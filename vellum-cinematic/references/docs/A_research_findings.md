# A. RESEARCH FINDINGS & REFERENCES

This document consolidates the evidence base. Each finding is tagged **[VERIFIED]** (from a cited source) or **[ARTISTIC]** (a craft recommendation derived from verified principles). Limitations are stated explicitly. All source URLs are listed at the end.

---

## A.1 FACIAL EXPRESSION SCIENCE (FACS)

**[VERIFIED]** The Facial Action Coding System (Ekman & Friesen 1978; revised Ekman, Friesen & Hager 2002) decomposes facial movement into **Action Units (AUs)** based on muscle contraction. ~27–30 facial AUs (9 upper-face, 18 lower-face in 2002). Intensity coded **A–E** (trace → maximum). FACS is **descriptive, not interpretive** — emotion interpretation lives in EMFACS/FACSAID, not in FACS itself. [1][2][3][4][5]

**[VERIFIED]** Key AUs used throughout this system: AU1 inner brow raise, AU2 outer brow raise, AU4 brow lowerer, AU5 upper lid raise, AU6 cheek raiser (Duchenne smile marker), AU7 lid tightener, AU9 nose wrinkle, AU10 upper lip raise, AU12 lip corner puller, AU15 lip corner depressor, AU17 chin raiser, AU20 lip stretcher, AU23 lip tightener, AU24 lip pressor, AU25 lips part, AU26 jaw drop, AU45 blink. [1][5]

**[VERIFIED]** AU combinations can be **additive** (AU1+2 = surprise/brow-flash) or **non-additive** (modify each other's appearance). [3]

**[ARTISTIC→VERIFIED BRIDGE]** We treat AUs as the rig parameter vocabulary: each AU is a 0–1 (or A–E mapped) driving value. Expressions become AU vectors, giving anatomy-based control instead of "make him sad." This is the standard practice in facial animation (ARKit 52 blendshapes map to AUs). [3][research/04]

---

## A.2 ANIMATION PRINCIPLES

**[VERIFIED]** Disney's 12 principles (Thomas & Johnston, *The Illusion of Life*, 1981): Squash/Stretch (volume preserved), Anticipation, Staging, Straight-ahead vs Pose-to-pose, Follow-through/Overlapping, Slow-in/Slow-out, Arcs, Secondary action, Timing/Spacing, Exaggeration, Solid drawing, Appeal. [6][7][8]

**[VERIFIED]** Lasseter (1987) translated them to CG: timing, anticipation, staging, follow-through/overlap, exaggeration, secondary action survive intact; squash/stretch, ease, arcs, appeal, straight-ahead/pose-to-pose keep meaning but change application; Solid Drawing drops (no "lever" in CG, handled by rigs). [7]

**[VERIFIED]** "Moving Hold": hold a pose 8–16 frames but drift between two slightly different versions to avoid the pose going dead. [7]

**[ARTISTIC]** We enforce arcs via Bézier interpolation (never linear lerp of endpoints), ease via cubic functions, follow-through via damped-spring child transforms.

---

## A.3 CINEMATOGRAPHY — LENS, LIGHT, CAMERA

**[VERIFIED]** Focal length controls perspective via **camera distance**, not the lens alone. Wide (<35mm) exaggerates depth, close to face distorts; normal (35–58mm) ≈ human eye; telephoto (85mm+) compresses, flatters, isolates. [9][10][11][12]

**[VERIFIED]** Depth of field: shallower with wider aperture, longer focal length, closer subject, larger sensor. *Her* (2013) uses shallow DOF for loneliness; *Citizen Kane* (1941) uses deep focus for power/relationship clarity. [10][12]

**[VERIFIED]** Director signature focal lengths: Hitchcock ≈ 50mm (next-door realism); Spielberg ≈ 21mm (vast, abstract). Consistency of focal length builds a visual identity. [9]

**[VERIFIED]** Three-point lighting: key ~45° off axis / ~45° above; fill opposite, dim (25–50% of key), reflected or soft; back/rim behind, 50–100% of key, flagged off lens. Key-to-fill ratios: 2:1 soft, 4:1 defined, 8:1 dramatic, 16:1+ noir. Hard = small source + crisp shadows; soft = large/close/diffused. Inverse-square: 2× distance = −2 stops. One color temperature per shot; mixed temps = unfixable skin split. [13][14][15][16][17]

**[VERIFIED]** Camera moves need a reason. Dolly = real travel + parallax (immersion); zoom = focal change, flattens (observation). Dolly-zoom (Vertigo) keeps subject size, stretches background. Pan/tilt from a fixed head; track/truck = travel parallel; arc = curve around; crane/jib = vertical; handheld = immediacy/chaos; Steadicam/gimbal = smooth freedom. [18][19][20][21][22]

**[VERIFIED]** Lighting can encode character traits: a "leader" = low angle + center frame + wider lens pushed in; "compassionate" = flatter 2:1 ratio + warm hues; "selfless" = more headroom + deeper DOF; "endurance" = low angle + subtle boom up/down. [9]

---

## A.4 COLOR SCIENCE & GRADING

**[VERIFIED]** Teal-and-orange is the dominant Hollywood complementary scheme (peaked ~2007–2012). Mechanism: skin sits in the orange band on the vectorscope (~11 o'clock); teal is its complement, so pushing shadows/background toward teal separates the subject. Named by Todd Miro (2010). [23][24][25][26][27]

**[VERIFIED]** Skin-tone line: narrow hue band center→~11 o'clock; melanin changes saturation/luminance, not hue. Target reference. [27]

**[VERIFIED]** Film look: lift blacks off zero (shadows ~3–8%, not pure black), shadow color bias (slight cool/teal), controlled highlight saturation, S-curve contrast, grain/halation last. LUTs only after exposure/white-balance correction, at 60–80% intensity. [23][24][25]

**[VERIFIED—AND OUR DEVIATION]** Generic teal/orange is exactly the "typical AI cinematic" look the brief forbids. We therefore use **Ash & Accent** (Rule 7): analogous desaturated world + one per-beat accent, separating by luminance/backlight rather than the teal/orange hue split. This is a documented, intentional deviation from the cliché, informed by [27]'s "use analogous palette / separate with value not color" recommendation. [27]

---

## A.5 BODY LANGUAGE & NONVERBAL COMMUNICATION

**[VERIFIED]** Nonverbal = expression + posture + gesture + gaze + proxemics + autonomic. Read as "more honest" than words when they conflict. Mehrabian's ~93% figure applies to *emotional* content only (not universal). [28][29][30]

**[VERIFIED]** Ekman: 6 universal emotions recognized cross-culturally (anger, fear, disgust, happiness, sadness, surprise); often a 7th (contempt). Brain reads facial emotion in ~200 ms. [28][29][31]

**[VERIFIED—IMPORTANT CAVEAT]** Micro-expressions (1/25–1/5 s) are NOT reliable deception indicators; METT training showed no better than chance; they are ~2% of facial movements. We use them as *accents*, not proof. Gaze aversion is **not** diagnostic of lying (Vrij; 80%+ deception researchers agree). [29][30][31]

**[VERIFIED]** Clusters: read ≥3 thematically-related cues triggered by a stimulus; establish a per-person **baseline**; deviations = meaning. Pupils dilate involuntarily with interest/arousal (Hess) — code as autonomic accent. Rapid blink = stress. Shoulder raise = uncertainty; tense raised shoulders = defensiveness; physical contraction (rounded shoulders, caved chest) = insecure/ashamed. Forward lean = interest; crossed arms = context-dependent (NOT deterministic). [28][29][30][31][32]

---

## A.6 EDITING & CONTINUITY

**[VERIFIED]** Continuity editing minimizes viewer confusion about where/when. **180° rule**: camera stays on one side of the axis of action → consistent screen direction. Crossing ("jumping the line") scrambles orientation and cannot be fixed in edit. **30° rule**: adjacent shots need ≥30° angle change or noticeable size change, else jump cut. **Eyeline match**: consistent off-camera gaze so singles cut together. **Match on action**: one continuous action bridges the cut. **Shot-reverse-shot**: standard dialogue coverage; closer shot = more sympathy (Mackendrick). Deakins uses wide lens for S/R (exaggerate faces); Greengrass uses long lens (voyeurism). [33][34][35][36][37]

**[VERIFIED]** Continuity types to guard: props/wardrobe, eyeline, movement/direction, action, lighting. [35]

---

## A.7 TECHNOLOGY — THREE.JS / WEBGL / WEBGPU / SHADERS

**[VERIFIED]** Skeletal animation: bones + ≤4 vertex weights; vertex shader blends per frame. glTF carries skins + clips; three.js `AnimationMixer` crossfades. **Candy-wrapper** collapse past 90° twist → fix with a twist bone. Retargeting needs matching bone names/proportions. Skinned `Box3` must use `precise=true`; normalize scale `model.scale.multiplyScalar(targetH/size.y)`, then `position.y -= box.min.y`. Use quaternions (slerp), not Euler. Manual bone edits AFTER `mixer.update`. [38][39][40][41]

**[VERIFIED]** Morph targets / blendshapes for faces; real productions use skeleton + morph together. ARKit = 52 blendshapes. three.js: `morphTargetDictionary`, `morphTargetInfluences[index]` 0–1. [38][39][42]

**[VERIFIED]** WebGL2: GLSL, vertex+fragment shaders, no compute pipeline, global state (error-prone). WebGPU: WGSL, compute shaders, stateless pipelines, async error handling, storage buffers (128MB+ vs 64KB uniform). Benchmarks: WebGPU 3–8× faster at 2048²+ matrices; for small inputs WebGL can be faster due to lower setup overhead. Browser support 2025: Chrome 113+ default; Firefox Nightly flag; Safari TP. [43][44][45][46][47]

**[VERIFIED]** Practical gain example (Galante 2026): naive WebGL updating 15k objects on CPU → ~20–30 fps, 98% CPU; WebGPU+TSL single InstancedMesh → 200k+ objects at locked 60 fps, <2% CPU. Conclusion: stop animating via CPU loops; embrace instancing + GPU-side logic (TSL). [44]

**[VERIFIED]** SSS: skin is multi-layer translucent; needs ≥3 layers for realism (d'Eon & Luebke 2007). Separable SSSS blur (H+V passes) with per-channel vec3 weights (red scatters farther), bilateral depth weighting to avoid haloing, blur DIFFUSE only (specular after). Thickness/depth approach for translucency; Fresnel modulates skin specular (reflective at grazing). [48][49][50][51][52]

---

## A.8 SOUND DESIGN

**[VERIFIED]** Five-layer mix: Dialogue (−12 dBFS avg, center, room tone under every edit), Ambience/room tone (−30 to −35 dBFS; record 30–60s per location; loop continuously; automate), SFX (−18 to −12 dBFS peaks), Foley (custom sync: footsteps, cloth, props; sync tighter than life for tension), Music (under dialogue −24 to −28 dBFS). [53][54][55][56][57]

**[VERIFIED]** Diegetic (in-world) vs Non-diegetic (audience only) vs Trans-diegetic (blurs, e.g., watch→score). **Non-diegetic silence** is powerful (Bresson: "soundtrack invented silence"); use sparingly; silence only noticed when surrounded by sound. Sub-bass 20–80Hz = tension (felt, not heard); Shepard tone (Nolan/Dunkirk) = perpetual ascending panic. Dynamic range essential. [53][54][55][56][57]

---

## A.9 CLAUDE'S CAPABILITIES & LIMITS

**[VERIFIED]** Claude Artifacts render HTML/SVG/React/code live; **hard constraints**: no external requests (CSP), no backend, single page, .html/.htm/.md only, 16 MiB limit, inline everything, images as data URIs. `window.claude.complete()` (2025) lets artifacts call Claude; persistent storage 20MB text-only. [58][59][60][61][62]

**[VERIFIED—CRITICAL]** Claude writes **code, not pixels**. It cannot "see" rendered output by default. Therefore the system must: (a) make intent explicit as inspectable data, (b) include a **headless QA harness** (Node) Claude can run to validate continuity/asset/timing without visuals, (c) emit deterministic frames a test can assert against. **Never trust that code is correct because it compiles.** [derived from 58–62 + engineering practice]

---

## A.10 LIMITATIONS (stated honestly)

1. **No photoreal guarantee.** Vellum is stylized realism. We do not claim human-indistinguishable output.
2. **Claude cannot self-view rendered pixels** without an artifact/image-return path; QA depends on deterministic data + numeric frame assertions + (where available) human/Claude image inspection of exported frames.
3. **Procedural characters without assets** (our default to avoid binary dependencies) are necessarily stylized; photoreal faces require imported rigged glTF + morph targets, which we support via the architecture but do not bundle.
4. **WebGPU availability** varies by browser; we default to WebGL2 for portability and architect a swappable backend.
5. **Audio** in artifacts cannot load external files; we synthesize procedurally via Web Audio (tones, filtered noise, envelopes).

---

## A.11 SOURCE LINKS

[1] https://en.wikipedia.org/wiki/Facial_Action_Coding_System
[2] https://www.paulekman.com/facial-action-coding-system/
[3] http://www.jeffcohn.net/wp-content/uploads/2020/01/Cohn-chapter-2007.pdf
[4] https://noldus.com/.../facereader-and-the-facial-action-coding-system-facs
[5] https://local.psy.miami.edu/.../FACSChapter_SAGEEncyclopedia.pdf
[6] https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation
[7] https://sceneos.io/kb/twelve-principles-of-animation/
[8] https://www.mythstudio.co.uk/glossary/12-principles-of-animation
[9] https://www.filmmakersacademy.com/depth-of-field-emotion/
[10] https://howtofilmschool.com/cinematography-basics-10-things-every-beginner-should-know/
[11] https://www.adorama.com/alc/language-of-lenses-in-cinematography/
[12] https://www.filmburst.com/blog/cinematography-basics/
[13] https://www.filmmakingcentral.com/three-point-lighting-setup-diagram-examples
[14] https://www.jmltechstudios.com/blog/three-point-lighting-guide
[15] https://martech.zone/how-to-setup-3-point-lighting/
[16] https://evelize.com/blog/how-to-use-3-point-lighting-videos
[17] https://exportlab.io/blog/three-point-lighting
[18] https://www.apovedam.com/en/free-video-editing-course/camera-movements.html
[19] https://www.filmmakingcentral.com/mastering-camera-movements-in-cinematography
[20] https://coltconcepts.com/video/cinematic-camera-movements
[21] https://www.broadway.org.uk/.../The%20'Grammar'%20of%20Television%20and%20Film.pdf
[22] http://sekmome.weebly.com/grammar-of-the-film-2.html
[23] https://djordanmedia.com/blogs/news/cinematic-color-grading
[24] https://presetcurator.com/teal-and-orange-lut/
[25] https://leumos.ai/blog/cinematic-color-grading
[26] https://pacinghouse.com/guides/cinematic-color-grading-davinci-resolve/
[27] https://www.dfirentals.com/news/why-do-movies-look-orange-and-teal-color-grading
[28] https://psychology.town/general/decoding-non-verbal-cues-social-interactions/
[29] https://psychology.town/general/detecting-deception-non-verbal-cues/
[30] https://darkpsychology.eu/body-language-and-manipulation/
[31] https://coldreading.io/book/appendices/body-language-signals
[32] https://www.rd.com/article/body-language/
[33] https://open.library.okstate.edu/introfilmtv/part/editing/
[34] https://purrlearn.com/en/guide/film-aesthetics/continuity-editing
[35] https://www.apovedam.com/en/free-video-editing-course/180-degree-rule-and-continuity.html
[36] https://www.backstage.com/magazine/article/what-is-shot-reverse-shot-film-examples-75550/
[37] https://en.wikipedia.org/wiki/Eyeline_match
[38] https://jargon-buster.sivaram.dev/3d-webgl/rigging-skinning-skeletal-animation/
[39] https://discourse.threejs.org/t/driving-a-smile-with-one-slider-on-a-free-rigged-glb/98395
[40] https://threejsresources.com/guides/character-models
[41] https://www.packtpub.com/en-ca/learning/how-to-tutorials/mesh-animation
[42] https://examplejavascript.com/three/skinnedmesh/
[43] https://dl.acm.org/doi/10.1145/3730567.3764504
[44] https://gjgalante.medium.com/webgl-vs-webgpu-the-performance-gap-fbd121fb221a
[45] https://www.sitepoint.com/webgpu-vs-webgl-inference-benchmarks/
[46] https://developer.chrome.com/docs/web-platform/webgpu/from-webgl-to-webgpu
[47] https://www.figma.com/blog/figma-rendering-powered-by-webgpu/
[48] https://forum.cocosengine.org/t/tutorial-cocos-creator-practical-and-cost-effective-rendering-character-skin/54774
[49] https://salivity.github.io/glsl/article/glsl-separable-subsurface-scattering-blur-kernel
[50] https://dqlin.xyz/tech/2016/12/02/03_sss/
[51] https://echoesofsomewhere.com/2023/10/16/sub-surface-scattering/
[52] https://www.derschmale.com/2011/04/22/subsurface-scattering-and-advanced-skin-rendering-in-away3d-4-0-broomstick/
[53] https://onshow.iadt.ie/.../Diegetic%20and%20Non-Diegetic%20Sound%20Effects%20in%20Film.pdf
[54] https://web2ds.net/m08.html
[55] https://www.buddisystems.com/blog/sound-design-beyond-just-dialogue-and-music
[56] https://www.canonoutsideofauto.ca/2025/04/21/cinematic-sound-design/
[57] https://authory.com/RhondaFletcher/a/Sound-Design-as-Storytelling-...
[58] https://aiwiki.ai/wiki/claude_artifacts
[59] https://learnllm.nl/en/knowledge-base/claude-guide/claude-artifacts/
[60] https://code.claude.com/docs/en/artifacts
[61] https://claudefa.st/blog/guide/mechanics/claude-code-artifacts
[62] https://www.eesel.ai/blog/what-are-claude-code-artifacts
