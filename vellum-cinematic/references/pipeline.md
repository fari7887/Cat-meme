# Pipeline reference — end-to-end render

## Environment requirements (verify, never assume)

| Need | Check | Fallback used in the audit sandbox |
|---|---|---|
| bash + filesystem write access | you are in an agent environment | — |
| ffmpeg + ffprobe (libx264, libass, loudnorm, sidechaincompress) | `ffmpeg -version`, `ffmpeg -filters \| grep -E 'ass\|loudnorm\|sidechain'` | `pip install --user imageio-ffmpeg static-ffmpeg` (user-space; `static_ffmpeg` fetches real binaries) |
| Python ≥3.9 | `python3 --version` | — |
| numpy, Pillow, soundfile, librosa | import test | preinstalled in audit sandbox |
| TTS | `piper --version` or module import | `pip install --user piper-tts` + voice download (see audio.md) |
| Montserrat ExtraBold | `fc-match 'Montserrat ExtraBold'` / presence in `assets/fonts/` | downloaded via Google Fonts CSS API into `assets/fonts/` |
| SVG rasterizer (characters) | cairosvg import + test conversion | `pip install --user cairosvg` (needs libcairo); ImageMagick fallback in code |

If `apt` is available with sudo, the system equivalents are:
`apt install ffmpeg espeak-ng fonts-montserrat librsvg2-bin` + `pip install piper-tts cairosvg`.

## Render order (`scripts/render.py`)

1. **Ensure characters** — if `assets/characters/<char>/<pose>.png` missing,
   run `scripts/build_characters.py`.
2. **TTS** — one trimmed WAV per line in `out/voice/<line_id>.wav`
   (+ `.meta.json` cache keyed by text+voice hash; `--force-tts` bypasses).
3. **Timing** — `out/timing.json`: per scene `[start,end]`, per line
   `start_sec/end_sec/onset_frame`, SFX cue absolute times, total duration.
   Rule: sequential clips per scene; scene duration = head 0.35 + Σclips
   (+0.12 gaps) + tail 0.5. Single-line scenes reduce to clip + 0.85.
   (For parallel/alternate takes use the longest clip — not needed by demo.)
4. **Lip-sync** — `out/lip_sync.json` (see audio.md).
5. **Subtitles** — `out/<name>.ass` + `out/<name>.srt` (see subtitles.md).
6. **Mix** — stems in `out/stems/`, master `final_mix.wav` (see audio.md).
7. **Frames + encode** — deterministic Pillow frames (fixed 30 fps, seeded
   backgrounds/dust, no wall-clock or unseeded randomness) piped as rawvideo
   to FFmpeg; `ass` burn-in filter; `libx264 yuv420p crf18 preset medium`,
   AAC 160k @48kHz, `+faststart`. Frame count = `round(total_duration × fps)`.

Outputs (defaults): `out/demo.mp4`, `out/demo.ass`, `out/demo.srt`,
`out/timing.json`, `out/lip_sync.json`, `out/voice/*.wav`,
`out/stems/{voice,music,sfx,pre_mix,final_mix}.wav`, `out/stems/mix_stats.json`.

## Flags

- `--demo PATH` — scene JSON (default `examples/demo.json`)
- `--name SLUG` — output basename (default: demo `slug`)
- `--out-dir PATH` — output directory (default `out/`)
- `--force-tts` — re-synthesize even when cache matches
- `--landscape` — 1920×1080 instead of the 1080×1920 vertical default
  (PlayRes/subtitle geometry follows the configured size)

## Rebuild pieces independently

```bash
python3 scripts/tts.py --force
python3 scripts/lipsync.py
python3 scripts/subtitles.py            # needs out/timing.json
python3 scripts/mix.py                  # needs out/timing.json + voice WAVs
python3 scripts/build_characters.py     # SVG+PNG poses + contact sheet
python3 scripts/build_player.py         # player/player.html
python3 scripts/qa_frames.py            # GATE_VISUAL_AUTO extraction+metrics
bash    scripts/check_mp4.sh            # MP4 spec + loudness verification
```

## Determinism

Same demo + same voice models ⇒ same WAVs (Piper CPU inference is
deterministic for a fixed model), same timing, same frames (all randomness
seeded), same encode settings. The only nondeterministic element is AAC/MP4
muxing metadata timestamps, which do not affect content frames.

## Troubleshooting

- `sidechaincompress makeup out of range` — makeup must be 1–64 (we use 1);
  do not set 0.
- Subtitles fall back to a default font — Montserrat missing from
  `assets/fonts/` (the `ass` filter gets `fontsdir` pointing there) or from
  fontconfig. Re-download via the Google Fonts CSS API (weight 800).
- `cairosvg` fails with OSError on libcairo — install `librsvg2-bin` or
  libcairo2 system package; build_characters.py then uses ImageMagick.
- Piper model missing — `tts.py` downloads to `$VELLUM_PIPER_DIR` or
  `~/.cache/vellum-piper/` automatically when `piper_tts` is installed.
