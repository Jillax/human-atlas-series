#!/usr/bin/env python3
"""Compare source track vs muxed master around the 07:07 / 428s region."""
import math
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

SRC = Path(r"D:\03_工作项目\做视频\bgm\synthwave\02_R3cover_Lazer_Boomerang.mp3")
MASTER = Path(r"D:\03_工作项目\做视频\Tech\output\_bgm_master_synthwave.m4a")
VIDEO = Path(r"D:\03_工作项目\做视频\Tech\release\archive\人类现代科技史实力图谱_1950-2026_1080p_v5.4.4.mp4")
OUT = Path(r"D:\03_工作项目\做视频\Tech\output\_audio_diag")
OUT.mkdir(parents=True, exist_ok=True)


def decode_wav(src: Path, dest: Path, ss: float | None, t: float | None):
    cmd = ["ffmpeg", "-y"]
    if ss is not None:
        cmd += ["-ss", f"{ss:.3f}"]
    cmd += ["-i", str(src)]
    if t is not None:
        cmd += ["-t", f"{t:.3f}"]
    cmd += ["-ac", "1", "-ar", "22050", str(dest)]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)


def envelope(wav_path: Path, hop_sec: float = 0.05):
    with wave.open(str(wav_path), "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        raw = w.readframes(n)
        sw = w.getsampwidth()
    if sw == 2:
        samples = struct.unpack("<" + "h" * (len(raw) // 2), raw)
        scale = 32768.0
    else:
        raise SystemExit(f"unexpected sampwidth {sw}")
    hop = max(1, int(sr * hop_sec))
    rows = []
    for i in range(0, len(samples) - hop, hop):
        chunk = [x / scale for x in samples[i : i + hop]]
        rms = math.sqrt(sum(x * x for x in chunk) / len(chunk))
        peak = max(abs(x) for x in chunk)
        z = sum(1 for a, b in zip(chunk, chunk[1:]) if a * b < 0)
        rows.append((i / sr, rms, peak, z / hop * sr))  # zcr in crossings/sec
    return rows


def find_silence(wav_path: Path, thresh=0.008, min_sec=0.25):
    rows = envelope(wav_path, 0.05)
    hits = []
    run_start = None
    for t, rms, peak, zcr in rows:
        if rms < thresh:
            if run_start is None:
                run_start = t
        else:
            if run_start is not None and t - run_start >= min_sec:
                hits.append((run_start, t, t - run_start))
            run_start = None
    return hits


def main():
    src_win = OUT / "src_128_145.wav"
    mst_win = OUT / "mst_423_440.wav"
    # Track 2 starts at 295.5s in master; 428s master ~= 132.5s in source
    decode_wav(SRC, src_win, 125.0, 20.0)
    decode_wav(MASTER, mst_win, 420.0, 20.0)

    print("=== SOURCE 125-145s (track local) ===")
    for t, rms, peak, zcr in envelope(src_win, 0.1):
        print(f"  src t={t:5.1f}  rms={rms:.4f} peak={peak:.3f} zcr={zcr:7.0f}")

    print("\n=== MASTER 420-440s ===")
    for t, rms, peak, zcr in envelope(mst_win, 0.1):
        print(f"  mst t={420+t:7.1f} rms={rms:.4f} peak={peak:.3f} zcr={zcr:7.0f}")

    full_src = OUT / "src_full_22k.wav"
    decode_wav(SRC, full_src, None, None)
    print("\n=== SOURCE silence (< -42dB, >=250ms) ===")
    for a, b, d in find_silence(full_src, 0.008, 0.25):
        print(f"  {a:.2f} -> {b:.2f} ({d:.2f}s)")

    # Full master silence
    full_m = OUT / "mst_full_22k.wav"
    decode_wav(MASTER, full_m, None, None)
    print("\n=== MASTER silence (< -42dB, >=250ms) ===")
    sil = find_silence(full_m, 0.008, 0.25)
    print(f"  count={len(sil)}")
    for a, b, d in sil[:30]:
        print(f"  {a:.2f} -> {b:.2f} ({d:.2f}s)")


if __name__ == "__main__":
    main()
