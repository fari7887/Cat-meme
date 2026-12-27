# E. ACTION, REACTION & TIMING HANDBOOK

> "A character should not instantly react to everything. Human behavior requires believable timing." — brief.

---

## E.1 THE TEMPORAL VOCABULARY

| Term | Definition | Code representation |
|---|---|---|
| Anticipation | small reverse wind-up before action | pre-action keyframe, 80–200ms |
| Action | the main movement | keyframe(s) at peak |
| Follow-through | parts continue past stop, oscillate | damped spring on child transforms |
| Overlapping | body parts move at different rates | per-part phase offsets |
| Slow-in/out | accel/decel; more frames near extremes | cubic ease functions |
| Weight | heavy = slower accel/decel, more settle | mass→ease exponent |
| Reaction delay | gap between stimulus and response | `reactionDelayMs` per character |
| Emotional beat | a unit of felt time (a breath, a pause) | ~400–600ms base |
| Held breath | 200–500ms stillness after a beat | Rule 9 punctuation |
| Negative cut | cut on exhalation / frame before expected | edit point selection |

---

## E.2 THE DURATION METHOD (how long should anything take?)

We do **not** guess. Every action/reaction duration is computed from a small model:

```
duration(action) = base(actionType) × weightFactor(mass) × intentFactor(emphasis)
reactionDelay   = character.reactionDelayMs + contextDelay(beat)
```

**Base durations (ms), [ARTISTIC, derived from animation craft + human perception]:** [VERIFIED principles: 6][7][8]

| Action type | Base (ms) | Rationale |
|---|---|---|
| Eye blink | 140–180 | [VERIFIED: Rule 2] |
| Micro-blink | 1 frame (~33ms) | thought tick |
| Brow raise (subtle) | 180–300 | |
| Brow raise (full) | 250–450 | |
| Mouth smile (social) | 300–600 | |
| Gaze shift (head turn 30°) | 350–550 | saccade+settle |
| Gaze shift (head turn 90°) | 600–900 | |
| Shoulder raise | 80–150 onset | [VERIFIED: 28] |
| Full posture shift | 200–600 | [VERIFIED: 28] |
| Reach for object | 500–900 | arc + ease |
| Stand up | 1200–1800 | multi-joint |
| Walk step | 500–700 | |
| Realization (face) | 400–900 | D.2 Stage 2 |
| Devastating-news arc | 3000–5000 | D.2 full |
| Emotional beat (breath) | 400–600 | |
| Held breath (pause) | 200–500 | Rule 9 |
| Speech syllable | 150–250 | |
| Sentence | 1500–3500 | |

**Weight factor:** mass m in kg → `weightFactor = clamp(0.6 + m/120, 0.6, 1.8)`. A 5kg object: 0.64 (snappy). A 80kg person standing: 1.27 (grounded).

**Intent factor:** `emphasis` 0.5 (subtle) → 1.5 (exaggerated). Multiply.

**Example:** A weathered keeper (reactionDelay 360ms) reacts to a loud boom (stimulus). His flinch: reactionDelay 360 + 120 = 480ms gap, then shoulder raise 80–150ms, head pull-back 200ms, full posture 400ms. Total readable flinch ≈ 1.1s. A child with reactionDelay 180ms flinches in ~0.7s. **Difference is visible and motivated.**

**[Code]**
```js
const BASE = {blink:160, browRaise:300, gazeShift30:450, shoulderRaise:120,
  postureShift:400, reach:700, stand:1500, realize:650, heldBreath:350, beat:500};
function duration(type, mass=70, emphasis=1){
  const w = clamp(0.6 + mass/120, 0.6, 1.8);
  return BASE[type]*w*emphasis;
}
function reactionDelay(char, beat){
  return char.reactionDelayMs + (beat.contextDelayMs||0);
}
```

---

## E.3 SLOW MOTION, REAL-TIME, TIME COMPRESSION

| Technique | When | Implementation |
|---|---|---|
| Real-time | dialogue, mundane action | timeScale=1 |
| Slow motion | impact, realization, fall | timeScale 0.3–0.6 on the beat |
| Time compression | travel, waiting | cutaway + skip (no floaty motion) |
| Frame hold | a single powerful image | hold last frame 400–800ms |
| Match on action | bridge compressed time | continuous motion across cut [36] |

**[Vellum]** Slow motion is **earned**: only on a realization, an impact, a loss. Not a default "cinematic" crutch. Flag `slowMo:{start,end,scale}`.

---

## E.4 REACTION DELAYS (the anti-instant rule)

A stimulus at time T produces:
- **Perceptual catch:** 150–250ms (saccade freeze).
- **Onset:** +80–150ms (shoulder/brow).
- **Full reaction:** +200–600ms (posture).
- **Verbal response:** +400–900ms (if any).

We encode `stimulus → reaction` as an **event link** in the timeline:
```js
timeline.addStimulus({at:2.0, type:'letterRead', target:'Mara'});
timeline.addReaction({for:'Mara', after:'letterRead', delay:charMara.reactionDelayMs,
  animation:'griefArc', start:2.0+charMara.reactionDelayMs/1000});
```

**[Test]** Assert every reaction has a `stimulus` and `delay ≥ character.reactionDelayMs`. No reaction at t=stimulus. [prevents "instant react"]

---

## E.5 EMOTIONAL BEATS & PACING

A scene's rhythm = sequence of beats. We annotate:
```
beat = {id, emotion, intensity(0..1), duration, holdAfter, slowMo?}
```
Pacing rule: **intensity rises → shots tighten (C.1); intensity peaks → held breath + maybe slow-mo; resolution → pull-out or threshold.**

---

## E.6 SCENE TRANSITIONS (motivated)

| Transition | Use | Vellum note |
|---|---|---|
| Cut (invisible) | continuous time/space | default |
| Match cut | visual/audio rhyme | motivated |
| Action match | continuous motion across cut | [36] |
| Fade | time jump, dream | soft, 400–800ms |
| Threshold wipe | scene/state change | Rule 12 (doorway/light) |
| Cross-dissolve | gentle time/place shift | 600–1200ms |
| Iris/Filament | symbolic | drifting filament only at thresholds |

**[Rule]** Transitions are **invisible** within a scene; **visible (threshold/fade)** only between scenes or states. Never use a flashy transition for its own sake.

---

## E.7 FAILURE CASES & CORRECTIONS (timing)

| Failure | Symptom | Correction |
|---|---|---|
| Instant reaction | char responds at stimulus frame | add reactionDelay link |
| Floaty motion | constant velocity, no ease | apply cubic easeInOut |
| Mechanical straight line | limb moves linearly | interpolate along Bézier arc |
| No weight | light & heavy move same | scale duration by mass |
| No settle | pose stops dead | add follow-through spring |
| Robotic blink | perfectly periodic | jitter blink rate ±20%, add micro-blinks |
| Overlong pause | dead air | clamp heldBreath to 200–500ms |
| Underlong beat | emotion unread | extend to ≥400ms |
| mismatched cut | action doesn't continue | match-on-action check [36] |

---

## E.8 REFERENCES
[6][7][8] animation principles; [28][29] reaction timing; [33][34][35][36] match-on-action. See `A_research_findings.md` §A.2, A.5, A.6.
