#!/usr/bin/env python3
"""Build Tier A character pose sets (layered vector SVG -> PNG).

Tier A definition (references/characters.md): code-only stylized anime,
layered vector shapes — back hair, neck, torso/outfit, face, cel shading,
front hair, brows/eyes with highlights, nose, mouth variants, outlines,
blush and simple hands. No photorealism is claimed.

Poses per character: idle, talk-open, talk-closed, blink, gesture, reaction.
Outputs:
  assets/characters/<char>/<pose>.svg
  assets/characters/<char>/<pose>.png      (transparent, 640x800)
  qa/characters/<char>_<pose>.png          (copies for visual review)
  qa/characters/contact_sheet.png          (labelled montage)
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W, H = 640, 800
POSES = ["idle", "talk-open", "talk-closed", "blink", "gesture", "reaction"]

DEFAULT_CHARS = {
    "mina": {
        "hair_style": "long",
        "palette": {
            "skin": "#ffd9c2", "skin_shadow": "#e8a987", "hair": "#4a2438",
            "hair_shadow": "#331726", "eyes": "#8a4b12", "outfit": "#c65b3f",
            "outfit_shadow": "#9c3f28", "accent": "#ffe8c8", "outline": "#33231f",
            "blush": "#ff9d8a",
        },
    },
    "theo": {
        "hair_style": "curly",
        "palette": {
            "skin": "#f2c49b", "skin_shadow": "#d99a68", "hair": "#2e211d",
            "hair_shadow": "#1d1411", "eyes": "#5b3a1e", "outfit": "#2f6f73",
            "outfit_shadow": "#1f4c4f", "accent": "#f4ead8", "outline": "#2b201b",
            "blush": "#ff9d8a",
        },
    },
}


def load_characters() -> dict:
    demo = ROOT / "examples" / "demo.json"
    if demo.exists():
        try:
            data = json.loads(demo.read_text(encoding="utf-8"))
            chars = data.get("characters") or {}
            if chars:
                return chars
        except Exception as exc:  # fall back to built-in defaults, but say so
            print(f"[build_characters] WARNING demo.json unreadable ({exc}); using defaults", file=sys.stderr)
    return DEFAULT_CHARS


def eye(cx, cy, state, pal, side):
    """side: -1 left (viewer), +1 right. Returns SVG group for one eye."""
    ol = pal["outline"]
    if state == "blink":
        return (f'<path d="M{cx-28} {cy+2} Q{cx} {cy+16} {cx+28} {cy+2}" fill="none" '
                f'stroke="{ol}" stroke-width="7" stroke-linecap="round"/>')
    if state == "wide":  # reaction: bigger sclera, smaller iris, double highlight
        return f'''
      <ellipse cx="{cx}" cy="{cy}" rx="36" ry="27" fill="#fffaf2" stroke="{ol}" stroke-width="4"/>
      <circle cx="{cx}" cy="{cy+2}" r="14" fill="{pal['eyes']}"/>
      <circle cx="{cx}" cy="{cy+2}" r="7" fill="{ol}"/>
      <circle cx="{cx-5}" cy="{cy-4}" r="5.5" fill="#ffffff"/>
      <circle cx="{cx+6}" cy="{cy+8}" r="3" fill="#ffffff" opacity="0.9"/>
      <path d="M{cx-36} {cy-6} Q{cx} {cy-27} {cx+36} {cy-6}" fill="none" stroke="{ol}" stroke-width="7" stroke-linecap="round"/>'''
    # normal open anime eye: almond sclera, large iris, two highlights, thick upper lash
    return f'''
      <ellipse cx="{cx}" cy="{cy}" rx="34" ry="23" fill="#fffaf2" stroke="{ol}" stroke-width="4"/>
      <circle cx="{cx}" cy="{cy+1}" r="17" fill="{pal['eyes']}"/>
      <circle cx="{cx}" cy="{cy+1}" r="8.5" fill="{ol}"/>
      <circle cx="{cx-6}" cy="{cy-5}" r="6" fill="#ffffff"/>
      <circle cx="{cx+6}" cy="{cy+9}" r="3.2" fill="#ffffff" opacity="0.9"/>
      <path d="M{cx-34} {cy-4} Q{cx} {cy-22} {cx+34} {cy-4}" fill="none" stroke="{ol}" stroke-width="7" stroke-linecap="round"/>
      <path d="M{cx-26} {cy+19} Q{cx} {cy+24} {cx+26} {cy+19}" fill="none" stroke="{ol}" stroke-width="3" opacity="0.55"/>'''


def brows(state, pal):
    """Drawn after front hair so brows stay readable (common anime convention)."""
    ol = pal["outline"]
    if state == "raised":
        # high, friendly arcs (not stern)
        return f'''
      <path d="M216 254 Q258 234 306 250" fill="none" stroke="{ol}" stroke-width="8" stroke-linecap="round"/>
      <path d="M334 250 Q382 234 424 254" fill="none" stroke="{ol}" stroke-width="8" stroke-linecap="round"/>'''
    if state == "surprised":
        return f'''
      <path d="M214 242 Q258 218 308 238" fill="none" stroke="{ol}" stroke-width="8" stroke-linecap="round"/>
      <path d="M332 238 Q382 218 426 242" fill="none" stroke="{ol}" stroke-width="8" stroke-linecap="round"/>'''
    # calm: soft arcs sitting well above the eyes
    return f'''
      <path d="M218 264 Q260 248 304 260" fill="none" stroke="{ol}" stroke-width="8" stroke-linecap="round"/>
      <path d="M336 260 Q380 248 422 264" fill="none" stroke="{ol}" stroke-width="8" stroke-linecap="round"/>'''


def mouth(kind, pal):
    ol = pal["outline"]
    if kind == "closed":
        return (f'<path d="M293 403 Q320 416 347 403" fill="none" stroke="{ol}" '
                f'stroke-width="7" stroke-linecap="round"/>')
    if kind == "flat":  # talk-closed: lips together mid-speech
        return (f'<path d="M297 406 Q320 410 343 406" fill="none" stroke="{ol}" '
                f'stroke-width="7" stroke-linecap="round"/>')
    if kind == "o":  # reaction
        return f'''
      <ellipse cx="320" cy="410" rx="14" ry="18" fill="#7a2e35" stroke="{ol}" stroke-width="5"/>
      <ellipse cx="320" cy="420" rx="8" ry="6" fill="#e07a7a"/>'''
    if kind == "smile-open":  # gesture: open smile with teeth band
        return f'''
      <path d="M294 400 Q320 394 346 400 Q342 430 320 434 Q298 430 294 400 Z" fill="#7a2e35" stroke="{ol}" stroke-width="5" stroke-linejoin="round"/>
      <path d="M297 402 Q320 397 343 402 L341 410 Q320 405 299 410 Z" fill="#ffffff"/>
      <ellipse cx="320" cy="426" rx="13" ry="6" fill="#e07a7a"/>'''
    # talk-open: rounded oval, thin teeth band, tongue low
    return f'''
      <path d="M295 398 Q320 390 345 398 Q341 432 320 436 Q299 432 295 398 Z" fill="#7a2e35" stroke="{ol}" stroke-width="6" stroke-linejoin="round"/>
      <path d="M298 401 Q320 396 342 401 L340 409 Q320 404 300 409 Z" fill="#ffffff"/>
      <ellipse cx="320" cy="428" rx="13" ry="6" fill="#e07a7a"/>'''


def back_hair(style, pal):
    hair, hs, ol = pal["hair"], pal["hair_shadow"], pal["outline"]
    if style == "curly":
        # halo of curls behind/above the head
        circles = []
        for cx, cy, r in [(215,230,42),(245,175,48),(300,150,52),(360,150,52),(400,180,48),(430,235,42),
                          (200,295,36),(440,295,36),(225,140,36),(415,140,36)]:
            circles.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{hair}" stroke="{ol}" stroke-width="5"/>')
        return "\n".join(circles)
    # long: big mass falling behind shoulders
    return f'''
    <path d="M320 118 C212 118 176 208 186 332 C191 432 176 562 196 672
             C224 694 256 668 248 566 C243 478 250 428 320 428
             C390 428 397 478 392 566 C384 668 416 694 444 672
             C464 562 449 432 454 332 C464 208 428 118 320 118 Z"
          fill="{hair}" stroke="{ol}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M405 170 C440 240 446 330 438 430 C432 330 420 250 405 170 Z" fill="{hs}" opacity="0.55"/>'''


def front_hair(style, pal):
    hair, hs, ol = pal["hair"], pal["hair_shadow"], pal["outline"]
    if style == "curly":
        circles = []
        for cx, cy, r in [(232,214,34),(272,187,38),(315,180,40),(358,187,38),(400,214,34),
                          (248,228,26),(392,228,26)]:
            circles.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{hair}" stroke="{ol}" stroke-width="5"/>')
        return "\n".join(circles) + f'''
    <path d="M338 150 C390 165 420 210 424 268 C402 205 372 172 338 150 Z" fill="{hs}" opacity="0.35"/>'''
    # long: scalloped fringe + side locks over the outfit
    return f'''
    <path d="M190 282 C192 178 250 128 320 128 C390 128 448 178 450 282
             C442 252 424 238 402 246 C390 228 366 224 348 236
             C334 224 306 224 292 236 C274 224 250 230 238 246 C226 238 206 254 198 268 C194 274 191 278 190 282 Z"
          fill="{hair}" stroke="{ol}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M396 146 C430 182 444 232 442 282 C428 226 414 182 396 146 Z" fill="{hs}" opacity="0.6"/>
    <path d="M198 292 C190 410 196 520 216 598 C228 612 242 598 238 540 C233 450 235 365 226 305 Z"
          fill="{hair}" stroke="{ol}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M442 292 C450 410 444 520 424 598 C412 612 398 598 402 540 C407 450 405 365 414 305 Z"
          fill="{hair}" stroke="{ol}" stroke-width="6" stroke-linejoin="round"/>'''


def raised_arm(pal, char_id):
    """Gesture arm: sleeve from the viewer's right shoulder up to an open hand."""
    ol, outfit, osha = pal["outline"], pal["outfit"], pal["outfit_shadow"]
    skin = pal["skin"]
    accent = pal["accent"]
    return f'''
    <path d="M445 530 L565 435 L602 478 L495 608 Z" fill="{outfit}" stroke="{ol}" stroke-width="6" stroke-linejoin="round"/>
    <ellipse cx="582" cy="460" rx="30" ry="22" fill="{accent}" stroke="{ol}" stroke-width="5" transform="rotate(-38 582 460)"/>
    <g>
      <ellipse cx="580" cy="450" rx="40" ry="36" fill="{skin}" stroke="{ol}" stroke-width="6"/>
      <ellipse cx="540" cy="442" rx="12" ry="23" fill="{skin}" stroke="{ol}" stroke-width="5" transform="rotate(38 540 442)"/>
      <ellipse cx="556" cy="412" rx="13" ry="31" fill="{skin}" stroke="{ol}" stroke-width="5" transform="rotate(-22 556 412)"/>
      <ellipse cx="583" cy="398" rx="13" ry="35" fill="{skin}" stroke="{ol}" stroke-width="5" transform="rotate(-7 583 398)"/>
      <ellipse cx="610" cy="402" rx="13" ry="33" fill="{skin}" stroke="{ol}" stroke-width="5" transform="rotate(10 610 402)"/>
      <ellipse cx="627" cy="426" rx="12" ry="27" fill="{skin}" stroke="{ol}" stroke-width="5" transform="rotate(27 627 426)"/>
    </g>'''


def character_svg(char_id, cfg, pose):
    pal = cfg["palette"]
    style = cfg.get("hair_style", "long")
    skin, skinsh = pal["skin"], pal["skin_shadow"]
    outfit, osha, accent, ol = pal["outfit"], pal["outfit_shadow"], pal["accent"], pal["outline"]

    # --- pose state table ---
    cfg_pose = {
        "idle":       dict(eyes="open",  brow="calm",      mouth="closed",     tilt=0,  blush=0.35, arm="down"),
        "talk-open":  dict(eyes="open",  brow="raised",    mouth="open",       tilt=0,  blush=0.30, arm="down"),
        "talk-closed":dict(eyes="open",  brow="raised",    mouth="flat",       tilt=0,  blush=0.30, arm="down"),
        "blink":      dict(eyes="blink", brow="calm",      mouth="closed",     tilt=0,  blush=0.35, arm="down"),
        "gesture":    dict(eyes="open",  brow="raised",    mouth="smile-open", tilt=3,  blush=0.55, arm="raised"),
        "reaction":   dict(eyes="wide",  brow="surprised", mouth="o",          tilt=-5, blush=0.65, arm="down"),
    }[pose]

    tilt = cfg_pose["tilt"]
    transform = f' transform="rotate({tilt} 320 320)"' if tilt else ""

    # outfit layer differs: Mina wears a scarf; Theo an open jacket over a shirt
    if char_id == "mina":
        outfit_layer = f'''
      <path d="M205 505 C240 468 285 456 320 456 C355 456 400 468 435 505 L478 800 L162 800 Z"
            fill="{outfit}" stroke="{ol}" stroke-width="6" stroke-linejoin="round"/>
      <path d="M392 480 C425 500 455 560 470 800 L420 800 C405 620 398 540 392 480 Z" fill="{osha}" opacity="0.55"/>
      <path d="M282 462 C302 444 338 444 358 462 L362 514 C336 530 304 530 278 514 Z"
            fill="{accent}" stroke="{ol}" stroke-width="5" stroke-linejoin="round"/>
      <path d="M282 488 C304 502 336 502 358 488" fill="none" stroke="{ol}" stroke-width="4" opacity="0.55"/>'''
    else:
        outfit_layer = f'''
      <path d="M205 505 C240 468 285 456 320 456 C355 456 400 468 435 505 L478 800 L162 800 Z"
            fill="{outfit}" stroke="{ol}" stroke-width="6" stroke-linejoin="round"/>
      <path d="M288 462 L352 462 L338 800 L302 800 Z" fill="{accent}" stroke="{ol}" stroke-width="5" stroke-linejoin="round"/>
      <path d="M288 462 L262 520 L292 800 L302 800 Z" fill="{osha}" opacity="0.65"/>
      <path d="M352 462 L382 522 L348 800 L338 800 Z" fill="{osha}" opacity="0.65"/>'''

    arms_down = f'''
      <path d="M205 520 L168 700 L206 712 L232 560 Z" fill="{outfit}" stroke="{ol}" stroke-width="6" stroke-linejoin="round"/>
      <path d="M435 520 L472 700 L434 712 L408 560 Z" fill="{outfit}" stroke="{ol}" stroke-width="6" stroke-linejoin="round"/>
      <ellipse cx="190" cy="728" rx="22" ry="28" fill="{skin}" stroke="{ol}" stroke-width="5"/>
      <ellipse cx="450" cy="728" rx="22" ry="28" fill="{skin}" stroke="{ol}" stroke-width="5"/>''' if cfg_pose["arm"] == "down" else f'''
      <path d="M205 520 L168 700 L206 712 L232 560 Z" fill="{outfit}" stroke="{ol}" stroke-width="6" stroke-linejoin="round"/>
      <ellipse cx="190" cy="728" rx="22" ry="28" fill="{skin}" stroke="{ol}" stroke-width="5"/>'''

    raised = raised_arm(pal, char_id) if cfg_pose["arm"] == "raised" else ""
    ears = "" if style == "long" else f'''
    <ellipse cx="194" cy="326" rx="19" ry="29" fill="{skin}" stroke="{ol}" stroke-width="5"/>
    <ellipse cx="446" cy="326" rx="19" ry="29" fill="{skin}" stroke="{ol}" stroke-width="5"/>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <g{transform}>
    {back_hair(style, pal)}
    <path d="M292 392 L292 492 C292 512 348 512 348 492 L348 392 Z" fill="{skin}" stroke="{ol}" stroke-width="5"/>
    <path d="M292 400 L348 400 L348 448 C330 466 310 466 292 448 Z" fill="{skinsh}" opacity="0.7"/>
    {outfit_layer}
    {arms_down}
    {ears}
    <ellipse cx="320" cy="300" rx="132" ry="138" fill="{skin}" stroke="{ol}" stroke-width="6"/>
    <path d="M398 188 C436 240 440 330 405 395 C420 310 418 242 398 188 Z" fill="{skinsh}" opacity="0.3"/>
    <ellipse cx="240" cy="372" rx="25" ry="13" fill="{pal['blush']}" opacity="{cfg_pose['blush']}"/>
    <ellipse cx="400" cy="372" rx="25" ry="13" fill="{pal['blush']}" opacity="{cfg_pose['blush']}"/>
    <path d="M327 340 C320 358 316 368 326 374" fill="none" stroke="{ol}" stroke-width="4" stroke-linecap="round" opacity="0.75"/>
    {mouth(cfg_pose['mouth'], pal)}
    {front_hair(style, pal)}
    {brows(cfg_pose['brow'], pal)}
    {eye(258, 322, cfg_pose['eyes'], pal, -1)}
    {eye(382, 322, cfg_pose['eyes'], pal, 1)}
    {raised}
  </g>
</svg>
'''


def svg_to_png(svg_text: str, png_path: Path) -> None:
    """Rasterize with cairosvg if available, else ImageMagick, else fail loudly."""
    try:
        import cairosvg
        cairosvg.svg2png(bytestring=svg_text.encode("utf-8"), write_to=str(png_path),
                         output_width=W, output_height=H)
        return
    except Exception as exc:
        print(f"[build_characters] cairosvg unavailable ({exc}); trying ImageMagick", file=sys.stderr)
    magick = shutil.which("magick") or shutil.which("convert")
    if magick:
        tmp = png_path.with_suffix(".svg")
        tmp.write_text(svg_text, encoding="utf-8")
        subprocess.run([magick, str(tmp), "-background", "none", "-resize", f"{W}x{H}", str(png_path)],
                       check=True, capture_output=True, text=True)
        tmp.unlink(missing_ok=True)
        return
    raise RuntimeError("No SVG rasterizer available (install cairosvg or librsvg2-bin)")


def build_contact_sheet(chars, png_map) -> Path:
    from PIL import Image, ImageDraw, ImageFont
    cols, rows = len(POSES), len(chars)
    tw, th = 220, 275
    sheet = Image.new("RGB", (cols * tw, rows * (th + 28)), (32, 30, 28))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    except Exception:
        font = ImageFont.load_default()
    for r, cid in enumerate(chars):
        for c, pose in enumerate(POSES):
            p = png_map.get((cid, pose))
            x, y = c * tw, r * (th + 28)
            if p and Path(p).exists():
                im = Image.open(p).convert("RGBA")
                im.thumbnail((tw, th))
                sheet.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2), im)
            draw.text((x + 8, y + th + 4), f"{cid} · {pose}", fill=(232, 226, 216), font=font)
    out = ROOT / "qa" / "characters" / "contact_sheet.png"
    sheet.save(out)
    return out


def main() -> int:
    chars = load_characters()
    png_map = {}
    for cid, cfg in chars.items():
        out_dir = ROOT / "assets" / "characters" / cid
        qa_dir = ROOT / "qa" / "characters"
        out_dir.mkdir(parents=True, exist_ok=True)
        qa_dir.mkdir(parents=True, exist_ok=True)
        for pose in POSES:
            svg = character_svg(cid, cfg, pose)
            (out_dir / f"{pose}.svg").write_text(svg, encoding="utf-8")
            png_path = out_dir / f"{pose}.png"
            svg_to_png(svg, png_path)
            shutil.copyfile(png_path, qa_dir / f"{cid}_{pose}.png")
            png_map[(cid, pose)] = png_path
            print(f"[build_characters] {cid}/{pose} -> {png_path.relative_to(ROOT)}")
    sheet = build_contact_sheet(list(chars.keys()), png_map)
    print(f"[build_characters] contact sheet -> {sheet.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
