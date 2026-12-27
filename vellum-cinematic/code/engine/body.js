/* VELLUM ENGINE — body.js
 * Body-language parameter model + cluster validation (doc A.5, D.3).
 */
(function () {
  const V = (typeof window !== 'undefined') ? (window.VELLUM = window.VELLUM || {})
                                           : (global.VELLUM = global.VELLUM || {});

  V.emptyBody = () => ({
    postureOpen: 0.8, shoulderTension: 0.1, shoulderRaise: 0,
    lean: 0, headTilt: 0, gaze: 'target', gazeAversion: 0,
    selfTouch: 0, blinkRate: 0.25, pupil: 1, breathRate: 12, breathAmp: 0.5,
    breathMode: 'normal' // 'normal' | 'hold' | 'tremor' | 'shudder'
  });

  V.lerpBody = (a, b, t) => {
    const out = V.emptyBody();
    for (const k in out) {
      if (typeof out[k] === 'number') out[k] = V.util.lerp(a[k] ?? out[k], b[k] ?? out[k], t);
    }
    out.gaze = (t < 0.5 ? a.gaze : b.gaze) || 'target';
    out.breathMode = (t < 0.5 ? a.breathMode : b.breathMode) || 'normal';
    return out;
  };

  V.sampleBody = (track, t, durSec) => {
    if (!track || !track.length) return V.emptyBody();
    const tt = V.util.clamp(t, 0, durSec);
    let i = 0;
    while (i < track.length - 1 && track[i + 1].t <= tt) i++;
    const a = track[i], b = track[Math.min(i + 1, track.length - 1)];
    const seg = (b.t - a.t) > 1e-6 ? (tt - a.t) / (b.t - a.t) : 0;
    const e = V.util.easeInOut(V.util.clamp(seg, 0, 1));
    return V.lerpBody(a, b, e);
  };

  // Cluster check: a body state should be a coherent cluster, not a single stray cue.
  // Returns a warning string if it looks like an isolated/implausible cue.
  V.bodyClusterCheck = (b) => {
    const cues = [];
    if (b.shoulderTension > 0.6) cues.push('shoulderTension');
    if (b.shoulderRaise > 0.4) cues.push('shoulderRaise');
    if (b.postureOpen < 0.4) cues.push('contraction');
    if (b.gazeAversion > 0.5) cues.push('gazeAversion');
    if (b.selfTouch > 0.5) cues.push('selfTouch');
    if (b.breathMode === 'tremor' || b.breathMode === 'shudder') cues.push(b.breathMode);
    // a single high cue among otherwise-neutral reads as noise -> flag for director review
    const active = cues.filter(c => c !== 'tremor' && c !== 'shudder');
    if (active.length === 1 && (b.postureOpen > 0.7 && b.shoulderTension < 0.2 && b.gazeAversion < 0.2))
      return `isolated cue '${active[0]}' without supporting cluster — verify intent`;
    return null;
  };
})();
