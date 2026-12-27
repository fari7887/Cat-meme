# GATE_VISUAL_AUTO — frame review (agent-inspected)

Automated extraction (`scripts/qa_frames.py`) pulled 16 frames from
`out/demo.mp4`: scene start/middle/end for all 4 scenes plus one frame just
after each spoken line begins. Metrics: `qa/frame_metrics.json`
(0 black frames, 0 size failures, subtitle text detected in every active
frame). The agent then **viewed** the frames below (full-size reads) and the
character pose contact sheet (`qa/characters/contact_sheet.png`).

## Per-scene verdicts (agent visual review, 2026-12-27)

| Scene | Frames viewed | Verdict | Notes |
|---|---|---|---|
| scene1_platform | start f2, middle f74, end f146 | **PASS with notes** | Mina centered, talk-open mouth mid-line matches subtitle. Blank hanging sign + canopy read as station. Subtitles legible in safe zone. Note: canopy top edge sits at y≈288 (just below the 250px top safe line — set dressing only, no critical content). |
| scene2_arrival | start f149, middle f218, end f286 | **PASS** | Theo speaking (talk-open), Mina listening idle. Lit windows are flat-design squares — stylized, noted. No overlap; subtitles clear of hems. |
| scene3_letter | start f289, middle f392, end f495 | **PASS with notes** | Close two-shot works; window-light trapezoid is very geometric (flat-style limitation). Listener/idle + speaker mouth states correct at sampled frames. |
| scene4_sunrise | start f498, middle f561, end f623 | **PASS (after fix)** | First render had Mina overlapping Theo with a shocked reaction face. Fixed in demo staging (separated x, raised hems above subtitle zone, removed reaction beat) and re-rendered; middle frame now shows a clean two-shot with subtitles fully below the figures. |

## Subtitle frames (T6)

Viewed: `sub_s1_mina_f23`, `sub_s3_mina_f311` (plus every scene middle).
Burned ASS subtitles render in Montserrat ExtraBold (the extra-bold rounded
glyphs are visibly neither DejaVu nor a system fallback), white with a 7px
black outline, bottom-centered, max 2 lines, fully inside the bottom safe
zone (380px margin) and below all character hems after the staging fix.

## Safe areas (T12)

- Top 250px: sky/canopy only; no text or faces in the zone (scene3 heads top
  edge ≈307px after fix). PASS.
- Bottom 380px: subtitle band only (plus dark ground gradient); character
  hems end at ≈1370–1410px, above the subtitle top edge. PASS.
- Left/right: no critical content within 70px edge margins (ASS MarginL/R=70).

## Character poses (T10, `qa/characters/`)

All 6 poses × 2 characters reviewed on the contact sheet (two generator
iterations; defects fixed: droopy lash arcs, fringe scallops, face-shadow
streak, gesture fist → open hand, conditional ears). Verdict per pose:

- idle PASS · talk-open PASS (rounded mouth, teeth band, tongue) ·
  talk-closed PASS (flat lip line) · blink PASS (closed-eye arcs) ·
  gesture PASS after fix (open hand with separated fingers) ·
  reaction PASS (wide eyes, raised brows, small “o” mouth).

Residual stylization limits (honest): Mina’s fringe humps and straight side
locks remain simple; hands/arms are mitten-simplified in down poses. This is
Tier A code-only stylized anime — not studio anime and not photoreal
(see `references/limits.md`).

## Contrast / black frames

`qa_frames.py` metrics: no black frames (lowest mean luminance ≈66.7,
scene2 dusk), all frames 1080×1920, luminance std 38–60 (healthy contrast),
subtitle white-text fraction 0.022–0.079 in active frames vs ≈0.001 in
inactive bands. PASS.

---

## GATE_VISUAL (human) — PENDING

The automated/agent gate above does **not** replace human review. A human
should still confirm, checklist-style:

- [ ] Watch the full MP4 with sound: voices intelligible, music/SFX balance feels right, no clicks at music loop joins
- [ ] Lip-sync reads acceptably at full speed (amplitude approximation — see limits)
- [ ] Subtitle timing vs speech feels right on all 7 cues (no early/late drift)
- [ ] Character acting (gesture/reaction/blink beats) reads as intended per scene
- [ ] No embarrassing flat-design artifacts at phone size (building windows, window-light trapezoid)
- [ ] Loudness sounds consistent (measured −13.84 LUFS / −1.40 dBTP; listen on phone speaker + headphones)

Until these are ticked, the release state is: **GATE_VISUAL_AUTO PASS ·
GATE_VISUAL (human) PENDING**.
