/* VELLUM ENGINE — qa.js
 * QA framework (doc J): static data checks + render-numeric checks.
 * Returns {errors, warns, checks:[{id,status,detail}]}. ERROR gates ship.
 */
(function () {
  const V = (typeof window !== 'undefined') ? (window.VELLUM = window.VELLUM || {})
                                           : (global.VELLUM = global.VELLUM || {});
  const finite = (n) => typeof n === 'number' && isFinite(n);

  V.qa = {
    /* ---------------- STATIC (blueprint, pre-compile or compiled) ---------------- */
    static(blueprint) {
      const errors = [], warns = [];
      const checks = [];
      const shots = blueprint.shots || {};
      const scenes = blueprint.scenes || [];
      const chars = blueprint.characters || {};
      const record = (id, errs) => {
        if (errs.length) { errors.push(...errs); checks.push({ id, status: 'ERROR', detail: errs.join('; ') }); }
        else checks.push({ id, status: 'PASS', detail: '' });
      };
      const recordWarn = (id, ws) => {
        if (ws.length) { warns.push(...ws); checks.push({ id, status: 'WARN', detail: ws.join('; ') }); }
        else checks.push({ id, status: 'PASS', detail: '' });
      };

      // 1 schema — every shot/scene/character referenced exists and is complete
      {
        const e = [];
        if (!blueprint.title) e.push('missing title');
        if (!blueprint.vellum || !blueprint.vellum.kickerHue) e.push('missing vellum.kickerHue');
        for (const sc of scenes) {
          if (!Array.isArray(sc.shots) || !sc.shots.length) e.push(`${sc.id}: scene has no shots`);
          for (const id of sc.shots) if (!shots[id]) e.push(`${id}: referenced by ${sc.id} but not defined`);
        }
        for (const id in shots) {
          const s = shots[id];
          if (!s.size) e.push(`${id}: missing size`);
          if (!finite(s.durationSec) || s.durationSec <= 0) e.push(`${id}: invalid durationSec`);
          if (s.durationSec < 1.2) warns.push(`${id}: very short shot (${s.durationSec}s) — verify intent (E.2)`);
          if (!s.subject) e.push(`${id}: missing subject`);
          else if (!chars[s.subject]) e.push(`${id}: unknown subject '${s.subject}'`);
          for (const cid of s.charactersInFrame || []) if (!chars[cid]) e.push(`${id}: unknown characterInFrame '${cid}'`);
        }
        record('schema', e);
      }

      // 2 proportions match Vellum (Rule 1) — deviations must be documented
      {
        const e = [], w = [];
        for (const cid in chars) {
          const p = chars[cid].proportions;
          if (!p) continue;
          if (Math.abs(p.heightHeads - V.CONST.proportion.heightHeads) > 0.3 && !chars[cid].proportionDeviation)
            e.push(`${cid}: heightHeads ${p.heightHeads} deviates from Vellum 7.5 without proportionDeviation note`);
          if (p.heightHeads < 5.5 || p.heightHeads > 9) e.push(`${cid}: implausible heightHeads ${p.heightHeads} (anatomyValid)`);
        }
        record('proportionsMatchVellum', e); recordWarn('anatomyValid(warns)', w);
      }

      // 3 continuity — axis / 30deg / lens / eyeline / move-reason (doc C.6)
      // (camera checks need compiled camera fields; call after compile)
      if (blueprint.timeline && blueprint.timeline.length && shots[blueprint.timeline[0].shotId]) {
        record('axisStable', V.cameraChecks.axisStable(shots, scenes));
        record('rule30', V.cameraChecks.rule30(shots, scenes));
        record('lensMatchSR', V.cameraChecks.lensMatchSR(shots, scenes));
        record('eyelineMatch', V.cameraChecks.eyelineMatch(blueprint.blocking || {}, shots, scenes));
        record('moveHasReason', V.cameraChecks.moveHasReason(shots));
      } else {
        checks.push({ id: 'continuity(compiled-only)', status: 'SKIP', detail: 'run compile() first' });
      }

      // 4 perspective — camera distance consistent with size+focal (J#8, #9)
      {
        const e = [];
        for (const id in shots) {
          const s = shots[id]; if (!s.camera) continue;
          const expect = V.distanceFor(s.size, s.camera.lens);
          if (!finite(s.camera.distance) || s.camera.distance < 0.35) e.push(`${id}: camera distance invalid/clipping risk`);
          else if (Math.abs(s.camera.distance - expect) / expect > 0.35) e.push(`${id}: distance ${s.camera.distance.toFixed(2)}m vs expected ${expect.toFixed(2)}m for ${s.size}@${s.camera.lens}mm`);
        }
        record('perspectiveValid+cameraNotClipping', e);
      }

      // 5 AU vectors valid + progression (no instant emotion switch, J#5)
      {
        const e = [], w = [];
        const ft = blueprint.faceTracks || {};
        for (const sid in ft) for (const cid in ft[sid]) {
          const track = ft[sid][cid];
          let prev = null;
          for (const kf of track) {
            for (const k in kf.AU || {}) {
              if (V.AU_KEYS.indexOf(k) === -1) e.push(`${sid}/${cid}: unknown AU '${k}'`);
              else if (!finite(kf.AU[k]) || kf.AU[k] < 0 || kf.AU[k] > 1) e.push(`${sid}/${cid}: AU${k} out of [0,1]`);
            }
            if (prev) {
              const dt = kf.t - prev.t;
              let maxJump = 0;
              for (const k of V.AU_KEYS) maxJump = Math.max(maxJump, Math.abs((kf.AU[k] || 0) - (prev.AU[k] || 0)));
              if (dt < 0.12 && maxJump > 0.5) e.push(`${sid}/${cid}: instant emotion switch at t=${kf.t} (no anticipation/reaction)`);
              else if (dt < 0.3 && maxJump > 0.75) w.push(`${sid}/${cid}: abrupt AU jump ${maxJump.toFixed(2)} at t=${kf.t}`);
            }
            prev = kf;
          }
        }
        record('auVectorValid+auProgressionValid', e); recordWarn('auProgression(warns)', w);
      }

      // 6 body clusters + ranges; mechanical warn if body track missing on subject
      {
        const e = [], w = [];
        const bt = blueprint.bodyTracks || {};
        for (const sid in bt) for (const cid in bt[sid]) {
          for (const kf of bt[sid][cid]) {
            for (const f of ['postureOpen', 'shoulderTension', 'shoulderRaise', 'gazeAversion', 'selfTouch']) {
              if (kf[f] != null && (!finite(kf[f]) || kf[f] < 0 || kf[f] > 1)) e.push(`${sid}/${cid}: ${f} out of [0,1]`);
            }
            const c = V.bodyClusterCheck(Object.assign(V.emptyBody(), kf));
            if (c) w.push(`${sid}/${cid} t=${kf.t}: ${c}`);
          }
        }
        for (const id in shots) {
          const subj = shots[id].subject;
          if (subj && !(bt[id] && bt[id][subj])) w.push(`${id}: no bodyTrack for subject ${subj} (mechanical risk)`);
        }
        record('bodyRangesValid', e); recordWarn('bodyCluster+motion(warns)', w);
      }

      // 7 reaction delays — nobody reacts faster than their baseline (E.4)
      {
        const e = [];
        for (const r of blueprint.reactions || []) {
          const base = (chars[r.for] && chars[r.for].reactionDelayMs) || 120;
          if (!finite(r.delayMs) || r.delayMs < base) e.push(`${r.for}: reaction ${r.delayMs}ms < baseline ${base}ms after ${r.after || 'stimulus'}`);
        }
        record('timingValid(reactionDelays)', e);
      }

      // 8 assets present + anchored (J#3, #15)
      {
        const e = [];
        for (const a of blueprint.assets || []) {
          if (!a.anchor) e.push(`${a.id}: asset has no anchor/parent (floating risk)`);
          for (const sid of a.must_appear_in || []) {
            const sh = shots[sid];
            if (!sh) e.push(`${a.id}: must_appear_in unknown shot ${sid}`);
            else if ((sh.assets || []).indexOf(a.id) === -1) e.push(`${a.id}: missing in ${sid}`);
          }
        }
        record('assetsPresent+assetsAnchored', e);
      }

      // 9 lighting continuity per scene (J#10): key angle + kicker hue constant
      {
        const e = [], w = [];
        for (const sc of scenes) {
          let keyAngle = null, hue = null, temp = null;
          for (const id of sc.shots) {
            const sh = shots[id];
            const L = sh.light || V.LIGHT.build(sh, blueprint.vellum || {});
            if (keyAngle === null) { keyAngle = L.key.angle; hue = L.kicker.hue; temp = L.key.temp; }
            else {
              if (L.key.angle !== keyAngle) e.push(`${id}: key angle changed mid-scene (lightContinuous)`);
              if (L.kicker.hue !== hue) e.push(`${id}: kicker hue changed mid-scene`);
              if (L.key.temp !== temp) w.push(`${id}: key temp changed mid-scene (${temp}K->${L.key.temp}K)`);
            }
          }
        }
        record('lightContinuous', e); recordWarn('lightTemp(warns)', w);
      }

      // 10 transitions valid
      {
        const e = [];
        const allowed = ['cut', 'thresholdWipe', 'fade', 'matchCut', 'invisible'];
        for (const tr of blueprint.transitions || []) {
          if (allowed.indexOf(tr.type) === -1) e.push(`transition ${tr.from}->${tr.to}: unknown type '${tr.type}'`);
          if (!tr.type) e.push(`transition ${tr.from}->${tr.to}: missing type`);
        }
        record('transitionValid', e);
      }

      // 11 audio present + synced (layers + cues inside shot duration, J#20)
      {
        const e = [], w = [];
        for (const id in shots) {
          const sh = shots[id];
          const au = sh.audio || (blueprint.audio && blueprint.audio[id]);
          if (!au) { w.push(`${id}: no audio spec (silence must be intentional — add silenceBeats)`); continue; }
          if (au.silenceBeats && au.silenceBeats.indexOf('full') > -1 && au.layers && au.layers.music != null && au.layers.music > -60)
            w.push(`${id}: 'full silence' declared but music layer present`);
          for (const cue of au.scoreCues || []) {
            if (finite(cue.atSec) && (cue.atSec < 0 || cue.atSec > sh.durationSec)) e.push(`${id}: score cue at ${cue.atSec}s outside shot (${sh.durationSec}s)`);
          }
        }
        record('audioSynced', e); recordWarn('audioSpec(warns)', w);
      }

      // 12 filament discipline (Rule 12): rare, threshold beats only -> warn if overused
      {
        const w = [];
        const n = Object.keys(shots).filter(id => shots[id].filament).length;
        if (n > Math.max(2, Math.ceil(Object.keys(shots).length / 3))) w.push(`filament in ${n} shots — motif should be rare (Rule 12)`);
        recordWarn('filamentDiscipline(warn)', w);
      }

      return { errors, warns, checks, gateCompile: errors.length === 0 };
    },

    /* ---------------- RENDER-NUMERIC (compiled film, pure sampling) ---------------- */
    render(film, stepSec = 0.5) {
      const errors = [], warns = [], checks = [];
      const e1 = [], w1 = [];
      let frames = 0;
      for (let t = 0; t <= film.duration + 1e-6; t += stepSec) {
        frames++;
        const st = V.sampleFrame(film, Math.min(t, film.duration));
        if (!finite(st.camera.distance) || st.camera.distance <= 0) e1.push(`t=${t.toFixed(2)}: bad camera distance`);
        if (!st.kickerHue) e1.push(`t=${t.toFixed(2)}: kicker hue missing (Rule 6)`);
        for (const c of st.characters) {
          for (const k of V.AU_KEYS) if (!finite(c.face.AU[k])) e1.push(`t=${t.toFixed(2)} ${c.id}: AU${k} NaN`);
          if (!finite(c.fig.totalH) || c.fig.totalH <= 0) e1.push(`t=${t.toFixed(2)} ${c.id}: bad figure height`);
        }
        if (st.filament && (!finite(st.filament.x) || !finite(st.filament.y))) e1.push(`t=${t.toFixed(2)}: filament NaN`);
      }
      // determinism: same t twice -> identical AU sample
      const a = V.sampleFrame(film, Math.min(1.0, film.duration));
      const b = V.sampleFrame(film, Math.min(1.0, film.duration));
      const ja = JSON.stringify(a.characters.map(c => c.face.AU));
      const jb = JSON.stringify(b.characters.map(c => c.face.AU));
      if (ja !== jb) e1.push('render not deterministic at t=1.0');

      if (e1.length) { errors.push(...e1); checks.push({ id: 'qaRenderNumeric', status: 'ERROR', detail: e1.slice(0, 8).join('; ') }); }
      else checks.push({ id: 'qaRenderNumeric', status: 'PASS', detail: `${frames} frames sampled, deterministic` });
      checks.push({ id: 'irisRatioConstant', status: V.CONST.quietEye.irisRatio === 0.82 ? 'PASS' : 'ERROR', detail: `irisRatio=${V.CONST.quietEye.irisRatio} (Rule 2)` });
      if (V.CONST.quietEye.irisRatio !== 0.82) errors.push('iris ratio deviates from Vellum Rule 2');
      return { errors, warns, checks, frames, gateRender: errors.length === 0 };
    },

    /* ---------------- FULL PIPELINE ---------------- */
    run(blueprint) {
      const compiled = V.compile(blueprint);
      const s = V.qa.static(compiled);
      const r = V.qa.render(compiled);
      const errors = s.errors.concat(r.errors);
      const warns = s.warns.concat(r.warns);
      return {
        film: compiled, errors, warns,
        checks: s.checks.concat(r.checks),
        gateCompile: s.gateCompile, gateRender: r.gateRender,
        gateVisual: null, // human/director inspection (J.4) — never auto-passed
        pass: errors.length === 0
      };
    }
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = V;
})();
