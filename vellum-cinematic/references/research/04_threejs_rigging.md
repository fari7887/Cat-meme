# Research Wave 2: Three.js / WebGL Rigging & Animation (verified)

## SKELETAL ANIMATION (source: Jargon Buster, ThreeDee, Three.js forum, threejsresources)
- Bones inside mesh; each vertex weighted to ≤4 bones. Animating skeleton bends skin.
- **Rigging** = armature (hierarchy of bones) + IK handles. **Skinning** = vertex weights (weight painting), ≤4 influences, weights normalize to 1.
- **Skeletal animation** = keyframe bone transforms; vertex shader blends by weights every frame. Cost: bone matrix palette per frame + weighted matrix mults per vertex (cheap but non-zero).
- glTF carries skins + animation clips. three.js: `GLTFLoader` → `AnimationMixer` → `clipAction(name)` → `fadeIn/fadeOut(0.3)` crossfades.
- **Candy-wrapper collapse**: linear blend skinning pinches wrist/forearm past 90° twist. Fix: twist bone taking half the rotation.
- Retargeting only works if bone names/proportions match. Skinned meshes fight instancing (crowds = different problem).
- **Box3 gotcha**: `setFromObject(model)` uses stale cached box for skinned meshes. Use `new THREE.Box3().setFromObject(model, true)` (precise reads posed vertices) and normalize scale: `model.scale.multiplyScalar(targetHeight/size.y)`, then `position.y -= box.min.y`. Mixamo/Blender often export at 0.01 scale.
- Bones are Object3D: use quaternions (`setFromAxisAngle`, `slerp`), not Euler (flips near 90°, blends badly).
- AnimationMixer overwrites bones each frame → manual bone edits must happen AFTER `mixer.update(delta)`.
- Read posed vertex: `mesh.skeleton.update(); mesh.getVertexPosition(i, v); mesh.localToWorld(v)`.
- Hold a prop: `bone = model.getObjectByName('mixamorigRightHand'); bone.add(prop)` then adjust local transform; if rig scaled, compensate with `prop.scale` or `bone.attach(prop)` after world placement.
- Mobile avatar budget: 10–30k tris, one 1024–2048 px KTX2 texture.

## MORPH TARGETS / BLENDSHAPES (for faces)
- Morph animation = interpolate between vertex position sets (targets). Better than bones for faces & squishy shape changes. Real productions use BOTH (skeleton for structure, morph for face/expressions).
- three.js: `mesh.morphTargetDictionary` (name→index), `mesh.morphTargetInfluences[index]` (0..1). Drive per-frame.
- ARKit has 52 facial blendshapes (e.g., mouthSmileLeft/Right can be driven separately for crooked grin). Business Bull rig (ThreeDee) is a free 52-blendshape GLB example.

## RECOMMENDATION FOR OUR SYSTEM
- Characters authored as glTF with skeleton (body) + morph targets (face, FACS-mapped).
- For code-only generation without external assets, build PROCEDURAL geometry (parametric head from ellipsoids + feature curves) so no binary asset dependency; drive features via FACS AU parameters mapped to morph-like vertex deformations.
- Expose `character.setAU('AU12', 0.8)` API; timeline interpolates AU values.
