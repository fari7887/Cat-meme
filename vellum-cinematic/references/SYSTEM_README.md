# CINEMATIC CODE-TO-VIDEO PRODUCTION SYSTEM — "VELLUM"

An original, evidence-based production system that turns a written story into a
directed, cinematic film **written entirely as code** by Claude: story → blueprint
→ compiled timeline → deterministic rendering → automated QA → human visual gate.
It is **not** an AI-video-prompt library, and it does not claim photorealism.

**Visual identity:** *The Vellum System / Substrate Realism* — 7.5-head matte
figures, Quiet Eye (iris 0.82), warm-amber edge subsurface over cool fill, ash
world + one accent, a single warm kicker rim, earned camera movement, cuts on
the breath, and a rare Drifting Filament motif. Twelve fixed rules (doc B) make
every film recognizably Vellum while stories vary freely.

## ▶ Watch it (no install)

Open **`code/player.html`** — one self-contained file (works offline). Two films:
*The Lighthouse Keeper's Letter* (46.5 s, grief) and *The Postcard at Dusk*
(17.5 s, wonder). Play/pause, scrub, switch films, optional procedural waves.

## ▶ Verify it (Node, no dependencies)

```bash
node code/qa_harness.js                # 23 checks × 2 films → GATE_COMPILE + GATE_RENDER
node code/failure_injection_test.js    # proves QA catches 5 injected defect classes
node code/render_smoke_test.js         # executes the real renderer headlessly
node code/director_demo.js             # shows reasoned shot/sound/reaction decisions
python3 code/build_player.py           # rebuild the single-file player after any change
```

## ▶ Make a new film

1. Paste the prompt in `docs/N_production_prompt.md` (condensed: `templates/PRODUCTION_PROMPT.md`)
2. Start from `templates/blueprint_skeleton.json`; fill `templates/character_bible.md`,
   `scene_bible.md`, `asset_registry.csv` as you go.
3. Run the QA loop (doc J/M): fix **data**, never pixels, until both gates pass;
   finish with human GATE_VISUAL inspection (`templates/qa_checklist.md`).

## Layout

| Path | What |
|---|---|
| `docs/00_INDEX.md` | Master navigation — start here |
| `docs/A…N` | A research · B visual identity · C camera · D acting/FACS · E timing · F story→scene · G architecture · H Claude instructions · I continuity · J QA · **K worked film** · L roadmap · M testing · N production prompt |
| `research/01…09` | Sourced raw research (links inside) |
| `code/engine/` | constants, facs, body, camera, lighting, character, filament, director, render2d, qa, compile |
| `code/films/` | `theLighthouseKeeper.js`, `thePostcardAtDusk.js` + generated `qaReport_*.json` |
| `code/player.html` | The playable films (generated artifact — rebuild, don't hand-edit) |
| `templates/` | Bibles, skeleton blueprint, registries, checklist, prompt |

**Status (2026-12-27):** Phase 0 prototype complete and verified — both films pass
GATE_COMPILE + GATE_RENDER with zero errors/warnings; GATE_VISUAL is by design a
human step. Roadmap for 3D/WebGPU/audio phases: `docs/L_roadmap.md`.
