# K. COMPLETE WORKED FILM-PRODUCTION EXAMPLE

## "The Lighthouse Keeper's Letter" — blueprint → compile → render → QA → corrected

This is the end-to-end proof of the pipeline (doc F): an original 46.5-second,
3-scene, 10-shot film with two characters, implemented as data in
`../code/films/theLighthouseKeeper.js`, compiled by `compile.js`, rendered by
`render2d.js`, and gated by `qa.js` via `node code/qa_harness.js`.

**Logline:** A keeper's daughter brings the letter she has already read: the sea
kept her brother. Her father reads it standing still.

**Why this story:** it exercises every system at once — one character who *already
knows* (Mara: conceal-with-leak, doc D.4) and one who *receives the news on screen*
(Tomas: the devastating-news cascade, doc D.2) — so the same stimulus must produce
two different, profile-driven performances.

---

## K.1 PIPELINE TRACE (doc F stages → this film's data)

| Stage | This film |
|---|---|
| ① Story analysis | Themes: grief carried quietly; the pause before news becomes real. Vellum overrides: `kickerHue #FFB347`, accents `#C0392B/#2E6F95`, `worldAsh #9a8f80` |
| ② Emotional progression | anticipation 0.5 → devastating-news/grief 0.95 → acceptance 0.55 (`emotionCurve`) |
| ③ Character analysis | Mara γ-conceal, 120 ms baseline; Tomas γ-show, 280 ms baseline (K.2) |
| ④ Scene breakdown | `s1_cliffPath` arrival → `s2_doorTerrace` the letter → `s3_lampRoom` acceptance; `axisSide: 1` throughout |
| ⑤ Shot list | 10 shots, sizes WS→MS→TWOSHOT / MCU→CU→ECU→MCU / WS→MCU→MS |
| ⑥ Camera direction | Still by default; only two earned moves (s2_1 push-in, s3_1 pull-out), each with `reason` |
| ⑦ Blocking | Mara screen-right / Tomas screen-left eyelines (one deliberate defect was caught by QA — K.7) |
| ⑧ Facial animation | FACS AU tracks per shot; never adjectives (K.4) |
| ⑨ Body animation | Held breath, shoulder tremor/shudder, gaze drop — clusters, not single cues (K.4) |
| ⑩ Environment & light | Cliff/terrace/lamp-room; LIGHT.build per shot, kicker `#FFB347` @150°, ratios 4:1→8:1→2:1 |
| ⑪ Sound | Waves/wind diegetic bed; **full silence** declared on s2_2/s2_3 (`music:-60`) |
| ⑫ Timing | Durations 3.5–5.5 s; reactions: Tomas 280 ms, Mara 120 ms; held breath 200–500 ms (Rule 9) |
| ⑬ Transitions | `thresholdWipe` through doorways of light (Rule 12) |
| ⑭ Continuity | `qa.run()` → GATE_COMPILE + GATE_RENDER pass (K.6) |

## K.2 CHARACTER BIBLE (extract — full template in `../templates/character_bible.md`)

| | Mara, 38 | Tomas, 72 |
|---|---|---|
| Role | Keeper's daughter; already knows | The keeper; receives news on screen |
| Proportions | 7.5 heads (exact Vellum) | 7.3 heads, 2.0 shoulders — *documented age deviation* |
| Strategy (D.4) | **Conceal**: mask AU24 lip-press; feeling leaks via body | **Show**: full AU cascade, face leads body by ~200 ms |
| Facial gain | 0.75 | 1.05 |
| Reaction baseline | 120 ms | 280 ms |
| Body baseline | postureOpen 0.62, breath 13/min | postureOpen 0.55, breath 11/min |

## K.3 SHOT-BY-SHOT PRODUCTION TABLE

| Shot | Dur | Size · Lens · Camera (reason) | Action / reaction | Light · Sound · Assets |
|---|---|---|---|---|
| s1_1 | 4.5 s | WS · 28 mm · **static** — geography/smallness first | Mara walks the cliff path, letter inside coat | normal 4:1 · waves/wind · — |
| s1_2 | 4.0 s | MS · 40 mm · **static** — a vigil waits | Tomas at the door, lantern lit, watching the path | normal · lantern creak · `lantern` |
| s1_3 | 5.0 s | TWOSHOT · 40 mm · **static** — relationship geography | She arrives; his hopeful smile fades as he reads her face | normal · + string note at 3.2 s · `lantern` |
| s2_1 | 4.5 s | MCU · 85 mm · **push-in 6%** — the truth approaches at her courage's speed | Mara holds out the `letter` (mask: AU24 0.45→0.6); Tomas reaches | dramatic 8:1 · paper foley · `letter` |
| s2_2 | 5.0 s | CU · 85 mm · **static** — reaction > dialogue; hold | **Tomas reads** (K.4 stages 0–3); filament drifts | dramatic · **full silence** · `letter`, filament |
| s2_3 | 3.5 s | ECU · 85 mm · +35° azimuth · **static** — peak only | Eyes: catch, blink-through-tears, gaze holds | dramatic · silence |
| s2_4 | 4.5 s | MCU · 85 mm · **static** — counter-shot | Mara's mask slips in brows/lips only; body leaks (self-touch, tremor) | dramatic · waves return |
| s3_1 | 5.0 s | WS · 28 mm · **pull-out 10%** — leave them in the light | Both small under the lamp; Captain's log closed (symbol, K.5) | soft 2:1 · lamp mechanism |
| s3_2 | 5.0 s | MCU · 85 mm · **static** — let the tear play | Mara weeps openly now — concealment ends; filament | soft · silence→breath · filament |
| s3_3 | 5.5 s | MS · 40 mm · **static** — Negative Cut on the breath | Tomas's hand on her shoulder; shared stillness to end | soft · warm resolve at 4.6 s |

## K.4 THE DEVASTATING-NEWS BEAT (s2_2, doc D.2 Stage 0–3, in code)

Tomas's face track (`faceTracks.s2_2.Tomas`) — every keyframe an AU vector:

| t | Stage | AU signature | Pupil/tear | Body (same t) |
|---|---|---|---|---|
| 0.0 s | 0 Listening | neutral + AU1 0.3, AU5 0.3 | 1.00 | normal breath 11/min |
| 0.9 s | 1 Catch (+280 ms delay embodied) | surprise-lite: AU1 .45 AU5 .45 AU25/26 .15 | 1.10 | **held breath** (rate 4, amp .08) — Rule 9 |
| 1.8 s | 2 Onset | sadness: AU1 .5 AU4 .45 AU15 .55 AU17 .25 | 1.16, tear .15 | shoulder tension .55, tremor begins |
| 3.2 s | 3 Held grief | grief: AU15 .8 | 1.18, tear .4 | postureOpen .38, gaze aversion .55, tremor |
| 5.0 s | settle (not recovery) | grief AU15 .7 | 1.10, tear .3 | breath normalizes low, posture stays contracted |

Mara's counter-beat (s2_4) never exceeds sadness-lite on the face (AU15 ≤ .35,
AU24 lip-press retained) while her body carries shoulderTension .6, selfTouch .45,
tremor — **conceal-with-leak** (D.4). Same event, two grammars, both from data.

## K.5 SYMBOLISM & MOTIF USE

- **Drifting Filament (Rule 12):** appears exactly twice — s2_2 (reading) and s3_2
  (her release). QA enforces rarity (`filamentDiscipline`).
- **Thresholds:** both scene transitions are doorway `thresholdWipe`s; s3_1's pull-out
  reframes the pair inside the lamp-room doorway.
- **The letter** is the only prop that changes hands; its anchor registry entry
  (`Mara.rightHand → Tomas hands`) is what `assetsAnchored` verifies.

## K.6 QA RESULTS (actual run, 2026-12-27)

```
$ node code/qa_harness.js
FILM: The Lighthouse Keeper's Letter — Duration 46.5s | Shots: 10 | Frames sampled: 94
  [PASS] schema · proportionsMatchVellum · axisStable · rule30 · lensMatchSR
  [PASS] eyelineMatch · moveHasReason · perspectiveValid · auVectorValid
  [PASS] bodyRangesValid · timingValid · assetsPresent+Anchored · lightContinuous
  [PASS] transitionValid · audioSynced · filamentDiscipline · qaRenderNumeric (deterministic)
GATE_COMPILE: PASS  GATE_RENDER: PASS  GATE_VISUAL: PENDING (human inspection, J.4)
```

Machine report: `../code/films/qaReport_lighthouseKeeper.json`.
Watch it: open `../code/player.html` (single file, offline) → Play, scrub, toggle
procedural waves. Headless render proof: `node code/render_smoke_test.js`.

## K.7 HONEST ENGINEERING LOG (defects found & fixed during this build)

1. **Eyeline mismatch (s3)** — QA caught Mara/Tomas eyelines pointing the same way
   across a cut. Fixed in *data* (blocking), re-ran green. (J.5 discipline.)
2. **Lens-intent key mismatch** — `lensFor('intimate')` silently fell through to 40 mm
   because the engine key was `'intimacy'`. Caught by `director_demo.js`, fixed in
   `camera.js` (synonyms accepted), intimate shots now correctly 85 mm.
3. **drawBody scale** — shoulder width was `fig.shoulderW * 6` (≈3 px). Fixed to
   head-relative pixels (Rule 1).
4. **Stray brace** in shot s3_3 and an over-lax instant-emotion threshold (0.9 →
   realistic 0.5 @ <120 ms) — found by `node --check` and failure-injection test.

## K.8 THE SAME MOMENT, FILMED THREE WAYS (brief §5)

Tomas reading the letter: **WS/28 mm** = a man dwarfed by cliff and sea (fate);
**still CU/85 mm** (chosen) = the thought itself, no escape from the face;
**low-angle MS** = defiance — he would read it standing tall. The blueprint picks
CU because the beat is *realization*, not geography or heroism (doc C.8).

## K.9 PORTABILITY PROOF — A DIFFERENT FILM, SAME SYSTEM

`../code/films/thePostcardAtDusk.js` (17.5 s, 2 scenes, 4 shots): a 9-year-old runs
in with a forty-year-old postcard; her grandmother reads it at dusk. Different genre
(wonder vs grief), different overrides (`kickerHue #E8A13D`, `worldAsh #8f867a`,
axisSide −1), a *documented child-proportion deviation* (6.0 heads) — and every
Vellum Rule 1–12 constant unchanged. It passes the identical 23-check QA run
(`qaReport_postcardAtDusk.json`). That is the system's claim: **identity constant,
stories variable.**
