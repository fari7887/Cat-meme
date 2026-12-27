# CHANGELOG

## Baseline audit — 2026-12-27 (before vertical MP4 upgrade)

### Located project

The Vellum skill lives at `cinematic_system/` (53 files, 389K before this upgrade).
No `SKILL.md` existed yet. The markers found were the Canvas player and the JS engine.

Entry points found:

| Entry point | Size | Role |
|---|---:|---|
| `code/player.html` | 89,627 bytes | Self-contained 960×540 Canvas preview player (preserved) |
| `code/build_player.py` | 8,236 bytes | Rebuilds `code/player.html` from engine + films |
| `code/engine/compile.js` | 2,161 bytes | Blueprint → compiled timeline |
| `code/engine/render2d.js` | 8,508 bytes | Deterministic Canvas renderer / player |
| `code/qa_harness.js` | 2,902 bytes | Node QA gates for the two JS films |
| `code/films/theLighthouseKeeper.js` | 17,850 bytes | Worked-example film blueprint (46.5 s) |
| `code/films/thePostcardAtDusk.js` | 8,346 bytes | Second-story portability film (17.5 s) |
| `docs/00_INDEX.md` | 3,472 bytes | Master document navigation |
| `README.md` | 2,970 bytes | Project overview |

Full pre-upgrade inventory (path, bytes):

```text
README.md	2970
code/build_player.py	8236
code/director_demo.js	1812
code/engine/body.js	2352
code/engine/camera.js	5298
code/engine/character.js	7801
code/engine/compile.js	2161
code/engine/constants.js	2755
code/engine/director.js	7472
code/engine/facs.js	3236
code/engine/filament.js	1087
code/engine/lighting.js	2027
code/engine/qa.js	13107
code/engine/render2d.js	8508
code/films/qaReport_lighthouseKeeper.json	2358
code/films/qaReport_postcardAtDusk.json	2346
code/films/theLighthouseKeeper.js	17850
code/films/thePostcardAtDusk.js	8346
code/player.html	89627
code/qa_harness.js	2902
code/render_smoke_test.js	1854
docs/00_INDEX.md	3472
docs/A_research_findings.md	16619
docs/B_visual_identity.md	11056
docs/C_cinematography_handbook.md	10805
docs/D_expressions_acting_handbook.md	9368
docs/E_timing_handbook.md	6489
docs/F_story_to_scene.md	7554
docs/G_tech_architecture.md	6496
docs/H_claude_master_instructions.md	5609
docs/I_continuity_templates.md	4108
docs/J_qa_framework.md	6279
docs/K_worked_example.md	8971
docs/L_roadmap.md	3955
docs/M_testing_methodology.md	5017
docs/N_production_prompt.md	6093
research/01_facs_facial.md	2791
research/02_animation_principles.md	2370
research/03_lighting_and_color.md	3480
research/04_threejs_rigging.md	2870
research/05_body_language.md	4146
research/06_editing_continuity.md	2696
research/07_claude_capabilities.md	3450
research/08_shaders_skin.md	3084
research/09_sound_design.md	2656
templates/PRODUCTION_PROMPT.md	1644
templates/asset_registry.csv	501
templates/blueprint_skeleton.json	2429
templates/character_bible.md	1265
templates/qa_checklist.md	1251
templates/scene_bible.md	1053
templates/shot_list_template.csv	460
```

The authoritative fresh listing is reproducible with
`find . -type f -printf '%P\t%s\n' | sort`.

### Scene / timeline format (pre-upgrade)

- Films are JavaScript blueprint objects attached to `V.FILMS.<key>` (UMD pattern,
  loadable in browser and Node).
- A blueprint contains: `title`, `logline`, `vellum {kickerHue, accentPalette, worldAsh}`,
  `characters {}`, `emotionCurve []`, `scenes []` (each scene has `id`, `location`,
  `axisSide`, `intention`, `shots []`), `shots {}` (object map; each shot also carries
  its own `id`), `blocking {}`, `faceTracks {}`, `bodyTracks {}`, `assets []`,
  `reactions []`, `transitions []`.
- `V.compile()` (in `code/engine/compile.js`) clones the blueprint, fills camera
  distance/lens via `camera.js`, and builds `film.timeline`:
  `[{shotId, sceneId, start, end, size}]` plus `film.duration`.
- There was **no version field** in the old format. The MP4 upgrade adds a new
  versioned JSON format (`vellum.vertical-video/v1`) alongside it; old JS blueprints
  are unchanged and still load (see regression proof below).

### Gates (pre-upgrade)

From `code/engine/qa.js` + `docs/J_qa_framework.md`:

- `GATE_COMPILE` — static blueprint checks (schema, proportions, axis, 30° rule,
  lens/S-R, eyeline, AU/body validity, reaction delays, assets anchored/present,
  light continuity, transitions, audio spec, filament discipline).
- `GATE_RENDER` — numeric sampling checks (finite values, deterministic sampling,
  iris ratio constant).
- `GATE_VISUAL` — human/director inspection only; never auto-passed. This upgrade
  adds `GATE_VISUAL_AUTO` (agent-inspected frames) while keeping the human gate
  explicitly labelled pending.

### What worked on day one (actually run)

- `node code/qa_harness.js` — **PASS** on both films (Lighthouse 46.5 s / 10 shots,
  Postcard 17.5 s / 4 shots; GATE_COMPILE + GATE_RENDER green, GATE_VISUAL pending).
- `node code/render_smoke_test.js` — **PASS** (renderer executes headlessly with a
  mock 2D context; correct shot sequence for both films).
- Old-scene load test — both `V.FILMS` blueprints load and compile in Node
  (Lighthouse 46.5 s / 10 shots; Postcard 17.5 s / 4 shots).
- `code/player.html` — self-contained 960×540 preview; no external requests.

### What did not exist (the gaps this upgrade closes)

- No MP4 export, no FFmpeg pipeline, no 9:16 vertical default.
- No voiceover, lip-sync, timed subtitles, music mixing, or loudness master.
- Canvas stick/shape faces only; no anime character pose set.
- No automated visual QA (`GATE_VISUAL_AUTO`).

### Environment audit (run, not assumed)

Baseline machine (Step 0, before installs):

| Tool | Baseline result |
|---|---|
| `python3` | 3.13.18 at `/usr/local/bin/python3` |
| `node` | v20.20.2 at `/usr/bin/node` |
| `ffmpeg` / `ffprobe` | **not found** |
| `piper`, `espeak-ng`, `espeak`, `flite` | **not found** |
| Python `numpy`, `PIL`, `soundfile`, `librosa` | present |
| Python `cairosvg`, `edge_tts`, `pyttsx3`, `gtts` | missing |
| Montserrat ExtraBold | **not installed** (`fc-match` fell back to DejaVu Sans) |
| `ffmpeg` filters `ass/subtitles` | **could not check — no ffmpeg** |
| `rsvg-convert`, `inkscape` | not found; ImageMagick 7.1.1 present |

Install attempts (one standard install per missing tool, logged honestly):

1. `apt` route: `apt-get` exists but there is **no passwordless sudo**
   (`sudo: a password is required`) and apt candidate lists were empty, so a
   system install was not possible in this sandbox.
2. Fallback user-space install (succeeded):
   `python3 -m pip install --user imageio-ffmpeg static-ffmpeg piper-tts cairosvg edge-tts`
   (exit 0). `static_ffmpeg` then fetched real `ffmpeg`/`ffprobe` binaries
   (v8.0.1). The `imageio-ffmpeg` build (v9.0.2) was run and verified to contain
   filters `ass`, `subtitles`, `drawtext`, `sidechaincompress`, `loudnorm`,
   `ebur128` and encoders `libx264` + `aac`.
3. Piper voices `en_US-amy-medium` and `en_US-lessac-medium` were downloaded to
   `~/.cache/vellum-piper` and **actually synthesized test WAVs**
   (Amy: 84,992 frames @ 22,050 Hz = 3.855 s; Lessac: 45,824 frames = 2.078 s).
4. Montserrat ExtraBold: the guessed GitHub static path 404'd; the font was then
   fetched via the Google Fonts CSS API (weight 800, TrueType) into
   `assets/fonts/Montserrat-ExtraBold.ttf`; `fc-scan` reports
   “Montserrat ExtraBold” and `fc-match` resolves it correctly.
5. `cairosvg` real conversion test: a 20×20 SVG rendered to a 102-byte PNG without
   error (system libcairo was present).

Conclusion: rendering is possible **in this agent environment** (bash + FFmpeg +
Python). Regular Claude chat without bash/FFmpeg still cannot render — see
`references/limits.md`.

---

## Vertical MP4 upgrade — 2026-12-27

Added (see `REPORT.md` for measured results):

- `examples/demo.json` — versioned `vellum.vertical-video/v1` scene format
  (4 scenes, 2 characters, voice-driven timing). Old JS blueprints unchanged.
- `scripts/render.py` + `tts.py` + `lipsync.py` + `subtitles.py` + `mix.py` +
  `qa_frames.py` + `check_mp4.sh` + `build_characters.py` — full pipeline:
  TTS → lip-sync → ASS/SRT → music/SFX stems → sidechain duck → −14 LUFS master →
  deterministic 1080×1920 @30 fps frames → burned subtitles → H.264/AAC MP4.
- `scripts/build_characters.py` — Tier A layered-vector anime pose sets
  (idle, talk-open, talk-closed, blink, gesture, reaction) as SVG + PNG.
- `player/player.html` — new 1080×1920 vertical Canvas preview (old
  `code/player.html` preserved untouched as the legacy preview).
- `assets/fonts/Montserrat-ExtraBold.ttf` (+ OFL), procedural music/SFX in
  `assets/music` + `assets/sfx`, licences in `assets/LICENSES.txt`.
- `qa/frames/`, `qa/characters/`, `qa/frame_review.md` — automated visual QA.
- `SKILL.md` + `references/` — skill entry point and operating references.

Migration note: old scene files did **not** change format and still load/compile
(proven in `REPORT.md` T13). To render an old JS film as MP4, export its shots to
the v1 JSON with dialogue lines added (the old blueprints contain no spoken text).
