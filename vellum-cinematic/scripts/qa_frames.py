#!/usr/bin/env python3
"""GATE_VISUAL_AUTO: extract frames from the rendered MP4 and check them.

Extracts, per scene: start / middle / end frames, plus one frame just after
each subtitle cue starts. Checks per frame: dimensions, black-frame
detection (mean/std luminance), subtitle-band white-text presence when a cue
is active, and safe-zone statistics (top 250px / bottom 380px). Writes
qa/frame_metrics.json and prints paths for the agent visual review, whose
verdicts live in qa/frame_review.md (human final gate remains separate).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
import mix as mix_mod  # noqa: E402


def probe_video(mp4: Path) -> dict:
    fp = mix_mod.find_ffprobe()
    out = subprocess.run([fp, "-hide_banner", "-show_streams", "-show_format",
                          "-of", "json", str(mp4)], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"ffprobe failed:\n{out.stderr[-1200:]}")
    return json.loads(out.stdout)


def extract_frame(ffmpeg: str, mp4: Path, t_sec: float, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run([ffmpeg, "-y", "-ss", f"{t_sec:.3f}", "-i", str(mp4),
                           "-frames:v", "1", str(dest)], capture_output=True, text=True)
    return proc.returncode == 0 and dest.exists()


def frame_metrics(path: Path, expect_w: int, expect_h: int, subtitle_active: bool) -> dict:
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.float64)
    lum = a.mean(axis=2)
    sub_top, sub_bot = expect_h - 380 - 170, expect_h - 380 + 20  # band where bottom subtitles sit
    band = a[sub_top:sub_bot]
    white_frac = float(np.mean(np.all(band > 200, axis=2))) if band.size else 0.0
    return {
        "width": im.width, "height": im.height,
        "size_ok": im.width == expect_w and im.height == expect_h,
        "mean_luminance": round(float(lum.mean()), 2),
        "luminance_std": round(float(lum.std()), 2),
        "is_black_frame": bool(lum.mean() < 3 and lum.std() < 2),
        "top250_mean_luminance": round(float(lum[:250].mean()), 2),
        "bottom380_mean_luminance": round(float(lum[-380:].mean()), 2),
        "subtitle_band_white_text_fraction": round(white_frac, 5),
        "subtitle_active": subtitle_active,
        "subtitle_text_detected": bool(white_frac > 0.004),
    }


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Extract + metric-check rendered frames")
    ap.add_argument("--mp4", default=str(ROOT / "out" / "demo.mp4"))
    ap.add_argument("--timing", default=str(ROOT / "out" / "timing.json"))
    ap.add_argument("--frames-dir", default=str(ROOT / "qa" / "frames"))
    ap.add_argument("--out", default=str(ROOT / "qa" / "frame_metrics.json"))
    args = ap.parse_args()
    mp4, timing_path = Path(args.mp4), Path(args.timing)
    timing = json.loads(timing_path.read_text(encoding="utf-8"))
    info = probe_video(mp4)
    vstream = next(s for s in info["streams"] if s["codec_type"] == "video")
    expect_w, expect_h = int(vstream["width"]), int(vstream["height"])
    fps = float(timing.get("fps", 30))
    ffmpeg = mix_mod.find_ffmpeg()
    frames_dir = Path(args.frames_dir)

    jobs: list[tuple[str, float, bool]] = []  # (label, t_sec, subtitle_active)
    for sc in timing["scenes"]:
        a, b = float(sc["start_sec"]), float(sc["end_sec"])
        jobs.append((f"{sc['id']}_start", a + 0.05, False))
        jobs.append((f"{sc['id']}_middle", (a + b) / 2, True))
        jobs.append((f"{sc['id']}_end", max(a, b - 0.05), False))
    # subtitle-change frames: just after each spoken line starts
    for ln in timing["lines"]:
        jobs.append((f"sub_{ln['id']}", float(ln["start_sec"]) + 2 / fps + 0.35, True))

    results = []
    for label, t_sec, sub_active in jobs:
        frame_no = int(round(t_sec * fps))
        dest = frames_dir / f"{label}_f{frame_no}.png"
        ok = extract_frame(ffmpeg, mp4, t_sec, dest)
        if not ok:
            results.append({"label": label, "t_sec": round(t_sec, 3), "extract_ok": False})
            print(f"[qa] EXTRACT FAIL {label} @ {t_sec:.2f}s")
            continue
        m = frame_metrics(dest, expect_w, expect_h, sub_active)
        m.update({"label": label, "t_sec": round(t_sec, 3), "frame": frame_no,
                  "extract_ok": True, "path": str(dest.relative_to(ROOT))})
        results.append(m)
        flags = []
        if not m["size_ok"]:
            flags.append("SIZE")
        if m["is_black_frame"]:
            flags.append("BLACK")
        if sub_active and not m["subtitle_text_detected"]:
            flags.append("NO-TEXT-DETECTED")
        print(f"[qa] {label} f{frame_no} t={t_sec:.2f}s {m['width']}x{m['height']} "
              f"lum={m['mean_luminance']} std={m['luminance_std']} "
              f"textfrac={m['subtitle_band_white_text_fraction']} {' '.join(flags)}")
    summary = {
        "mp4": str(mp4.relative_to(ROOT)), "expected_size": [expect_w, expect_h],
        "frames_extracted": sum(1 for r in results if r.get("extract_ok")),
        "black_frames": [r["label"] for r in results if r.get("is_black_frame")],
        "size_failures": [r["label"] for r in results if r.get("extract_ok") and not r.get("size_ok")],
        "subtitle_misses": [r["label"] for r in results
                            if r.get("subtitle_active") and not r.get("subtitle_text_detected")],
        "frames": results,
    }
    Path(args.out).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[qa] wrote {args.out} | black={summary['black_frames']} "
          f"size_fail={summary['size_failures']} subtitle_misses={summary['subtitle_misses']}")
    return 0 if (not summary["black_frames"] and not summary["size_failures"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
