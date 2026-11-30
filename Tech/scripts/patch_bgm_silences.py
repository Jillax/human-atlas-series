#!/usr/bin/env python3
"""Fill accidental silence holes in the existing beat-synced BGM master
without changing duration (so video cuts stay aligned).

v5.4.4 master has:
  - ~9s of near-silence around 17:11 (track 4 quiet outro into Daytona)
  - ~5s of silence around 27:00 (Bloume tail into Victory)
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
MASTER = OUT / "_bgm_master_synthwave.m4a"
BACKUP = OUT / "_bgm_master_synthwave_v544_backup.m4a"
WAV_IN = OUT / "_bgm_patch_in.wav"
WAV_OUT = OUT / "_bgm_patch_out.wav"


def decode(src: Path, dest: Path):
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(src), "-ac", "2", "-ar", "48000", str(dest)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def encode(src: Path, dest: Path):
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(src), "-c:a", "aac", "-b:a", "320k", "-ar", "48000", str(dest)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def rms_envelope(x: np.ndarray, sr: int, hop_sec: float = 0.05) -> tuple[np.ndarray, np.ndarray]:
    hop = max(1, int(sr * hop_sec))
    n = x.shape[0]
    rms = []
    times = []
    for i in range(0, n - hop, hop):
        chunk = x[i : i + hop]
        rms.append(float(np.sqrt(np.mean(chunk ** 2))))
        times.append(i / sr)
    return np.array(times), np.array(rms)


def find_holes(times, rms, thresh=0.012, min_sec=0.28, merge_gap=0.40):
    holes = []
    run = None
    for t, v in zip(times, rms):
        if v < thresh:
            if run is None:
                run = [t, t]
            else:
                run[1] = t
        else:
            if run is not None and run[1] - run[0] >= min_sec:
                holes.append(tuple(run))
            run = None
    if run is not None and run[1] - run[0] >= min_sec:
        holes.append(tuple(run))
    merged = []
    for a, b in holes:
        if merged and a - merged[-1][1] <= merge_gap:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    return merged


def pick_donor(x: np.ndarray, sr: int, a: float, dur: float) -> np.ndarray:
    """Find a same-length stretch before `a` whose RMS is musical, not another hole."""
    n = int(round(dur * sr))
    a_i = int(round(a * sr))
    need = max(n, int(0.4 * sr))
    search_end = max(0, a_i - int(0.15 * sr))
    best_i = None
    best_rms = -1.0
    step = int(0.25 * sr)
    i = search_end - n
    while i >= int(8.0 * sr):
        chunk = x[i : i + n]
        if chunk.shape[0] < n:
            break
        r = float(np.sqrt(np.mean(chunk ** 2)))
        if r > 0.04 and r > best_rms:
            best_rms = r
            best_i = i
            if r > 0.08:
                break
        i -= step
        if search_end - i > int(90 * sr) and best_i is not None:
            break
    if best_i is None:
        best_i = max(int(8 * sr), a_i - n - int(sr))
    return x[best_i : best_i + n]


def xfade_paste(x: np.ndarray, sr: int, a: float, b: float, donor: np.ndarray, fade=0.12):
    a_i = int(round(a * sr))
    b_i = int(round(b * sr))
    n = b_i - a_i
    if n <= 0:
        return
    if donor.shape[0] < n:
        reps = int(np.ceil(n / donor.shape[0]))
        donor = np.tile(donor, (reps, 1) if donor.ndim == 2 else reps)
    donor = donor[:n]
    fade_n = min(int(fade * sr), n // 3)
    out = donor.astype(np.float64)
    if fade_n > 0:
        ramp = np.linspace(0.0, 1.0, fade_n)
        if out.ndim == 2:
            ramp = ramp[:, None]
        out[:fade_n] = (1.0 - ramp) * x[a_i : a_i + fade_n] + ramp * out[:fade_n]
        out[-fade_n:] = ramp * x[b_i - fade_n : b_i] + (1.0 - ramp) * out[-fade_n:]
    x[a_i:b_i] = out


def main():
    if not BACKUP.exists():
        BACKUP.write_bytes(MASTER.read_bytes())
        print(f"Backup -> {BACKUP.name}")
    print("Decoding master AAC -> wav ...")
    decode(BACKUP if BACKUP.exists() else MASTER, WAV_IN)
    sr, data = wavfile.read(WAV_IN)
    if data.dtype == np.int16:
        x = data.astype(np.float64) / 32768.0
    else:
        x = data.astype(np.float64)
        peak = np.max(np.abs(x)) or 1.0
        if peak > 1.5:
            x = x / 32768.0
    print(f"  sr={sr} shape={x.shape} dur={x.shape[0]/sr:.3f}s")
    mono = x if x.ndim == 1 else x.mean(axis=1)
    times, rms = rms_envelope(mono, sr)
    holes = find_holes(times, rms)
    total = x.shape[0] / sr
    holes = [(a, b) for a, b in holes if a > 2.0 and b < total - 4.0]
    print("Holes:")
    for a, b in holes:
        print(f"  {a:.2f} -> {b:.2f} ({b-a:.2f}s)")
    for a, b in holes:
        dur = b - a
        donor = pick_donor(x, sr, a, dur)
        xfade_paste(x, sr, a, b, donor)
        print(f"  filled {a:.2f}-{b:.2f}s")
    y = np.clip(x, -1.0, 1.0)
    wavfile.write(WAV_OUT, sr, (y * 32767.0).astype(np.int16))
    encode(WAV_OUT, MASTER)
    WAV_IN.unlink(missing_ok=True)
    WAV_OUT.unlink(missing_ok=True)
    print(f"Patched master -> {MASTER}")


if __name__ == "__main__":
    main()
