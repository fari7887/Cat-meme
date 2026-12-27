# B. ORIGINAL VISUAL IDENTITY & DESIGN PHILOSOPHY

## The Vellum System — "Substrate Realism for Code-Driven Cinema"

### Naming & positioning

We name the system **VELLUM** (from *vellum*, the fine layered parchment used for manuscripts): a surface that is soft, tactile, slightly warm underneath, and structured by light rather than line. The working subtitle is **Substrate Realism** — a look that is grounded in realistic anatomy, physics, and cinematography, but rendered through a deliberately restrained, layered, light-defined substrate that reads as *authored*, not photographed and not cartoonish.

> **Honest positioning:** We do not claim Vellum is wholly unprecedented. Real-time stylized realism (e.g., *Spider-Man: Into the Spider-Verse*'s "halfway between comic and film" look, *Arcane*'s painterly 3D, *The Missing Link*'s layered soft-surface puppetry, and game studios' "stylized PBR" such as *Guerrilla's Horizon* or *Studio Ghibli's* background realism) all explore the band between realism and stylization. Vellum's originality is the **specific, coherent combination** of twelve fixed rules below, the **FACS-as-rig-parameters** performance model, the **"Ash & Accent" per-beat palette**, the **earned-movement camera grammar**, and the **drifting-filament motif** — applied consistently across unrelated stories. Prior art informs it; the combination is ours.

### Design intention

Vellum is built to answer one question per frame: *"What does this moment feel like, and how do we make the image carry that feeling without telling the viewer?"* It favors:
- **Restraint over spectacle.** The image is quiet until the story earns noise.
- **Light as structure.** Form is defined by the key + the signature kicker, not by outlines.
- **Warmth under cool.** Skin and intimate objects glow from within; the world is temperate and slightly desaturated.
- **Continuity of identity.** The same 12 rules govern a romance, a thriller, and a fable, so the studio "signature" is recognizable.

---

## THE TWELVE FIXED RULES OF VELLUM

### Rule 1 — Proportion Law ("7.5-head restrained")
- Figures use a **7.5-head** total height (vs. 8 for heroic, 6.5 for cute), reading as adult and grounded.
- **Neck elongation 1.15×** the nominal anatomical length — a subtle elegance that signals "authored" without distorting.
- **Shoulder width = 2.2 head-widths** (not 2.5 heroic, not 1.8 frail).
- **Hands slightly large (1.05×)** relative to forearm — expressive, readable in close-up.
- **Limb taper** follows a quadratic (not linear) curve so joints read as volume, not tubes.
- *Why:* generic 3D characters default to 7-head heroic or 8-head fashion; 7.5 + neck rule is the recognizable Vellum silhouette.

### Rule 2 — The Quiet Eye
- Iris rendered at **0.82× the visible eye opening** (never fills the socket → avoids "shocked/cartoon" look).
- **Soft limbal ring** (subtle darkening at iris edge) for realism; no hard anime ring.
- **Sclera is not pure white** — a faint warm-gray (#E8E2DA-ish) with a cool shadow on the far side.
- **Blink duration 140–180 ms**, plus frequent **micro-blinks** (single-frame lid flicker) to convey thought/processing.
- *Why:* big round eyes + full iris = the "plastic/fake" tell the brief explicitly forbids.

### Rule 3 — Vellum Subsurface (skin)
- A **stylized, cheap, controllable** subsurface: warm amber scatter **only on thin edges** — ear rim, nose wing, lower lip, fingertips, eyelid — via a thickness mask × Fresnel.
- Ambient fill is **cool** (blue-gray) so the warm scatter reads as life, not as uniform pink.
- **No uniform pink SSS** (the plastic look). The scatter is localized and low-intensity (0.15–0.35 of local light).
- In 2D prototype: emulate with radial warm gradients on thin edges + soft wrap shading (half-Lambert).
- In 3D: separable SSSS blur (screen-space) or pre-integrated SSS, with Vellum's amber scatter color, specular via Fresnel.

### Rule 4 — Material: Matte Micro-Porous
- Surfaces are **matte with micro-porosity**: roughness 0.6–0.85 for skin, fabric 0.7–0.9, stone 0.5–0.7.
- **No specular sheen on skin** except a Fresnel rim at grazing angles.
- Textiles use **light drape simulation** (Verlet/constraint) with soft self-shadow; cloth does not stick to the body.
- *Why:* glossy "plastic" skin is the most common AI-generated tell. Matte + localized subsurface fixes it.

### Rule 5 — Environment: Negative Architecture
- Spaces are defined by **light and void**, not clutter. A room is "three lit planes and a shadow."
- **One motivated practical light source** per environment (window, lamp, fire) that justifies the key.
- Negative space (empty frame area) is composed deliberately — usually 30–50% of frame is calm.
- *Why:* generic AI scenes fill every pixel; restraint is the signature.

### Rule 6 — Lighting Signature: The Vellum Kicker
- **Key of Intention:** motivated, 40–50° off axis, 35–50° above eye line, soft (large source).
- **The Vellum Kicker:** a **thin rim light at ~150° behind the subject**, fixed **hue per film** (e.g., sodium amber `#FFB347`-leaning, or cold cyan `#7FD4E0`), intensity **0.4–0.7× of key**.
- The kicker is the **recognizable signature** — present in nearly every shot, like a maker's mark.
- **Key-to-fill ratio** is chosen per emotional beat (see Rule 11 / Handbook C), not fixed.

### Rule 7 — Color: Ash & Accent (per-beat palette)
- **World = Ash:** desaturated, slightly warm-neutral base (skin tones, stone, cloth in the `#9a8f80`–`#c9bfb0` family; shadows tilted cool-gray).
- **One saturated Accent per emotional beat**, introduced deliberately: a red thread, a blue window, a amber lamp. The accent is the emotional index.
- **Explicitly avoid** the default teal/orange cliché. If a cool/warm split is used, it is derived from the film's own accent, not from a generic LUT.
- Skin vector is **protected** on the vectorscope (kept on the skin-tone line) so grading never turns faces green/cyan.

### Rule 8 — Depth: Backlight Separation, not Bokeh
- Baseline is **deep focus**; subject separation comes from **backlight + negative fill**, not from smeared shallow DOF.
- Shallow DOF, when used, is **motivated** (intimacy = slight soft, 1–2 stops), never a constant "cinematic blur."
- *Why:* permanent shallow DOF is the other great AI tell. Vellum separates by light, which is harder and more distinctive.

### Rule 9 — Motion: The Held Breath
- Actions are punctuated by **200–500 ms beats of stillness** ("held breath") — the moment after a realization, before speaking.
- **Arcs always** (no straight-line motion except mechanical objects).
- **Weight** via slow-in/slow-out; heavier characters accelerate/decelerate more.
- **Secondary lag:** hair, cloth, sleeve, and loose objects lag the body by **1–2 frames** with damped spring.
- *Why:* constant fluid motion reads as "rendered"; punctuation reads as "directed."

### Rule 10 — Camera Grammar: Earned Movement
- **Camera is still unless a story reason exists** (reveal, approach an emotion, follow a glance).
- Recurring **"settle" move:** a tiny dolly-in (2–4%) on a realization or a held breath.
- **No unmotivated whip/pan.** A pan must connect two things or sweep a space with intent.
- *Why:* random camera movement is the brief's explicit anti-pattern.

### Rule 11 — Editing: The Negative Cut
- **Cut on the breath** (exhalation) or on the frame *before* the expected cut — leaving a reaction to breathe.
- **Measured rhythm:** wide→close as intensity rises; sudden early close-up = emphasis.
- Let reactions play; do not cut them off.
- *Why:* cutting on the beat (action) kills subtext; cutting on the breath preserves it.

### Rule 12 — Symbolism: The Drifting Filament & Thresholds
- A recurring **drifting filament** — a single slow particle of dust/ash/light — appears at threshold moments (decisions, loss, awakening). It is the visual leitmotif.
- **Thresholds** (doorways, windows, doorways-of-light) are the primary transition device between scenes/states.
- Handled via a small motif system so it stays consistent, not random.

---

## TECHNICAL SPECIFICATION TABLE (Vellum constants)

| Parameter | Vellum value | Notes |
|---|---|---|
| Figure height | 7.5 heads | Rule 1 |
| Neck length | 1.15× nominal | Rule 1 |
| Shoulder width | 2.2 head-widths | Rule 1 |
| Hand size | 1.05× forearm-relative | Rule 1 |
| Iris/opening | 0.82 | Rule 2 |
| Blink duration | 140–180 ms | Rule 2 |
| Micro-blink | 1 frame, 12–20% frequency during thought | Rule 2 |
| Skin roughness | 0.6–0.85 | Rule 4 |
| Subsurface scatter | amber, thin-edge only, 0.15–0.35× | Rule 3 |
| Ambient fill temp | cool blue-gray | Rule 3 |
| Kicker angle | ~150° behind | Rule 6 |
| Kicker intensity | 0.4–0.7× key | Rule 6 |
| Key angle | 40–50° off, 35–50° above | Rule 6 |
| World palette | Ash (desat warm-neutral) | Rule 7 |
| Accent | 1 per emotional beat | Rule 7 |
| DOF baseline | deep focus | Rule 8 |
| Held-breath pause | 200–500 ms | Rule 9 |
| Secondary lag | 1–2 frames, damped | Rule 9 |
| Camera | still unless earned | Rule 10 |
| Edit | cut on breath | Rule 11 |

---

## HOW VELLUM STAYS CONSISTENT ACROSS STORIES

The **Vellum Constants** above are global. Per-film overrides are **narrow and intentional**:
- `kickerHue` (one fixed hue per film)
- `accentPalette` (the film's allowed accent colors)
- `worldAsh` (the film's specific desaturated base)
- `proportionTweaks` (e.g., a frail elder gets shoulder 1.9×, not 2.2× — a *documented* deviation in the character bible)

Everything else is locked. A viewer should recognize "a Vellum film" whether the story is a war drama or a children's fable.

---

## VELLUM vs THE FORBIDDEN LOOKS (explicit)

| Forbidden (brief) | Vellum answer |
|---|---|
| Generic Pixar-like | 7.5-head restrained + matte porous + quiet eye (not big-eyed cute) |
| Generic anime | realistic iris ratio, no hard limbal ring, no cel outline |
| Ordinary 2D cartoon | subsurface + light-defined form + photographic camera grammar |
| Typical AI cinematic | ash palette + accent (not teal/orange), backlight separation (not bokeh) |
| Random art-style mash | 12 fixed rules; no ad-hoc style mixing |
| Unmotivated camera | earned-movement grammar |
| Plastic faces | matte + localized subsurface + quiet eye |
| Unnatural movement | arcs + held-breath + secondary lag |

---

## IMPLEMENTATION NOTE (honesty about limits)

- Vellum in **2D prototype** (Canvas): proportions, quiet eye, ash/accent, kicker glow, held-breath timing, drifting filament are all directly achievable. True subsurface is *approximated* with gradients; we label it "stylized SSS."
- Vellum in **3D/WebGPU**: full SSSS, Verlet cloth, real backlight separation are achievable with the shader approach in `research/08_shaders_skin.md`. We recommend 3D for final films; 2D for rapid prototyping and for Claude's own QA (deterministic, inspectable frames).
- **We do not claim photoreal.** Vellum is stylized realism by design.
