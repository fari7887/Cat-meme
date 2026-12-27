#!/usr/bin/env python3
"""Amplitude lip-sync: per-frame mouth openness from voice RMS.

For every rendered video frame (default 30 fps) we compute the RMS of the
spoken line in that frame's window, map it dB-wise between the line's own
noise floor (10th percentile) and ceiling (95th percentile), smooth lightly,
and quantize to 4 mouth states with hysteresis:

    0 closed · 1 small · 2 open · 3 wide

render.py selects the `talk-open` pose when mouth >= 0.45 and `talk-closed`
otherwise while a character is speaking. This is amplitude approximation,
not phoneme visemes (Piper CLI exposes no phoneme timing) — see
references/limits.md.

Output: out/lip_sync.json with per-line frame tracks plus change statistics
(transitions per speech-second — acceptance wants > 4/s during speech).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import soundfile as sf

STATE_NAMES = ["closed", "small", "open", "wide"]
THRESHOLDS = [0.18, 0.38, 0.62]
HYST = 0.06


def _quantize(mouth: np.ndarray) -> tuple[np.ndarray, int]:
    """Quantize 0..1 mouth values to states 0..3 with hysteresis. Returns (states, transitions)."""
    states = np.zeros(len(mouth), dtype=int)
    cur = 0
    # start from instantaneous level of first frame
    cur = int(np.sum(mouth[0] > np.array(THRESHOLDS))) if len(mouth) else 0
    transitions = 0
    for i, m in enumerate(mouth):
        while cur < 3 and m > THRESHOLDS[cur] + HYST:
            cur += 1
        while cur > 0 and m < THRESHOLDS[cur - 1] - HYST:
            cur -= 1
        states[i] = cur
        if i > 0 and states[i] != states[i - 1]:
            transitions += 1
    return states, transitions


def compute_mouth_track(wav_path: str | Path, fps: int = 30) -> dict:
    y, sr = sf.read(str(wav_path), always_2d=False)
    if y.ndim > 1:
        y = y.mean(axis=1)
    y = y.astype(np.float64)
    spf = sr / fps  # samples per frame (may be fractional: 22050/30 = 735 exactly)
    n_frames = int(np.ceil(len(y) / spf)) if len(y) else 0
    rms = np.zeros(n_frames)
    for i in range(n_frames):
        a, b = int(round(i * spf)), int(round((i + 1) * spf))
        seg = y[a:b]
        rms[i] = float(np.sqrt(np.mean(seg ** 2))) if seg.size else 0.0
    if n_frames == 0:
        return {"fps": fps, "sample_rate": sr, "duration_sec": 0.0, "frames": [],
                "transitions": 0, "changes_per_sec": 0.0}
    db = 20 * np.log10(np.maximum(rms, 1e-7))
    floor = float(np.percentile(db, 10))
    ceil = float(np.percentile(db, 95))
    if ceil - floor < 6.0:
        ceil = floor + 6.0
    mouth = np.clip((db - floor) / (ceil - floor), 0.0, 1.0)
    # light smoothing (3-tap) — preserves syllabic motion, kills single-frame spikes
    if len(mouth) >= 3:
        sm = mouth.copy()
        sm[1:-1] = 0.25 * mouth[:-2] + 0.5 * mouth[1:-1] + 0.25 * mouth[2:]
        mouth = sm
    states, transitions = _quantize(mouth)
    duration = len(y) / sr
    frames = [
        {"frame": i, "t": round(i / fps, 4), "rms_db": round(float(db[i]), 2),
         "mouth": round(float(mouth[i]), 4), "state": int(states[i]), "state_name": STATE_NAMES[int(states[i])]}
        for i in range(n_frames)
    ]
    return {
        "fps": fps, "sample_rate": sr, "duration_sec": round(duration, 6),
        "frames": frames, "transitions": int(transitions),
        "changes_per_sec": round(transitions / duration, 3) if duration else 0.0,
        "floor_db": round(floor, 2), "ceil_db": round(ceil, 2),
    }


def build_for_demo(demo: dict, voice_dir: Path, fps: int = 30) -> dict:
    result = {"fps": fps, "lines": {}, "summary": {}}
    total_trans = 0
    total_dur = 0.0
    for scene in demo["scenes"]:
        for line in scene.get("lines", []):
            wav = Path(voice_dir) / f"{line['id']}.wav"
            track = compute_mouth_track(wav, fps=fps)
            track["character"] = line["character"]
            track["text"] = line["text"]
            result["lines"][line["id"]] = track
            total_trans += track["transitions"]
            total_dur += track["duration_sec"]
            print(f"[lipsync] {line['id']}: {track['transitions']} transitions / "
                  f"{track['duration_sec']:.2f}s = {track['changes_per_sec']:.2f}/s")
    result["summary"] = {
        "total_transitions": total_trans,
        "total_speech_sec": round(total_dur, 3),
        "mean_changes_per_sec": round(total_trans / total_dur, 3) if total_dur else 0.0,
        "states": STATE_NAMES,
    }
    print(f"[lipsync] MEAN {result['summary']['mean_changes_per_sec']}/s speech "
          f"(target > 4/s: {'PASS' if result['summary']['mean_changes_per_sec'] > 4 else 'FAIL'})")
    return result


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Compute amplitude lip-sync tracks")
    ap.add_argument("--demo", default=str(Path(__file__).resolve().parents[1] / "examples" / "demo.json"))
    ap.add_argument("--voice-dir", default=str(Path(__file__).resolve().parents[1] / "out" / "voice"))
    ap.add_argument("--out", default=str(Path(__file__).resolve().parents[1] / "out" / "lip_sync.json"))
    ap.add_argument("--fps", type=int, default=30)
    args = ap.parse_args()
    demo = json.loads(Path(args.demo).read_text(encoding="utf-8"))
    result = build_for_demo(demo, Path(args.voice_dir), fps=args.fps)
    Path(args.out).write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"[lipsync] wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
