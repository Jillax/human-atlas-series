#!/usr/bin/env python3
"""
Build the seamless loudness-normalized Synthwave BGM master and compute
frame-exact (30fps) beat-synced slide cut timestamps (~20s per slide,
snapped to strong downbeats/kicks within +/-1.8s).

Outputs:
  - output/_bgm_master_synthwave.m4a  (48kHz stereo, 320k AAC, -16 LUFS)
  - output/beat_schedule.json         (exact frame counts, durations, cut timestamps, track cues)
"""

import json
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
BGM_DIR = ROOT / "bgm" / "synthwave"
if not BGM_DIR.exists():
    BGM_DIR = ROOT.parent / "bgm" / "synthwave"
OUT_DIR = ROOT / "output"
WEB_DATA = ROOT / "web" / "data" / "full_60_data.json"

FPS = 30
INTRO_TARGET_SEC = 7.0
INTRO_TOL_SEC = 0.9
TARGET_SEC = 25.0
MIN_SEC = 23.2
MAX_SEC = 26.8
OUTRO_TARGET_SEC = 16.0
OUTRO_TOL_SEC = 1.5
CROSSFADE_SEC = 2.5
BGM_VOLUME = 0.88


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


# Optional per-track start trim (seconds) to shorten overly long intros on clean downbeats
TRACK_TRIM_START = {
    "05_The_Midnight_Daytona.m4a": 52.38,  # cuts 52.4s of 72s intro, keeping ~19.5s (8-bar) build-up into drop
}

# Optional per-track end trim (seconds) to cut long quiet/silent outro tails cleanly
TRACK_TRIM_END = {
    "01_Timecop1983_On_the_Run.mp3": 298.0,
    "02_R3cover_Lazer_Boomerang.mp3": 202.0,
    "03_FM84_Arcade_Summer.m4a": 236.0,
    "04_Lazer_Boomerang_Time_to_Pretend.m4a": 298.0,  # cut quiet outro that punched a hole ~17:11
    "05_The_Midnight_Daytona.m4a": 291.5,
    "07_Bloume_Sunrise_in_the_City.flac": 205.0,  # cut 5s tail silence before Victory
    "07_Pacific_Coast_Highway.m4a": 258.5,
}


def build_raw_master_wav(tracks: list[Path], out_wav: Path, min_total_sec: float = 1565.0) -> tuple[float, list[dict]]:
    """Loudness-normalize each Synthwave track to -16 LUFS, trim intro/outro cleanly, loop gracefully if needed, and crossfade into 48kHz WAV."""
    base_spans = []
    for t in tracks:
        raw_d = probe_duration(t)
        st = TRACK_TRIM_START.get(t.name, 0.0)
        ed = min(raw_d, TRACK_TRIM_END[t.name]) if t.name in TRACK_TRIM_END else raw_d
        base_spans.append((t, st, ed, max(1.0, ed - st)))

    # Repeat from track 1 as a Reprise if playlist is shorter than min_total_sec
    playlist = list(base_spans)
    acc = sum(x[3] for x in playlist) - CROSSFADE_SEC * max(0, len(playlist) - 1)
    rep_i = 0
    while acc < min_total_sec:
        item = base_spans[rep_i % len(base_spans)]
        playlist.append(item)
        acc += item[3] - CROSSFADE_SEC
        rep_i += 1

    track_cues = []
    cursor = 0.0
    for i, (t, st, ed, dur) in enumerate(playlist):
        track_cues.append({
            "index": i + 1,
            "file": t.name,
            "trim_start_sec": round(st, 3),
            "start_sec": round(cursor, 3),
            "duration_sec": round(dur, 3),
        })
        cursor += dur - (CROSSFADE_SEC if i < len(playlist) - 1 else 0.0)

    cmd = ["ffmpeg", "-y"]
    for t, _, _, _ in playlist:
        cmd += ["-i", str(t)]

    fc = []
    for i, (t, st, ed, dur) in enumerate(playlist):
        if st > 0.0 or t.name in TRACK_TRIM_END:
            trim_expr = f"atrim=start={st:.3f}:end={ed:.3f},asetpts=PTS-STARTPTS,"
        else:
            trim_expr = ""
        fc.append(
            f"[{i}:a]{trim_expr}aformat=sample_rates=48000:channel_layouts=stereo,"
            f"loudnorm=I=-16:TP=-1.5:LRA=11[a{i}]"
        )

    if len(playlist) == 1:
        last_lbl = "a0"
    else:
        prev = "a0"
        for i in range(1, len(playlist)):
            nxt = f"m{i}"
            fc.append(f"[{prev}][a{i}]acrossfade=d={CROSSFADE_SEC}:c1=tri:c2=tri[{nxt}]")
            prev = nxt
        last_lbl = prev

    fc.append(f"[{last_lbl}]volume={BGM_VOLUME},afade=t=in:st=0:d=1.2[aout]")

    cmd += [
        "-filter_complex", ";".join(fc),
        "-map", "[aout]",
        "-c:a", "pcm_s16le",
        str(out_wav),
    ]
    print(f"[1/3] Building 48kHz master WAV from {len(playlist)} Synthwave track slots...")
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg master WAV failed:\n{res.stderr[-1500:]}")

    total_dur = probe_duration(out_wav)
    print(f"      Master WAV ready: {total_dur:.2f}s ({total_dur/60:.2f} min)")
    return total_dur, track_cues


def detect_beat_cuts(wav_path: Path, n_slides: int, total_audio_dur: float) -> list[dict]:
    """
    Detect strong musical beats/downbeats across the master audio and pick
    frame-exact 30fps cut timestamps (~20s per slide, within [18.2s, 21.8s]).
    """
    print("[2/3] Loading master audio into librosa for beat & kick-drum onset detection...")
    sr = 22050
    y, sr = librosa.load(str(wav_path), sr=sr, mono=True)
    hop = 512

    # Full-band onset strength + low-frequency kick/bass onset strength (40-220 Hz)
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
    low_mask = (freqs >= 35) & (freqs <= 220)
    S_low = S[low_mask, :]

    onset_full = librosa.onset.onset_strength(S=librosa.amplitude_to_db(S + 1e-6), sr=sr, hop_length=hop)
    onset_low = librosa.onset.onset_strength(S=librosa.amplitude_to_db(S_low + 1e-6), sr=sr, hop_length=hop)

    # Normalize both envelopes and combine (kick/bass weighted 65% + full-band 35%)
    onset_full = onset_full / (np.percentile(onset_full, 99) + 1e-6)
    onset_low = onset_low / (np.percentile(onset_low, 99) + 1e-6)
    onset_comb = 0.65 * onset_low + 0.35 * onset_full

    # Track beats in 60s overlapping windows so tempo changes across songs stay razor-accurate
    win_sec = 60.0
    step_sec = 45.0
    all_beats = []
    t_win = 0.0
    while t_win < total_audio_dur - 5.0:
        s0 = int(t_win * sr / hop)
        s1 = int(min(total_audio_dur, t_win + win_sec) * sr / hop)
        if s1 - s0 < 100:
            break
        sub_env = onset_comb[s0:s1]
        tempo, beat_frames = librosa.beat.beat_track(
            onset_envelope=sub_env, sr=sr, hop_length=hop, tightness=100
        )
        # Convert local frames to global times
        beat_times = librosa.frames_to_time(beat_frames + s0, sr=sr, hop_length=hop)
        # Keep beats inside the non-edge interior of this window
        lo = t_win + (5.0 if t_win > 0 else 0.0)
        hi = min(total_audio_dur, t_win + win_sec - 5.0)
        for bt in beat_times:
            if lo <= bt <= hi:
                all_beats.append(float(bt))
        t_win += step_sec

    # Deduplicate beats closer than 0.25s (keep stronger onset)
    all_beats.sort()
    dedup_beats = []
    for bt in all_beats:
        f_idx = min(len(onset_comb) - 1, int(round(bt * sr / hop)))
        # Peak onset in +/- 2 frames (~45ms) window
        strength = float(np.max(onset_comb[max(0, f_idx - 2):min(len(onset_comb), f_idx + 3)]))
        if dedup_beats and (bt - dedup_beats[-1][0]) < 0.25:
            if strength > dedup_beats[-1][1]:
                dedup_beats[-1] = (bt, strength)
        else:
            dedup_beats.append((bt, strength))

    print(f"      Detected {len(dedup_beats)} clean musical beats across {total_audio_dur:.1f}s.")

    # Select frame-exact cut points for all n_slides (62 slides -> 62 durations, 61 interior cuts + final end)
    cuts_frames = [0]
    beat_info = []
    prev_t = 0.0

    for slide_idx in range(n_slides):
        if slide_idx == 0:
            slide_target = INTRO_TARGET_SEC
            lo_t = prev_t + (INTRO_TARGET_SEC - INTRO_TOL_SEC)
            hi_t = min(total_audio_dur - 1.5, prev_t + (INTRO_TARGET_SEC + INTRO_TOL_SEC))
        elif slide_idx == n_slides - 1:
            slide_target = OUTRO_TARGET_SEC
            lo_t = prev_t + (OUTRO_TARGET_SEC - OUTRO_TOL_SEC)
            hi_t = min(total_audio_dur - 1.0, prev_t + (OUTRO_TARGET_SEC + OUTRO_TOL_SEC))
        else:
            slide_target = TARGET_SEC
            lo_t = prev_t + MIN_SEC
            hi_t = min(total_audio_dur - 1.5, prev_t + MAX_SEC)
        target_t = prev_t + slide_target

        candidates = [(bt, st) for (bt, st) in dedup_beats if lo_t <= bt <= hi_t]
        if candidates:
            # Score each beat: onset strength + strong kick bonus + gentle proximity to target
            best_bt = target_t
            best_score = -1e9
            best_strength = 0.0
            for idx_c, (bt, st) in enumerate(candidates):
                dist = abs(bt - target_t)
                prox_bonus = 0.28 * np.exp(-0.5 * (dist / 1.0) ** 2)
                score = st + prox_bonus
                if score > best_score:
                    best_score = score
                    best_bt = bt
                    best_strength = st
            chosen_t = best_bt
        else:
            chosen_t = target_t
            best_strength = 0.0

        # Snap to exact 30fps frame boundary so concat has ZERO drift
        cut_frame = int(round(chosen_t * FPS))
        dur_frames = cut_frame - cuts_frames[-1]
        dur_sec = dur_frames / FPS
        actual_t = cut_frame / FPS

        beat_info.append({
            "slide": slide_idx,
            "start_frame": cuts_frames[-1],
            "end_frame": cut_frame,
            "frames": dur_frames,
            "start_sec": round(cuts_frames[-1] / FPS, 4),
            "end_sec": round(actual_t, 4),
            "duration_sec": round(dur_sec, 4),
            "delta_from_target": round(dur_sec - slide_target, 3),
            "beat_strength": round(best_strength, 3),
        })
        cuts_frames.append(cut_frame)
        prev_t = actual_t

    return beat_info


def finalize_master_aac(wav_path: Path, total_duration: float, out_m4a: Path):
    """Trim master WAV to exact video duration, add smooth 3.5s fade-out, encode 320k AAC."""
    fade_out_st = max(0.0, total_duration - 3.5)
    cmd = [
        "ffmpeg", "-y",
        "-i", str(wav_path),
        "-af", f"atrim=0:{total_duration:.4f},afade=t=out:st={fade_out_st:.4f}:d=3.5",
        "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
        str(out_m4a),
    ]
    print(f"[3/3] Encoding final 320kbps 48kHz AAC master ({total_duration:.3f}s) -> {out_m4a.name}")
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg final AAC failed:\n{res.stderr[-1200:]}")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    exts = (".mp3", ".m4a", ".flac", ".wav", ".aac", ".ogg")
    tracks = sorted([p for p in BGM_DIR.iterdir() if p.is_file() and p.suffix.lower() in exts])
    if not tracks:
        print(f"ERROR: No tracks found in {BGM_DIR}", file=sys.stderr)
        sys.exit(1)

    data = json.loads(WEB_DATA.read_text(encoding="utf-8"))
    n_slides = len(data["fields"]) + 3 + bool(data["meta"].get("country_ranking"))
    print(f"Found {len(tracks)} Synthwave tracks, {n_slides} total slides.")

    raw_wav = OUT_DIR / "_bgm_raw_master.wav"
    final_m4a = OUT_DIR / "_bgm_master_synthwave.m4a"
    schedule_json = OUT_DIR / "beat_schedule.json"

    min_total_sec = max(1565.0, n_slides * (TARGET_SEC + 1.5))
    total_audio_dur, track_cues = build_raw_master_wav(tracks, raw_wav, min_total_sec=min_total_sec)
    schedule = detect_beat_cuts(raw_wav, n_slides, total_audio_dur)

    total_video_dur = schedule[-1]["end_sec"]
    finalize_master_aac(raw_wav, total_video_dur, final_m4a)
    raw_wav.unlink(missing_ok=True)

    durs = [s["duration_sec"] for s in schedule]
    summary = {
        "fps": FPS,
        "target_sec": TARGET_SEC,
        "total_slides": n_slides,
        "total_frames": schedule[-1]["end_frame"],
        "total_duration_sec": total_video_dur,
        "min_slide_sec": round(min(durs), 3),
        "max_slide_sec": round(max(durs), 3),
        "avg_slide_sec": round(sum(durs) / len(durs), 3),
        "master_audio": str(final_m4a),
        "tracks": track_cues,
        "slides": schedule,
    }
    schedule_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n=== BEAT-SYNC SCHEDULE SUMMARY ===")
    print(f"Total slides   : {n_slides}")
    print(f"Total duration : {total_video_dur:.3f}s ({total_video_dur/60:.2f} min)")
    print(f"Slide dur range: {min(durs):.2f}s .. {max(durs):.2f}s (avg {sum(durs)/len(durs):.2f}s)")
    print("First 10 cuts  :")
    for s in schedule[:10]:
        print(f"  Slide {s['slide']:02d}: {s['start_sec']:7.2f}s -> {s['end_sec']:7.2f}s (dur={s['duration_sec']:5.2f}s, Δ={s['delta_from_target']:+5.2f}s, beat={s['beat_strength']:.2f})")
    print(f"Saved -> {schedule_json}")


if __name__ == "__main__":
    main()
