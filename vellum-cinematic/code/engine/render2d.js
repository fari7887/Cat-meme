/* VELLUM ENGINE — render2d.js
 * Deterministic 2D renderer (docs G, J.3).
 *  - sampleFrame(film, t): PURE state sampling (no canvas) — used by Node QA.
 *  - renderFrame(ctx, film, t, W, H): draws that state.
 *  - createPlayer(canvas, film): browser playback controller.
 * Same blueprint + same t => identical frame. No Math.random anywhere.
 */
(function () {
  const V = (typeof window !== 'undefined') ? (window.VELLUM = window.VELLUM || {})
                                           : (global.VELLUM = global.VELLUM || {});

  // Per-character on-screen placement defaults (fraction of frame width).
  const SLOT_X = { Mara: 0.38, Tomas: 0.62, Wren: 0.40, Gran: 0.60 };

  V.sampleFrame = (film, t) => {
    const { seg, local, shot } = V.shotAt(film, t);
    const dur = seg.end - seg.start;
    const prog = dur > 0 ? V.util.clamp(local / dur, 0, 1) : 0;
    const ease = V.util.easeInOut(prog);
    const cam = V.applyMove(shot.camera || {}, shot.move, ease);
    const light = shot.light || V.LIGHT.build(shot, film.vellum);
    const kickerHue = (light.kicker && light.kicker.hue) || film.vellum.kickerHue;

    const chars = [];
    const faceMap = (film.faceTracks && film.faceTracks[shot.id]) || {};
    const bodyMap = (film.bodyTracks && film.bodyTracks[shot.id]) || {};
    const blockMap = (film.blocking && film.blocking[shot.id]) || {};
    const inShot = shot.charactersInFrame || (shot.subject ? [shot.subject] : []);
    for (const cid of inShot) {
      const ch = film.characters[cid];
      if (!ch) continue;
      const face = V.sampleFace(faceMap[cid], local, dur);
      const body = V.sampleBody(bodyMap[cid], local, dur);
      const fig = V.buildFigure(ch, body, local);
      const blk = blockMap[cid] || {};
      const pos = blk.position || [SLOT_X[cid] ?? 0.5, 0.42];
      chars.push({
        id: cid, face, body, fig,
        xFrac: pos[0], yFrac: pos[1],
        eyeline: blk.eyeline || null,
        gesture: blk.gesture || 'none',
        skin: ch.appearance && ch.appearance.skin,
        coat: ch.appearance && ch.appearance.coat
      });
    }
    const fil = V.FILAMENT.sample(shot, local, dur, 7);
    return {
      t, shotId: shot.id, sceneId: seg.sceneId, local, dur, prog,
      size: shot.size, camera: cam, light, kickerHue,
      characters: chars,
      filament: fil,
      audio: shot.audio || (film.audio && film.audio[shot.id]) || null,
      assets: shot.assets || []
    };
  };

  V.renderFrame = (ctx, film, t, W = 960, H = 540) => {
    const st = V.sampleFrame(film, t);
    const U = V.util;
    ctx.save();
    ctx.clearRect(0, 0, W, H);

    // ---- Ash world (Rule 7) ----
    const bg = V.grade.background(film.vellum.worldAsh, null, null);
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, U.rgbToCss(U.mix(bg, { r: 210, g: 200, b: 180 }, 0.35)));
    g.addColorStop(0.62, U.rgbToCss(bg));
    g.addColorStop(1, U.rgbToCss(U.mix(bg, { r: 70, g: 62, b: 52 }, 0.45)));
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);

    // ---- kicker glow wash (Rule 6): faint backlight bloom on kicker side ----
    const kh = U.hexToRgb(st.kickerHue);
    const glow = ctx.createRadialGradient(W * 0.78, H * 0.30, 10, W * 0.78, H * 0.30, W * 0.55);
    glow.addColorStop(0, U.rgbToCss(kh, 0.16));
    glow.addColorStop(1, U.rgbToCss(kh, 0));
    ctx.fillStyle = glow;
    ctx.fillRect(0, 0, W, H);

    // ---- environment silhouettes by scene location keyword ----
    ctx.fillStyle = 'rgba(52,48,42,0.55)';
    ctx.beginPath(); // ground / cliff mass
    ctx.moveTo(0, H * 0.82);
    ctx.quadraticCurveTo(W * 0.4, H * 0.70, W, H * 0.80);
    ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.closePath(); ctx.fill();
    // lighthouse tower (right third) — present in cliff/lamp scenes
    const loc = (st.sceneId || '').toLowerCase();
    if (loc.indexOf('cliff') > -1 || loc.indexOf('lamp') > -1 || loc.indexOf('terrace') > -1) {
      ctx.fillStyle = 'rgba(38,34,30,0.8)';
      const tx = W * 0.80;
      ctx.fillRect(tx, H * 0.18, W * 0.045, H * 0.64);
      ctx.fillRect(tx - W * 0.012, H * 0.12, W * 0.069, H * 0.07);
      ctx.fillStyle = U.rgbToCss(U.hexToRgb(st.kickerHue), 0.85);
      ctx.beginPath(); ctx.arc(tx + W * 0.022, H * 0.155, H * 0.018, 0, Math.PI * 2); ctx.fill();
    }
    // door threshold (transition motif, Rule 12) in doorway scenes
    if (loc.indexOf('door') > -1 || loc.indexOf('lamp') > -1) {
      ctx.fillStyle = 'rgba(30,26,22,0.35)';
      ctx.fillRect(W * 0.06, H * 0.22, W * 0.10, H * 0.62);
    }

    // ---- characters (back-to-front by yFrac) ----
    const frac = (V.SHOT_HEAD_FRAC[st.size] || 0.5);
    const R = (H * frac) / 2; // head radius px from shot size
    const sorted = st.characters.slice().sort((a, b) => a.yFrac - b.yFrac);
    // camera push-in/pull-out narrows framing: scale subject about center
    const distScale = st.camera.distance ? 1 : 1;
    for (const c of sorted) {
      const cx = c.xFrac * W;
      const groundY = H * (0.30 + c.yFrac * 0.55);
      const cy = groundY - R * 1.0;
      V.drawBody(ctx, cx, cy, R, c.fig, c.body, { skin: c.skin, coat: c.coat });
      V.drawHead(ctx, cx, cy, R, c.face, c.fig, { skin: c.skin, kickerHue: st.kickerHue });

      // ---- anchored props (Rule: assetsAnchored) ----
      if (c.gesture === 'holdsLetter' && (st.assets.indexOf('letter') > -1 || st.assets.indexOf('postcard') > -1)) {
        ctx.save();
        ctx.translate(cx + R * 0.55, cy + R * 1.15 + Math.sin(st.local * 2) * 1.5); // held-breath micro sway
        ctx.rotate(-0.12);
        ctx.fillStyle = '#efe6d4';
        ctx.fillRect(-R * 0.34, -R * 0.22, R * 0.68, R * 0.44);
        ctx.strokeStyle = 'rgba(90,70,50,0.6)';
        ctx.strokeRect(-R * 0.34, -R * 0.22, R * 0.68, R * 0.44);
        ctx.strokeStyle = 'rgba(120,90,60,0.7)';
        ctx.beginPath();
        ctx.moveTo(-R * 0.34, -R * 0.22); ctx.lineTo(0, R * 0.06); ctx.lineTo(R * 0.34, -R * 0.22);
        ctx.stroke();
        ctx.restore();
      }
      if (c.gesture === 'handOnShoulder' && c.id === 'Tomas') {
        ctx.strokeStyle = U.rgbToCss(U.hexToRgb(c.skin || '#c9a98c'), 0.9);
        ctx.lineWidth = Math.max(3, R * 0.16);
        ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.moveTo(cx - R * 1.4, cy + R * 1.25);
        ctx.quadraticCurveTo(cx - R * 0.7, cy + R * 1.05, cx - R * 0.95, cy + R * 0.95);
        ctx.stroke();
      }
    }

    // ---- Drifting Filament (Rule 12) ----
    if (st.filament) {
      const fx = (st.filament.x / 100) * W, fy = (st.filament.y / 100) * H;
      const fg = ctx.createRadialGradient(fx, fy, 0, fx, fy, 14);
      fg.addColorStop(0, U.rgbToCss(kh, st.filament.alpha));
      fg.addColorStop(1, U.rgbToCss(kh, 0));
      ctx.fillStyle = fg;
      ctx.beginPath(); ctx.arc(fx, fy, 14, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = U.rgbToCss(kh, Math.min(1, st.filament.alpha + 0.2));
      ctx.beginPath(); ctx.arc(fx, fy, Math.max(1.2, st.filament.r), 0, Math.PI * 2); ctx.fill();
    }

    // ---- subtle vignette (deep-focus baseline still grades edges) ----
    const vg = ctx.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 0.95);
    vg.addColorStop(0, 'rgba(0,0,0,0)');
    vg.addColorStop(1, 'rgba(10,8,6,0.28)');
    ctx.fillStyle = vg;
    ctx.fillRect(0, 0, W, H);

    ctx.restore();
    return st;
  };

  V.createPlayer = (canvas, film) => {
    const ctx = canvas.getContext('2d');
    let current = film, playing = false, t0 = 0, offset = 0, raf = null, lastTs = 0;
    const draw = (t) => V.renderFrame(ctx, current, t, canvas.width, canvas.height);
    const loop = (ts) => {
      if (!playing) return;
      const dt = lastTs ? (ts - lastTs) / 1000 : 0;
      lastTs = ts;
      offset = Math.min(offset + dt, current.duration);
      draw(offset);
      if (offset >= current.duration) { playing = false; return; }
      raf = requestAnimationFrame(loop);
    };
    draw(0);
    return {
      play() { if (playing) return; if (offset >= current.duration) offset = 0; playing = true; lastTs = 0; raf = requestAnimationFrame(loop); },
      pause() { playing = false; if (raf) cancelAnimationFrame(raf); },
      seek(sec) { offset = V.util.clamp(sec, 0, current.duration); draw(offset); },
      setFilm(f) { current = f; offset = 0; draw(0); },
      time() { return offset; },
      playing() { return playing; },
      duration() { return current.duration; }
    };
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = V;
})();
