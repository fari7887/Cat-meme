# Research Wave 4: Film Sound Design & Atmosphere (verified)

## FIVE-LAYER PROFESSIONAL MIX (verified)
Sources: IADT Diegetic/Non-diegetic thesis; Filmmaker Curriculum M08; Buddisystems; Canon Out of Focus; Sound Design as Storytelling (Authory).

1. **Dialogue** — highest priority. Target -12 dBFS average; always center; cut room tone under every edit.
2. **Ambience / room tone** — world continuity & presence. -30 to -35 dBFS. Record 30-60s at every location; loop continuously; automate levels to evolve with scene.
3. **SFX (spot)** — specific event sounds. -18 to -12 dBFS at peaks.
4. **Foley** — studio-recorded custom sync sounds: footsteps, cloth, object handling, prop sounds. Sync tighter than life for tension; emphasize transient peaks.
5. **Music** — score (non-diegetic) or source (diegetic). Under dialogue ~ -24 to -28 dBFS.

## DIEGETIC vs NON-DIEGETIC (verified)
- **Diegetic**: within story world, characters hear it (radio, car horn, footsteps, foley, source music).
- **Non-diegetic**: only audience hears (score, VO, risers, bass drops).
- **Trans-diegetic**: blurs the line — e.g., a ticking watch morphs into score tempo; diegetic source music gradually becomes non-diegetic score (audience shouldn't notice the exact moment).
- **Non-diegetic silence**: complete audio drop is impossible in real life but possible in mix; "the soundtrack invented silence" (Bresson). Silence only noticed when surrounded by sound; creates anticipation/focus. Use sparingly.

## EMOTIONAL FREQUENCY & TEXTURE (verified)
- Sub-bass 20-80Hz: tension, unease, felt in body (Nolan Shepard tones in Dunkirk — perpetual ascending panic).
- High-freq sustained tones: anxiety/tinnitus.
- Warm mid 800Hz-2kHz: human presence.
- Metallic/resonant: industrial cold.
- EQ: cut 200-300Hz muddiness, 2-4kHz harshness; boost 3-5kHz dialogue presence.
- Distortion/filtering/modulation = psychological stress, panic, fracture. Restraint > spectacle.
- Dynamic range essential: quiet must stay quiet so loud hits. Avoid over-compression & continuous scoring (dulls tension).

## IMPLICATION FOR OUR SYSTEM
- Each shot/sound-event in the blueprint carries an audio spec: layer, diegetic flag, frequency band, level (dBFS), reverb, and sync point (frame). 
- Claude generates a **sound map** (data) + Web Audio API synthesis (procedural tones, noise, filtered envelopes — no asset files needed) since artifacts forbid external audio assets.
- Silence is a deliberate directable choice ("drop ambience 2s before reveal").
- QA: verify every dialogue line has room tone under it; every visual event has a matching foley/SFX sync; no orphan sounds.
