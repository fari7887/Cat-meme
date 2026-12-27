#!/usr/bin/env python3
"""Music / SFX generation + stem mixing + loudness master for Vellum videos.

Pipeline (references/audio.md):
  voice stems (per line, from tts.py) -> timeline voice stem (48 kHz stereo)
  procedural music loop (generated here if missing) -> tiled, RMS-matched to
      -20 dB below voice over speech, then sidechain-ducked under the voice
  procedural SFX cues -> RMS-matched to -12 dB below voice over cue windows
  final mix -> two-pass loudnorm to -14 LUFS, TP <= -1 dBTP

All music/SFX is synthesized in this repo (no external samples) — see
assets/LICENSES.txt.
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
SR = 48000


# --------------------------------------------------------------------------- #
# binary discovery (never assume ffmpeg exists)
# --------------------------------------------------------------------------- #
def find_ffmpeg() -> str:
    env = os.environ.get("FFMPEG")
    if env and Path(env).exists():
        return env
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass
    try:
        import static_ffmpeg
        cand = Path(static_ffmpeg.__file__).resolve().parent / "bin" / "linux" / "ffmpeg"
        if cand.exists():
            return str(cand)
    except Exception:
        pass
    raise RuntimeError("ffmpeg not found. Install: apt install ffmpeg  OR  "
                       "python3 -m pip install imageio-ffmpeg static-ffmpeg (user-space fallback)")


def find_ffprobe() -> str:
    env = os.environ.get("FFPROBE")
    if env and Path(env).exists():
        return env
    if shutil.which("ffprobe"):
        return "ffprobe"
    try:
        import static_ffmpeg
        cand = Path(static_ffmpeg.__file__).resolve().parent / "bin" / "linux" / "ffprobe"
        if cand.exists():
            return str(cand)
    except Exception:
        pass
    raise RuntimeError("ffprobe not found (comes with ffmpeg; see find_ffmpeg)")


# --------------------------------------------------------------------------- #
# procedural assets (deterministic; seeded)
# --------------------------------------------------------------------------- #
def _to_stereo(y: np.ndarray) -> np.ndarray:
    if y.ndim == 1:
        return np.column_stack([y, y])
    return y


def generate_music_loop(path: Path, loop_sec: float = 8.0) -> Path:
    """Gentle Am7–Fmaj7–Cmaj7–G6 pad + soft arpeggio, exactly loop_sec long."""
    rng = np.random.default_rng(7)
    n = int(loop_sec * SR)
    t = np.arange(n) / SR
    chords = [
        [220.00, 261.63, 329.63, 392.00],   # Am7
        [174.61, 220.00, 261.63, 329.63],   # Fmaj7
        [196.00, 261.63, 329.63, 392.00],   # Cmaj7
        [196.00, 246.94, 293.66, 329.63],   # G6
    ]
    seg = loop_sec / 4
    mono = np.zeros(n)
    for k, freqs in enumerate(chords):
        start = int(k * seg * SR)
        length = int(seg * SR) + int(0.15 * SR)  # overlap tail for crossfade feel
        tt = np.arange(length) / SR
        env = np.ones(length)
        a = int(0.25 * SR); r = int(0.25 * SR)
        env[:a] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a)
        env[-r:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(r) / r)
        sig = np.zeros(length)
        for f in freqs:
            sig += np.sin(2 * np.pi * f * tt) * 0.16
            sig += np.sin(2 * np.pi * f * 2 * tt + 0.7) * 0.045  # soft octave shimmer
        end = min(n, start + length)
        mono[start:end] += sig[:end - start] * env[:end - start]
    # soft arpeggio: eighth notes cycling chord tones x2
    step = int(0.25 * SR)
    for i in range(int(loop_sec / 0.25)):
        ch = chords[(i // 8) % 4]
        f = ch[i % 4] * 2
        s0 = i * step
        ln = min(step * 2, n - s0)
        if ln <= 0:
            break
        tt = np.arange(ln) / SR
        note = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2 * tt)) * np.exp(-tt * 9) * 0.10
        mono[s0:s0 + ln] += note
    mono += rng.normal(0, 0.0006, n)  # dither-ish bed, inaudible alone
    # stereo: right channel detuned a hair + delayed arpeggio shimmer
    right = np.roll(mono, int(0.012 * SR)) * 0.92
    right[:int(0.012 * SR)] = mono[:int(0.012 * SR)]
    y = np.column_stack([mono, right])
    peak = float(np.max(np.abs(y))) or 1.0
    y = y * (0.5 / peak)
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), y.astype(np.float32), SR, subtype="PCM_16")
    return path


def generate_sfx_assets(sfx_dir: Path) -> dict[str, Path]:
    """Synthesize chime / whoosh / paper cues (deterministic)."""
    sfx_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(11)
    out: dict[str, Path] = {}

    def save(name: str, y: np.ndarray, peak: float) -> Path:
        y = y.astype(np.float32)
        m = float(np.max(np.abs(y))) or 1.0
        y = y * (peak / m)
        p = sfx_dir / f"{name}.wav"
        sf.write(str(p), _to_stereo(y), SR, subtype="PCM_16")
        return p

    # chime: bell partials, long decay
    t = np.arange(int(3.0 * SR)) / SR
    y = np.zeros_like(t)
    for f, g in [(880, 0.5), (1318.5, 0.32), (1760, 0.2), (2637, 0.1)]:
        y += g * np.sin(2 * np.pi * f * t) * np.exp(-t * 1.6)
    out["chime"] = save("chime", y, 0.8)

    # whoosh: lowpassed noise swell
    n = int(1.4 * SR)
    noise = rng.normal(0, 1, n)
    kern = np.ones(500) / 500
    y = np.convolve(noise, kern, mode="same")
    env = np.sin(np.pi * np.arange(n) / n) ** 2
    out["whoosh"] = save("whoosh", y * env, 0.7)

    # paper: highpassed noise in short rustle bursts
    n = int(0.9 * SR)
    noise = rng.normal(0, 1, n)
    smooth = np.convolve(noise, np.ones(60) / 60, mode="same")
    y = noise - smooth
    env = np.zeros(n)
    for c in np.linspace(0.12, 0.78, 6):
        idx = np.arange(n)
        env += np.exp(-((idx / SR - c) ** 2) / (2 * 0.018 ** 2))
    out["paper"] = save("paper", y * np.minimum(env, 1.2), 0.6)
    return out


# --------------------------------------------------------------------------- #
# stem assembly
# --------------------------------------------------------------------------- #
def load_48k(path: Path) -> np.ndarray:
    y, sr = sf.read(str(path), always_2d=False)
    if y.ndim == 1:
        y = np.column_stack([y, y])
    if sr != SR:
        import librosa
        y = librosa.resample(y.T, orig_sr=sr, target_sr=SR).T
        if y.ndim == 1:
            y = np.column_stack([y, y])
    return y.astype(np.float64)


def rms_db(x: np.ndarray) -> float:
    r = float(np.sqrt(np.mean(np.asarray(x, dtype=np.float64) ** 2))) if x.size else 0.0
    return 20 * math.log10(r) if r > 0 else -999.0


def tile_with_crossfade(loop: np.ndarray, total_samples: int, xfade_sec: float = 0.05) -> np.ndarray:
    out = np.zeros((total_samples, loop.shape[1]))
    xf = int(xfade_sec * SR)
    step = len(loop) - xf
    pos = 0
    first = True
    while pos < total_samples:
        end = min(total_samples, pos + len(loop))
        seg = loop[:end - pos]
        if first:
            out[pos:end] += seg
            first = False
        else:
            w = np.linspace(0, 1, xf)[:, None]
            # seg already follows previous tail in the overlap zone
            out[pos:pos + xf] = out[pos:pos + xf] * (1 - w) + seg[:xf] * w
            out[pos + xf:end] += seg[xf:]
        pos += step
        if end >= total_samples:
            break
    return out


def build_stems(demo: dict, timing: dict, voice_dir: Path, music_path: Path,
                sfx_paths: dict[str, Path], out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    total = float(timing["total_duration_sec"])
    total_n = int(round(total * SR))

    # ---- voice timeline ----
    voice = np.zeros((total_n, 2))
    speech_mask = np.zeros(total_n, dtype=bool)
    for line in timing["lines"]:
        y = load_48k(Path(voice_dir) / f"{line['id']}.wav")
        s0 = int(round(float(line["start_sec"]) * SR))
        s1 = min(total_n, s0 + len(y))
        if s1 > s0:
            voice[s0:s1] += y[:s1 - s0]
            speech_mask[s0:s1] = True
    voice_rms = float(np.sqrt(np.mean(voice[speech_mask] ** 2))) if speech_mask.any() else 0.01
    voice_db = 20 * math.log10(voice_rms) if voice_rms > 0 else -99.0

    # ---- music stem: -20 dB below voice (RMS over speech), pre-duck ----
    loop = load_48k(music_path)
    music = tile_with_crossfade(loop, total_n)
    m_rms = float(np.sqrt(np.mean(music[speech_mask] ** 2))) if speech_mask.any() else 0.01
    music_target_db = float(demo["audio"].get("music_db_below_voice", -20.0))
    g_music = (voice_rms * (10 ** (music_target_db / 20))) / max(m_rms, 1e-9)
    music *= g_music
    m_peak = float(np.max(np.abs(music)))
    if m_peak > 0.95:
        music *= 0.95 / m_peak

    # ---- sfx stem: -12 dB below voice (RMS over active cue samples) ----
    sfx = np.zeros((total_n, 2))
    cue_windows = []
    for cue in timing.get("sfx_cues", []):
        asset = sfx_paths.get(cue["type"])
        if not asset or not Path(asset).exists():
            continue
        y = load_48k(Path(asset))
        s0 = int(round(float(cue["start_sec"]) * SR))
        s1 = min(total_n, s0 + len(y))
        if s1 > s0:
            sfx[s0:s1] += y[:s1 - s0]
            cue_windows.append((s0, s1))
    active = np.zeros(total_n, dtype=bool)
    for a, b in cue_windows:
        active[a:b] |= np.max(np.abs(sfx[a:b]), axis=1) > 1e-4
    sfx_target_db = float(demo["audio"].get("sfx_db_below_voice", -12.0))
    if active.any():
        s_rms = float(np.sqrt(np.mean(sfx[active] ** 2)))
        g_sfx = (voice_rms * (10 ** (sfx_target_db / 20))) / max(s_rms, 1e-9)
        sfx *= g_sfx
        s_peak = float(np.max(np.abs(sfx)))
        if s_peak > 0.95:
            sfx *= 0.95 / s_peak
            g_sfx *= 0.95 / s_peak
    else:
        g_sfx = 0.0

    sf.write(str(out_dir / "voice.wav"), voice.astype(np.float32), SR, subtype="PCM_16")
    sf.write(str(out_dir / "music.wav"), music.astype(np.float32), SR, subtype="PCM_16")
    sf.write(str(out_dir / "sfx.wav"), sfx.astype(np.float32), SR, subtype="PCM_16")

    stats = {
        "voice_rms_dbfs_speech": round(voice_db, 2),
        "music_rms_dbfs_speech_pre_duck": round(rms_db(music[speech_mask]), 2) if speech_mask.any() else None,
        "music_below_voice_db": round(voice_db - rms_db(music[speech_mask]), 2) if speech_mask.any() else None,
        "music_target_db_below_voice": music_target_db,
        "sfx_rms_dbfs_active_cues": round(rms_db(sfx[active]), 2) if active.any() else None,
        "sfx_below_voice_db": round(voice_db - rms_db(sfx[active]), 2) if active.any() else None,
        "sfx_target_db_below_voice": sfx_target_db,
        "gains": {"music": round(float(g_music), 5), "sfx": round(float(g_sfx), 5)},
        "sample_rate": SR, "duration_sec": round(total, 3),
    }
    return stats


def ffmpeg_mix_and_master(music_wav: Path, voice_wav: Path, sfx_wav: Path,
                          pre_path: Path, final_path: Path, target_lufs: float = -14.0,
                          true_peak: float = -1.0) -> dict:
    ff = find_ffmpeg()
    fc = ("[1:a]asplit=2[sc][vm];"
          "[0:a][sc]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=300:makeup=1[duck];"
          "[duck][vm][2:a]amix=inputs=3:duration=first:dropout_transition=0:normalize=0[out]")
    cmd = [ff, "-y", "-i", str(music_wav), "-i", str(voice_wav), "-i", str(sfx_wav),
           "-filter_complex", fc, "-map", "[out]", "-ar", str(SR), "-ac", "2",
           "-c:a", "pcm_f32le", str(pre_path)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"sidechain mix failed:\n{proc.stderr[-2000:]}")

    # loudnorm pass 1 (measure)
    ln = f"loudnorm=I={target_lufs}:TP={true_peak}:LRA=11"
    proc = subprocess.run([ff, "-i", str(pre_path), "-vn", "-af", ln + ":print_format=json",
                           "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", proc.stderr)
    if not m:
        raise RuntimeError(f"loudnorm measurement parse failed:\n{proc.stderr[-1500:]}")
    meas = json.loads(m[-1])
    # loudnorm pass 2 (apply, linear if possible)
    ln2 = (ln + f":measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:"
           f"measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:"
           f"offset={meas['target_offset']}:linear=true")
    proc = subprocess.run([ff, "-y", "-i", str(pre_path), "-vn", "-af", ln2,
                           "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(final_path)],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"loudnorm apply failed:\n{proc.stderr[-1500:]}")
    return {"measured_pass1": meas, "target_lufs": target_lufs, "true_peak_dbtp": true_peak,
            "pre_mix": str(pre_path), "final_mix": str(final_path)}


def build_all(demo: dict, timing: dict, voice_dir: Path, out_dir: Path,
              music_path: Path | None = None, sfx_dir: Path | None = None) -> dict:
    music_path = Path(music_path) if music_path else ROOT / "assets" / "music" / "loop.wav"
    sfx_dir = Path(sfx_dir) if sfx_dir else ROOT / "assets" / "sfx"
    if not music_path.exists():
        generate_music_loop(music_path)
        print(f"[mix] generated procedural music loop -> {music_path}")
    sfx_paths = generate_sfx_assets(sfx_dir)
    stats = build_stems(demo, timing, Path(voice_dir), music_path, sfx_paths, Path(out_dir))
    master = ffmpeg_mix_and_master(Path(out_dir) / "music.wav", Path(out_dir) / "voice.wav",
                                   Path(out_dir) / "sfx.wav", Path(out_dir) / "pre_mix.wav",
                                   Path(out_dir) / "final_mix.wav",
                                   float(demo["audio"].get("target_lufs", -14.0)),
                                   float(demo["audio"].get("true_peak_dbtp", -1.0)))
    stats["master"] = master
    (Path(out_dir) / "mix_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(f"[mix] voice {stats['voice_rms_dbfs_speech']} dBFS · music "
          f"{stats['music_below_voice_db']} dB below voice · sfx "
          f"{stats['sfx_below_voice_db']} dB below voice")
    print(f"[mix] measured loudnorm input_i={master['measured_pass1']['input_i']} LUFS "
          f"-> final_mix.wav (-14 LUFS / -1 dBTP target)")
    return stats


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Build stems + sidechain mix + loudnorm master")
    ap.add_argument("--demo", default=str(ROOT / "examples" / "demo.json"))
    ap.add_argument("--timing", default=str(ROOT / "out" / "timing.json"))
    ap.add_argument("--voice-dir", default=str(ROOT / "out" / "voice"))
    ap.add_argument("--out-dir", default=str(ROOT / "out" / "stems"))
    args = ap.parse_args()
    demo = json.loads(Path(args.demo).read_text(encoding="utf-8"))
    timing = json.loads(Path(args.timing).read_text(encoding="utf-8"))
    build_all(demo, timing, Path(args.voice_dir), Path(args.out_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
