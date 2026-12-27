# Subtitles reference — ASS burn-in + SRT sidecar

## Style (all values verified in `out/demo.ass` header)

```ini
PlayResX: 1080   PlayResY: 1920
Style: Default, Montserrat ExtraBold, 46,
  PrimaryColour &H00FFFFFF (white), OutlineColour &HFF000000 (black),
  BackColour &H96000000, BorderStyle 1, Outline 7, Shadow 1,
  Alignment 2 (bottom-center), MarginL 70, MarginR 70, MarginV 380
```

- **Bottom safe margin 380px**: subtitle block bottom sits at y = 1920−380.
- **Top safe 250px**: the single bottom-aligned style can never place text in
  the top zone; staging keeps faces below y≈250 as well.
- **Max 2 lines, ~30 chars/line**: text is wrapped at 30 chars; spoken lines
  longer than 2 wrapped lines are split into balanced sequential cues
  (char-proportional timing), each ≤2 lines. Demo: 4 lines → 7 cues.
- Font: `assets/fonts/Montserrat-ExtraBold.ttf` (OFL). FFmpeg’s `ass` filter
  is passed `fontsdir=<abs path to assets/fonts>` so the bundled font is used
  even when fontconfig has no Montserrat installed. If the file is missing,
  libass falls back silently — render.py warns; check the frame review.

## Timing

Cue boundaries come from `timing.json` line windows (voice-trimmed onsets).
Split cues divide the line window proportionally to character counts.
Burn-in happens during the single encode pass (`ass` filter on the raw
frame pipe), so there is exactly one lossy video generation; the .ass/.srt
sidecars in `out/` carry identical timings for editors/platform upload.

## Files

- `out/demo.ass` — burn source (also valid standalone: PlayRes-correct)
- `out/demo.srt` — sidecar for platforms/players (same 7 cues)

## Checks

`qa_frames.py` confirms white-text presence in the subtitle band on active
frames (T6/T12); the agent additionally views subtitle frames full-size
(`qa/frame_review.md`). Short-form platforms often re-wrap captions anyway —
keep master lines ≤ ~30 chars/line so re-wraps stay inside the safe band.
