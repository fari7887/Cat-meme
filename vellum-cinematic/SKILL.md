---
name: vellum-cinematic
description: Turn a story or scene JSON into a directed vertical 9:16 MP4 film written entirely as code using the Vellum system — story analysis, character/scene bibles, shot list, FACS facial performance, earned camera movement, voiceover-driven timing, amplitude lip-sync, burned Montserrat subtitles, ducked procedural music/SFX, -14 LUFS master, and automated QA gates (GATE_COMPILE, GATE_RENDER, GATE_VISUAL_AUTO, human GATE_VISUAL). Use when the user asks for a story film, animated short, code-to-video film, vertical reel film, or cinematic scene direction/rendering from a story with code. Stylized Tier A characters, never photoreal, never an AI-video-generator prompt. Rendering needs an agent environment with bash and ffmpeg; regular Claude chat directs and writes code but cannot render.
---

# Vellum Cinematic Skill — code-to-video vertical MP4 pipeline

Turn a scene JSON into a **vertical 9:16 MP4 (1080×1920, 30 fps)** with
AI voiceover, amplitude lip-sync, burned-in Montserrat subtitles, ducked
procedural music/SFX, a −14 LUFS master, and automated visual QA — entirely
from code, in an agent environment with bash + FFmpeg. (Regular Claude chat
without bash/FFmpeg cannot render; see `references/limits.md`.)

Legacy 16:9 Canvas system (handbooks in `docs/`, player in `code/player.html`)
is preserved unchanged; this skill adds the vertical MP4 path beside it.

## Quickstart

```bash
# 0. one-time environment (see references/pipeline.md for fallbacks + audit)
python3 -m pip install --user imageio-ffmpeg static-ffmpeg piper-tts cairosvg

# 1. render the demo (TTS -> timing -> lip-sync -> subtitles -> mix -> MP4)
python3 scripts/render.py
#    -> out/demo.mp4  out/demo.ass  out/demo.srt  out/timing.json
#       out/voice/*.wav  out/stems/{voice,music,sfx,final_mix}.wav

# 2. verify the MP4 (codec/size/fps/duration/loudness)
bash scripts/check_mp4.sh out/demo.mp4 out/timing.json

# 3. automated visual QA (extract frames, metrics, then review by eye)
python3 scripts/qa_frames.py        # -> qa/frames/*.png, qa/frame_metrics.json
#    then view qa/frames/* and record verdicts in qa/frame_review.md

# 4. preview in a browser (silent, 1080x1920 Canvas)
python3 scripts/build_player.py     # -> player/player.html
```

## How a render works (6 stages, all in `scripts/render.py`)

1. **TTS** (`tts.py`) — one trimmed WAV per dialogue line (Piper neural
   voices; espeak-ng / edge-tts fallbacks).
2. **Timing** — voice drives the timeline: scene = clip(s) + 0.35 s head +
   0.5 s tail. Emitted as `out/timing.json` (onsets are frame-exact).
3. **Lip-sync** (`lipsync.py`) — per-frame mouth openness from voice RMS
   (4 states with hysteresis) → `talk-open`/`talk-closed` pose selection.
4. **Subtitles** (`subtitles.py`) — ASS (PlayRes 1080×1920, Montserrat
   ExtraBold, 7px outline, bottom margin 380, ≤2 lines) + SRT sidecar.
5. **Mix** (`mix.py`) — procedural music loop (−20 dB re voice, sidechain
   ducked), procedural SFX (−12 dB), two-pass loudnorm to −14 LUFS / ≤ −1 dBTP.
6. **Frames + encode** — deterministic Pillow frames piped to FFmpeg:
   `libx264 yuv420p crf18 preset medium`, subtitles burned via `ass` filter,
   AAC 48 kHz, faststart. (16:9 is `--landscape` only.)

## Scene format (`examples/demo.json`, `vellum.vertical-video/v1`)

```jsonc
{ "format": "vellum.vertical-video/v1", "version": 1,
  "video": { "width":1080, "height":1920, "fps":30, ... },
  "audio": { "sample_rate":48000, "target_lufs":-14, "music_db_below_voice":-20, "sfx_db_below_voice":-12 },
  "characters": { "mina": { "voice": {"engine":"piper","model":"en_US-amy-medium"},
                            "palette": {...}, "hair_style": "long" } },
  "scenes": [ { "id":"scene1", "background":"platform_dawn", "camera":"wide",
                "staging":[{ "character":"mina","role":"speaker","x":0.5,"base_y":0.715,"height_frac":0.52,"flip":1 }],
                "lines":[{ "id":"s1_mina","character":"mina","text":"..." }],
                "sfx":[{ "type":"chime","offset_sec":0.08 }],
                "listener_reaction": null } ] }
```

Old JS blueprints (`code/films/*.js`, no version field) still load and compile
in Node — migration note in `CHANGELOG.md`. To render one as MP4, export its
shots to v1 JSON and add dialogue lines (old blueprints contain no spoken text).

## Characters — Tier A (default and active)

Code-only stylized anime, layered vector (SVG → PNG via cairosvg):
head/hair/eyes with highlights/cel shading/outlines/silhouette, 6 poses per
character — `idle, talk-open, talk-closed, blink, gesture, reaction`.
Rebuild/review: `python3 scripts/build_characters.py` → `qa/characters/`
(contact sheet must be viewed and recorded in `qa/frame_review.md`).
Tier B (image-generated sprites) is **not** used by default; no photoreal
claim is made for either tier. See `references/characters.md`.

## Gates

| Gate | How | Pass condition |
|---|---|---|
| GATE_COMPILE (legacy) | `node code/qa_harness.js` | static blueprint checks green |
| GATE_RENDER (legacy) | same harness | numeric sampling green |
| MP4 spec | `bash scripts/check_mp4.sh` | 1080×1920 H.264 yuv420p, AAC 48 kHz, duration ≤0.1 s vs timing, −14±1 LUFS, TP ≤−1 |
| GATE_VISUAL_AUTO | `python3 scripts/qa_frames.py` + agent views frames | no black/size failures; per-scene verdicts in `qa/frame_review.md` |
| GATE_VISUAL (human) | human checklist in `qa/frame_review.md` | ticked by a person — **never auto-passed** |

## File map

```text
SKILL.md                  this file (<500 lines)
CHANGELOG.md              baseline audit + upgrade log / migration notes
REPORT.md                 measured acceptance results (T1–T14)
references/               pipeline·characters·audio·subtitles·qa·limits
scripts/                  render.py tts.py lipsync.py subtitles.py mix.py
                          qa_frames.py build_characters.py build_player.py
                          check_mp4.sh
player/player.html        vertical 1080×1920 Canvas preview (silent)
assets/characters/        <char>/<pose>.svg|.png pose sets (Tier A)
assets/fonts/             Montserrat-ExtraBold.ttf (+ OFL)
assets/music/ assets/sfx/ procedural loop + cues (generated; CC0, see LICENSES)
assets/LICENSES.txt       font/music/SFX/voice-model licences
examples/demo.json        4 scenes, 2 characters (the acceptance demo)
out/                      demo.mp4 demo.ass demo.srt timing.json lip_sync.json
                          voice/*.wav  stems/{voice,music,sfx,pre_mix,final_mix}.wav
qa/frames/                extracted review frames   qa/frame_metrics.json
qa/characters/            pose PNGs + contact_sheet.png   qa/frame_review.md
docs/ research/ code/     legacy Vellum system (handbooks, JS engine, old films)
```

## Hard limits (read before promising anything)

Code-drawn Tier A characters are **not** studio anime or photoreal; lip-sync
is amplitude-based, not phoneme visemes; subtitle burn-in re-encodes once;
music/SFX are procedural; rendering needs FFmpeg with libass; **regular
Claude chat cannot render** (needs the agent environment); human
GATE_VISUAL review is still required. Details: `references/limits.md`.
