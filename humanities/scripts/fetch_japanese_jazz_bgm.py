#!/usr/bin/env python3
"""
Download 7 curated, strictly instrumental Japanese Jazz tracks at highest available
audio quality (extracted to lossless 48kHz FLAC) into humanities/bgm/.
"""

import json
import subprocess
from pathlib import Path

PROXY = "http://127.0.0.1:7897"
BGM_DIR = Path(r"D:\03_工作项目\做视频\humanities\bgm")
BGM_DIR.mkdir(parents=True, exist_ok=True)

TRACKS = [
    ("01_Ryo_Fukui_Scenery", "Ryo Fukui Scenery 1976"),
    ("02_bohemianvoodoo_Adria_Blue", "bohemianvoodoo Adria Blue"),
    ("03_Fox_Capture_Plan_Butterfly_Effect", "fox capture plan Butterfly Effect"),
    ("04_Nujabes_Aruarian_Dance", "Nujabes Aruarian Dance"),
    ("05_Uyama_Hiroto_81summer", "Uyama Hiroto 81summer"),
    ("06_JABBERLOOP_Shirokuma", "JABBERLOOP シロクマ"),
    ("07_T_Square_Twilight_in_Upper_West", "T-SQUARE Twilight in Upper West"),
]

BAD_WORDS = ("cover", "piano cover", "guitar cover", "karaoke", "tutorial", "lesson", "1 hour", "loop", "slowed", "reverb", "remix", "8d")


def pick_best_url(query: str) -> dict | None:
    cmd = [
        "yt-dlp",
        "--proxy", PROXY,
        "--dump-json",
        "--flat-playlist",
        "--no-warnings",
        f"ytsearch6:{query}",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=45)
    if res.returncode != 0:
        return None
    candidates = []
    for line in res.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            item = json.loads(line)
        except Exception:
            continue
        title = (item.get("title") or "").lower()
        dur = item.get("duration") or 0
        if not (150 <= dur <= 700):
            continue
        if any(bw in title for bw in BAD_WORDS):
            continue
        channel = (item.get("channel") or item.get("uploader") or "").lower()
        score = 0
        if "topic" in channel:
            score += 5
        if "official" in title or "official" in channel:
            score += 3
        if "live" in title:
            score -= 3
        candidates.append((score, dur, item))
    if not candidates:
        return None
    candidates.sort(key=lambda x: x[0], reverse=True)
    return candidates[0][2]


def download_track(fname: str, query: str) -> tuple[bool, str]:
    out_flac = BGM_DIR / f"{fname}.flac"
    if out_flac.exists() and out_flac.stat().st_size > 1_000_000:
        return True, f"ALREADY EXISTS: {out_flac.name}"

    cand = pick_best_url(query)
    if not cand:
        return False, f"NO MATCH for {query}"

    url = cand.get("webpage_url") or cand.get("url")
    if url and not url.startswith("http"):
        url = f"https://www.youtube.com/watch?v={url}"

    out_tmpl = str(BGM_DIR / f"{fname}.%(ext)s")
    cmd = [
        "yt-dlp",
        "--proxy", PROXY,
        "--extractor-args", "youtube:player_client=android,web",
        "-f", "bestaudio/best",
        "--extract-audio",
        "--audio-format", "flac",
        "--postprocessor-args", "ffmpeg:-ar 48000",
        "--no-playlist",
        "--no-warnings",
        "-o", out_tmpl,
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    if res.returncode != 0 or not out_flac.exists():
        return False, f"DL FAILED ({cand.get('title')}): {res.stderr[-300:]}"
    return True, f"OK: {out_flac.name} <- {cand.get('title')} ({cand.get('duration')}s, {cand.get('channel')})"


def main():
    for fname, query in TRACKS:
        ok, msg = download_track(fname, query)
        print(msg, flush=True)


if __name__ == "__main__":
    main()
