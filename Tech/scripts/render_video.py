#!/usr/bin/env python3
"""
Razor-Sharp Lossless PNG-Frame + FFmpeg CRF-14 Master 1080p MP4 Renderer
for the 60-Field Global Tech Atlas.

Browser JavaScript and CSS animations advance on an explicit 30fps
timeline. Captures are independent of host load and PNG encoding time.
The final entrance frame is held until the original beat-aligned cut.

Usage:
  python scripts/render_video.py --force --workers 4
"""

import argparse
import concurrent.futures
import functools
import http.server
import json
import shutil
import socketserver
import subprocess
import sys
import threading
import time
from pathlib import Path
from datetime import datetime, timedelta, timezone

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"
BGM_DIR = ROOT / "bgm"
OUT_DIR = ROOT / "output"
CLIPS_DIR = OUT_DIR / "clips_hq"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_static_server(directory: Path) -> tuple[http.server.ThreadingHTTPServer, int]:
    handler = functools.partial(QuietHandler, directory=str(directory))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    httpd.daemon_threads = True
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def find_bgm_tracks(explicit_path: str | None) -> list[Path]:
    if explicit_path:
        p = Path(explicit_path)
        if p.exists():
            return [p]
        print(f"[WARN] Specified BGM not found: {p}", file=sys.stderr)
        return []

    BGM_DIR.mkdir(parents=True, exist_ok=True)
    exts = (".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg")
    candidates = [p for p in BGM_DIR.iterdir() if p.is_file() and p.suffix.lower() in exts]
    # Order cleanly: R3cover first, then Space Only Advance, then HEAVENLY JUMPSTYLE, then others
    def sort_key(p: Path):
        n = p.name.lower()
        if "r3cover" in n or "lazer" in n:
            return (0, n)
        if "space" in n or "advance" in n or "timecop" in n:
            return (1, n)
        if "disco" in n or "ecstatic" in n or "heavenly" in n:
            return (2, n)
        return (3, n)
    return sorted(candidates, key=sort_key)


def build_playlist_audio(bgm_tracks: list[Path], total_duration: float, bgm_volume: float) -> Path:
    """Build a loudness-balanced, 2.5s crossfaded seamless BGM master covering total_duration."""
    master_wav = OUT_DIR / "_bgm_master.m4a"
    # Repeat track list enough times so combined duration easily exceeds total_duration
    playlist = []
    # Probe each track's duration via ffprobe
    durs = []
    for t in bgm_tracks:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(t)],
            text=True,
        ).strip()
        durs.append(float(out) if out else 180.0)

    acc = 0.0
    idx = 0
    while acc < total_duration + 15.0:
        playlist.append(bgm_tracks[idx % len(bgm_tracks)])
        acc += max(10.0, durs[idx % len(durs)] - 2.5)
        idx += 1

    cmd = ["ffmpeg", "-y"]
    for p in playlist:
        cmd += ["-i", str(p)]

    # Normalize each input's loudness so all 3 tracks have consistent volume, then chain acrossfade=d=2.5
    fc_parts = []
    for i in range(len(playlist)):
        fc_parts.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-16:TP=-1.5:LRA=11[a{i}]")

    if len(playlist) == 1:
        last_lbl = "a0"
    else:
        prev = "a0"
        for i in range(1, len(playlist)):
            nxt = f"m{i}"
            fc_parts.append(f"[{prev}][a{i}]acrossfade=d=2.5:c1=tri:c2=tri[{nxt}]")
            prev = nxt
        last_lbl = prev

    fade_out_st = max(0.0, total_duration - 3.0)
    fc_parts.append(
        f"[{last_lbl}]atrim=0:{total_duration:.3f},volume={bgm_volume},"
        f"afade=t=in:st=0:d=1.5,afade=t=out:st={fade_out_st:.3f}:d=3.0[aout]"
    )

    cmd += [
        "-filter_complex", ";".join(fc_parts),
        "-map", "[aout]",
        "-c:a", "aac", "-b:a", "256k",
        str(master_wav),
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"BGM playlist build failed:\n{res.stderr[-1200:]}")
    return master_wav


def slide_duration(s_idx: int, total_slides: int, intro_sec: float, field_sec: float, outro_sec: float) -> float:
    if s_idx == 0:
        return intro_sec
    if s_idx == total_slides - 1:
        return outro_sec
    return field_sec


FPS = 30
ENTRANCE_FRAMES = 54
CLOCK_EPOCH = datetime(2026, 1, 1, tzinfo=timezone.utc)


def open_frame_clock(context):
    page = context.new_page()
    page.clock.install(time=CLOCK_EPOCH)
    page.clock.pause_at(CLOCK_EPOCH + timedelta(minutes=1))
    return page


def start_field_motion(page, url):
    page.goto(f"{url}&frameclock=1", wait_until="domcontentloaded", timeout=30000)
    page.locator('[data-capture-ready="true"]').wait_for(state="attached", timeout=10000)
    # Playwright's virtual requestAnimationFrame callbacks run on a 16 ms grid.
    phase = page.evaluate("Math.round(performance.now()) % 16")
    if phase:
        page.clock.run_for(16 - phase)
    page.evaluate("window.__startAtlasCapture()")
    page.locator(".field-screen").wait_for(state="attached", timeout=10000)
    page.evaluate("""async () => {
        await document.fonts.ready;
        await Promise.all([...document.images].map(img => img.decode().catch(() => undefined)));
    }""")


def step_field_motion(page, previous_ms, target_ms):
    if target_ms != previous_ms:
        page.clock.run_for(target_ms - previous_ms)
    page.evaluate("""time => {
        for (const animation of document.getAnimations()) {
            animation.pause();
            animation.currentTime = time;
        }
    }""", target_ms)


def capture_field_entrance(page, url, fdir, entrance_frames=ENTRANCE_FRAMES):
    """Advance JS timers and CSS animations to the same absolute frame times."""
    start_field_motion(page, url)
    previous_ms = 0
    for frame in range(entrance_frames):
        target_ms = round(1000 * frame / FPS)
        step_field_motion(page, previous_ms, target_ms)
        name = "final.png" if frame == entrance_frames - 1 else f"f_{frame:03d}.png"
        page.screenshot(path=str(fdir / name), type="png", animations="allow")
        previous_ms = target_ms


def _render_batch_worker(
    worker_id: int,
    port: int,
    batch: list[tuple[int, float, int, str]],
    force: bool,
    beat_sync: bool = False,
    num_fields: int = 72,
    outro_index: int = 74,
) -> list[int]:
    """Capture lossless 1920x1080 PNG entrance sequence + final hold frame, then encode CRF 14 MP4."""
    tmp_root = OUT_DIR / f"_png_w{worker_id}"
    tmp_root.mkdir(parents=True, exist_ok=True)
    done = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={"width": 1920, "height": 1080},
                device_scale_factor=1,
            )
            page = context.new_page()
            animation_page = None

            for s_idx, dur, dur_frames, accent_hex in batch:
                clip_mp4 = CLIPS_DIR / f"clip_{s_idx:02d}.mp4"
                if clip_mp4.exists() and not force:
                    done.append(s_idx)
                    continue

                fdir = tmp_root / f"s_{s_idx:02d}"
                if fdir.exists():
                    shutil.rmtree(fdir)
                fdir.mkdir(parents=True, exist_ok=True)

                is_field = (s_idx > 0 and s_idx <= num_fields)
                if is_field:
                    if animation_page is None:
                        animation_page = open_frame_clock(context)
                    url = f"http://127.0.0.1:{port}/?export=1&slide={s_idx}&dur={dur:.3f}&notopbar=1"
                    capture_field_entrance(animation_page, url, fdir)
                    final_png = fdir / "final.png"
                    hold_sec = max(1.0, dur - (ENTRANCE_FRAMES - 1) / FPS + 0.5)
                    fade_in_d = 0.08
                    fade_out_d = 0.08
                    fade_out_st = max(0.0, dur - fade_out_d)
                    hex_col = accent_hex.lstrip("#")

                    # Join the fixed-clock entrance, final hold, and progress bar.
                    fc = (
                        f"[0:v]fps=30,setpts=PTS-STARTPTS[v0];"
                        f"[1:v]fps=30,setpts=PTS-STARTPTS[v1];"
                        f"[v0][v1]concat=n=2:v=1:a=0,"
                        f"drawbox=x=0:y=0:w='min(1920,1920*t/{dur:.4f})':h=3:color=0x{hex_col}@0.95:t=fill,"
                        f"fade=t=in:st=0:d={fade_in_d:.2f},fade=t=out:st={fade_out_st:.4f}:d={fade_out_d:.2f},"
                        f"format=yuv420p[vout]"
                    )
                    cmd = [
                        "ffmpeg", "-y",
                        "-framerate", str(FPS), "-i", str(fdir / "f_%03d.png"),
                        "-loop", "1", "-t", f"{hold_sec:.3f}", "-i", str(final_png),
                        "-filter_complex", fc,
                        "-map", "[vout]",
                        "-frames:v", str(dur_frames),
                        "-c:v", "libx264", "-preset", "medium", "-profile:v", "high", "-level", "4.2",
                        "-g", "60", "-keyint_min", "60", "-sc_threshold", "0", "-x264-params", "open-gop=0",
                        "-crf", "14", "-an",
                        str(clip_mp4),
                    ]
                else:
                    # Intro (slide 0), Summary (slide 61), & Outro Notes (slide 62): unified smooth fades
                    url = f"http://127.0.0.1:{port}/?export=1&slide={s_idx}&dur={dur:.3f}&notopbar=1"
                    page.goto(url, wait_until="networkidle", timeout=30000)
                    # Wait long enough for all staggered matrix cells & counters to settle at 100% opacity
                    page.wait_for_timeout(1900 if s_idx > num_fields else 400)
                    still_png = fdir / "still.png"
                    page.screenshot(path=str(still_png), type="png")
                    fade_in_d = 0.80 if s_idx == 0 else 0.30
                    fade_out_d = 2.00 if s_idx == outro_index else 0.30
                    fade_out_st = max(0.0, dur - fade_out_d)
                    vf = f"fps=30,fade=t=in:st=0:d={fade_in_d:.2f},fade=t=out:st={fade_out_st:.4f}:d={fade_out_d:.2f},format=yuv420p"
                    cmd = [
                        "ffmpeg", "-y",
                        "-loop", "1", "-t", f"{dur + 0.5:.3f}", "-i", str(still_png),
                        "-vf", vf,
                        "-frames:v", str(dur_frames),
                        "-c:v", "libx264", "-preset", "medium", "-profile:v", "high", "-level", "4.2",
                        "-g", "60", "-keyint_min", "60", "-sc_threshold", "0", "-x264-params", "open-gop=0",
                        "-crf", "14", "-an",
                        str(clip_mp4),
                    ]

                res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
                if res.returncode != 0:
                    raise RuntimeError(f"FFmpeg HQ clip failed for slide {s_idx}:\n{res.stderr[-900:]}")
                shutil.rmtree(fdir, ignore_errors=True)
                done.append(s_idx)
                print(f"   [W{worker_id}] HQ clip_{s_idx:02d}.mp4 ({dur:.2f}s / {dur_frames}f) OK", flush=True)

            browser.close()
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)
    return done


def render_hq_clips(
    slide_indices: list[int],
    accents: dict[int, str],
    durations_map: dict[int, tuple[float, int]],
    force: bool = False,
    workers: int = 4,
    beat_sync: bool = False,
    num_fields: int = 72,
    outro_index: int = 74,
) -> list[Path]:
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    httpd, port = start_static_server(WEB_DIR)
    actual_workers = max(1, min(workers, len(slide_indices)))
    print(f"[1/2] Local server http://127.0.0.1:{port} — rendering {len(slide_indices)} LOSSLESS-PNG -> CRF-14 clips ({actual_workers} workers, beat_sync={beat_sync})...")

    items = [
        (s_idx, durations_map[s_idx][0], durations_map[s_idx][1], accents.get(s_idx, "#f0b94b"))
        for s_idx in slide_indices
    ]
    batches: list[list[tuple[int, float, int, str]]] = [[] for _ in range(actual_workers)]
    for i, item in enumerate(items):
        batches[i % actual_workers].append(item)

    t0 = time.time()
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=actual_workers) as ex:
            futs = [
                ex.submit(_render_batch_worker, wid + 1, port, b, force, beat_sync, num_fields, outro_index)
                for wid, b in enumerate(batches)
                if b
            ]
            for fut in concurrent.futures.as_completed(futs):
                fut.result()
    finally:
        httpd.shutdown()

    clips = [CLIPS_DIR / f"clip_{s_idx:02d}.mp4" for s_idx in slide_indices]
    print(f"   All {len(clips)} razor-sharp HQ clips rendered in {time.time() - t0:.1f}s.")
    return clips


def assemble_final_mp4(
    slide_indices: list[int],
    durations_map: dict[int, tuple[float, int]],
    bgm_tracks: list[Path],
    bgm_volume: float,
    out_mp4: Path,
    prebuilt_master_audio: Path | None = None,
):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    concat_file = OUT_DIR / "clips_hq_concat.txt"

    lines = []
    total_frames = 0
    for s_idx in slide_indices:
        clip = CLIPS_DIR / f"clip_{s_idx:02d}.mp4"
        if not clip.exists():
            raise FileNotFoundError(f"Missing clip {clip}.")
        escaped = clip.as_posix().replace("'", "'\\''")
        lines.append(f"file '{escaped}'")
        total_frames += durations_map[s_idx][1]

    total_duration = total_frames / 30.0
    concat_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file)]

    master_audio = None
    delete_master = False
    if prebuilt_master_audio and prebuilt_master_audio.exists():
        print(f"[2/2] Muxing prebuilt beat-synced Synthwave master audio: {prebuilt_master_audio.name}")
        master_audio = prebuilt_master_audio
    elif bgm_tracks:
        names = " -> ".join(p.name for p in bgm_tracks)
        print(f"[2/2] Building loudness-normalized crossfaded BGM playlist ({len(bgm_tracks)} tracks): {names}")
        master_audio = build_playlist_audio(bgm_tracks, total_duration, bgm_volume)
        delete_master = True

    if master_audio:
        cmd += [
            "-i", str(master_audio),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "copy",
            "-shortest",
            "-movflags", "+faststart",
            str(out_mp4),
        ]
    else:
        cmd += ["-c:v", "copy", "-movflags", "+faststart", str(out_mp4)]

    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    if delete_master and master_audio and master_audio.exists():
        master_audio.unlink(missing_ok=True)
    if res.returncode != 0:
        print("FFmpeg assembly failed:\n", res.stderr[-1500:], file=sys.stderr)
        sys.exit(res.returncode)

    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"\nSUCCESS! Rendered RAZOR-SHARP 1080p MP4: {out_mp4} ({size_mb:.2f} MB, {total_duration:.2f}s / {total_frames}f, CRF 14, 1920x1080 @ 30fps)")


def main():
    parser = argparse.ArgumentParser(description="Render razor-sharp lossless-PNG -> CRF-14 1080p MP4.")
    parser.add_argument("--slides", type=str, default="", help="Comma-separated slide indices. Default: all.")
    parser.add_argument("--intro-sec", type=float, default=20.0)
    parser.add_argument("--field-sec", type=float, default=20.0)
    parser.add_argument("--outro-sec", type=float, default=20.0)
    parser.add_argument("--beat-schedule", type=str, default="", help="Path to beat_schedule.json for frame-exact beat-synced cuts.")
    parser.add_argument("--bgm", type=str, default=None)
    parser.add_argument("--bgm-volume", type=float, default=0.88)
    parser.add_argument("--output", type=str, default="")
    parser.add_argument("--skip-record", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    data = json.loads((WEB_DIR / "data" / "full_60_data.json").read_text(encoding="utf-8"))
    total_slides = len(data["fields"]) + 3 + bool(data["meta"].get("country_ranking"))
    accents = {i + 1: f.get("accent", "#f0b94b") for i, f in enumerate(data["fields"])}

    slide_indices = [int(x.strip()) for x in args.slides.split(",") if x.strip()] if args.slides else list(range(total_slides))

    beat_sync = False
    prebuilt_master = None
    durations_map: dict[int, tuple[float, int]] = {}
    if args.beat_schedule:
        sched = json.loads(Path(args.beat_schedule).read_text(encoding="utf-8"))
        beat_sync = True
        for entry in sched["slides"]:
            durations_map[int(entry["slide"])] = (float(entry["duration_sec"]), int(entry["frames"]))
        if not set(slide_indices).issubset(durations_map) or (not args.slides and len(durations_map) != total_slides):
            parser.error("Beat schedule does not match the current slide catalog")
        if sched.get("master_audio"):
            prebuilt_master = Path(sched["master_audio"])
    else:
        for s_idx in range(total_slides):
            d = slide_duration(s_idx, total_slides, args.intro_sec, args.field_sec, args.outro_sec)
            f = int(round(d * 30))
            durations_map[s_idx] = (f / 30.0, f)

    bgm_tracks = [] if prebuilt_master else find_bgm_tracks(args.bgm)
    out_mp4 = Path(args.output) if args.output else (OUT_DIR / "global_tech_atlas_1080p.mp4")

    if not args.skip_record:
        render_hq_clips(
            slide_indices=slide_indices,
            accents=accents,
            durations_map=durations_map,
            force=args.force,
            workers=args.workers,
            beat_sync=beat_sync,
            num_fields=len(data["fields"]),
            outro_index=total_slides - 1,
        )

    assemble_final_mp4(
        slide_indices=slide_indices,
        durations_map=durations_map,
        bgm_tracks=bgm_tracks,
        bgm_volume=args.bgm_volume,
        out_mp4=out_mp4,
        prebuilt_master_audio=prebuilt_master,
    )


if __name__ == "__main__":
    main()
