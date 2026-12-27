#!/usr/bin/env python3
"""Vellum vertical MP4 renderer.

Pipeline: demo.json -> TTS WAVs -> voice-driven timing.json -> amp lip-sync
-> ASS/SRT subtitles -> stems + sidechain mix + -14 LUFS master ->
deterministic 1080x1920 @30fps frames (Pillow) -> libx264/AAC MP4 with
burned subtitles. See references/pipeline.md.

Usage: python3 scripts/render.py [--demo examples/demo.json] [--name demo]
       [--out-dir out] [--force-tts] [--landscape]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import lipsync as lipsync_mod  # noqa: E402
import mix as mix_mod  # noqa: E402
import subtitles as subs_mod  # noqa: E402
import tts as tts_mod  # noqa: E402

POSE_FALLBACK = "idle"


# --------------------------------------------------------------------------- #
# timing (voice drives the timeline)
# --------------------------------------------------------------------------- #
def compute_timing(demo: dict, line_meta: dict[str, dict]) -> dict:
    cfg_t = demo.get("timing", {})
    head = float(cfg_t.get("head_sec", 0.35))
    tail = float(cfg_t.get("tail_sec", 0.5))
    gap = float(cfg_t.get("inter_line_gap_sec", 0.12))
    fps = int(demo["video"]["fps"])
    scenes_out, lines_out, sfx_cues = [], [], []
    cursor = 0.0
    for scene in demo["scenes"]:
        s_start = cursor
        tcur = s_start + head
        lines = scene.get("lines", [])
        for i, line in enumerate(lines):
            dur = float(line_meta[line["id"]]["duration_sec"])
            l_start, l_end = tcur, tcur + dur
            lines_out.append({
                "id": line["id"], "scene_id": scene["id"], "character": line["character"],
                "text": line["text"], "wav": f"{line['id']}.wav",
                "start_sec": round(l_start, 3), "end_sec": round(l_end, 3),
                "duration_sec": round(dur, 3),
                "onset_frame": int(round(l_start * fps)),
                "onset_sec": round(l_start, 3),
            })
            tcur = l_end + (gap if i < len(lines) - 1 else 0.0)
        s_end = tcur + tail
        scenes_out.append({"id": scene["id"], "title": scene.get("title", scene["id"]),
                           "start_sec": round(s_start, 3), "end_sec": round(s_end, 3),
                           "duration_sec": round(s_end - s_start, 3)})
        for cue in scene.get("sfx", []):
            sfx_cues.append({"type": cue["type"], "scene_id": scene["id"],
                             "start_sec": round(s_start + float(cue.get("offset_sec", 0.0)), 3),
                             "note": cue.get("note", "")})
        cursor = s_end
    return {
        "title": demo.get("title", ""), "slug": demo.get("slug", "demo"),
        "width": int(demo["video"]["width"]), "height": int(demo["video"]["height"]),
        "fps": fps, "head_sec": head, "tail_sec": tail,
        "scenes": scenes_out, "lines": lines_out, "sfx_cues": sfx_cues,
        "total_duration_sec": round(cursor, 3),
    }


# --------------------------------------------------------------------------- #
# backgrounds (deterministic, drawn once per scene type)
# --------------------------------------------------------------------------- #
def _gradient(w: int, h: int, stops: list[tuple[float, tuple[int, int, int]]]) -> Image.Image:
    cols = np.zeros((h, 3))
    ys = np.linspace(0, 1, h)
    for c in range(3):
        cols[:, c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])
    arr = np.repeat(cols[:, None, :], w, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


def _glow(img: Image.Image, cx: float, cy: float, r: float, color: tuple[int, int, int, int]) -> None:
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    ov = ov.filter(ImageFilter.GaussianBlur(max(6, r / 5)))
    base = img.convert("RGBA")
    base.alpha_composite(ov)
    img.paste(base.convert("RGB"), (0, 0))


def _vignette_and_bottom_shade(img: Image.Image) -> None:
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w]
    dx = (xx - w / 2) / (w / 2); dy = (yy - h / 2) / (h / 2)
    dist = np.sqrt(dx * dx + dy * dy)
    alpha = np.clip((dist - 0.62) / 0.8, 0, 1) * 105
    # gentle darkening reserved for the subtitle safe zone (bottom 380px)
    shade_top = h - 380
    ramp = np.clip((yy - (shade_top - 160)) / 160.0, 0, 1) * 70
    alpha = np.maximum(alpha, np.where(yy >= shade_top - 160, ramp, 0))
    black = Image.new("RGBA", (w, h), (8, 6, 4, 255))
    mask = Image.fromarray(alpha.astype(np.uint8), "L")
    img.paste(black, (0, 0), mask)


def _dust(img: Image.Image, seed: int, n: int = 80) -> None:
    rng = np.random.default_rng(seed)
    w, h = img.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0.12 * h, 0.72 * h)
        r = rng.uniform(1.2, 3.2); a = int(rng.uniform(25, 85))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 230, 190, a))
    img_rgba = img.convert("RGBA"); img_rgba.alpha_composite(ov)
    img.paste(img_rgba.convert("RGB"), (0, 0))


def make_background(kind: str, w: int, h: int) -> Image.Image:
    d_seed = abs(hash(kind)) % 10000
    if kind == "platform_dawn":
        img = _gradient(w, h, [(0, (43, 53, 84)), (0.45, (122, 85, 96)), (0.66, (232, 151, 90)), (1, (74, 64, 56))])
        _glow(img, 0.76 * w, 0.60 * h, 170, (255, 196, 120, 110))
        d = ImageDraw.Draw(img)
        d.ellipse([0.76 * w - 52, 0.60 * h - 52, 0.76 * w + 52, 0.60 * h + 52], fill=(255, 224, 170))
        d.polygon([(0, 0.66 * h), (0.25 * w, 0.56 * h), (0.45 * w, 0.64 * h), (0.7 * w, 0.58 * h), (w, 0.65 * h), (w, 0.70 * h), (0, 0.70 * h)], fill=(58, 50, 66))
        d.rectangle([0, 0.68 * h, w, h], fill=(84, 72, 60))
        d.line([(0, 0.68 * h), (w, 0.68 * h)], fill=(40, 34, 28), width=6)
        # canopy + pillars + hanging blank sign
        d.polygon([(0, 0.15 * h), (0.64 * w, 0.15 * h), (0.56 * w, 0.235 * h), (0, 0.235 * h)], fill=(46, 42, 51))
        for px in (0.07 * w, 0.52 * w):
            d.rectangle([px, 0.235 * h, px + 20, 0.68 * h], fill=(38, 34, 40))
        sx, sy = 0.50 * w - 135, 0.27 * h
        d.line([(sx + 40, 0.235 * h), (sx + 40, sy)], fill=(30, 26, 24), width=5)
        d.line([(sx + 230, 0.235 * h), (sx + 230, sy)], fill=(30, 26, 24), width=5)
        d.rounded_rectangle([sx, sy, sx + 270, sy + 88], radius=14, fill=(232, 220, 195), outline=(52, 44, 34), width=6)
        # bench
        d.rectangle([0.16 * w, 0.665 * h, 0.46 * w, 0.685 * h], fill=(58, 49, 41))
        d.rectangle([0.16 * w, 0.615 * h, 0.46 * w, 0.635 * h], fill=(58, 49, 41))
        d.rectangle([0.19 * w, 0.685 * h, 0.22 * w, 0.735 * h], fill=(44, 37, 31))
        d.rectangle([0.40 * w, 0.685 * h, 0.43 * w, 0.735 * h], fill=(44, 37, 31))
    elif kind == "street_dusk":
        img = _gradient(w, h, [(0, (51, 40, 77)), (0.5, (138, 74, 82)), (0.70, (224, 138, 78)), (1, (70, 58, 51))])
        d = ImageDraw.Draw(img)
        rng = np.random.default_rng(5)
        for x0, bw, top in [(0, 0.26 * w, 0.30 * h), (0.05 * w, 0.18 * w, 0.42 * h), (0.76 * w, 0.24 * w, 0.34 * h), (0.82 * w, 0.18 * w, 0.47 * h)]:
            d.rectangle([x0, top, x0 + bw, 0.72 * h], fill=(36, 29, 46))
            for _ in range(26):
                wx, wy = rng.uniform(x0 + 14, x0 + bw - 26), rng.uniform(top + 18, 0.68 * h)
                if rng.random() < 0.55:
                    d.rectangle([wx, wy, wx + 13, wy + 18], fill=(255, 205, 120))
        _glow(img, 0.84 * w, 0.40 * h, 120, (255, 190, 110, 120))
        d = ImageDraw.Draw(img)
        d.rectangle([0.84 * w - 5, 0.40 * h, 0.84 * w + 5, 0.72 * h], fill=(30, 26, 30))
        d.ellipse([0.84 * w - 20, 0.375 * h, 0.84 * w + 20, 0.415 * h], fill=(255, 224, 160))
        d.rectangle([0, 0.70 * h, w, h], fill=(70, 58, 51))
        d.rectangle([0.30 * w, 0.665 * h, 0.62 * w, 0.685 * h], fill=(52, 43, 36))
        d.rectangle([0.30 * w, 0.615 * h, 0.62 * w, 0.635 * h], fill=(52, 43, 36))
    elif kind == "letter_close":
        img = _gradient(w, h, [(0, (93, 64, 52)), (0.6, (70, 48, 40)), (1, (51, 36, 30))])
        _glow(img, 0.26 * w, 0.44 * h, 230, (255, 210, 150, 100))
        d = ImageDraw.Draw(img)
        d.polygon([(0.06 * w, 0.30 * h), (0.44 * w, 0.22 * h), (0.52 * w, 0.66 * h), (0.12 * w, 0.72 * h)], fill=(255, 222, 168))
        d.line([(0.28 * w, 0.26 * h), (0.33 * w, 0.69 * h)], fill=(90, 62, 48), width=10)
        d.line([(0.09 * w, 0.51 * h), (0.49 * w, 0.44 * h)], fill=(90, 62, 48), width=10)
        for yy in (0.30 * h, 0.45 * h, 0.60 * h, 0.75 * h):
            d.line([(0, yy), (w, yy)], fill=(46, 34, 28), width=4)
        _glow(img, 0.80 * w, 0.18 * h, 90, (255, 200, 130, 110))
        d = ImageDraw.Draw(img)
        d.rectangle([0.80 * w - 4, 0, 0.80 * w + 4, 0.18 * h], fill=(36, 30, 28))
        d.ellipse([0.80 * w - 24, 0.15 * h, 0.80 * w + 24, 0.20 * h], fill=(255, 226, 170))
        d.rectangle([0.10 * w, 0.70 * h, 0.92 * w, 0.725 * h], fill=(58, 46, 38))
        d.rectangle([0.10 * w, 0.645 * h, 0.92 * w, 0.665 * h], fill=(58, 46, 38))
    elif kind == "sunrise_wide":
        img = _gradient(w, h, [(0, (47, 58, 99)), (0.52, (160, 96, 84)), (0.70, (255, 179, 122)), (1, (63, 55, 47))])
        _glow(img, 0.50 * w, 0.635 * h, 270, (255, 190, 120, 110))
        d = ImageDraw.Draw(img)
        d.ellipse([0.50 * w - 95, 0.635 * h - 95, 0.50 * w + 95, 0.635 * h + 95], fill=(255, 228, 175))
        d.rectangle([0.44 * w, 0.66 * h, 0.56 * w, 0.76 * h], fill=(255, 200, 140))
        d.polygon([(0, 0.68 * h), (0.30 * w, 0.60 * h), (0.42 * w, 0.66 * h), (0.42 * w, 0.70 * h), (0, 0.70 * h)], fill=(54, 46, 58))
        d.polygon([(w, 0.68 * h), (0.70 * w, 0.60 * h), (0.58 * w, 0.66 * h), (0.58 * w, 0.70 * h), (w, 0.70 * h)], fill=(54, 46, 58))
        d.rectangle([0, 0.74 * h, w, h], fill=(63, 55, 47))
        for px in (0.12 * w, 0.88 * w):
            d.rectangle([px - 5, 0.52 * h, px + 5, 0.74 * h], fill=(36, 32, 34))
            d.ellipse([px - 18, 0.50 * h, px + 18, 0.535 * h], fill=(255, 224, 170))
    else:  # generic dawn
        img = _gradient(w, h, [(0, (47, 58, 99)), (0.65, (232, 151, 90)), (1, (74, 64, 56))])
        _dust(img, d_seed)
    if kind != "generic":
        _dust(img, d_seed)
    _vignette_and_bottom_shade(img)
    return img


# --------------------------------------------------------------------------- #
# posing
# --------------------------------------------------------------------------- #
class PoseCache:
    def __init__(self, chars_dir: Path):
        self.dir = chars_dir
        self.cache: dict[tuple, Image.Image] = {}

    def get(self, char: str, pose: str, flip: int, target_h: int) -> Image.Image:
        key = (char, pose, flip, target_h)
        if key in self.cache:
            return self.cache[key]
        path = self.dir / char / f"{pose}.png"
        if not path.exists():
            path = self.dir / char / f"{POSE_FALLBACK}.png"
        im = Image.open(path).convert("RGBA")
        tw = max(1, int(round(im.width * target_h / im.height)))
        im = im.resize((tw, target_h), Image.LANCZOS)
        if flip < 0:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        self.cache[key] = im
        return im


def blink_offset(char: str) -> tuple[float, float]:
    period = 3.1 + (sum(ord(c) for c in char) % 5) * 0.23
    offset = (sum(ord(c) for c in char) * 0.37) % period
    return period, offset


def choose_pose(char: str, scene: dict, t_scene: float, t_abs: float,
                scene_lines: list[dict], lip_tracks: dict) -> str:
    # listener reaction window (scene-relative seconds)
    react = scene.get("listener_reaction") or {}
    if react.get("character") == char:
        at = float(react.get("at_sec", 0.0)); dur = float(react.get("duration_sec", 1.2))
        if at <= t_scene < at + dur:
            return "reaction"
    active = None
    for ln in scene_lines:
        if ln["character"] == char and float(ln["start_sec"]) <= t_abs < float(ln["end_sec"]):
            active = ln
            break
    pose = "idle"
    if active is not None:
        lt = t_abs - float(active["start_sec"])
        if lt < 0.55:
            pose = "gesture"
        else:
            track = lip_tracks.get(active["id"])
            mouth = 0.5
            if track and track.get("frames"):
                idx = min(int(lt * int(track.get("fps", 30))), len(track["frames"]) - 1)
                mouth = float(track["frames"][idx].get("mouth", 0.5))
            pose = "talk-open" if mouth >= 0.45 else "talk-closed"
    if pose not in ("reaction", "gesture"):
        period, off = blink_offset(char)
        if (t_abs + off) % period < 0.13:
            pose = "blink"
    return pose


def render_frame(base: Image.Image, scene: dict, timing_scene: dict, t_abs: float,
                 scene_lines: list[dict], lip_tracks: dict, cache: PoseCache,
                 w: int, h: int) -> Image.Image:
    img = base.copy()
    t_scene = t_abs - float(timing_scene["start_sec"])
    for entry in scene.get("staging", []):
        char = entry["character"]
        pose = choose_pose(char, scene, t_scene, t_abs, scene_lines, lip_tracks)
        target_h = int(round(float(entry.get("height_frac", 0.5)) * h))
        sprite = cache.get(char, pose, int(entry.get("flip", 1)), target_h)
        speaking = any(ln["character"] == char and float(ln["start_sec"]) <= t_abs < float(ln["end_sec"])
                       for ln in scene_lines)
        if speaking:
            dy = int(round(2.5 * np.sin(2 * np.pi * 2.2 * t_abs)))
        else:
            dy = int(round(1.5 * np.sin(2 * np.pi * 0.35 * t_abs + sum(ord(c) for c in char))))
        cx = int(float(entry.get("x", 0.5)) * w)
        bottom = int(float(entry.get("base_y", 0.8)) * h) + dy
        x = cx - sprite.width // 2
        y = bottom - sprite.height
        img.paste(sprite, (x, y), sprite)
    return img


# --------------------------------------------------------------------------- #
# main pipeline
# --------------------------------------------------------------------------- #
def ensure_characters(demo: dict) -> None:
    missing = [c for c in demo.get("characters", {})
               if not (ROOT / "assets" / "characters" / c / "idle.png").exists()]
    if missing:
        print(f"[render] building missing character poses: {missing}")
        subprocess.run([sys.executable, str(SCRIPTS / "build_characters.py")], check=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Render a Vellum vertical MP4")
    ap.add_argument("--demo", default=str(ROOT / "examples" / "demo.json"))
    ap.add_argument("--name", default=None, help="output slug (default: demo slug)")
    ap.add_argument("--out-dir", default=str(ROOT / "out"))
    ap.add_argument("--force-tts", action="store_true")
    ap.add_argument("--landscape", action="store_true", help="1920x1080 instead of 1080x1920 vertical")
    args = ap.parse_args()

    t_start = time.perf_counter()
    demo_path = Path(args.demo)
    demo = json.loads(demo_path.read_text(encoding="utf-8"))
    name = args.name or demo.get("slug", "demo")
    out_dir = Path(args.out_dir)
    voice_dir = out_dir / "voice"
    stems_dir = out_dir / "stems"
    for d in (out_dir, voice_dir, stems_dir):
        d.mkdir(parents=True, exist_ok=True)

    if args.landscape:
        demo["video"]["width"], demo["video"]["height"] = 1920, 1080
    W = int(demo["video"]["width"]); H = int(demo["video"]["height"]); FPS = int(demo["video"]["fps"])
    if (W, H) == (1920, 1080) and not args.landscape:
        print("[render] WARNING: 16:9 config without --landscape (vertical 1080x1920 is the default)")

    ensure_characters(demo)

    # 1) TTS ---------------------------------------------------------------
    print("[render] step 1/6: voiceover (one WAV per line)")
    line_meta: dict[str, dict] = {}
    for scene in demo["scenes"]:
        for line in scene.get("lines", []):
            voice = demo["characters"][line["character"]]["voice"]
            meta = tts_mod.synthesize_line(line["text"], voice, voice_dir / f"{line['id']}.wav",
                                           force=args.force_tts)
            line_meta[line["id"]] = meta
            print(f"  {line['id']}: {meta['duration_sec']:.3f}s via {meta['engine_used']}")

    # 2) timing --------------------------------------------------------------
    print("[render] step 2/6: voice-driven timeline")
    timing = compute_timing(demo, line_meta)
    (out_dir / "timing.json").write_text(json.dumps(timing, indent=2), encoding="utf-8")
    for sc in timing["scenes"]:
        print(f"  {sc['id']}: {sc['start_sec']:.2f}-{sc['end_sec']:.2f}s")
    print(f"  TOTAL {timing['total_duration_sec']:.3f}s @ {FPS}fps = "
          f"{int(round(timing['total_duration_sec'] * FPS))} frames")

    # 3) lip-sync --------------------------------------------------------------
    print("[render] step 3/6: amplitude lip-sync tracks")
    lip = lipsync_mod.build_for_demo(demo, voice_dir, fps=FPS)
    (out_dir / "lip_sync.json").write_text(json.dumps(lip, indent=2), encoding="utf-8")
    lip_tracks = lip["lines"]

    # 4) subtitles -------------------------------------------------------------
    print("[render] step 4/6: ASS + SRT subtitles")
    events = subs_mod.build_events(timing)
    ass_path = out_dir / f"{name}.ass"
    srt_path = out_dir / f"{name}.srt"
    subs_mod.write_ass(ass_path, timing, events, width=W, height=H)
    subs_mod.write_srt(srt_path, events)
    print(f"  {len(events)} cues -> {ass_path.name}, {srt_path.name}")

    # 5) mix -------------------------------------------------------------------
    print("[render] step 5/6: stems, sidechain duck, loudnorm master")
    mix_stats = mix_mod.build_all(demo, timing, voice_dir, stems_dir)
    final_wav = stems_dir / "final_mix.wav"

    # 6) frames + encode ---------------------------------------------------------
    print("[render] step 6/6: deterministic frames + H.264/AAC encode (subtitles burned)")
    backgrounds = {bg: make_background(bg, W, H)
                   for bg in {s.get("background", "generic") for s in demo["scenes"]}}
    cache = PoseCache(ROOT / "assets" / "characters")
    timing_scenes = {s["id"]: s for s in timing["scenes"]}
    timing_lines_by_scene: dict[str, list[dict]] = {}
    for ln in timing["lines"]:
        timing_lines_by_scene.setdefault(ln["scene_id"], []).append(ln)

    total_frames = int(round(timing["total_duration_sec"] * FPS))
    ff = mix_mod.find_ffmpeg()
    font_dir = ROOT / "assets" / "fonts"
    if not (font_dir / "Montserrat-ExtraBold.ttf").exists():
        print("[render] WARNING: Montserrat-ExtraBold.ttf missing in assets/fonts — "
              "libass will fall back to another font", file=sys.stderr)
    ass_filter = f"ass={ass_path.resolve()}:fontsdir={font_dir.resolve()}"
    mp4_path = out_dir / f"{name}.mp4"
    cmd = [ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "pipe:0", "-i", str(final_wav.resolve()),
           "-vf", ass_filter,
           "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
           "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
           "-movflags", "+faststart", "-metadata", f"title={demo.get('title', name)}",
           str(mp4_path.resolve())]
    log_path = out_dir / f"{name}.encode.log"
    t_enc = time.perf_counter()
    with open(log_path, "w", encoding="utf-8") as logf:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=logf, stderr=logf)
        try:
            scene_list = demo["scenes"]
            # scene boundaries in frames for O(1) lookup
            bounds = [(float(timing_scenes[s["id"]]["start_sec"]), float(timing_scenes[s["id"]]["end_sec"]), s)
                      for s in scene_list]
            for fi in range(total_frames):
                t_abs = fi / FPS
                scene = bounds[-1][2]
                for a, b, s in bounds:
                    if a <= t_abs < b:
                        scene = s
                        break
                frame = render_frame(backgrounds[scene.get("background", "generic")], scene,
                                     timing_scenes[scene["id"]], t_abs,
                                     timing_lines_by_scene.get(scene["id"], []),
                                     lip_tracks, cache, W, H)
                proc.stdin.write(frame.tobytes())
                if (fi + 1) % 150 == 0 or fi + 1 == total_frames:
                    print(f"  frame {fi + 1}/{total_frames}")
            proc.stdin.close()
        except BrokenPipeError:
            pass
        rc = proc.wait()
    enc_sec = time.perf_counter() - t_enc
    if rc != 0 or not mp4_path.exists():
        tail = log_path.read_text(encoding="utf-8", errors="replace")[-2500:]
        raise RuntimeError(f"encode failed (exit {rc}). ffmpeg log tail:\n{tail}")
    elapsed = time.perf_counter() - t_start
    print(f"[render] encoded {mp4_path} ({mp4_path.stat().st_size/1e6:.2f} MB) "
          f"in {enc_sec:.1f}s encode / {elapsed:.1f}s total")
    try:
        fp = mix_mod.find_ffprobe()
        out = subprocess.run([fp, "-hide_banner", "-i", str(mp4_path)], capture_output=True, text=True).stderr
        for line in out.splitlines():
            if "Stream" in line or "Duration" in line:
                print("  " + line.strip())
    except Exception as exc:
        print(f"[render] note: ffprobe summary unavailable ({exc})")
    print(f"[render] DONE in {elapsed:.1f}s | timing={out_dir/'timing.json'} | "
          f"lip={out_dir/'lip_sync.json'} | mix_stats={stems_dir/'mix_stats.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
