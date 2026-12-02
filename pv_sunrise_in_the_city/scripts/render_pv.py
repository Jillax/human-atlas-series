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

PROJECT_DIR = r"D:\03_工作项目\做视频\pv_sunrise_in_the_city"
AUDIO_PATH = r"D:\03_工作项目\做视频\bgm\synthwave\07_Bloume_Sunrise_in_the_City.flac"
DATA_PATH = os.path.join(PROJECT_DIR, "data", "audio_features.json")
OUT_DIR = os.path.join(PROJECT_DIR, "output")
SEG_DIR = os.path.join(OUT_DIR, "segments_1080p")
FINAL_MP4 = os.path.join(OUT_DIR, "Bloume_Sunrise_in_the_City_PV_1080p.mp4")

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

    # Use NVIDIA RTX 4060 hardware NVENC (high-quality CQ 15, preset p6) for blazing fast studio quality!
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
            "--no-sandbox",
            "--enable-webgl",
            "--ignore-gpu-blocklist",
            "--use-gl=angle",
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
    sample_dir = os.path.join(OUT_DIR, "qa_1080p")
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
            print(f"QA Sample -> {out_jpg}")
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
    print(f"Multi-threaded asset server on http://127.0.0.1:{port}")

    if args.samples_only:
        # 10 iconic moments covering ALL visual modes across the entire song!
        qa_points = [
            ("01_intro_title",     220),   # 0:07.3 Opening Cinema Magazine Title
            ("02_gp_sketch_build", 940),   # 0:31.3 Real Blender 5.2 Grease Pencil Build!
            ("03_ignition_kick",   1095),  # 0:36.5 First Kick Kinetic Hero + GP overlay
            ("04_manga_triptych",  1410),  # 0:47.0 Diagonal Manga 3-Panel Split-Screen!
            ("05_drop1_horizon",   1740),  # 0:58.0 Drop 1 Bay Bridge + Giant Watermark
            ("06_cockpit_hud",     2160),  # 1:12.0 80s Cockpit POV + Digital Speed HUD
            ("07_synth_3d_pip",    2820),  # 1:34.0 GLSL 3D Outrun Grid + Slanted Anime PiP!
            ("08_viewfinder",      3600),  # 2:00.0 35mm Viewfinder Breakdown Interlude
            ("09_climax_gp_build", 4695),  # 2:36.5 Blender 5.2 Golden GP Climax Build + Giant Word!
            ("10_final_sunrise",   4815),  # 2:40.5 IMAX Final Golden Sunrise Drop!
        ]
        snapshot_qa(port, qa_points)
        httpd.shutdown()
        return

    workers = min(args.workers, max(1, total_frames // 30))
    print(f"=== Rendering Bloume - Sunrise in the City PV (1080p NVENC Master) ===")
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

    print(f"Muxing final 1080p video + 320kbps AAC audio -> {FINAL_MP4}")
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
