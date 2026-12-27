# Research Wave 4: GLSL Skin / Subsurface Scattering & Shader Approach (verified)

## SSS FUNDAMENTALS (verified)
Sources: Cocos forums; glsl-separable-SSS; Daqi's PBR blog; Echoes of Somewhere; Der Schmale / Away3D.

- Skin is a **translucent, multi-layer** material (thin oily layer, epidermis, dermis). Single-surface shading looks "clay-like"/harsh (d'Eon & Luebke 2007: ≥3 layers needed).
- Light enters skin, scatters internally, exits elsewhere → softens diffuse, "bleeds" through thin regions (ears, nose, fingers).
- BSSRDF (Jensen 2001 dipole diffusion) is the physically correct model; d'Eon 2007 fit 6 Gaussians per RGB channel to approximate 3-layer profile.
- **Red scatters farther than green/blue** in human skin → chromatic scattering weights (vec3 kernel weights).

## PRACTICAL REAL-TIME METHODS (verified, code-level)
1. **Separable SSSS blur (screen-space)** [glsl-separable-SSS]: blur the DIRECT DIFFUSE buffer in 2 passes (H then V). Steps:
   - Project world-space scatter radius R to screen: Δuv = (R * FOVscale / Depth) * Dir.
   - 7-sample symmetric kernel with **per-channel vec3 weights** (red wider).
   - **Bilateral depth weighting** (`clamp(1 - depthDiff*corr, 0,1)`) prevents haloing across silhouettes.
   - Only blur DIFFUSE; apply specular & AO after, else plastic look.
   - Optional translucency mask texture to clamp/widen kernel on nostrils/earlobes.
2. **Thickness/translucency depth approach** [Der Schmale, Echoes]: render depth from light's POV; thickness = difference → mix scatter color (thin) vs base (thick). Fresnel modulates specular (skin more reflective at grazing angles).
3. **Pre-integrated SSS** [Penner & Borshukov 2011]: local pixel shader; curvature + N·L LUT; blur normal map per channel for bump scattering. No extra passes.
4. **Fresnel specular** on skin: reflectivity rises at shallow view angles → strong highlights only at grazing.

## OUR SYSTEM'S RENDERING STANCE
- We do NOT promise photoreal skin. Our original visual language deliberately uses a **stylized subsurface approximation**: a cheap, art-directed "inner glow" — a warm rim/translucency term on thin features (ears, nose, lower lip, fingers) via a thickness mask + Fresnel, plus soft diffuse wrap lighting (half-Lambert). This is verifiable, controllable, and matches a stylized-but-cinematic identity (NOT plastic).
- In the 2D prototype we emulate with radial gradients (warm translucent glow on thin edges) + soft shadow shaping.
- In a 3D/WebGPU build we implement method #1 (separable SSSS) or #3 (pre-integrated) as a post/forward pass, with our palette's warm scatter color (not generic pink).

## SHADER STACK RECOMMENDATION
- WebGL2 + GLSL: standard, universal support, sufficient for our needs (forward + one SSS post pass).
- WebGPU + WGSL/TSL: use when scene scales (crowds, particles, compute-driven physics). 200k+ objects at 60fps vs 15k at 20fps (Galante 2026 benchmark). TSL lets us write GPU logic in JS.
- Decision: default WebGL2 for portability; architect renderer behind an interface so a WebGPU backend can drop in.
