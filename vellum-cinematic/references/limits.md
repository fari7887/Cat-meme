# Honest limits — what this system does NOT do

Read this before quoting capability claims externally.

1. **Code-drawn characters, not studio anime or photoreal.** Tier A poses are
   flat layered vector shapes drawn by `scripts/build_characters.py`.
   Hands (down poses), fringe, hair and cloth are heavily simplified.
   Backgrounds are flat procedural illustrations. Nothing here is
   photorealistic, mocap-based, or comparable to a professional anime studio
   pipeline.
2. **Amplitude lip-sync is approximate.** Mouth poses follow voice RMS energy
   (4 states). There are no phoneme visemes, no jaw physics, and no
   coarticulation modelling. It reads as plausible talking at phone size;
   close inspection will show it is energy-driven.
3. **Voices are TTS.** Piper (medium-quality neural voices) by default —
   intelligible and expressive enough for shorts, but not human voice
   acting: prosody/emphasis control is limited to text punctuation and
   voice choice. espeak-ng fallback is markedly robotic.
4. **Music/SFX are procedural.** The music loop and chime/whoosh/paper cues
   are synthesized in-repo (CC0). They sit correctly in the mix (-20/-12 dB,
   ducked, −14 LUFS master) but they are not library/production tracks.
5. **Subtitle burn-in = one re-encode.** The `ass` filter bakes captions into
   the H.264 pass. Quality is preserved at crf18, but captions cannot be
   restyled after rendering (the .srt/.ass sidecars remain editable).
6. **Requires FFmpeg with libass.** `ass`/`subtitles` filters + libx264 +
   loudnorm/sidechaincompress must exist in the ffmpeg build. Fontconfig or
   the bundled `assets/fonts/` must provide Montserrat ExtraBold, else
   libass substitutes silently (check frames).
7. **Regular Claude chat cannot render.** This pipeline needs bash,
   filesystem access, and FFmpeg — i.e. an agent environment (or a local
   machine). A chat-only session can write/iterate the JSON and scripts but
   cannot produce the MP4 or run GATE_VISUAL_AUTO.
8. **GATE_VISUAL remains human.** Automated extraction + agent frame review
   catch technical defects, but acting quality, mix feel, and timing feel
   still need the human checklist in `qa/frame_review.md`.
9. **Render time (demo, this sandbox):** ~24 s total for a 20.8 s film
   (624 frames @1080×1920, x264 medium). Scale roughly linearly with duration;
   60 s shorts ≈ 1–1.5 min. TTS/loudnorm passes are seconds.
10. **Vertical-first.** 1080×1920 is the default and the tested path;
    `--landscape` (16:9) reuses the same staging fractions but is not
    frame-reviewed to the same standard. Legacy 960×540 player remains for
    the old films only.
11. **No capability invention.** If a tool is missing (ffmpeg, Piper voices,
    Montserrat, cairosvg), the scripts fail loudly or fall back explicitly —
    see the environment audit in `CHANGELOG.md`. Network is needed once for
    Piper voice downloads (cached afterwards in `~/.cache/vellum-piper/`).
