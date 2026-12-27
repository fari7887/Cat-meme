# G. TECHNICAL ARCHITECTURE & CODE IMPLEMENTATION STRATEGY

## G.1 TECHNOLOGY COMPARISON (recommended per requirement)

| Requirement | Best tech | Avoid | Reason |
|---|---|---|---|
| Procedural 2D character + cinematic frame | **Canvas 2D** + JS | — | Deterministic, inspectable, no assets, Claude can QA numerically |
| Vector/illustrative scenes, scalable UI | **SVG** + JS | — | Crisp, animatable, easy to diff |
| Stylized 3D characters, morph faces | **Three.js + glTF** | hand-rolled WebGL | Skeletal + morph (research/04), AnimationMixer |
| Custom skin/shader looks | **GLSL / WGSL** | — | SSS separable blur (research/08) |
| Crowds, particles, compute physics | **WebGPU + TSL** | CPU loops | 200k obj @60fps vs 15k @20fps (research/07, Galante) |
| Physics (cloth, rigid) | **Verlet / cannon-es / rapier** | none | drape + collision |
| Audio (no asset files) | **Web Audio API** | external files | synth tones/noise (research/09) |
| App shell / UI | **HTML + CSS (inline)** | CDNs in artifacts | CSP (research/07) |

**Do NOT use every technology.** Recommended stack:
- **Prototype / QA / rapid iteration:** Canvas 2D + SVG + Web Audio (self-contained, Claude-testable).
- **Final film (stylized 3D):** Three.js (WebGL2 default, WebGPU optional) + glTF chars + GLSL SSS + Verlet cloth + Web Audio.
- **Heavy simulation:** WebGPU + TSL as a swappable backend behind a `Renderer` interface.

---

## G.2 MODULAR ARCHITECTURE (separation of concerns)

```
src/
  data/
    story.js          // raw prose + logline
    blueprint.js      // compiled-structured blueprint (F.3 schema)
  core/
    compile.js        // story→blueprint→timeline (F.4)
    schema.js         // validation of blueprint
    timeline.js       // absolute-time track merger + reaction links
    director.js       // decision intelligence (C.8, H)
  characters/
    rig2d.js          // procedural 2D head/body from params (Vellum proportions)
    facs.js           // AU vector → vertex/feature deformation
    bodyModel.js      // body param vector → pose
    profile.js        // per-character facialProfile/bodyProfile (D.5)
  camera/
    cameraSystem.js   // shot size→distance, angle, move, lens (C)
    continuity.js     // 180°/30°/eyeline/axis validation (C.6)
  lighting/
    lightRig.js       // 3-point + Vellum kicker (Rule 6)
    grade.js          // Ash&Accent color (Rule 7) + S-curve + grain
  render/
    renderer2d.js     // Canvas2D renderer (prototype)
    renderer3d.js     // Three.js renderer (final) — same interface
    sss.js            // GLSL separable SSSS pass (research/08)
    filament.js       // drifting-filament motif (Rule 12)
  audio/
    audioEngine.js    // Web Audio 5-layer synth (research/09)
    soundMap.js       // blueprint→audio events
  qa/
    qaRunner.js       // runs all checks (J)
    checks/           // axis,30°,lens,eyeline,asset,anatomy,timing,lighting
  app/
    index.html        // runs the film
    player.js         // frame loop, timeline playback
```

**Interface contract:** `Renderer.renderFrame(film, timeSec)` returns a frame (Canvas or WebGL context). Both `renderer2d` and `renderer3d` implement it → swappable (satisfies "don't blindly use one tech").

---

## G.3 DATA FLOW (no freeform at runtime)

```
blueprint (data)
  → compile() → timeline (data) + qa pre-checks
  → director.decide() fills any under-specified shot with justified choices
  → renderer.renderFrame(film, t) per frame
  → qaRunner.inspect(frames) post-render
```

Everything is **data → deterministic transform → pixels**. Claude validates the *data* headlessly (Node), which is the key to "never trust compiles."

---

## G.4 CLAUDE'S CODE WORKFLOW (generate → test → debug)

1. **Write data first.** Blueprint JSON before any render code. Validate with `schema.js`.
2. **Write pure modules.** Each module is a pure function of its inputs (rig, camera, light, grade). No hidden state.
3. **Write a Node test harness.** `node qa/qaRunner.js films/theLighthouseKeeper.js` runs all checks without a browser. This is how Claude "sees" correctness.
4. **Render to deterministic frames.** Renderer seeds RNG; same input → same pixels. Enables frame diffing.
5. **Inspect.** Export N frames (e.g., every 0.5s) as PNG/data-URI; Claude or human compares; QA asserts numeric properties (e.g., "subject brightness within key ratio", "no NaN in positions").
6. **Fix & re-run.** Until all gates green.

---

## G.5 WHY THIS ARCHITECTURE PREVENTS THE BRIEF'S FAILURE MODES

| Failure (brief §9) | Architectural guard |
|---|---|
| Appearance changes between shots | `profile.js` + asset registry (I); character state read from registry each frame |
| Inconsistent faces/proportions | Vellum constants (B) global; `facs.js` deterministic |
| Floating objects | physics/anchor checks (J) |
| Incorrect anatomy | proportion law enforced in `rig2d`/`rig3d` |
| Unnatural expressions | FACS + duration model (D/E) |
| Mechanical movement | arcs + ease mandated (E.7) |
| Broken perspective | camera math validated (C) |
| Camera clipping | collision clamp in QA (J) |
| Lighting inconsistency | per-scene key direction locked (continuity) |
| Physics errors | Verlet stability checks |
| Timing errors | duration model + reaction links (E.4) |
| Scene discontinuity | continuity bible + axis/eyeline checks |
| Missing objects | asset registry presence check |
| Wrong layering | z-order rules per shot |
| Frame-rate problems | fixed timestep accumulator in player |
| Rendering artifacts | deterministic seed + artifact scan |
| Broken transitions | transition schema (E.6) |
| Audio sync errors | soundMap frame-locked to timeline |

---

## G.6 THREE.JS / WEBGPU SPECIFICS (verified guards)

- Use **quaternions + slerp**, not Euler (avoids 90° flips) [38][40].
- `AnimationMixer` overwrites bones each frame → manual bone edits AFTER `mixer.update(delta)` [38][40].
- Normalize skinned scale: `model.scale.multiplyScalar(targetH/size.y); position.y -= box.min.y` using `Box3.setFromObject(model, true)` [40].
- Twist bone for candy-wrapper fix [38].
- For WebGPU: prefer TSL/InstancedMesh over per-object CPU loops [44]; expect async errors [46].
- SSS: separable blur on DIFFUSE only, bilateral depth weight, per-channel vec3 (red wider) [49][50].

---

## G.7 REFERENCES
[38][39][40][41][42] Three.js; [43][44][45][46][47] WebGPU; [48][49][50][51][52] SSS; [58][59][60][61][62] Claude artifacts. See `A_research_findings.md`.
