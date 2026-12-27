#!/usr/bin/env python3
"""Text-to-speech for Vellum vertical videos: one WAV per dialogue line.

Backends (tried in order, first that works wins):
  1. Piper (local neural TTS) — `piper` CLI or `python -m piper_tts`.
     Models are searched in $VELLUM_PIPER_DIR, assets/voices/,
     ~/.cache/vellum-piper/. Missing models are downloaded with
     piper_tts.download_voices (HuggingFace rhasspy/piper-voices).
  2. espeak-ng CLI if present on PATH.
  3. edge-tts (Microsoft) if installed and network allows; mp3 -> wav via ffmpeg.

Every line WAV is leading/trailing-silence trimmed (5 ms pre-roll kept) so the
timeline onset in timing.json lands on the first audible sample (within a frame).
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CACHE = Path.home() / ".cache" / "vellum-piper"


def model_search_dirs() -> list[Path]:
    dirs: list[Path] = []
    env = os.environ.get("VELLUM_PIPER_DIR")
    if env:
        dirs.append(Path(env).expanduser())
    dirs += [ROOT / "assets" / "voices", DEFAULT_CACHE, Path.cwd(), Path.home() / ".local/share/piper"]
    seen, out = set(), []
    for d in dirs:
        if str(d) not in seen:
            seen.add(str(d)); out.append(d)
    return out


def find_model(model_name: str) -> tuple[Path, Path] | None:
    for d in model_search_dirs():
        onnx, cfg = d / f"{model_name}.onnx", d / f"{model_name}.onnx.json"
        if onnx.exists() and cfg.exists():
            return onnx, cfg
    return None


def ensure_model(model_name: str) -> tuple[Path, Path]:
    found = find_model(model_name)
    if found:
        return found
    target = Path(os.environ.get("VELLUM_PIPER_DIR", str(DEFAULT_CACHE))).expanduser()
    target.mkdir(parents=True, exist_ok=True)
    try:
        from piper_tts.download_voices import download_voice
    except Exception as exc:
        raise RuntimeError(
            f"Piper model '{model_name}' not found in {model_search_dirs()} and "
            f"piper_tts is unavailable to download it ({exc}). Install: "
            "python3 -m pip install piper-tts"
        ) from exc
    print(f"[tts] downloading Piper voice {model_name} -> {target}", file=sys.stderr)
    download_voice(model_name, target)
    found = find_model(model_name)
    if not found:
        raise RuntimeError(f"Piper model download finished but '{model_name}' still not found in {target}")
    return found


def piper_command(model: Path, config: Path, out_wav: Path) -> list[str]:
    exe = shutil.which("piper") or str(Path.home() / ".local/bin/piper")
    args = ["--model", str(model), "--config", str(config), "--output-file", str(out_wav),
            "--sentence-silence", "0"]
    if Path(exe).exists() or shutil.which("piper"):
        return [str(Path(exe) if Path(exe).exists() else "piper"), *args]
    return [sys.executable, "-m", "piper_tts", *args]


def trim_silence(y: np.ndarray, sr: int) -> tuple[np.ndarray, float, float]:
    """Trim leading/trailing silence. Returns (trimmed, lead_removed_sec, tail_removed_sec)."""
    if y.size == 0:
        return y, 0.0, 0.0
    peak = float(np.max(np.abs(y))) or 0.0
    thr = max(0.008, peak * 0.03)
    idx = np.flatnonzero(np.abs(y) > thr)
    if idx.size == 0:
        return y, 0.0, 0.0
    pre = int(0.005 * sr)
    start = max(0, int(idx[0]) - pre)
    end = min(y.size, int(idx[-1]) + int(0.05 * sr))
    return y[start:end], start / sr, (y.size - end) / sr


def synthesize_piper(text: str, voice: dict, out_wav: Path) -> None:
    onnx, cfg = ensure_model(voice["model"])
    tmp = out_wav.with_suffix(".raw.wav")
    proc = subprocess.run(piper_command(onnx, cfg, tmp), input=(text.strip() + "\n").encode(),
                          capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Piper failed ({proc.returncode}): {proc.stderr.decode(errors='replace')[-1200:]}")
    y, sr = sf.read(str(tmp), always_2d=False)
    if y.ndim > 1:
        y = y.mean(axis=1)
    y, _, _ = trim_silence(y.astype(np.float32), sr)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out_wav), y, sr, subtype="PCM_16")
    tmp.unlink(missing_ok=True)


def synthesize_espeak(text: str, voice: dict, out_wav: Path) -> None:
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    if not exe:
        raise RuntimeError("espeak-ng not found")
    tmp = out_wav.with_suffix(".raw.wav")
    proc = subprocess.run([exe, "-v", "en-us", "-s", "165", "-w", str(tmp), text],
                          capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(f"espeak-ng failed: {proc.stderr.decode(errors='replace')[-800:]}")
    y, sr = sf.read(str(tmp), always_2d=False)
    if y.ndim > 1:
        y = y.mean(axis=1)
    y, _, _ = trim_silence(y.astype(np.float32), sr)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out_wav), y, sr, subtype="PCM_16")
    tmp.unlink(missing_ok=True)


def synthesize_edge(text: str, voice: dict, out_wav: Path) -> None:
    import asyncio
    import edge_tts  # type: ignore
    edge_voice = voice.get("edge_voice", "en-US-AriaNeural")
    mp3 = out_wav.with_suffix(".mp3")
    asyncio.run(edge_tts.Communicate(text, edge_voice).save(str(mp3)))
    # decode via any ffmpeg we can find
    ff = _find_ffmpeg_any()
    if not ff:
        raise RuntimeError("edge-tts produced mp3 but no ffmpeg found to decode it")
    subprocess.run([ff, "-y", "-i", str(mp3), "-ar", "22050", "-ac", "1", str(out_wav)],
                   capture_output=True, check=True)
    mp3.unlink(missing_ok=True)


def _find_ffmpeg_any() -> str | None:
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        p = Path.home() / ".local/lib/python3.13/site-packages/static_ffmpeg/bin/linux/ffmpeg"
        return str(p) if p.exists() else None


def synthesize_line(text: str, voice: dict, out_wav: Path, force: bool = False) -> dict:
    """Synthesize (or reuse cached) one line WAV. Returns metadata dict."""
    out_wav = Path(out_wav)
    key_src = json.dumps({"text": text, "voice": voice}, sort_keys=True).encode()
    cache_key = hashlib.sha256(key_src).hexdigest()[:16]
    meta_path = out_wav.with_suffix(".meta.json")
    engine = voice.get("engine", "piper")
    if out_wav.exists() and meta_path.exists() and not force:
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            if meta.get("cache_key") == cache_key:
                meta["cached"] = True
                return meta
        except Exception:
            pass
    errors = []
    order = []
    if engine == "piper":
        order = [("piper", synthesize_piper), ("espeak-ng", synthesize_espeak), ("edge-tts", synthesize_edge)]
    elif engine == "espeak-ng":
        order = [("espeak-ng", synthesize_espeak), ("piper", synthesize_piper)]
    else:
        order = [(engine, synthesize_piper)]
    used = None
    for name, fn in order:
        try:
            fn(text, voice, out_wav)
            used = name
            break
        except Exception as exc:
            errors.append(f"{name}: {exc}")
    if used is None:
        raise RuntimeError("All TTS backends failed for line: " + text + " | " + " || ".join(errors))
    info = sf.info(str(out_wav))
    meta = {
        "cache_key": cache_key, "text": text, "voice": voice, "engine_used": used,
        "wav": str(out_wav), "sample_rate": info.samplerate, "channels": info.channels,
        "frames": info.frames, "duration_sec": round(info.frames / info.samplerate, 6),
        "cached": False,
    }
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Synthesize one WAV per dialogue line")
    ap.add_argument("--demo", default=str(ROOT / "examples" / "demo.json"))
    ap.add_argument("--out-dir", default=str(ROOT / "out" / "voice"))
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    demo = json.loads(Path(args.demo).read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir)
    for scene in demo["scenes"]:
        for line in scene.get("lines", []):
            voice = demo["characters"][line["character"]]["voice"]
            wav = out_dir / f"{line['id']}.wav"
            meta = synthesize_line(line["text"], voice, wav, force=args.force)
            print(f"[tts] {line['id']} ({line['character']}, {meta['engine_used']}) "
                  f"{meta['duration_sec']:.3f}s -> {wav}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
