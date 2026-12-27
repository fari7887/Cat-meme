# J. QUALITY ASSURANCE & DEBUGGING FRAMEWORK

> "Never assume code is correct simply because it compiles." — brief §9.

The QA framework has **three layers**: (1) **Static** data checks (run in Node, no rendering), (2) **Render** numeric checks (deterministic frames), (3) **Visual** inspection (exported frames for human/Claude review). Layer 1 is the workhorse; it runs after every code change.

---

## J.1 FAILURE CATALOG → CHECK

| # | Failure (brief §9) | Check | Gate |
|---|---|---|---|
| 1 | Appearance changes between shots | `characterStateStable()` compares proportions/appearance across shots | ERROR |
| 2 | Inconsistent faces/proportions | `proportionsMatchVellum()` + `auVectorValid()` | ERROR |
| 3 | Floating objects | `assetsAnchored()` — every prop has a parent transform | ERROR |
| 4 | Incorrect anatomy | `anatomyValid()` — joint angles within limits, limb lengths from proportions | WARN |
| 5 | Unnatural facial expressions | `auProgressionValid()` — anticipation + reaction, no instant | ERROR |
| 6 | Mechanical movement | `motionIsArced()` — path curvature > 0 for organic parts | WARN |
| 7 | Incorrect hand positioning | `handsValid()` — hand near intended grip target | WARN |
| 8 | Broken perspective | `perspectiveValid()` — projected sizes match focal/distance | ERROR |
| 9 | Camera clipping | `cameraNotClipping()` — camera outside all geometry bounds | ERROR |
| 10 | Lighting inconsistency | `lightContinuous()` — key dir/temp constant per scene | ERROR |
| 11 | Incorrect shadows | `shadowConsistent()` — shadow dir matches key dir | WARN |
| 12 | Physics errors | `physicsStable()` — Verlet doesn't explode (NaN/∞) | ERROR |
| 13 | Animation timing errors | `timingValid()` — durations from E.2, reaction links present | ERROR |
| 14 | Scene discontinuity | `axisStable()` + `eyelineMatch()` + `directionLock()` | ERROR |
| 15 | Missing objects | `assetsPresent()` — must_appear_in satisfied | ERROR |
| 16 | Incorrect layering | `zOrderValid()` — foreground/background per shot spec | WARN |
| 17 | Frame-rate problems | `frameTiming()` — fixed timestep, no drift | ERROR |
| 18 | Rendering artifacts | `artifactScan()` — NaN pixels, >2σ brightness outliers | WARN |
| 19 | Broken transitions | `transitionValid()` — schema + continuity across cut | ERROR |
| 20 | Audio sync errors | `audioSynced()` — foley/SFX locked to timeline frames | ERROR |

---

## J.2 STATIC CHECKS (Node, no render) — pseudocode

```js
function qaStatic(blueprint){
  const errors=[], warns=[];
  // 1. schema
  schema.validate(blueprint, errors);
  // 2. continuity: axis
  for(const sc of blueprint.scenes){
    const side = sc.axisSide;
    sc.shots.forEach(id=>{
      const sh = blueprint.shots[id];
      if(sh.axisSide!==side && !sh.crossAxis)
        errors.push(`${id}: crossed axis`);
    });
  }
  // 3. 30° rule
  for(const sc of blueprint.scenes){
    const arr = sc.shots.map(id=>blueprint.shots[id]);
    for(let i=1;i<arr.length;i++){
      const d = angleDelta(arr[i-1].camera, arr[i].camera);
      const sizeJump = Math.abs(tier(arr[i-1].size)-tier(arr[i].size));
      if(sameSubject(arr[i-1],arr[i]) && d<30 && sizeJump<1)
        errors.push(`${arr[i].id}: jump cut (<30° & no size change)`);
    }
  }
  // 4. lens match in S/R
  // 5. eyeline match across axis
  // 6. AU valid + progression
  for(const [sid,tracks] of Object.entries(blueprint.faceTracks))
    for(const [cid,track] of Object.entries(tracks))
      auProgressionValid(track, blueprint.characters[cid], errors);
  // 7. reaction delays
  for(const link of blueprint.timeline.reactions)
    if(link.delay < blueprint.characters[link.for].reactionDelayMs)
      errors.push(`${link.for}: reaction faster than baseline`);
  // 8. assets present
  for(const a of blueprint.assets)
    for(const shotId of a.must_appear_in)
      if(!rendersAsset(blueprint, shotId, a.id)) errors.push(`${a.id} missing in ${shotId}`);
  // 9. lighting continuity per scene
  // 10. audio layers present + sync
  return {errors, warns};
}
```

---

## J.3 RENDER-NUMERIC CHECKS (deterministic frames)

Renderer is **seeded**: same blueprint → identical frames. We export frames at fixed times and assert:
- No `NaN`/∞ in any pixel channel or transform.
- Subject luminance within `key ratio ± 1 stop` of background (lighting intentional).
- Kicker rim present (edge pixels on subject back show kickerHue within tolerance).
- Iris ratio ≈ 0.82 (measure iris bbox / eye opening).
- Asset bounding boxes present where `must_appear_in`.

```js
function qaRender(film){
  const errors=[];
  for(let t=0;t<film.duration;t+=0.5){
    const f = renderer.renderFrame(film, t, {seed:1});
    if(hasNaN(f)) errors.push(`NaN at t=${t}`);
    if(!kickerPresent(f, film.kickerHue)) errors.push(`kicker missing at t=${t}`);
    if(!irisRatioOK(f, 0.82)) errors.push(`iris ratio off at t=${t}`);
  }
  return errors;
}
```

---

## J.4 VISUAL INSPECTION LOOP (Claude + human)

1. Export a **contact sheet**: one frame per shot (or every 0.5s) as PNG/data-URI.
2. Claude (or human) inspects: Does the face read the intended emotion? Is the camera justified? Is lighting consistent? Is the kicker visible?
3. Log observations as `qaVisualNotes`. If a look is wrong but not a hard error, file a **director note** with a fix.
4. Apply fix to **data**, re-render, re-inspect.

---

## J.5 DEBUGGING PROTOCOL (iterate until green)

```
loop:
  run qaStatic  → fix data errors
  run qaRender  → fix numeric errors
  export frames → inspect → fix look issues
  if errors==0 and notes==resolved: DONE
```

**Key discipline:** fix the **blueprint/data**, never patch pixels ad hoc. If a face looks wrong, adjust the AU track or `facialProfile`, not a one-off draw call. This keeps the system consistent across stories.

---

## J.6 GATES

- **GATE_COMPILE:** schema valid, no static ERROR.
- **GATE_RENDER:** no render ERROR.
- **GATE_VISUAL:** director notes resolved.
- A film ships only at GATE_VISUAL. QA report (`qaReport.json`) records all WARNs (WARNs allowed but logged).

---

## J.7 REFERENCES
C.6 continuity; D AU model; E timing; B Vellum; research/04 (Three.js), research/07 (Claude limits), research/09 (audio). See `A_research_findings.md`.
