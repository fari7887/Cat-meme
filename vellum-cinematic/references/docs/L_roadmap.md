# L. IMPLEMENTATION ROADMAP

Phased build-out from the working 2D prototype to production 3D. Each phase has an
exit gate; do not start a phase on a red gate (doc J.6).

---

## PHASE 0 — PROTOTYPE SYSTEM ✅ DELIVERED (this document set)

- Research corpus (01–09), handbooks A–J, Vellum identity (B)
- Engine: constants/FACS/body/camera/lighting/character/filament/director/render2d/qa/compile (`../code/engine/`)
- Two compiled films passing GATE_COMPILE + GATE_RENDER; playable single-file player
- Node harnesses: QA, failure-injection, render smoke, director demo

**Exit gate:** `node code/qa_harness.js` green on both films ✅ · failure-injection catches 5/5 classes ✅

## PHASE 1 — 2D HARDENING (next; weeks, not months)

| Task | Detail | Acceptance |
|---|---|---|
| Contact-sheet exporter | `node code/export_frames.js` — render every shot boundary to PNG (via `canvas` npm or headless browser screenshot) | One PNG/shot; GATE_VISUAL becomes inspectable by humans |
| Golden frames | Store approved frame hashes per shot; CI diff | Any pixel-level regression flags in QA |
| Richer environments | Parallax cliff/sea/lamp layers from `env` spec; rain/wind particles (seeded) | `qaRenderNumeric` still green; determinism kept |
| Wordless dialogue cues | `audio.scoreCues` → Web Audio pluck/string synth in player | Cues fire within ±1 frame of blueprint time |
| 2 more films in new genres | e.g. a farewell (train platform), a confrontation (powerShift lens change — exercises the exception path) | Both green; at least one *expected* WARN exercised & logged |

## PHASE 2 — 3D MIGRATION (Three.js, per doc G guards)

- Skeletal rigs from the same `proportions` spec (7.5 heads etc.); Box3 `precise=true` checks (research/04)
- **AU → morph-target map**: each AU in `facs.js` becomes a named morph weight; `EXPRESSIONS` library reused verbatim — performance data carries over unchanged
- Stylized SSS shader (warm amber, thin-edge approximation; research/08) behind a renderer interface — WebGL2 default
- AnimationMixer crossfades (0.3 s) replace `lerpAU` stepping; quaternion joints only

**Exit gate:** lighthouse film re-staged in 3D passes the *same* `qa.js` static checks
(data-identical) + new render checks (kicker rim pixels, iris ratio in 3D projection).

## PHASE 3 — SCALE & SIMULATION (only if a story needs it)

- WebGPU/TSL path for crowds/environments (200k objects vs 15k — research/08); strict
  guard: no per-frame CPU loops over instances
- Verlet cloth/hair for garments; seeded physics with NaN-explosion QA (`physicsStable`, J#12)
- Mocap import retargeted onto Vellum proportions (joint-angle limits from `anatomyValid`)

**Exit gate:** physics QA + fixed-timestep frame-timing check green at 60 fps target.

## PHASE 4 — SOUND COMPLETION

- Procedural foley synth library (paper, steps, door, breath) keyed to `audio.diegetic` events
- Optional TTS dialogue with mouth AU25/26 driven by phoneme timing (dialogue −12 dBFS layer, research/09)
- Mix automation from the 5-layer spec; silence beats rendered as true digital quiet except room tone

## PHASE 5 — PRODUCTIONIZATION

- Shot/version registry (extends `asset_registry.csv`); render farm presets (fixed timestep, seeded)
- Director-note workflow in-repo: `qaVisualNotes` resolved-or-explained before GATE_VISUAL
- New-film onboarding = copy `templates/blueprint_skeleton.json` + paste `N_production_prompt.md`

---

## RISKS & HONEST LIMITS (standing)

- **2D ≠ photoreal.** The prototype proves *direction and consistency*, not skin realism; claim accordingly (brief).
- **Claude cannot see its own renders** inside a chat artifact (research/07) → the harnesses + exported frames are the eyes; never skip them.
- **WebGPU is a scale tool, not a quality tool** — default WebGL2/GLSL until a scene proves it needs more.
- Performance regressions usually come from CPU-side per-frame work; profile before adding (doc G).
