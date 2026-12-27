/* VELLUM ENGINE — filament.js
 * The Drifting Filament motif (Rule 12): a single slow particle at threshold beats.
 * Deterministic (seeded) so QA can verify it appears where scripted.
 */
(function () {
  const V = (typeof window !== 'undefined') ? (window.VELLUM = window.VELLUM || {})
                                           : (global.VELLUM = global.VELLUM || {});

  V.FILAMENT = {
    // returns {x,y,alpha} for time t if a filament is active in this shot window
    sample(shot, tLocal, durSec, seed = 1) {
      if (!shot.filament) return null;
      const rnd = (n) => { const x = Math.sin(seed * 12.9898 + n * 78.233) * 43758.5453; return x - Math.floor(x); };
      const prog = tLocal / durSec;
      const x = (0.15 + 0.7 * rnd(1) + 0.1 * Math.sin(prog * Math.PI * 2 + rnd(2) * 6)) * 100; // % width
      const y = (0.9 - prog * 0.7 + 0.05 * Math.sin(prog * 3 + rnd(3) * 6)) * 100; // drifts downward
      const alpha = 0.25 + 0.5 * Math.sin(prog * Math.PI); // fades in/out
      return { x, y, alpha: V.util.clamp(alpha, 0, 1), r: 1.5 + rnd(4) };
    }
  };
})();
