/* VELLUM ENGINE — camera.js
 * Shot sizes, angles, lens, movement, and continuity (doc C, esp. C.6).
 */
(function () {
  const V = (typeof window !== 'undefined') ? (window.VELLUM = window.VELLUM || {})
                                           : (global.VELLUM = global.VELLUM || {});

  const HEAD_H = 0.24; // meters, head height for distance math

  // Shot size -> fraction of frame height the head occupies.
  V.SHOT_HEAD_FRAC = {
    EWS: 0.08, WS: 0.22, MWS: 0.34, MS: 0.5, MCU: 0.7, CU: 0.95, ECU: 1.6, OTS: 0.7, POV: 0.95, TWOSHOT: 0.34, PROFILE: 0.5
  };

  // camera distance (meters) from shot size + focal length (doc C.1).
  V.distanceFor = (size, focal, sensorH = 0.024) => {
    const frac = V.SHOT_HEAD_FRAC[size] || 0.5;
    const fov = 2 * Math.atan(sensorH / (2 * focal));
    return (1 / frac) * HEAD_H / (2 * Math.tan(fov / 2));
  };

  // Angle from power relation (doc C.2).
  V.angleFor = (relation) => {
    if (relation === 'dominant') return { type: 'low', degrees: 18, roll: 0 };
    if (relation === 'submissive') return { type: 'high', degrees: 20, roll: 0 };
    if (relation === 'unease') return { type: 'dutch', degrees: 0, roll: 8 };
    return { type: 'eye', degrees: 0, roll: 0 };
  };

  // Lens from intent (doc C.4, Vellum policy). Accepts synonym intents used
  // across director.js / blueprints ('intimate' == 'intimacy', etc.).
  V.lensFor = (intent) => {
    if (['isolation', 'environment', 'wide'].indexOf(intent) > -1) return V.CONST.lens.wide;
    if (['intimacy', 'intimate', 'private', 'close'].indexOf(intent) > -1) return V.CONST.lens.intimate;
    return V.CONST.lens.normal;
  };

  // Apply a camera move over eased progress e (doc C.3).
  V.applyMove = (cam, move, e) => {
    const c = Object.assign({}, cam);
    if (!move || move.type === 'static') return c;
    const amt = move.amount || 0;
    if (move.type === 'pushIn') c.distance = V.util.lerp(cam.distance, cam.distance * (1 - amt), e);
    else if (move.type === 'pullOut') c.distance = V.util.lerp(cam.distance, cam.distance * (1 + amt), e);
    else if (move.type === 'rackFocus') c.focusPlane = V.util.lerp(move.from, move.to, e);
    else if (move.type === 'pan' || move.type === 'tilt') c[move.type] = V.util.lerp(move.from || 0, move.to || 0, e);
    return c;
  };

  // ---- CONTINUITY CHECKS (doc C.6, J.1) ----
  V.cameraChecks = {
    axisStable(shots, scenes) {
      const errors = [];
      for (const sc of scenes) {
        const side = sc.axisSide;
        for (const id of sc.shots) {
          const sh = shots[id];
          if (sh.axisSide !== side && !sh.crossAxis)
            errors.push(`${id}: crossed 180° axis without declared crossAxis`);
        }
      }
      return errors;
    },
    rule30(shots, scenes) {
      const errors = [];
      for (const sc of scenes) {
        const arr = sc.shots.map(id => shots[id]);
        for (let i = 1; i < arr.length; i++) {
          const prev = arr[i - 1], cur = arr[i];
          if (prev.subject && cur.subject && prev.subject === cur.subject) {
            const d = Math.max(
              Math.abs((cur.camera?.roll || 0) - (prev.camera?.roll || 0)),
              Math.abs((cur.camera?.azimuth || 0) - (prev.camera?.azimuth || 0))
            );
            const tierJump = Math.abs((V.SHOT_TIER[cur.size] || 3) - (V.SHOT_TIER[prev.size] || 3));
            if (d < V.CONST.rule30 && tierJump < 1)
              errors.push(`${cur.id}: jump cut (<30° angle change & no shot-size change)`);
          }
        }
      }
      return errors;
    },
    lensMatchSR(shots, scenes) {
      const errors = [];
      // group consecutive same-subject shots; lens must match unless powerShift
      for (const sc of scenes) {
        const arr = sc.shots.map(id => shots[id]);
        for (let i = 1; i < arr.length; i++) {
          const a = arr[i - 1], b = arr[i];
          if (a.subject === b.subject && (a.camera?.lens) !== (b.camera?.lens) && !b.powerShift)
            errors.push(`${b.id}: lens changed within shot-reverse pair without powerShift`);
        }
      }
      return errors;
    },
    eyelineMatch(blocking, shots, scenes) {
      const errors = [];
      for (const sc of scenes) {
        const arr = sc.shots.map(id => shots[id]);
        for (let i = 1; i < arr.length; i++) {
          const a = arr[i - 1], b = arr[i];
          if (a.subject !== b.subject) {
            const ea = blocking[a.id]?.[a.subject]?.eyeline;
            const eb = blocking[b.id]?.[b.subject]?.eyeline;
            // if A looks at B (offscreen) and B looks at A, they must be opposite screen sides
            if (ea && eb && ea === eb && !sc.crossAxis)
              errors.push(`${a.id}->${b.id}: both characters' eyelines point same way (no match)`);
          }
        }
      }
      return errors;
    },
    moveHasReason(shots) {
      const errors = [];
      for (const id in shots) {
        const m = shots[id].move;
        if (m && m.type && m.type !== 'static' && !m.reason)
          errors.push(`${id}: camera move '${m.type}' has no reason`);
        if ((!m || m.type === 'static') && !shots[id].restraintReason && !m?.reason)
          errors.push(`${id}: static shot has no documented intent (add restraintReason)`);
      }
      return errors;
    }
  };
})();
