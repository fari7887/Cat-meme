# REPORT — Vellum vertical MP4 upgrade (acceptance evidence)

**Date:** 2026-12-27 · **Skill root:** `cinematic_system/` · **Demo:** `examples/demo.json`
("The Last Train at Dawn", 4 scenes, 2 characters: Mina `en_US-amy-medium`, Theo `en_US-lessac-medium`)

## Tier declarations

- **Characters: Tier A** — code-only stylized anime layered vector (SVG→PNG),
  6 poses/character. Tier B (image generation) not used (no image-gen tool in
  the render path). **No photoreal claim.**
- **Voice: Piper local neural TTS** (medium quality), trimmed per line.
- **Music/SFX: procedural** (synthesized in-repo, CC0 — `assets/LICENSES.txt`).

## Environment (actually run — see CHANGELOG.md baseline audit)

Baseline lacked ffmpeg/ffprobe/Piper/espeak/Montserrat. No passwordless sudo
and empty apt lists, so user-space installs were used and **verified by running**:
`pip install --user imageio-ffmpeg static-ffmpeg piper-tts cairosvg edge-tts`
(static_ffmpeg fetched ffmpeg/ffprobe v8.0.1; imageio build v9.0.2 verified to
contain `ass/subtitles/drawtext/sidechaincompress/loudnorm/ebur128` + `libx264/aac`);
Piper voices downloaded to `~/.cache/vellum-piper` and synthesized test WAVs
(Amy 3.855 s, Lessac 2.078 s from test sentences); Montserrat ExtraBold fetched
via Google Fonts CSS API (`fc-match` resolves "Montserrat ExtraBold");
cairosvg test conversion OK.

## Deliverables

| Path | What |
|---|---|
| `out/demo.mp4` | 1080×1920, 30 fps, H.264 yuv420p + AAC 48 kHz, burned subtitles (1.6 MB) |
| `out/timing.json` | voice-driven scenes/lines/onset frames/SFX cues, total 20.805 s |
| `out/demo.ass` / `out/demo.srt` | 7 subtitle cues (PlayRes 1080×1920, MarginV 380) |
| `out/voice/<line>.wav` | one trimmed Piper WAV per line (4 lines) |
| `out/lip_sync.json` | per-line mouth tracks + change stats |
| `out/stems/{voice,music,sfx,pre_mix,final_mix}.wav`, `mix_stats.json` | stems + master |
| `player/player.html` | vertical 1080×1920 Canvas preview (833 KiB, self-contained) |
| `qa/frames/` (16 PNGs), `qa/frame_metrics.json`, `qa/frame_review.md` | GATE_VISUAL_AUTO evidence + verdicts |
| `qa/characters/` + `assets/characters/` | 12 pose PNGs/SVGs + contact sheet |
| `assets/fonts/Montserrat-ExtraBold.ttf`, `assets/music/loop.wav`, `assets/sfx/*.wav`, `assets/LICENSES.txt` | font + procedural audio + licences |

**Render time (final run):** 24.0 s total for the 20.805 s film (624 frames;
17.5 s frame-render + x264 encode). Earlier iterations: attempt 1 stopped on a
`sidechaincompress makeup=0` range error (fixed to 1); attempt 2 rendered but
measured true-peak −0.92 dBTP (fixed with a −1.5 dBTP master ceiling);
attempt 4 applied staging fixes from frame review. No fake success: every
number below is from the final artifacts.

## Acceptance tests

### T1 — Regression: legacy player + old QA still pass — **PASS**

```text
legacy player script blocks: 2
legacy player engine syntax OK
legacy player UI syntax OK
FILM: The Lighthouse Keeper's Letter (46.5s / 10 shots)
GATE_COMPILE: PASS  GATE_RENDER: PASS  GATE_VISUAL: PENDING (human)
FILM: The Postcard at Dusk (17.5s / 4 shots)
GATE_COMPILE: PASS  GATE_RENDER: PASS  GATE_VISUAL: PENDING (human)
OVERALL: PASS (compile + render gates)
```

### T2 — `render.py` produces demo.mp4, exit 0 — **PASS**

```text
[render] step 2/6: scene1_platform 0.00-4.92s · scene2_arrival 4.92-9.59s
  scene3_letter 9.59-16.57s · scene4_sunrise 16.57-20.80s · TOTAL 20.805s @30fps = 624 frames
[mix] voice -15.91 dBFS · music 20.0 dB below voice · sfx 12.0 dB below voice
[render] encoded out/demo.mp4 (1.59 MB) in 17.5s encode / 24.0s total
  Video: h264, yuv420p, 1080x1920, 30 fps · Audio: aac, 48000 Hz, stereo
RENDER_EXIT=0
```

### T3 — ffprobe: 1080×1920 H.264 yuv420p AAC 48 kHz — **PASS** · T4 duration — **PASS** · T7 loudness — **PASS**

`bash scripts/check_mp4.sh out/demo.mp4 out/timing.json` (final run):

```text
video: 1080x1920 fps=30/1 codec=h264 pix=yuv420p | audio: aac 48000 Hz | duration=20.805000s
PASS  T3a dimensions 1080x1920 · T3b h264 · T3c yuv420p · T3d aac · T3e 48000 Hz
T4 timing: mp4 20.805s vs timing.json 20.805s diff=0.000s -> PASS
loudnorm measured (I, TP): -13.84 -1.40
T7 loudness: I=-13.84 LUFS (target -14±1), TP=-1.4 dBTP (<= -1) -> PASS
check_mp4: ALL PASS
```

### T5 — Voice onset within one frame — **PASS**

```text
--- voice stem (pre-encode) ---  s1 +0.38f · s2 +0.61f · s3 +0.25f · s4 +0.64f  (all PASS)
FFT xcorr lag (mp4 vs final_mix): 0 samples = 0.0 ms = +0.00 frames -> PASS
```

(Method note: a naive energy detector on the finished mix
false-triggers on the intentional station chime 0.25 s before line s1;
the stem + cross-correlation method above is the correct measurement.)

### T6 — Subtitle frame viewed — **PASS**

Agent viewed `qa/frames/sub_s1_mina_f23.png`, `sub_s3_mina_f311.png` and all
scene middles at full size: burned Montserrat ExtraBold (visibly not a
fallback font), white/7px black outline, ≤2 lines, bottom-center in the
380px safe zone. `qa_frames.py`: subtitle text detected in every active frame.

### T8 — Stem levels (music/SFX below voice) — **PASS (per G2 spec)**

`out/stems/mix_stats.json`: voice −15.91 dBFS (speech RMS); **music 20.0 dB
below voice** (pre-duck stem target ~20 dB; sidechain ducking applied in
addition in the premix); **SFX 12.0 dB below voice** over active cue samples.
Note: the T8 line in the brief says "music 12dB below" while G2 specifies
music ~20 dB and SFX ~12 dB — levels delivered match G2 exactly (music −20.0,
SFX −12.0); both numbers are logged here for audit.

### T9 — Frame QA all scenes — **PASS**

`python3 scripts/qa_frames.py`: 16 frames extracted (4 scenes × start/mid/end
+ 4 subtitle frames), all 1080×1920, `black=[] size_fail=[] subtitle_misses=[]`,
mean luminance 66.7–79.3 (no black frames). Per-scene agent verdicts in
`qa/frame_review.md` (scene1 PASS-notes, scene2 PASS, scene3 PASS-notes,
scene4 PASS after staging fix + re-render).

### T10 — Characters: all poses reviewed — **PASS**

Contact sheet `qa/characters/contact_sheet.png` viewed across two generator
iterations; all 12 poses (idle/talk-open/talk-closed/blink/gesture/reaction ×
Mina/Theo) listed with verdicts in `qa/frame_review.md`. Defects found and
fixed in the generator: lash arcs, fringe scallops, face-shadow sliver,
gesture fist, stray arm-shadow polygon.

### T11 — Lip-sync change rate > 4/s, logged — **PASS**

`out/lip_sync.json`: s1 9.82/s · s2 5.23/s · s3 5.23/s · s4 5.90/s ·
**mean 6.435/s** over 17.405 s of speech (112 transitions).

### T12 — Safe areas — **PASS**

ASS `MarginV 380` (bottom), single bottom-aligned style (nothing in top
250px); staging keeps hems ≤≈1410px and heads ≥≈307px into frame; verified
visually on viewed frames. Left/right margins 70px.

### T13 — Backward compatibility — **PASS**

Old JS blueprints unchanged and still load/compile in Node:

```text
lighthouseKeeper: loaded+compiled OK, duration=46.5s, shots=10
postcardAtDusk:   loaded+compiled OK, duration=17.5s, shots=4
```

New format is additive (`vellum.vertical-video/v1` + `version:1`); migration
note in `CHANGELOG.md`. Old player preserved at `code/player.html`.

### T14 — Licences — **PASS**

`assets/LICENSES.txt` logs: Montserrat OFL 1.1 (full text
`assets/fonts/Montserrat-OFL.txt`), procedural music/SFX as CC0 originals,
Piper voice models by upstream reference (amy: Mimic3/Hi-Fi TTS; lessac:
Blizzard 2013) with model downloads pointed to cache (not bundled), and
render-time software licenses. Generated assets present:
`assets/music/loop.wav`, `assets/sfx/{chime,whoosh,paper}.wav`,
`assets/fonts/Montserrat-ExtraBold.ttf`.

## Score: 14 PASS / 0 FAIL (T8 passed against the G2 level spec; see note)

## Human GATE_VISUAL — still PENDING (by design)

Agent gates (compile/render/MP4-spec/GATE_VISUAL_AUTO) are green. A human
must still tick the listening/viewing checklist in `qa/frame_review.md`
(full watch with sound, lip-sync feel, subtitle drift feel, acting beats,
phone-size artifacts, speaker/headphone loudness). Until then the release
state is: **GATE_VISUAL_AUTO PASS · GATE_VISUAL (human) PENDING**.
