/* VELLUM ENGINE — lighting.js
 * 3-point rig + Vellum kicker (Rule 6) + Ash&Accent grade (Rule 7).
 */
(function () {
  const V = (typeof window !== 'undefined') ? (window.VELLUM = window.VELLUM || {})
                                           : (global.VELLUM = global.VELLUM || {});

  V.LIGHT = {
    // Build a default Vellum light rig for a shot from a beat's emotional flag.
    build(shot, vellum) {
      const intent = shot.lightIntent || 'normal';
      const fillRatio = intent === 'dramatic' ? 8 : intent === 'soft' ? 2 : 4;
      const keyTemp = intent === 'cold' ? 6500 : 5200;
      return {
        key: {
          angle: 45, height: 40, intensity: 1.0, temp: keyTemp,
          color: V.util.mix('#fff4e0', '#cfe2ff', intent === 'cold' ? 1 : 0)
        },
        fill: { ratio: fillRatio, temp: 6500, color: '#cfe2ff' }, // cool ambient fill (Rule 3)
        kicker: { hue: vellum.kickerHue, angle: V.CONST.kicker.angleDeg, intensity: 0.5 }
      };
    },
    // 2D helper: returns shading factors for a lit surface given normal-ish dot.
    shade(key, fillRatio, ndl) {
      // ndl in -1..1 (normal dot light dir). Return brightness multiplier.
      const keyB = Math.max(0, ndl) * key.intensity;
      const fillB = (1 / fillRatio) * 0.6; // soft fill
      return V.util.clamp(0.25 + keyB * 0.75 + fillB * 0.4, 0, 1.2);
    }
  };

  // Color grade: Ash & Accent (Rule 7). Produces a background tint + accent.
  V.grade = {
    background(worldAsh, accent, beat) {
      // desaturated warm-neutral base; accent introduced per beat
      const base = V.util.hexToRgb(worldAsh);
      const desat = V.util.mix(base, { r: 150, g: 148, b: 142 }, 0.35);
      return desat;
    },
    protectSkin(skinRgb) {
      // keep skin on its own vector (doc research/03): nudge toward warm-neutral line
      return V.util.mix(skinRgb, { r: 201, g: 169, b: 140 }, 0.12);
    },
    sCurve(x) {
      // filmic S-curve (doc research/03)
      return V.util.clamp(0.5 + (x - 0.5) * 1.15, 0, 1);
    }
  };
})();
