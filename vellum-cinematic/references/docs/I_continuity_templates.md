# I. CHARACTER & SCENE CONTINUITY TEMPLATES

Copy-ready templates. Fill one per character and per scene. The QA harness reads these.

---

## I.1 CHARACTER CONTINUITY BIBLE (per character)

```yaml
character_id: Mara
role: protagonist
# ---- Vellum proportions (B, Rule 1) ----
proportions:
  height_heads: 7.5
  neck_elongation: 1.15
  shoulder_width_heads: 2.2
  hand_size: 1.05
# ---- Facial profile (D.5) ----
facialProfile:
  baseline: { AU:{1:0.05,4:0.05,15:0.05}, blinkRate:0.25, pupil:1.0, restingMouth:0 }
  gains: { sadness:1.0, anger:1.2, fear:0.8, joy:1.1 }
  asymetryBias: 0.15
  reactionDelayMs: 260
  concealBias: 0.2
# ---- Body profile (D.3) ----
bodyProfile:
  baseline: { postureOpen:0.8, shoulderTension:0.1, lean:0, headTilt:0, gaze:'target', blinkRate:0.25, breathRate:12 }
  tells: { stress:'shoulderTension+blinkRate+', thought:'gazeUp+microBlink', shame:'postureOpen-+gazeDown' }
# ---- Appearance lock (prevents "looks different each shot") ----
appearance:
  skinTone: "#c9a98c"
  hair: "dark, shoulder-length"
  costume: "wool coat, ash-gray"
  distinguishing: "faint scar above left brow"
# ---- Arc ----
arc: "hope → devastation → acceptance"
# ---- Per-scene state (QA checks continuity at cuts) ----
sceneStates:
  s1: { costume:'coat', hair:'loose', prop:'letter' }
  s2: { costume:'coat', hair:'loose', prop:'letter (folded)' }
```

---

## I.2 SCENE CONTINUITY BIBLE (per scene)

```yaml
scene_id: s1
location: "cliff path, dawn"
time: "05:40, overcast"
intention: "Mara arrives carrying news"
emotionBeat: "anticipation"
# ---- Axis lock (C.6) ----
axisSide: 1            # +1 or -1; all shots must stay on this side
axisDefinition: "line through Mara and the sea horizon"
# ---- Lighting lock (prevents lighting inconsistency) ----
lightLock:
  keyDirection: "camera-left 45°, 40° above"
  keyTemp: 5200
  fillRatio: 4
  kickerHue: "#FFB347"
  kickerAngle: 150
# ---- Continuity checklist ----
props: [letter, coat]
wardrobe: [wool coat ash-gray, boots]
eyelineRule: "Mara looks toward sea (frame-right) when alone; toward bearer in dialogue"
directionLock: "Mara moves screen-right when ascending the path"
# ---- Per-shot continuity snapshot ----
shots:
  s1_1: { propPositions:{letter:'pocket'}, eyeline:'path', continuityOK:true }
  s1_2: { propPositions:{letter:'hand'}, eyeline:'letter', continuityOK:true }
```

---

## I.3 ASSET REGISTRY (presence + ownership)

```yaml
assets:
  - id: letter
    type: prop
    owner_scenes: [s1, s2]
    visual: "cream paper, red wax seal"
    must_appear_in: [s1_2, s1_3, s2_1]   # QA: present in all listed shots
  - id: lighthouse
    type: environment
    owner_scenes: [s1, s3]
    visual: "white tower, 30m"
  - id: Mara
    type: character
    rig: "rig2d:Mara"
    must_appear_in: [s1, s2]
```

QA checks: every `must_appear_in` shot actually renders the asset; no asset appears unregistered.

---

## I.4 ANIMATION VALIDATION RULES (summary for QA)

- AU values ∈ [0,1]; per-side AUs (1,2,4,12,15,20,24) have `.left`/`.right`.
- No AU jump > 0.6 between adjacent keyframes unless `snap:true` (conceal).
- Blink duration 140–180ms; blinkRate within [0.1, 0.6]/sec; micro-blink ≤1 frame.
- Reaction delay ≥ character.reactionDelayMs (E.4).
- Pupil dilation only on autonomic beats (grief/fear/interest); else ≈1.0.
- Arcs: limb/head motion interpolated along Bézier, not linear (E.7).
- Held breath 200–500ms; emotional beat ≥400ms.
- Body postureOpen ∈ [0,1]; shoulderTension ∈ [0,1]; gaze ∈ allowed set.

---

## I.5 RENDERING CHECKLIST (per shot, pre-export)

- [ ] Character proportions match `proportions` (B Rule 1).
- [ ] Quiet eye iris ratio 0.82 (Rule 2).
- [ ] Skin: matte + localized warm scatter only (Rule 3/4).
- [ ] Kicker present at 150°, hue = film kickerHue (Rule 6).
- [ ] World = ash; accent present and per-beat (Rule 7).
- [ ] Depth = deep focus unless intimacy/isolation flagged (Rule 8).
- [ ] Camera still or justified move (Rule 10).
- [ ] Axis/30°/eyeline consistent (C.6).
- [ ] Asset registry satisfied.
- [ ] Audio 5 layers + silence beats placed (research/09).
