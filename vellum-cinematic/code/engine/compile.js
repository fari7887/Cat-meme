/* VELLUM ENGINE — compile.js
 * Story blueprint -> compiled film with a flat timeline (doc F.4).
 */
(function () {
  const V = (typeof window !== 'undefined') ? (window.VELLUM = window.VELLUM || {})
                                           : (global.VELLUM = global.VELLUM || {});

  V.compile = (blueprint) => {
    const film = JSON.parse(JSON.stringify(blueprint)); // clone (data-only)
    // ensure camera per shot
    for (const id in film.shots) {
      const sh = film.shots[id];
      const lens = sh.lens || V.lensFor(sh.lensIntent || 'normal');
      const dist = V.distanceFor(sh.size, lens);
      sh.camera = Object.assign({
        lens,
        distance: dist,
        height: 1.6,
        angle: 0,
        roll: 0,
        azimuth: 0,
        focusPlane: dist
      }, sh.camera || {});
      // attach default restraint reason if static & none
      if ((!sh.move || sh.move.type === 'static') && !sh.restraintReason && !(sh.move && sh.move.reason))
        sh.restraintReason = 'default stillness (Rule 10)';
    }
    // build flat timeline (sequential shots, transitions between scenes)
    const timeline = [];
    let t = 0;
    // order shots by scene order then shot order
    const sceneOrder = film.scenes.map(s => s.id);
    for (const sc of film.scenes) {
      for (const sid of sc.shots) {
        const sh = film.shots[sid];
        timeline.push({ shotId: sid, sceneId: sc.id, start: t, end: t + sh.durationSec, size: sh.size });
        t += sh.durationSec;
      }
      // transition gap (visual only) — small hold for threshold wipe
      if (sc.id !== film.scenes[film.scenes.length - 1].id) t += 0.0;
    }
    film.timeline = timeline;
    film.duration = t;
    return film;
  };

  // Find which shot is active at global time t and local time within it.
  V.shotAt = (film, t) => {
    for (const seg of film.timeline) {
      if (t >= seg.start && t < seg.end) {
        return { seg, local: t - seg.start, shot: film.shots[seg.shotId] };
      }
    }
    const last = film.timeline[film.timeline.length - 1];
    return { seg: last, local: last.end - last.start, shot: film.shots[last.shotId] };
  };
})();
