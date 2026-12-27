# F. STORY-TO-SCENE TRANSLATION FRAMEWORK

This is the compiler: **written story → film-production blueprint → shots → code**. It is deterministic and inspectable so Claude (and QA) can verify it.

---

## F.1 THE 14-STAGE PIPELINE

```
Story (prose) ──①──▶ Story Analysis
                         │
                         ▼
                    ② Emotional Progression
                         │
                         ▼
                    ③ Character Analysis
                         │
                         ▼
                    ④ Scene Breakdown
                         │
                         ▼
                    ⑤ Shot List
                         │
                         ▼
                    ⑥ Camera Direction
                         │
                         ▼
                    ⑦ Character Blocking
                         │
                         ▼
                    ⑧ Facial Animation
                         │
                         ▼
                    ⑨ Body Animation
                         │
                         ▼
                    ⑩ Environment & Lighting
                         │
                         ▼
                    ⑪ Sound & Atmosphere
                         │
                         ▼
                    ⑫ Scene Timing
                         │
                         ▼
                    ⑬ Transitions
                         │
                         ▼
                    ⑭ Continuity Checks
                         │
                         ▼
                  COMPILED FILM (data) ──▶ Renderer ──▶ QA
```

Each stage produces a **structured object** (JSON-schema-like) consumed by the next. Nothing is freeform prose at compile time — that is what lets Claude validate.

---

## F.2 STAGE DEFINITIONS (input → output → rule)

**① Story Analysis** — *Input:* prose. *Output:* `logline`, `themes`, `tone`, `vellumOverrides` (kickerHue, accentPalette, worldAsh). *Rule:* extract the single controlling idea; choose Vellum overrides narrowly (B, Rule 7/12).

**② Emotional Progression** — *Output:* `emotionCurve` = array of `{beatId, emotion, intensity, atSec}`. *Rule:* every scene must have a rising→peak→resolve shape unless intentionally flat (then justify).

**③ Character Analysis** — *Output:* per character `facialProfile` (D.5), `bodyProfile`, `arc` (how they change). *Rule:* baseline + gains + reactionDelay; no two characters identical.

**④ Scene Breakdown** — *Output:* `scenes[]` each with `location, time, axisSide, characters, intention, emotionBeat`. *Rule:* assign `axisSide` once per scene (C.6).

**⑤ Shot List** — *Output:* `shots[]` = `{id, sceneId, size, angle, lens, move, durationSec, subject}`. *Rule:* size chosen by emotional weight (C.1); consecutive same-subject shots obey 30° rule.

**⑥ Camera Direction** — *Output:* per shot `camera = {distance, height, angle, lens, move{type,amount,ease,reason}, focusPlane}`. *Rule:* every move has `reason`; still is default (Rule 10).

**⑦ Character Blocking** — *Output:* per shot `blocking = {charId, position, facing, eyeline, gesture}`. *Rule:* eyelines match axis (C.6); positions continuous across cuts (continuity).

**⑧ Facial Animation** — *Output:* per char per shot `faceTrack = [{t, AU{...}, pupil, blink, tear}]`. *Rule:* from D.2/D.4; anticipation + reaction delay enforced (E.4).

**⑨ Body Animation** — *Output:* `bodyTrack = [{t, postureOpen, shoulderTension, lean, gaze, breathRate, ...}]`. *Rule:* D.3 mappings; arcs + held breath (Rule 9).

**⑩ Environment & Lighting** — *Output:* `env = {type, practicalLight, negativeSpace}`, `light = {key{angle,height,intensity,temp}, fill{ratio}, kicker{hue,intensity}}`. *Rule:* key 40–50°/35–50°; kicker 150° behind, hue = film's kickerHue (Rule 6); ratio per beat.

**⑪ Sound & Atmosphere** — *Output:* `audio = {layers[5], diegetic flags, silenceBeats[], scoreCues[]}`. *Rule:* 5-layer mix (research/09); silence is deliberate (Rule 11); no orphan sounds.

**⑫ Scene Timing** — *Output:* `timeline` of all tracks with absolute times + `reactionDelay` links (E.4). *Rule:* durations from E.2 model; no instant reactions.

**⑬ Transitions** — *Output:* `transitions[]` between scenes. *Rule:* invisible within scene; threshold/fade between scenes (E.6, Rule 12).

**⑭ Continuity Checks** — *Output:* `qaReport`. *Rule:* run J framework; gate pass required.

---

## F.3 BLUEPRINT SCHEMA (what Claude writes)

```json
{
  "title": "The Lighthouse Keeper's Letter",
  "vellum": { "kickerHue": "#FFB347", "accentPalette": ["#C0392B","#2E6F95"],
              "worldAsh": "#9a8f80" },
  "characters": {
    "Mara": { "facialProfile": {...D.5...}, "bodyProfile": {...}, "arc": "hope→grief→acceptance" }
  },
  "emotionCurve": [ {"beatId":"s1","emotion":"hope","intensity":0.5,"atSec":0} ],
  "scenes": [
    { "id":"s1", "location":"cliff path", "time":"dawn", "axisSide":1,
      "intention":"Mara arrives with news", "emotionBeat":"anticipation" }
  ],
  "shots": [ { "id":"s1_1", "sceneId":"s1", "size":"WS", "angle":"eye",
               "lens":40, "move":{"type":"static"}, "durationSec":4, "subject":"Mara" } ],
  "camera": { "s1_1": {"distance":6.2,"height":1.6,"angle":0,"lens":40,
                       "move":{"type":"static","reason":"restraint"},"focusPlane":6.2} },
  "blocking": { "s1_1": {"Mara":{"position":[0,0,0],"facing":0,"eyeline":"path","gesture":"none"}} },
  "faceTracks": { "s1_1": {"Mara":[{"t":0,"AU":{"1":0.05}}]} },
  "bodyTracks": { "s1_1": {"Mara":[{"t":0,"postureOpen":0.8,"breathRate":12}]} },
  "light": { "s1_1": {"key":{"angle":45,"height":40,"intensity":1.0,"temp":5200},
                       "fill":{"ratio":4},"kicker":{"hue":"#FFB347","intensity":0.5}} },
  "audio": { "s1_1": {"layers":{ "ambience":-32,"foley":-18,"music":-26 },
                       "silenceBeats":[], "diegetic":["waves","wind"] } },
  "transitions": []
}
```

---

## F.4 THE COMPILER (Claude's code)

Claude writes a `compile(blueprint)` function that:
1. Validates schema (every shot has camera/blocking/face/body/light/audio).
2. Runs continuity pre-checks (axis, 30°, lens, eyeline).
3. Builds a master `timeline` (absolute seconds) merging all tracks.
4. Emits a `Film` object the renderer consumes.

This is implemented in `../code/engine/compile.js` and exercised by `../code/films/theLighthouseKeeper.js`.

---

## F.5 EXAMPLE: ONE BEAT COMPILED

**Story (prose):** *"Mara reaches the cliff's edge at dawn. She unfolds the letter. The words say the sea took her brother. For a moment she does not move."*

**② Emotion:** anticipation(0.5) → realization(0.9) → stillness(0.7).
**⑤ Shot list:** s1_1 WS (arrival), s1_2 MCU push-in (unfolds letter), s1_3 CU static (reads — held breath), s1_4 ECU eyes (the catch), s1_5 pull-out (isolation).
**⑥ Camera:** s1_3 static (Rule 10 restraint); s1_2 pushIn 6% (realization approach); s1_5 pullOut (isolate).
**⑧ Face (s1_4):** D.2 grief arc Stage 2–3.
**⑨ Body (s1_4):** shoulder shudder, breath tremor, gaze lock→down.
**⑫ Timing:** reaction delay 260ms (Mara) after "reads"; held breath 400ms (Rule 9).
**⑬ Transition:** s1→s2 = threshold wipe (doorway of light) per Rule 12.

Full worked version in `K_worked_example.md` and `../code/films/`.

---

## F.6 REFERENCES
[6][7][8] principles; [9][12] lens; [33][34][35][36] continuity; research/01–09.
