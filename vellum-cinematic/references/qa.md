# QA reference — gates, checks, and review discipline

## Gate stack

| Gate | Tool | What it proves | Auto? |
|---|---|---|---|
| GATE_COMPILE | `node code/qa_harness.js` (legacy JS films) | blueprint schema/continuity static checks | yes |
| GATE_RENDER | same harness | deterministic numeric sampling | yes |
| MP4 spec (T3/T4/T7) | `bash scripts/check_mp4.sh` | 1080×1920, H.264 yuv420p, AAC 48 kHz, duration ≤0.1 s vs timing.json, −14±1 LUFS & TP≤−1 on the **decoded MP4** | yes |
| GATE_VISUAL_AUTO | `python3 scripts/qa_frames.py` + agent views frames | size/black-frame/subtitle-presence metrics, then per-scene visual verdicts in `qa/frame_review.md` | agent-reviewed |
| GATE_VISUAL (human) | checklist in `qa/frame_review.md` | listenability, acting, timing feel | **human only — never auto-passed** |

Legacy regression (T1) also covers the old Canvas player syntax + harness;
failure-injection (`node code/failure_injection_test.js`) proves the legacy
QA still catches its 5 defect classes. Backward compat (T13): old JS films
must still load/compile in Node (their format is unchanged; the MP4 format is
additive, `vellum.vertical-video/v1`).

## qa_frames.py metrics (per extracted frame)

Scene start/middle/end + one frame after each line onset. Per frame:
dimensions vs probe, mean/std luminance, black-frame flag
(mean<3 & std<2), top-250 / bottom-380 zone means, subtitle-band
white-text fraction (active frames must exceed 0.004). Summary in
`qa/frame_metrics.json`. Metrics alone never pass a scene — the agent views
the PNGs and writes verdicts (contrast, occlusion, safe areas, legibility).

## Audio/visual sync checks beyond check_mp4.sh

- **T5 onset**: threshold-detect onsets on `out/stems/voice.wav` per line
  (must be ≤1 frame vs timing.json) **and** FFT cross-correlation lag between
  decoded MP4 audio and `final_mix.wav` (must be ≤1 frame). Caution: naive
  energy detection on the finished mix false-triggers on intentional SFX
  placed just before a line (the s1 chime) — use the stem + lag method.
- **T8 stems**: RMS ratios from `out/stems/mix_stats.json`
  (music −20 dB re voice pre-duck; SFX −12 dB re voice over active cues).
  The premix (`out/stems/pre_mix.wav`) contains the additional sidechain
  ducking applied on top of the music stem level.
- **T11 lip-sync**: `out/lip_sync.json` summary mean changes/s (>4 required).

## Defect → fix discipline

Fix data/generators, never pixels: staging overlap → demo JSON staging;
subtitle split orphan → `subtitles.py` splitter; true-peak overshoot →
master ceiling in demo config; character look → generator parameters.
After any fix: re-render fully, re-run check_mp4 + qa_frames, re-view the
affected frames, and update `qa/frame_review.md` + `REPORT.md`.
(One encoding failure occurred during development — `sidechaincompress
makeup=0` out of range — fixed to `makeup=1`; see CHANGELOG/REPORT.)
