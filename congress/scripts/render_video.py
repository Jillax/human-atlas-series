#!/usr/bin/env python3
"""Render the caucus radar deck to a 1920x1080 H.264 video."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from playwright.sync_api import sync_playwright

from build_deck import main as build_deck

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web" / "deck.html"
OUT = ROOT / "output"
FRAMES = OUT / "frames"
CLIPS = OUT / "clips"

DRAW_FRAMES = 12
FPS = 30
SCENE_SECONDS = 20.0
HOLD = SCENE_SECONDS - DRAW_FRAMES / FPS
BGM_DIR = Path(r"D:\03_工作项目\Codex\高考题大起底\雷达图项目\BGM库\历史List_古风DJ")
MIN_BITRATE = 180_000


def ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if not found:
        raise SystemExit("ffmpeg not found")
    return found


def encode_scene(draw_dir: Path, hold: Path, hold_seconds: float, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    filter_complex = (
        "[0:v]scale=1920:1080,format=yuv420p,fps=30[d];"
        "[1:v]scale=1920:1080,format=yuv420p,fps=30[h];"
        "[d][h]concat=n=2:v=1:a=0[v]"
    )
    result = subprocess.run(
        [
            ffmpeg(), "-y",
            "-framerate", str(FPS), "-i", str(draw_dir / "f_%02d.png"),
            "-loop", "1", "-framerate", str(FPS), "-t", f"{hold_seconds:.3f}", "-i", str(hold),
            "-filter_complex", filter_complex,
            "-map", "[v]",
            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            str(dest),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        raise SystemExit(result.stderr[-2000:])


def probe(path: Path) -> tuple[int, float]:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "a:0",
            "-show_entries", "stream=bit_rate", "-show_entries", "format=duration",
            "-of", "json", str(path),
        ],
        text=True,
    )
    data = json.loads(out)
    stream_rate = int((data.get("streams") or [{}])[0].get("bit_rate") or 0)
    format_rate = int(data["format"].get("bit_rate") or 0)
    return stream_rate or format_rate, float(data["format"]["duration"])


def pick_tracks(need_seconds: float) -> list[Path]:
    """Catalog order, bitrate at least 180 kbps, skip hour-long loops and the long compilation."""
    ranked = sorted(BGM_DIR.glob("*.m4a"), key=lambda item: int(item.name.split("_", 1)[0]))
    chosen = []
    covered = 0.0
    for path in ranked:
        bitrate, duration = probe(path)
        if bitrate < MIN_BITRATE or duration >= 900:
            continue
        chosen.append(path)
        covered += duration - (0.8 if chosen[:-1] else 0)
        if covered >= need_seconds + 2:
            break
    return chosen


def build_bgm(duration: float, dest: Path) -> None:
    tracks = pick_tracks(duration)
    if not tracks:
        raise SystemExit(f"No high-bitrate tracks in {BGM_DIR}")
    print("bgm", len(tracks), "tracks")
    for path in tracks:
        print(" ", path.name)
    cmd = [ffmpeg(), "-y"]
    for path in tracks:
        cmd += ["-i", str(path)]
    filters = []
    label = "[0:a]"
    for index in range(1, len(tracks)):
        out = "[mix]" if index == len(tracks) - 1 else f"[a{index}]"
        filters.append(f"{label}[{index}:a]acrossfade=d=0.8:c1=tri:c2=tri{out}")
        label = out
    fade_out = max(duration - 3, 0)
    filters.append(
        f"[mix]volume=-3dB,afade=t=in:st=0:d=1,afade=t=out:st={fade_out:.2f}:d=3,atrim=0:{duration:.3f}[bed]"
    )
    cmd += [
        "-filter_complex", ";".join(filters),
        "-map", "[bed]",
        "-c:a", "aac", "-b:a", "256k",
        str(dest),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        raise SystemExit(result.stderr[-2000:])


def concat(clips: list[Path], dest: Path) -> None:
    listing = dest.with_suffix(".txt")
    listing.write_text("".join(f"file '{path.as_posix()}'\n" for path in clips), encoding="utf-8")
    subprocess.run(
        [
            ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
            "-c", "copy", "-movflags", "+faststart", str(dest),
        ],
        check=True,
        capture_output=True,
    )


def main() -> None:
    build_deck()
    if FRAMES.exists():
        shutil.rmtree(FRAMES)
    FRAMES.mkdir(parents=True)
    CLIPS.mkdir(parents=True, exist_ok=True)
    clips: list[Path] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        page.goto(WEB.as_uri())
        page.wait_for_selector("#stage[data-ready]")
        count = page.evaluate("() => window.SCENE_COUNT")
        for index in range(count):
            page.evaluate("(i) => window.renderScene(i)", index)
            page.wait_for_selector("#stage[data-ready]")
            scene_dir = FRAMES / f"{index:02d}"
            scene_dir.mkdir()
            for frame in range(DRAW_FRAMES):
                page.evaluate("(p) => window.setProgress(p)", frame / (DRAW_FRAMES - 1))
                page.screenshot(path=str(scene_dir / f"f_{frame:02d}.png"))
            hold = scene_dir / "hold.png"
            page.evaluate("() => window.setProgress(1)")
            page.screenshot(path=str(hold))
            dest = CLIPS / f"{index:02d}.mp4"
            encode_scene(scene_dir, hold, HOLD, dest)
            clips.append(dest)
            print("scene", index, dest.name)
        browser.close()
    silent = OUT / "_silent.mp4"
    final = OUT / "国会党团八维_Top30.mp4"
    concat(clips, silent)
    duration = SCENE_SECONDS * len(clips)
    bed = OUT / "_bgm.m4a"
    build_bgm(duration, bed)
    mux = subprocess.run(
        [
            ffmpeg(), "-y", "-i", str(silent), "-i", str(bed),
            "-map", "0:v", "-map", "1:a",
            "-c:v", "copy", "-c:a", "copy",
            "-shortest", "-movflags", "+faststart",
            str(final),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if mux.returncode != 0:
        raise SystemExit(mux.stderr[-2000:])
    print("wrote", final)


if __name__ == "__main__":
    main()
