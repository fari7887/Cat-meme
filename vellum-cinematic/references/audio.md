# Audio reference — voice, timing, lip-sync, mix, master

## TTS (`scripts/tts.py`)

One WAV per dialogue line → `out/voice/<line_id>.wav` (+ `.meta.json` cache).

Backend order: **Piper** (local neural, best quality/offline) → espeak-ng →
edge-tts. Piper models searched in `$VELLUM_PIPER_DIR`, `assets/voices/`,
`~/.cache/vellum-piper/`; missing models auto-download from
`rhasspy/piper-voices` (Hugging Face). Demo voices:
Mina = `en_US-amy-medium` (female), Theo = `en_US-lessac-medium` (male),
both 22,050 Hz mono, medium quality. Licences: `assets/LICENSES.txt`.

Every WAV is silence-trimmed (threshold max(0.8% FS, 3% of peak), 5 ms
pre-roll kept, 50 ms tail kept) so `timing.json` onsets land on the first
audible sample. Cache key = sha256(text + voice config); `--force-tts`
re-synthesizes.

## Voice-driven timeline (`render.py: compute_timing`)

- Scene head = **0.35 s**, tail = **0.5 s**, inter-line gap = 0.12 s.
- Lines are sequential inside a scene; scene duration =
  head + Σ(clips + gaps) + tail. (Single-line scenes: clip + 0.85 s.
  The spec’s “longest clip” wording applies to parallel/alternate takes;
  the demo uses sequential single lines, which reduce to the same formula.)
- `onset_frame = round(line_start × fps)` — verified ≤0.64 frames on the
  voice stem and 0.00 frames MP4↔master lag by FFT cross-correlation (T5).

## Lip-sync (`scripts/lipsync.py`) — amplitude approximation

Per video frame: RMS of the line WAV in that frame’s window → dBFS →
normalized between the line’s 10th-percentile floor and 95th-percentile
ceiling → 3-tap smoothing → 4 states (closed/small/open/wide) with
hysteresis. Renderer: speaker shows `talk-open` when mouth ≥ 0.45 else
`talk-closed`. Demo measured **6.44 state-changes/s** mean over speech
(s1 9.82, s2 5.23, s3 5.23, s4 5.90) — logged in `out/lip_sync.json`.

Honest scope: no phoneme visemes (Piper CLI exposes no phoneme timing);
mouth motion follows syllabic energy only. See `limits.md`.

## Stems and levels (`scripts/mix.py`)

All targets are RMS measurements over the relevant windows (not guesses):

| Stem | Target | Measured (demo) |
|---|---|---|
| voice (timeline) | — reference | −15.91 dBFS RMS over speech |
| music (loop, pre-duck) | **20 dB below voice** RMS over speech | −35.91 dBFS → **20.0 dB below** |
| SFX (placed cues, active samples) | **12 dB below voice** RMS over cue windows | **12.0 dB below** |
| final master | **−14 LUFS integrated, TP ≤ −1 dBTP** | −13.84 LUFS, −1.40 dBTP (MP4-measured) |

Music: original procedural 8 s loop (Am7–Fmaj7–Cmaj7–G6 pad + arpeggio,
`assets/music/loop.wav`, CC0) tiled with 50 ms crossfades, gain-matched to
target, then **sidechain-ducked** under the voice in FFmpeg
(`sidechaincompress threshold=0.02 ratio=8 attack=20 release=300 makeup=1`).
Note: `makeup` range is 1–64; 0 is an error.
SFX: procedural chime/whoosh/paper (`assets/sfx/`, CC0), placed per
`timing.json` cues, gain-matched over active samples (peak-capped at −0.45 dB).
Master: two-pass `loudnorm` (measure → linear apply). The demo config sets the
loudnorm ceiling to **−1.5 dBTP** (0.5 dB safety under the −1.0 spec) because
AAC encoding raised the first measured true peak to −0.92 dBTP at a −1.0
ceiling; the delivered MP4 measures −1.40 dBTP, satisfying “≤ −1 dBTP”.
Stem stats: `out/stems/mix_stats.json`.
