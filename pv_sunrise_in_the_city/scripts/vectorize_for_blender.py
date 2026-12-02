"""
Step 1: Vectorize our 11 anime film keyframes into clean comic/anime Grease Pencil stroke paths
using OpenCV multi-scale edge detection + contour approximation (Douglas-Peucker).
Saves compact stroke JSONs that Blender 5.2 Grease Pencil v3 imports and renders natively!
"""
import json
import os
import cv2
import numpy as np

PROJECT = r"D:\03_工作项目\做视频\pv_sunrise_in_the_city"
SCENE_DIR = os.path.join(PROJECT, "assets", "scenes")
STROKE_DIR = os.path.join(PROJECT, "data", "gp_strokes")
os.makedirs(STROKE_DIR, exist_ok=True)


def extract_anime_strokes(img_path: str, max_strokes: int = 520):
    raw = np.fromfile(img_path, dtype=np.uint8)
    img = cv2.imdecode(raw, cv2.IMREAD_COLOR)
    h, w = img.shape[:2]
    # Resize to standard 1280x720 working grid for clean anime line weight
    tw, th = 1280, 720
    img = cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA)

    # Bilateral filter keeps sharp architectural/anime edges while suppressing sky noise
    smooth = cv2.bilateralFilter(img, 7, 55, 55)
    gray = cv2.cvtColor(smooth, cv2.COLOR_BGR2GRAY)

    # Combine crisp Canny contours with strong luminance edges
    v = np.median(gray)
    lo = int(max(25, 0.55 * v))
    hi = int(min(220, 1.35 * v))
    edges = cv2.Canny(gray, lo, hi)

    # Slightly bridge 1px breaks for longer expressive pen strokes
    kernel = np.ones((2, 2), np.uint8)
    edges = cv2.dilate(edges, kernel, iterations=1)

    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)

    strokes = []
    for cnt in contours:
        arc = cv2.arcLength(cnt, False)
        if arc < 26:  # Filter tiny dust noise
            continue
        # Douglas-Peucker simplification for clean hand-drawn vector feel
        eps = max(1.6, arc * 0.0045)
        approx = cv2.approxPolyDP(cnt, eps, False)
        pts = approx.reshape(-1, 2)
        if len(pts) < 3:
            continue
        # Remove closed-contour doubling artifact from findContours (take first half if it retraces back)
        if len(pts) > 6:
            dist_end = np.linalg.norm(pts[0] - pts[-1])
            if dist_end < 6.0:
                pts = pts[: max(3, len(pts) // 2 + 1)]

        # Split contour if there is any jump > 28px (eliminates stray bridging lines)
        sub_segs = []
        cur = [pts[0]]
        for k in range(1, len(pts)):
            if np.linalg.norm(pts[k] - pts[k - 1]) > 28.0:
                if len(cur) >= 3:
                    sub_segs.append(np.array(cur))
                cur = [pts[k]]
            else:
                cur.append(pts[k])
        if len(cur) >= 3:
            sub_segs.append(np.array(cur))

        for seg_pts in sub_segs:
            norm_pts = []
            b_acc, g_acc, r_acc = 0.0, 0.0, 0.0
            for px, py in seg_pts:
                nx = ((px / tw) - 0.5) * (16.0 / 9.0) * 2.0
                ny = (0.5 - (py / th)) * 2.0
                norm_pts.append([round(float(nx), 4), round(float(ny), 4)])
                bgr = img[min(th - 1, int(py)), min(tw - 1, int(px))]
                b_acc += bgr[0]; g_acc += bgr[1]; r_acc += bgr[2]

            n = len(seg_pts)
            seg_len = float(cv2.arcLength(seg_pts.astype(np.float32), False))
            if seg_len < 22:
                continue
            strokes.append({
                "len": round(seg_len, 1),
                "rgb": [round(r_acc / (n * 255), 3), round(g_acc / (n * 255), 3), round(b_acc / (n * 255), 3)],
                "pts": norm_pts,
            })

    # Keep the longest, most structurally expressive anime strokes
    strokes.sort(key=lambda s: s["len"], reverse=True)
    strokes = strokes[:max_strokes]
    # Re-order strokes from left-to-right / horizon-outward for dramatic Build modifier reveal!
    strokes.sort(key=lambda s: (s["pts"][0][0] + s["pts"][0][1] * 0.35))
    return strokes


def main():
    files = sorted(f for f in os.listdir(SCENE_DIR) if f.endswith(".jpg"))
    for fname in files:
        in_path = os.path.join(SCENE_DIR, fname)
        base = os.path.splitext(fname)[0]
        out_path = os.path.join(STROKE_DIR, f"{base}_strokes.json")
        strokes = extract_anime_strokes(in_path, max_strokes=540)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump({"scene": base, "count": len(strokes), "strokes": strokes}, f, separators=(",", ":"))
        print(f"Vectorized {fname} -> {len(strokes)} Grease Pencil strokes ({os.path.getsize(out_path)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
