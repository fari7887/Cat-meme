# C. CINEMATOGRAPHY & CAMERA-DIRECTION HANDBOOK

> Format per concept: **Principle → Real example → Visual instruction → Claude interpretation → Code → Test → Failure cases.**

---

## C.1 SHOT SIZE TAXONOMY (when & why)

| Shot | Framing | Use when | Emotional intent |
|---|---|---|---|
| Extreme Wide (EWS) | subject < 1/4 frame, environment dominates | establishing scale, isolation, world | smallness, awe, loneliness |
| Wide (WS) | full body + headroom | staging action, geography | context, freedom |
| Medium-Wide (MWS) | knees–head | group, movement | spatial relationship |
| Medium (MS) | waist–head | dialogue, gesture | engagement |
| Medium Close-Up (MCU) | chest–head | reaction, intention | intimacy + context |
| Close-Up (CU) | head/face fills | emotion, realization | emotional truth |
| Extreme Close-Up (ECU) | eyes, hands, object | detail that must not be missed | obsession, subtext |
| Over-the-Shoulder (OTS) | shoulder + other's face | dialogue coverage | proximity, perspective |
| POV | through character's eyes | subjective experience | identification |
| Two-Shot | both characters | relationship beat | equality/tension |
| Profile | side-on | parallel isolation, walking | detachment, fate |

**[Principle]** Scenes generally move **wider→closer as intensity rises**; a sudden early CU reads as emphasis. [VERIFIED: 12]

**[Real example]** *Her* (2013): intimate CU + shallow DOF on Theodore's face during confession → emotional loneliness. *Citizen Kane*: deep-focus WS keeps Kane, his wife, and the world all sharp → power/relationship clarity. [10][12]

**[Visual instruction]** "Open on EWS of the harbor at dawn; push to MS as the keeper climbs the steps; CU on his hands as he reads the letter."

**[Claude interpretation]** Map each story beat to a shot size by its emotional weight; store `shot.size` and a `shot.sizeRationale`.

**[Code]**
```js
const SHOT_SIZES = {
  EWS:{headFraction:0.08}, WS:{headFraction:0.22}, MWS:{headFraction:0.34},
  MS:{headFraction:0.5}, MCU:{headFraction:0.7}, CU:{headFraction:0.95},
  ECU:{headFraction:1.6}
};
// camera distance derived from headFraction + lens
function distanceFor(size, lensFocal, sensorH=24){
  const fov = 2*Math.atan(sensorH/(2*lensFocal));
  return (1/size.headFraction) * headHeight / (2*Math.tan(fov/2));
}
```

**[Test]** For each consecutive shot of the same subject, assert `|angleDelta| >= 30° OR |sizeDelta| >= 1 tier` to avoid jump cuts (30° rule). [34]

**[Failure cases]** Jump cut (angle too small) → add cutaway or change size. Inconsistent head size within a shot → recompute distance from focal length, not eyeballed.

---

## C.2 CAMERA ANGLE (low / high / dutch / eye)

**[Principle]** Angle encodes power and subjectivity. Low angle = power/heroism; high angle = vulnerability/surveillance; Dutch = unease/disorientation; eye-level = honesty/equality. [VERIFIED: 21][9]

**[Real example]** Orson Welles used low angles in *Citizen Kane* to make Kane dominate; Hitchcock used high angles for helplessness. A director's **signature angle** (e.g., low + center + wide for "leader") builds identity. [9]

**[Visual instruction]** "Shoot the child from high angle to show her smallness; shoot the judge from low angle to show authority."

**[Claude interpretation]** Each shot carries `shot.angle = {type:'low'|'high'|'eye'|'dutch', degrees}`. The director module chooses based on `powerRelation` between character and scene.

**[Code]**
```js
function angleToCameraHeight(rel){
  if(rel==='dominant') return {type:'low', degrees:18};
  if(rel==='submissive') return {type:'high', degrees:20};
  if(rel==='unease') return {type:'dutch', degrees:8};
  return {type:'eye', degrees:0};
}
```

**[Test]** Assert angle sign matches `powerRelation` in the character bible for that beat; flag contradictions (e.g., submissive character shot from low angle without motivation).

**[Failure cases]** Accidental Dutch from a math error → clamp roll to 0 unless `unease` flag set. Inconsistent eye-line across S/R → enforce 180° axis (C.6).

---

## C.3 CAMERA MOVEMENT (grammar & intent)

**[Principle]** Every move needs a reason: follow, reveal, approach an emotion. Dolly = real travel + parallax (immersion); zoom = focal change, flattens (observation); dolly-zoom = subject fixed, world stretches (vertigo). [VERIFIED: 18][19][20]

| Move | Mechanism | Use for | Vellum rule |
|---|---|---|---|
| Static | none | restraint, let performance breathe | **default** (Rule 10) |
| Push-in (dolly) | travel toward | approach an emotion | "settle" 2–4% on realization |
| Pull-out (dolly) | travel away | isolate, retreat | end of scene, loneliness |
| Track/Truck | parallel travel | walk-with, describe space | immersion |
| Arc | curve around | importance, epic | sparingly |
| Crane/Jib | vertical | reveal place, end scene | open/close |
| Pan/Tilt | fixed head rotate | connect two things, sweep | must connect intent |
| Handheld | body-carried | urgency, doc realism | only in tension beats |
| Rack focus | change focus plane | shift attention | motivated by new subject |

**[Real example]** *Touch of Evil* (1958) opens with a crane+track long take following a car — immersion through real travel. [19] *Vertigo* (1958) dolly-zoom on the bell tower — subject locked, world warps = vertigo. [18]

**[Visual instruction]** "Hold static on the letter; slow push-in (6%) as he realizes what it says; cut."

**[Claude interpretation]** `shot.move = {type:'pushIn', amount:0.06, duration:2.5, ease:'easeInOut', reason:'realization'}`. If `reason` is empty → default to `static`.

**[Code]**
```js
function applyMove(cam, move, t){ // t in 0..1 eased
  const e = easeInOut(t);
  if(move.type==='pushIn') cam.dist = lerp(move.startDist, move.startDist*(1-move.amount), e);
  if(move.type==='rackFocus') cam.focusPlane = lerp(move.from, move.to, e);
}
```

**[Test]** Assert every non-static move has a non-empty `reason` referencing the beat's emotional intent; static shots must have `reason:'restraint'` or a documented intent.

**[Failure cases]** Unmotivated drift → caught by missing `reason`. Camera clipping through geometry → clamp camera position against collision bounds in QA.

---

## C.4 LENS SELECTION (perspective & emotion)

**[Principle]** Focal length = storytelling choice via **distance**, not number. Wide exaggerates/immerses/isolates in large spaces; normal ≈ human honesty; telephoto compresses/intimizes. [VERIFIED: 9][10][11][12]

**[Vellum lens policy]** Baseline **40mm** (slightly wide of 50 for gentle spatial honesty). Wider (24–35) only for environment/isolation; telephoto (85+) only for private intimacy. Never mix lenses within a dialogue S/R unless a character's power shifts (documented). [derived from 9][12]

**[Code]**
```js
const LENSES = { wide:28, normal:40, intimate:85 };
function chooseLens(intent){
  if(intent==='isolation'||intent==='environment') return LENSES.wide;
  if(intent==='intimacy'||intent==='private') return LENSES.intimate;
  return LENSES.normal; // default
}
```

**[Test]** Within a shot-reverse-shot pair, assert `lensA === lensB` unless `powerShift` flag set. [36]

---

## C.5 DEPTH OF FIELD (Vellum: backlight, not bokeh)

**[Principle]** DOF directs attention: shallow = isolation/intimacy; deep = relationship/clarity. [10][12]

**[Vellum Rule 8]** Baseline **deep focus**; separation via backlight + negative fill. Shallow DOF only when `intimacy` or `isolation` beat is flagged, and then mild (1–2 stops). Never constant blur.

**[Code]**
```js
function apertureFor(beat){
  if(beat.flag==='intimacy'||beat.flag==='isolation') return 2.8; // mild shallow
  return 8; // deep baseline
}
```

**[Test]** Count shallow-DOF shots; warn if >40% of film uses f/2.8 — likely AI-boohah. [flags "typical AI cinematic"]

---

## C.6 CONTINUITY: 180° AXIS, EYELINE, 30°

**[Principle]** Camera stays on one side of the axis of action → consistent screen direction. Crossing scrambles orientation, unfixable in edit. Eyelines must meet. 30° rule prevents jump cuts. [33][34][35][36][37]

**[Visual instruction]** "A looks frame-right at B; B's reverse is shot from the SAME side so B looks frame-left at A."

**[Claude interpretation]** Scene compiler assigns `scene.axisSide = +1|-1` and `character.eyeline` per shot. All shots inherit axisSide; a deliberate cross requires `crossAxis:{method:'move'|'neutral'|'characterMove'}` with a documented reason.

**[Code]**
```js
function validateAxis(shots){
  const errors=[];
  let side = shots[0].axisSide;
  shots.forEach((s,i)=>{
    if(s.axisSide !== side && !s.crossAxis)
      errors.push(`Shot ${i}: crossed axis without declared crossAxis`);
    if(s.crossAxis) side = s.axisSide; // re-establish
  });
  return errors;
}
```

**[Test]** Run `validateAxis` on every scene; zero errors required for gate pass.

**[Failure cases]** Characters appear to look the same way → axis cross. Fix: re-render reverse from same side, or insert neutral shot. [35]

---

## C.7 CAMERA POSITIONING & CONTINUITY CHECKLIST

- [ ] Camera height matches eyeline intent (C.2).
- [ ] Axis side consistent per scene (C.6).
- [ ] 30° delta or size change between consecutive same-subject shots.
- [ ] Lens consistent within S/R (C.4).
- [ ] Key light direction consistent across shots of a scene (lighting continuity).
- [ ] No clipping into geometry.
- [ ] Move has a `reason` (C.3).

---

## C.8 DECISION RULES (Film-Direction Intelligence)

The director module answers:

1. **CU or WS?** → If the beat is *emotional truth/reaction*, CU/ECU. If *context/scale*, WS/EWS.
2. **Still or move?** → Still unless a reason exists (reveal/follow/emotion-approach). Default still.
3. **Reaction > dialogue?** → If subtext lives in the face, cut to reaction and hold (Negative Cut, Rule 11).
4. **Silence > music?** → If the moment is internal, drop score; let room tone breathe.
5. **Hesitate?** → If character is deciding/shocked, insert 200–500ms held breath (Rule 9).
6. **Show or conceal emotion?** → Conflicted characters conceal (neutral mask + micro-leak, D.4); safe characters show.
7. **Symbolism?** → Insert drifting filament (Rule 12) only at threshold beats, not randomly.
8. **Change perspective?** → Only to reveal new information or power shift.
9. **Invisible transition?** → Match cut / action match; visible transition (threshold wipe) only between scenes/states.
10. **When to end scene?** → On the breath after the last meaningful beat, or on a threshold.

These are encoded as `director.decide(shot, context)` returning justified choices, always with a `rationale` field (never blind).

---

## C.9 REFERENCES
[9][10][11][12][18][19][20][21][22][33][34][35][36][37] — see `A_research_findings.md` §A.3, A.6.
