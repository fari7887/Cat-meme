# Characters — Tier A pose sets (code-only stylized anime)

## Tier declaration for this build: **Tier A (default)**

Tier B (image-generation sprites) was **not** used: this environment has no
image-generation tool wired into the render path, and the pipeline must stay
reproducible from code alone. No photorealism is claimed for Tier A.

## What Tier A is

Layered vector characters authored as parameterized SVGs
(`scripts/build_characters.py`), rasterized to transparent PNGs (640×800)
with cairosvg. Layers, back to front:

1. back hair / curl halo (silhouette)
2. neck (+ chin shadow)
3. torso outfit with cel-shadow shapes (scarf/turtleneck for Mina,
   open jacket + shirt for Theo)
4. down arms + hands (or raised gesture arm)
5. ears (curly style only; hidden under long hair otherwise)
6. face (skin ellipse) + cel shadow crescent + blush
7. nose, mouth variant
8. front hair (fringe/scallops or curl clusters) + side locks
9. brows (drawn over hair for readability)
10. eyes — sclera, iris, pupil, limbal emphasis, **two highlights**,
    upper-lash line, lower-lid line; closed-arc variant for blink;
    wide variant for reaction
11. outlines (5–7px dark strokes, round joins) on all major shapes

Palettes and hair styles come from the demo JSON `characters` block, so a new
character = new palette + `hair_style` (`long` | `curly`) — no code change.

## Pose set (6 per character, required minimum 4–6)

| Pose | Face/body state | Used when (render.py) |
|---|---|---|
| `idle` | eyes open, closed smile, arms down | default / listener |
| `talk-open` | mouth open (teeth band + tongue), raised brows | speaker & RMS mouth ≥ 0.45 |
| `talk-closed` | flat lip line, raised brows | speaker & RMS mouth < 0.45 |
| `blink` | closed-eye arcs | deterministic blink schedule (~every 3.1–4.0 s, 0.13 s) |
| `gesture` | open smile + raised arm, open hand with separated fingers | first 0.55 s of each spoken line |
| `reaction` | wide eyes, surprised brows, small “o” mouth, slight head tilt | listener_reaction windows from demo JSON |

Pose switching is instant at frame boundaries (by design — lip poses must
track RMS at 30 fps); a subtle vertical bob (speaking 2.2 Hz / breathing
0.35 Hz, 1.5–2.5 px) keeps stills alive between switches.

## Build + review workflow

```bash
python3 scripts/build_characters.py
# -> assets/characters/<char>/<pose>.svg|.png
# -> qa/characters/<char>_<pose>.png + qa/characters/contact_sheet.png
```

The agent must **view** `qa/characters/contact_sheet.png` (and any pose it
doubts at full size) and record per-pose verdicts in `qa/frame_review.md`
before shipping. Known defects caught this way during the build: droopy
floating lash arcs, fringe “horns”, a face-shadow sliver escaping the face
ellipse, a fist-like gesture hand, and a stray shadow polygon on the raised
arm — all fixed in the generator (data/code, never by patching PNGs).

## Staging rules that make poses read (learned in review)

- Keep character hems **above** the subtitle zone: `base_y × H ≤ H − 380 − ~40`
  (≈0.72 in 1920). Subtitles must never sit on clothing.
- Two-shots: sprite transparent margins are wide — effective body width is
  ~55% of sprite width. Separate centers by ≥0.34 of frame width and check
  the middle frame for face occlusion.
- `flip: -1` mirrors the sprite (gesture arm switches side). Speaker should
  be drawn last (on top) if overlap is unavoidable.

## Honest limits

Flat-shaded code vector art: mitten-simplified down-pose hands, simple
fringe shapes, no hair physics/cloth, no facial rig beyond the 6 poses.
It reads as clean flat anime at phone size; it is not studio anime,
not mocap, and not photoreal. See `limits.md`.
