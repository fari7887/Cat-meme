/* VELLUM ENGINE — facs.js
 * FACS Action-Unit model (doc A.1, D.1). Faces are AU vectors, never adjectives.
 */
(function () {
  const V = (typeof window !== 'undefined') ? (window.VELLUM = window.VELLUM || {})
                                           : (global.VELLUM = global.VELLUM || {});

  // The 17 AUs we drive (doc D.1). Each 0..1 unless noted.
  V.AU_KEYS = ['1','2','4','5','6','7','9','10','12','15','17','20','23','24','25','26','45'];

  // Expression library: emotion -> base AU vector (doc D.1). ARTISTIC, FACS-derived.
  V.EXPRESSIONS = {
    neutral:        { 1:0, 2:0, 4:0, 5:0.1, 6:0, 7:0, 9:0, 10:0, 12:0, 15:0, 17:0, 20:0, 23:0, 24:0, 25:0, 26:0, 45:0 },
    joyDuchenne:    { 1:0, 2:0, 4:0, 5:0.2, 6:0.8, 7:0, 9:0, 10:0, 12:0.8, 15:0, 17:0, 20:0, 23:0, 24:0, 25:0.2, 26:0.1, 45:0 },
    socialSmile:     { 1:0, 2:0, 4:0, 5:0.1, 6:0.2, 7:0, 9:0, 10:0, 12:0.7, 15:0, 17:0, 20:0, 23:0, 24:0, 25:0.05, 26:0, 45:0 },
    sadness:         { 1:0.3, 2:0.1, 4:0.4, 5:0.1, 6:0, 7:0, 9:0, 10:0, 12:0, 15:0.5, 17:0.2, 20:0, 23:0, 24:0, 25:0.1, 26:0, 45:0 },
    grief:           { 1:0.5, 2:0.2, 4:0.5, 5:0.2, 6:0, 7:0, 9:0, 10:0, 12:0, 15:0.7, 17:0.4, 20:0, 23:0, 24:0.1, 25:0.15, 26:0.1, 45:0 },
    anger:           { 1:0, 2:0, 4:0.7, 5:0.1, 6:0, 7:0.4, 9:0, 10:0.3, 12:0, 15:0, 17:0, 20:0.2, 23:0.3, 24:0.2, 25:0, 26:0, 45:0 },
    fear:            { 1:0.6, 2:0.4, 4:0.2, 5:0.7, 6:0, 7:0, 9:0, 10:0, 12:0, 15:0, 17:0, 20:0.4, 23:0, 24:0, 25:0.3, 26:0.2, 45:0 },
    surprise:        { 1:0.8, 2:0.6, 4:0, 5:0.8, 6:0, 7:0, 9:0, 10:0, 12:0, 15:0, 17:0, 20:0, 23:0, 24:0, 25:0.4, 26:0.4, 45:0 },
    disgust:         { 1:0.1, 2:0, 4:0.2, 5:0.1, 6:0, 7:0.2, 9:0.5, 10:0.4, 12:0, 15:0.3, 17:0.3, 20:0, 23:0, 24:0, 25:0.1, 26:0, 45:0 },
    concentration:   { 1:0, 2:0, 4:0.4, 5:0.1, 6:0, 7:0.3, 9:0, 10:0, 12:0, 15:0, 17:0, 20:0, 23:0, 24:0, 25:0.1, 26:0, 45:0 },
    concealMask:     { 1:0, 2:0, 4:0, 5:0.1, 6:0, 7:0, 9:0, 10:0, 12:0, 15:0, 17:0, 20:0, 23:0, 24:0.4, 25:0, 26:0, 45:0 }
  };

  // Build an AU vector with baseline defaults.
  V.emptyAU = () => V.AU_KEYS.reduce((o, k) => (o[k] = 0, o), {});

  // Interpolate two AU vectors.
  V.lerpAU = (a, b, t) => {
    const out = V.emptyAU();
    for (const k of V.AU_KEYS) out[k] = V.util.lerp(a[k] || 0, b[k] || 0, t);
    return out;
  };

  // Sample a face track (array of {t, AU, pupil?, blink?, tear?, side?}) at local time t (sec).
  V.sampleFace = (track, t, durSec) => {
    if (!track || !track.length) return { AU: V.emptyAU(), pupil: 1, blink: 0, tear: 0 };
    const tt = V.util.clamp(t, 0, durSec);
    let i = 0;
    while (i < track.length - 1 && track[i + 1].t <= tt) i++;
    const a = track[i], b = track[Math.min(i + 1, track.length - 1)];
    const seg = (b.t - a.t) > 1e-6 ? (tt - a.t) / (b.t - a.t) : 0;
    const e = V.util.easeInOut(V.util.clamp(seg, 0, 1));
    const AU = V.lerpAU(a.AU, b.AU, e);
    // pupil: autonomic accent (doc D.3) — only rises on grief/fear/interest beats
    const pupil = V.util.lerp(a.pupil || 1, b.pupil || 1, e);
    const blink = (a.blink != null ? a.blink : 0) || (b.blink != null ? b.blink : 0);
    const tear = V.util.lerp(a.tear || 0, b.tear || 0, e);
    return { AU, pupil, blink, tear };
  };
})();
