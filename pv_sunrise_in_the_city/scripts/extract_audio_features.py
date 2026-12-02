import json
import os
import numpy as np
import librosa

AUDIO_PATH = r"D:\03_工作项目\做视频\bgm\synthwave\07_Bloume_Sunrise_in_the_City.flac"
OUT_PATH = r"D:\03_工作项目\做视频\pv_sunrise_in_the_city\data\audio_features.json"
FPS = 30

os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
print("Loading lossless audio for deep rhythmic & emotional mapping...")
y, sr = librosa.load(AUDIO_PATH, sr=44100, mono=True)
duration = len(y) / sr
total_frames = int(np.ceil(duration * FPS))

n_fft = 2048
hop = 512
S = np.abs(librosa.stft(y, n_fft=n_fft, hop_length=hop))
freqs = librosa.fft_frequencies(sr=sr, n_fft=n_fft)
stft_times = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr, hop_length=hop)

# Harmonic / Percussive separation for exact Kick & Snare isolation
y_harm, y_perc = librosa.effects.hpss(y)
S_p = np.abs(librosa.stft(y_perc, n_fft=n_fft, hop_length=hop))
S_h = np.abs(librosa.stft(y_harm, n_fft=n_fft, hop_length=hop))

def norm_band(spec_mat, f_lo, f_hi):
    mask = (freqs >= f_lo) & (freqs < f_hi)
    val = np.mean(spec_mat[mask, :], axis=0)
    return np.clip(val / (np.percentile(val, 99) + 1e-8), 0.0, 1.3)

kick_raw = norm_band(S_p, 35, 115)
snare_raw = norm_band(S_p, 260, 3400)
sub_raw = norm_band(S, 20, 120)
bass_raw = norm_band(S, 120, 280)
mid_raw = norm_band(S_h, 280, 2400)
high_raw = norm_band(S, 2400, 12500)

onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
onset_env = np.clip(onset_env / (np.percentile(onset_env, 99) + 1e-8), 0.0, 1.5)

rms = librosa.feature.rms(S=S)[0]
rms_norm = np.clip(rms / (np.percentile(rms, 99) + 1e-8), 0.0, 1.2)

centroid = librosa.feature.spectral_centroid(S=S, sr=sr)[0]
cent_norm = np.clip((centroid - np.percentile(centroid, 5)) / (np.percentile(centroid, 98) - np.percentile(centroid, 5) + 1e-8), 0.0, 1.0)

harm_rms = librosa.feature.rms(S=S_h)[0]
perc_rms = librosa.feature.rms(S=S_p)[0]
arousal_raw = np.clip(0.45 * rms_norm + 0.35 * (perc_rms / (np.percentile(perc_rms, 99) + 1e-8)) + 0.20 * onset_env, 0.0, 1.2)
valence_raw = np.clip(0.55 * (harm_rms / (np.percentile(harm_rms, 99) + 1e-8)) + 0.45 * cent_norm, 0.0, 1.2)

# 32-band log spectrum for ultra-fluid visualizers
edges = np.geomspace(35, 14500, 33)
spec32 = np.zeros((32, S.shape[1]), dtype=np.float32)
for i in range(32):
    m = (freqs >= edges[i]) & (freqs < edges[i + 1])
    if np.any(m):
        spec32[i] = np.mean(S[m, :], axis=0)
spec32 = np.log1p(spec32 * 6.5)
spec32 = np.clip(spec32 / (np.percentile(spec32, 99.5) + 1e-8), 0.0, 1.0)

frame_times = np.arange(total_frames) / FPS

def interp_smooth(arr, release=0.30, attack=0.82):
    raw = np.interp(frame_times, stft_times, arr)
    out = np.zeros_like(raw)
    acc = raw[0]
    for i, x in enumerate(raw):
        acc = acc * (1 - attack) + x * attack if x > acc else acc * (1 - release) + x * release
        out[i] = acc
    return out

f_rms = interp_smooth(rms_norm, 0.22)
f_kick = interp_smooth(kick_raw, 0.42, 0.92)
f_snare = interp_smooth(snare_raw, 0.40, 0.92)
f_sub = interp_smooth(sub_raw, 0.32)
f_bass = interp_smooth(bass_raw, 0.28)
f_mid = interp_smooth(mid_raw, 0.22)
f_high = interp_smooth(high_raw, 0.28)
f_onset = interp_smooth(onset_env, 0.42, 0.90)
f_arousal = interp_smooth(arousal_raw, 0.14)
f_valence = interp_smooth(valence_raw, 0.12)

# Locked 85.00 BPM musical grid anchored at First Real Kick = 35.33s!
# Beat interval = 60 / 85.0 = 0.705882s, 1 Bar (4 beats) = 2.823529s
BPM = 85.0
BEAT_SEC = 60.0 / BPM
ANCHOR = 35.33

# Compute deterministic musical beat pulse & beat index for every frame
f_beat = np.zeros(total_frames, dtype=np.float32)
for i, t in enumerate(frame_times):
    # Only fire strong beat pulse when music has active rhythm (>23.5s and <204s)
    if 23.5 <= t <= 204.0:
        beat_pos = (t - ANCHOR) / BEAT_SEC
        frac = beat_pos - np.floor(beat_pos)
        # Sharp exponential punch right on each beat
        pulse = float(np.exp(-frac * 5.2))
        # Modulate by actual energy so breakdown stays gentle
        gate = 1.0 if (35.2 <= t <= 113.0 or 157.8 <= t <= 200.0) else 0.32
        f_beat[i] = pulse * gate

f_spec = np.zeros((total_frames, 32), dtype=np.float32)
for b in range(32):
    f_spec[:, b] = interp_smooth(spec32[b], 0.34)

def q(arr):
    return [int(round(float(x) * 1000)) for x in arr]

data = {
    "fps": FPS,
    "duration": round(duration, 4),
    "total_frames": total_frames,
    "bpm": BPM,
    "beat_sec": round(BEAT_SEC, 6),
    "anchor_sec": ANCHOR,
    "rms": q(f_rms),
    "kick": q(f_kick),
    "snare": q(f_snare),
    "sub": q(f_sub),
    "bass": q(f_bass),
    "mid": q(f_mid),
    "high": q(f_high),
    "onset": q(f_onset),
    "beat": q(f_beat),
    "arousal": q(f_arousal),
    "valence": q(f_valence),
    "spec": [[int(round(float(v) * 255)) for v in row] for row in f_spec],
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(data, f, separators=(",", ":"))

print(f"Saved deep rhythmic & emotion data -> {OUT_PATH} ({os.path.getsize(OUT_PATH)/1024:.1f} KB)")
