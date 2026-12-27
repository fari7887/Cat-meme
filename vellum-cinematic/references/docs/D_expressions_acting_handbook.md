# D. HUMAN EXPRESSIONS & CHARACTER ACTING HANDBOOK

> Core method: **FACS Action Units are the rig's parameter vocabulary.** A feeling is never "sad"; it is a vector of AUs + body params + timing, derived from a documented baseline, varying per character and context.

---

## D.1 THE FACS PARAMETER MODEL

Each character face exposes a normalized AU vector (0–1). We map the 17 most useful AUs [VERIFIED: 1][5]:

```js
face.AU = {
  1:0, 2:0, 4:0, 5:0, 6:0, 7:0, 9:0, 10:0,
  12:0, 15:0, 17:0, 20:0, 23:0, 24:0, 25:0, 26:0, 45:0
}
// 1 inner brow raise, 2 outer brow raise, 4 brow lowerer, 5 upper lid raise,
// 6 cheek raiser, 7 lid tightener, 9 nose wrinkle, 10 upper lip raise,
// 12 lip corner puller, 15 lip corner depressor, 17 chin raiser, 20 lip stretcher,
// 23 lip tightener, 24 lip pressor, 25 lips part, 26 jaw drop, 45 blink
```

**Expression library (AU vectors, [ARTISTIC] derived from FACS + performance craft):**

| Emotion | AU vector (approx) | Notes |
|---|---|---|
| Neutral (resting) | all 0, slight 5:0.1, 45 idle | baseline |
| Happiness (social) | 12:0.7, 6:0.2 | no eye involvement = polite mask |
| Joy (Duchenne) | 6:0.8, 12:0.8, 25:0.2, 26:0.1 | true smile, eye crinkle |
| Sadness | 1:0.3, 4:0.4, 15:0.5, 17:0.2, 25:0.1 | inner brow up, corners down |
| Grief/devastation | 1:0.5, 4:0.5, 15:0.7, 17:0.4, 25:0.15, 5:0.2, blink slow | + body (D.3) |
| Anger | 4:0.7, 7:0.4, 10:0.3, 23:0.3, 24:0.2 | brows down, lids tight, nose |
| Fear | 1:0.6, 2:0.4, 5:0.7, 20:0.4, 25:0.3, 26:0.2 | brows up, eyes wide, mouth stretch |
| Surprise | 1:0.8, 2:0.6, 5:0.8, 25:0.4, 26:0.4 | peak brow/eyelid/lid |
| Disgust | 9:0.5, 10:0.4, 15:0.3, 17:0.3 | nose wrinkle, upper lip |
| Contempt | 12:0.2 (one side), 14:0.4 (one side) | asymmetric — code per-side |
| Concentration | 4:0.4, 7:0.3, 25:0.1, gaze fixed | |
| Suppression mask | all→0 fast, micro 4:0.3 leak | conceal (D.4) |

Contempt and asymmetric expressions require **per-side AU** (left/right) — we store `face.AU.left` and `face.AU.right` for 1,2,4,12,15,20,24.

---

## D.2 THE DEVASTATING-NEWS EXAMPLE (worked, per the brief)

**Brief requirement:** when a character receives devastating news, do NOT simply "make the character sad." Specify eyes, brows, mouth, jaw, breathing, shoulders, hands, posture over time.

### Stage 0 — Baseline (200 ms before)
- AU all ≈ 0; 5:0.1 (idle lid); blink idle ~150ms every 4s; shoulders at baseline; breathing 12/min; gaze on the letter/face of bearer.

### Stage 1 — Anticipation / the words land (0–400 ms)
- **Eyes:** gaze locks; micro-saccade freeze (saccades stop ~200ms before a cognitive "catch"). AU5 flickers 0.1→0.2 (slight lid raise = attention).
- **Brows:** AU1 creeps 0→0.2 (inner brow begins to lift — the "please no" reflex), AU4 0→0.15.
- **Mouth:** neutral, lips slightly pressed AU24:0.1 (holding back).
- **Breath:** inhalation caught — breathing amplitude drops to ~0 (the held inhale).
- **Body:** shoulders begin to rise 0→0.2 (the "I don't know / bracing" shrug-raise [VERIFIED: 28][29]).

### Stage 2 — The catch / realization (400–900 ms)
- **Eyes:** AU5 0.2→0.4, pupils dilate +0.15 (autonomic, [VERIFIED: 32]); blink suppressed (no blink for ~1.2s).
- **Brows:** AU1 0.2→0.5, AU4 0.15→0.5 (full inner-brow raise + lowerer = the grief "peak" [VERIFIED: 1]).
- **Mouth:** AU15 0→0.7 (corners drag down), AU17 0→0.4 (chin trembles up), AU25 0→0.15 (lips part slightly — the breath trying to form words).
- **Jaw:** AU26 0→0.1 (slight drop, not open-mouthed).
- **Breath:** the held inhale releases as a **tremor** — breathing now 22/min, amplitude irregular (sob-prep).
- **Shoulders:** rise to 0.4 then a small **drop-and-shudder** (0.4→0.25 with 2Hz micro-oscillation) = the collapse beginning.
- **Hands:** fingers splay then curl (grip the letter/edge); AU for hand not FACS but a `hand.grip=0.6` param; knuckles whiten (render: desaturate + cool tint).
- **Posture:** spine flexes 4° forward (crumpling), head tilts down 8° (withdrawal [VERIFIED: 32]).

### Stage 3 — Aftermath / conceal-or-show (900 ms–3 s)
- If **showing**: AU15 holds 0.6, eyes well (render: lower-lid lower lashes catch light = tears), AU17 tremor continues, slow blink 180ms, breathing easing to 16/min.
- If **concealing** (conflicted character): AU snap to 0 within 300ms (mask), but a **micro-leak** AU4:0.3 for 120ms every ~2s, gaze drops (aversion [VERIFIED: 29][30]), jaw tightens AU24:0.4. Body says "fine," face leaks grief.

### The timeline (code)
```js
const griefBeat = [
  {t:0.0,  au:{1:0,4:0,15:0,17:0,24:0.1,5:0.1}, breath:1.0, shoulder:0.0, gaze:'letter'},
  {t:0.4,  au:{1:0.2,4:0.15,15:0,17:0,24:0.1,5:0.2}, breath:0.1, shoulder:0.2, gaze:'lock'},
  {t:0.9,  au:{1:0.5,4:0.5,15:0.7,17:0.4,25:0.15,26:0.1,5:0.4}, breath:'tremor', shoulder:'shudder', pupil:1.15, gaze:'lock', headTilt:-8},
  {t:3.0,  au:{1:0.4,4:0.4,15:0.6,17:0.3,25:0.1,5:0.3}, breath:0.7, shoulder:0.25, gaze:'down', tear:0.6}
];
```
The animator **interpolates AU values with easeInOut between keyframes** and drives `character.setAU()` each frame.

### Claude interpretation
Claude receives the story beat *"Mara reads that the sea took her brother"* and the director module emits this keyframe set with a `rationale` per stage ("brows lift = pleading disbelief; shoulders shudder = collapse beginning"). Claude does not freehand "sad."

### Test
- Assert AU vector stays within [0,1]; no AU jumps >0.6 between adjacent keyframes unless `snap:true` (conceal).
- Assert `breath` transitions are monotonic-ish or labeled 'tremor'/'shudder' (no undefined states).
- Assert pupil dilation only increases on autonomic beats (grief, fear, interest), never on neutral.

### Failure cases & corrections
- **Plastic fixed sad face** → AU15 held at 0.7 with no brow/eye/breath movement. Fix: add Stage 1–2 progression + breathing tremor.
- **Eyes too wide (cartoon)** → AU5 at 0.9 + iris fills socket. Fix: cap AU5 at 0.5, iris ratio 0.82 (Rule 2).
- **Instant sadness** → AU jumps at t=0. Fix: enforce anticipation (Stage 1) + reaction delay (200–400ms).
- **Symmetric where asymmetric** → contempt/conceal needs per-side AU. Fix: split AU.left/right.

---

## D.3 BODY LANGUAGE PARAMETER MODEL

```js
body = {
  postureOpen: 0..1,      // 1 open, 0 contracted (ashamed/cold)
  shoulderTension: 0..1,  // raised/tense = stress/defensive
  shoulderRaise: 0..1,    // "I don't know"/bracing
  lean: -1..1,            // + forward interest, - withdraw
  headTilt: -30..30 deg,  // + curiosity, - withdrawal
  armCross: 0..1,
  gaze: 'target'|'away'|'down'|'up'|'lock',
  gazeAversion: 0..1,
  selfTouch: 0..1,        // fidget/comfort
  blinkRate: perSec,
  pupil: 0.8..1.4,
  breathRate: perMin,
  breathAmp: 0..1,
  microLeakAU: {...}       // concealed emotion leaking
}
```

**[VERIFIED mappings]** (see research/05):
- Pupil dilate + interest/arousal (Hess) → autonomic accent. [32]
- Shoulder raise = uncertainty; tense raised = defensiveness; contraction = insecure/ashamed. [28][29][30][31][32]
- Forward lean = interest; crossed arms = context (NOT deterministic). [28][32]
- Gaze aversion ≠ lying; downward break = emotional processing; upward = visual thinking. [29][30]
- Rapid blink = stress; self-touch frequency rises under cognitive load. [28][29][32]
- Reaction timing: gaze aversion onset 120–300ms after stimulus; shoulder raise 80–150ms; full posture shift 200–600ms.

---

## D.4 SHOW vs CONCEAL (subtext engineering)

| Mode | Face | Body | When |
|---|---|---|---|
| Show | full AU vector | open posture, visible breath | safe, intimate, catharsis |
| Conceal | snap to neutral (mask) | "normal" but tense | conflict, power, shame |
| Leak | mask + micro AU4/AU15 every ~2s | gaze drops, jaw tight | repressed grief/anger |

The "devastating news" conceal variant: after Stage 2 peak, snap AU→0 in 300ms, then `microLeakAU:{4:0.3}` for 120ms every 2000ms, `gaze:'down'`, `jawTight:0.4`. Viewer reads dishonesty-with-self.

---

## D.5 PER-CHARACTER VARIATION (no two faces identical)

Each character has a **baseline** and **expression gain** so the same emotion reads differently:

```js
character.facialProfile = {
  baseline: {AU:{1:0.05,4:0.05,15:0.05}, blinkRate:0.25, pupil:1.0, restingMouth:0},
  gains: { // multiplier applied to emotion AU targets
    sadness:1.0, anger:1.2, fear:0.8, joy:1.1
  },
  asymetryBias: 0.15, // natural slight asymmetry
  reactionDelayMs: 260 // older/calmer = slower
}
```
- **Mara (warm, open):** gains.joy 1.2, fast blink, symmetric.
- **The Keeper (weathered, restrained):** gains.sadness 0.7 (suppresses), reactionDelay 360ms, strong conceal bias.
- **A child:** larger AU amplitude, faster blink, more visible pupil, shorter reaction delay.

This satisfies the brief: "explain how expressions should differ between characters and emotional contexts."

---

## D.6 MICRO-EXPRESSIONS (accent, not proof)

**[VERIFIED caveat]** Micro-expressions are unreliable as deception proof [29][30][31]. We use them as **accentual leaks** only: a 120ms AU4:0.3 on a concealing face; a 100ms AU12:0.2 (suppressed smile) on a grieving one. They are scheduled, not random, and tied to a stimulus.

---

## D.7 REFERENCES
[1][5] FACS; [28][29][30][31][32] body language; research/01, research/05. See `A_research_findings.md` §A.1, A.5.
