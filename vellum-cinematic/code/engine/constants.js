/* VELLUM ENGINE — constants.js
 * Global Vellum design constants (doc B) + shared math utilities.
 * UMD-style: attaches to window.VELLUM in browser, global.VELLUM in Node.
 */
(function () {
  const V = (typeof window !== 'undefined') ? (window.VELLUM = window.VELLUM || {})
                                           : (global.VELLUM = global.VELLUM || {});

  // ---------- VELLUM CONSTANTS (doc B, Rule 1-12) ----------
  V.CONST = {
    proportion: { heightHeads: 7.5, neckElong: 1.15, shoulderHeads: 2.2, handSize: 1.05 },
    quietEye:   { irisRatio: 0.82, blinkMs: [140, 180], microBlinkFrame: 1 },
    sss:        { color: '#d98a5a', edgeOnly: true, intensity: [0.15, 0.35] }, // warm amber, thin-edge only
    ambientTemp:'cool',
    kicker:     { angleDeg: 150, intensity: [0.4, 0.7] },
    key:        { angleDeg: [40, 50], heightDeg: [35, 50] },
    dof:        { baseline: 'deep', shallowStops: [1, 2] },
    heldBreathMs: [200, 500],
    secondaryLagFrames: [1, 2],
    lens:       { wide: 28, normal: 40, intimate: 85 },
    rule30: 30,        // degrees minimum between consecutive same-subject shots
    ashWorld: '#9a8f80'
  };

  // ---------- UTILITIES ----------
  V.util = {
    clamp: (x, a, b) => Math.max(a, Math.min(b, x)),
    lerp: (a, b, t) => a + (b - a) * t,
    inv: t => 1 - t,
    easeInOut: t => t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2,
    easeOut: t => 1 - Math.pow(1 - t, 3),
    easeIn: t => t * t * t,
    deg2rad: d => d * Math.PI / 180,
    // cubic Bezier point (arcs, not straight lines) — doc E.7
    bezier: (p0, p1, p2, p3, t) => {
      const u = 1 - t, uu = u * u, tt = t * t;
      return uu * u * p0 + 3 * uu * t * p1 + 3 * u * tt * p2 + tt * t * p3;
    },
    hexToRgb(h) {
      h = h.replace('#', '');
      if (h.length === 3) h = h.split('').map(c => c + c).join('');
      const n = parseInt(h, 16);
      return { r: (n >> 16) & 255, g: (n >> 8) & 255, b: n & 255 };
    },
    rgbToCss(c, a = 1) { return `rgba(${c.r | 0},${c.g | 0},${c.b | 0},${a})`; },
    mix(a, b, t) {
      const A = typeof a === 'string' ? V.util.hexToRgb(a) : a;
      const B = typeof b === 'string' ? V.util.hexToRgb(b) : b;
      return { r: V.util.lerp(A.r, B.r, t), g: V.util.lerp(A.g, B.g, t), b: V.util.lerp(A.b, B.b, t) };
    },
    // angle between two camera placements in degrees
    angleDelta(a, b) {
      // a,b are {angleType, degrees, height,...}; compare roll-like 'roll' + position angle
      const ra = (a.roll || 0), rb = (b.roll || 0);
      return Math.abs(((ra - rb + 540) % 360) - 180);
    }
  };

  // Tier index for shot size (used in 30-degree rule)
  V.SHOT_TIER = { EWS: 0, WS: 1, MWS: 2, MS: 3, MCU: 4, CU: 5, ECU: 6, OTS: 4, POV: 5, TWOSHOT: 2, PROFILE: 3 };
})();
