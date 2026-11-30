#!/usr/bin/env python3
"""
Frame-exact stitcher: replaces updated slides from output/clips_hq/clip_XX.mp4
into the existing release MP4 while keeping the exact beat-synced audio track,
and re-encodes the entire 25:48 video stream in ONE unified pass with strict
2-second Closed GOP (libx264 CRF-14, -g 60 -keyint_min 60 -sc_threshold 0 open-gop=0)
to eliminate any Bilibili / hardware-decoder mosaic/glitch issues.
"""

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BEAT_SCHEDULE = ROOT / "output" / "beat_schedule.json"
RELEASE_MP4 = ROOT / "release" / "archive" / "人类现代科技史实力图谱_1950-2026_1080p_v4.1.mp4"
if not RELEASE_MP4.exists():
    RELEASE_MP4 = ROOT / "release" / "人类现代科技史实力图谱_1950-2026_1080p.mp4"
CLIPS_DIR = ROOT / "output" / "clips_hq"
OUT_MP4 = ROOT / "output" / "人类现代科技史实力图谱_1950-2026_1080p_v4.1_soviet.mp4"
TMP_DIR = ROOT / "output" / "_stitch_tmp"


def main():
    sched = json.loads(BEAT_SCHEDULE.read_text(encoding="utf-8"))
    slides = sorted(sched["slides"], key=lambda x: int(x["slide"]))
    total_frames = sum(int(s["frames"]) for s in slides)

    if TMP_DIR.exists():
        shutil.rmtree(TMP_DIR)
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    # Group consecutive unchanged slides into contiguous ranges from RELEASE_MP4
    # to minimize seeking & extraction overhead, while splicing in every updated clip_XX.mp4
    segments = []  # list of ("orig", start_f, end_f) or ("clip", slide_idx, clip_path, frames)
    cur_orig_start = None
    cur_orig_end = None

    for s in slides:
        idx = int(s["slide"])
        st_f = int(s["start_frame"])
        en_f = int(s["end_frame"])
        n_f = int(s["frames"])
        clip_p = CLIPS_DIR / f"clip_{idx:02d}.mp4"
        if clip_p.exists():
            if cur_orig_start is not None:
                segments.append(("orig", cur_orig_start, cur_orig_end))
                cur_orig_start = None
                cur_orig_end = None
            segments.append(("clip", idx, clip_p, n_f))
        else:
            if cur_orig_start is None:
                cur_orig_start = st_f
                cur_orig_end = en_f
            else:
                cur_orig_end = en_f

    if cur_orig_start is not None:
        segments.append(("orig", cur_orig_start, cur_orig_end))

    print(f"Prepared {len(segments)} stitch segments covering {total_frames} frames ({total_frames/30:.2f}s).")
    t0 = time.time()

    # Extract each segment to an intermediate lossless-quality CFR 30fps segment, OR even cleaner:
    # extract contiguous original ranges with frame-exact trim + re-encode all into unified 2s closed-GOP!
    # Using concat demuxer on uniformly encoded intermediate segments vs single filter_complex:
    # Actually, extracting contiguous 'orig' ranges with -c:v libx264 -crf 10 -preset ultrafast (lossless-grade)
    # and then running ONE final unified CRF-14 2s Closed-GOP pass guarantees ZERO SEI/SPS discontinuities!
    concat_lines = []
    for i, seg in enumerate(segments):
        if seg[0] == "clip":
            _, idx, clip_p, n_f = seg
            print(f"  [{i+1:02d}/{len(segments)}] NEW  slide {idx:02d} ({n_f}f) -> {clip_p.name}")
            escaped = clip_p.resolve().as_posix().replace("'", "'\\''")
            concat_lines.append(f"file '{escaped}'")
        else:
            _, st_f, en_f = seg
            n_f = en_f - st_f
            st_sec = st_f / 30.0
            # Seek slightly before st_sec for fast accurate frame trim, then trim exact frames
            pre_seek = max(0.0, st_sec - 10.0)
            rel_start_f = st_f - int(round(pre_seek * 30.0))
            seg_mp4 = TMP_DIR / f"orig_{i:02d}_{st_f}_{en_f}.mp4"
            print(f"  [{i+1:02d}/{len(segments)}] ORIG frames [{st_f}, {en_f}) ({n_f}f)...")
            vf = (
                f"fps=30,"
                f"trim=start_frame={rel_start_f}:end_frame={rel_start_f + n_f},"
                f"setpts=PTS-STARTPTS,format=yuv420p"
            )
            cmd = [
                "ffmpeg", "-y", "-v", "error",
                "-ss", f"{pre_seek:.6f}",
                "-i", str(RELEASE_MP4),
                "-vf", vf,
                "-frames:v", str(n_f),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "12",
                "-an", str(seg_mp4),
            ]
            # Wait: -ss before -i on a 250-frame GOP may land on a slightly earlier keyframe,
            # so let's NOT guess rel_start_f with -ss before -i; instead use -ss after -i OR exact trim!
            # Even better: accurate single-pass trim with -ss before -i ONLY if we probe?
            # No! Putting -ss st_sec AFTER -i or using exact select is 100% frame-exact,
            # and decoding 1080p h264 on CPU runs at ~300fps (25 min takes only ~80s total!).
            # Even faster: use -ss (st_sec - 0.001) with NO pre_seek? No, -ss before -i is accurate in modern ffmpeg!
            # Let's verify: in ffmpeg >= 4, `-ss <time> -i <file>` is frame-accurate (decodes from preceding keyframe and discards up to <time>)!
            cmd = [
                "ffmpeg", "-y", "-v", "error",
                "-ss", f"{st_sec:.6f}",
                "-i", str(RELEASE_MP4),
                "-vf", "fps=30,setpts=PTS-STARTPTS,format=yuv420p",
                "-frames:v", str(n_f),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "12",
                "-g", "60", "-keyint_min", "60", "-sc_threshold", "0", "-x264-params", "open-gop=0",
                "-an", str(seg_mp4),
            ]
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if res.returncode != 0:
                print("Extract failed:", res.stderr, file=sys.stderr)
                sys.exit(res.returncode)
            escaped = seg_mp4.resolve().as_posix().replace("'", "'\\''")
            concat_lines.append(f"file '{escaped}'")

    concat_txt = TMP_DIR / "unified_concat.txt"
    concat_txt.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

    print(f"\n[Final Pass] Re-encoding unified 2s Closed-GOP CRF-14 1080p MP4 with original audio...")
    final_cmd = [
        "ffmpeg", "-y", "-v", "warning", "-stats",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-i", str(RELEASE_MP4),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-profile:v", "high", "-level", "4.2",
        "-g", "60", "-keyint_min", "60", "-sc_threshold", "0", "-x264-params", "open-gop=0",
        "-crf", "14", "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-shortest",
        "-movflags", "+faststart",
        str(OUT_MP4),
    ]
    res = subprocess.run(final_cmd)
    if res.returncode != 0:
        sys.exit(res.returncode)

    shutil.rmtree(TMP_DIR, ignore_errors=True)
    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"\nDONE in {time.time()-t0:.1f}s -> {OUT_MP4} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
