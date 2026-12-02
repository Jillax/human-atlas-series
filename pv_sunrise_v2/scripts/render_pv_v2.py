import argparse
import base64
import functools
import http.server
import json
import os
import subprocess
import threading
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

PROJECT_DIR = r"D:\03_工作项目\做视频\pv_sunrise_v2"
AUDIO_PATH = r"D:\03_工作项目\做视频\bgm\synthwave\07_Bloume_Sunrise_in_the_City.flac"
DATA_PATH = os.path.join(PROJECT_DIR, "data", "audio_features.json")
OUT_DIR = os.path.join(PROJECT_DIR, "output")
SEG_DIR = os.path.join(OUT_DIR, "segments_1080p")
FINAL_MP4 = os.path.join(OUT_DIR, "Bloume_Sunrise_in_the_City_PV_v2_1080p.mp4")

WIDTH = 1920
HEIGHT = 1080


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_http_server(directory: str):
    handler = functools.partial(QuietHandler, directory=directory)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    httpd.daemon_threads = True
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def render_chunk(args):
    worker_id, start_frame, end_frame, fps, port, seg_path, force = args
    if (not force) and os.path.exists(seg_path) and os.path.getsize(seg_path) > 3 * 1024 * 1024:
        print(f"  [Worker {worker_id}] Reusing segment {os.path.basename(seg_path)}", flush=True)
        return worker_id, seg_path, 0.0

    from playwright.sync_api import sync_playwright

    ffmpeg_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(fps),
        "-i", "-",
        "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "15", "-b:v", "0",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        seg_path,
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    count = end_frame - start_frame

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=[
            "--no-sandbox", "--enable-webgl", "--ignore-gpu-blocklist", "--use-gl=angle"
        ])
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
        page.goto(f"http://127.0.0.1:{port}/web/index.html?render=1", wait_until="domcontentloaded")
        page.wait_for_function("window.__PV_READY__ === true || window.__PV_ERROR__", timeout=90000)
        err = page.evaluate("window.__PV_ERROR__ || null")
        if err:
            raise RuntimeError(f"Page init error: {err}")

        for idx, f in enumerate(range(start_frame, end_frame)):
            b64 = page.evaluate("""(f) => {
                window.renderFrame(f);
                return document.getElementById('composite').toDataURL('image/jpeg', 0.96).slice(23);
            }""", f)
            proc.stdin.write(base64.b64decode(b64))
            if (idx + 1) % 150 == 0 or (idx + 1) == count:
                elapsed = time.time() - t0
                fps_rate = (idx + 1) / max(0.01, elapsed)
                print(f"  [Worker {worker_id}] {idx + 1}/{count} frames ({fps_rate:.1f} fps)", flush=True)

        browser.close()

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg segment {worker_id} failed with code {ret}")
    return worker_id, seg_path, time.time() - t0


def snapshot_qa(port: int, frames: list[tuple[str, int]]):
    from playwright.sync_api import sync_playwright
    sample_dir = os.path.join(OUT_DIR, "qa_v2_1080p")
    os.makedirs(sample_dir, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=[
            "--no-sandbox", "--enable-webgl", "--ignore-gpu-blocklist", "--use-gl=angle"
        ])
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
        page.goto(f"http://127.0.0.1:{port}/web/index.html?render=1", wait_until="domcontentloaded")
        page.wait_for_function("window.__PV_READY__ === true || window.__PV_ERROR__", timeout=90000)
        err = page.evaluate("window.__PV_ERROR__ || null")
        if err:
            raise RuntimeError(f"Page init error: {err}")
        for label, f in frames:
            b64 = page.evaluate("""(f) => {
                window.renderFrame(f);
                return document.getElementById('composite').toDataURL('image/jpeg', 0.95).slice(23);
            }""", f)
            out_jpg = os.path.join(sample_dir, f"{label}_f{f:05d}.jpg")
            with open(out_jpg, "wb") as fp:
                fp.write(base64.b64decode(b64))
            print(f"QA v2 -> {out_jpg}")
        browser.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--samples-only", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    os.makedirs(SEG_DIR, exist_ok=True)
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        meta = json.load(f)

    fps = meta["fps"]
    total_frames = meta["total_frames"]

    httpd, port = start_http_server(PROJECT_DIR)
    print(f"Multi-threaded v2 server on http://127.0.0.1:{port}")

    if args.samples_only:
        qa_points = [
            ("01_rainy_skyline",   210),   # 0:07.0 World 0 Rainy Blue-Hour Skyline + Intro Title
            ("02_gp_3d_blueprint", 920),   # 0:30.6 Native Blender 5.2 3D GP Metropolis Orbit Build!
            ("03_highway_car",     1110),  # 0:37.0 World 1 3D Neon Highway + Blender Retro Car!
            ("04_live_triptych",   1420),  # 0:47.3 LIVE 3-World Diagonal Split-Screen!
            ("05_bay_bridge_drop", 1800),  # 1:00.0 World 2 Volumetric Clouds + Bay Bridge + Train!
            ("06_outrun_ring",     2760),  # 1:32.0 World 3 Outrun Grid + 32-Band Radial Sculpture!
            ("07_balcony_clouds",  3660),  # 2:02.0 World 4 Cloud Sea + Blender Balcony Traveler!
            ("08_golden_gp_build", 4690),  # 2:36.3 Native Blender 5.2 Golden GP Climax Build!
            ("09_godrays_climax",  4840),  # 2:41.3 World 5 REAL Volumetric God Rays Sunrise Climax!
            ("10_morning_epilogue",6060),  # 3:22.0 World 0 Full-Circle Radiant Morning Skyline!
        ]
        snapshot_qa(port, qa_points)
        httpd.shutdown()
        return

    workers = min(args.workers, max(1, total_frames // 30))
    print(f"=== Rendering Bloume - Sunrise in the City PV v2.0 (100% Pure Code + Blender 5.2 GP) ===")
    print(f"Resolution: {WIDTH}x{HEIGHT} @ {fps}fps | Total Frames: {total_frames} | Workers: {workers}")

    chunk_size = (total_frames + workers - 1) // workers
    jobs = []
    seg_paths = []
    for w in range(workers):
        s = w * chunk_size
        e = min(total_frames, s + chunk_size)
        if s >= e:
            continue
        seg_path = os.path.join(SEG_DIR, f"seg_{w:02d}.mp4")
        seg_paths.append(seg_path)
        jobs.append((w, s, e, fps, port, seg_path, args.force))

    t_all = time.time()
    with ProcessPoolExecutor(max_workers=len(jobs)) as ex:
        futures = [ex.submit(render_chunk, job) for job in jobs]
        for fut in as_completed(futures):
            wid, sp, dt = fut.result()
            print(f"[DONE] Segment {wid:02d} -> {os.path.basename(sp)} in {dt:.1f}s", flush=True)

    httpd.shutdown()

    concat_list = os.path.join(SEG_DIR, "concat.txt")
    with open(concat_list, "w", encoding="utf-8") as f:
        for sp in seg_paths:
            f.write(f"file '{sp.replace(os.sep, '/')}'\n")

    print(f"Muxing final v2 1080p master + 320kbps AAC audio -> {FINAL_MP4}")
    mux_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
        "-f", "concat", "-safe", "0", "-i", concat_list,
        "-i", AUDIO_PATH,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "320k", "-ar", "44100",
        "-shortest", "-movflags", "+faststart",
        FINAL_MP4,
    ]
    subprocess.run(mux_cmd, check=True)
    size_mb = os.path.getsize(FINAL_MP4) / (1024 * 1024)
    print(f"=== COMPLETE! {FINAL_MP4} ({size_mb:.1f} MB) in {time.time() - t_all:.1f}s ===")


if __name__ == "__main__":
    main()
