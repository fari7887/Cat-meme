# Research Wave 1: Animation Principles

## Source Set
- [12 Principles Wikipedia](https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation)
- [Myth Studio glossary](https://www.mythstudio.co.uk/glossary/12-principles-of-animation)
- [SceneOS 12 principles](https://sceneos.io/kb/twelve-principles-of-animation/)
- Canon source: Thomas & Johnston, *The Illusion of Life* (1981).

## The 12 Principles (verified)
1. **Squash & Stretch** — weight/flexibility; volume must be preserved.
2. **Anticipation** — small reverse wind-up before main action.
3. **Staging** — present idea unmistakably via pose, framing, light, camera.
4. **Straight Ahead vs Pose-to-Pose** — frame-by-frame vs key poses + inbetween.
5. **Follow Through & Overlapping Action** — parts settle at different rates; inertia.
6. **Slow In / Slow Out (Ease)** — accel/decel; more drawings near extremes.
7. **Arcs** — natural movement follows curves, not straight lines (mechanical = straight).
8. **Secondary Action** — small supporting motion (glance, foot tap) that doesn't compete.
9. **Timing & Spacing** — frames between poses + their distribution = speed + personality.
10. **Exaggeration** — push pose/movement for readability.
11. **Solid Drawing** — volume, weight, balance, 3D form; avoid "twins" (mirrored limbs).
12. **Appeal** — charisma, not just prettiness; failure mode = clean but inert.

## Lasseter (1987) translation to CG (verified from SceneOS):
- Survive intact: timing, anticipation, staging, follow-through/overlap, exaggeration, secondary action.
- Keep meaning but change application: squash/stretch, slow in/out, arcs, appeal, straight-ahead/pose-to-pose.
- Lasseter's 11-principle list drops Solid Drawing (no "lever" in CG) but keeps meaning via rigs.

## Three-act micro-structure of a single action (Disney): ANTICIPATION → ACTION → SETTLE/FOLLOW-THROUGH.
Moving Hold: hold pose 8-16 frames but drift between two slightly different versions to avoid "going dead."

## Code Mapping
- Ease functions: `easeInOutQuad(t) = t<0.5 ? 2t² : 1-(-2t+2)²/2`.
- Arcs: interpolate position along a quadratic/cubic Bézier, never linear lerp of endpoints.
- Follow-through: child transforms lag parent by `lag = k * velocity` with critically-damped spring.
- Pose-to-pose: define keyframe array `{t, pose}`; interpolate with easing per segment.
