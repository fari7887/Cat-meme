/* VELLUM ENGINE — character.js
 * Procedural 2D rig implementing Vellum proportions (Rule 1) + Quiet Eye (Rule 2).
 * Pure geometry; the renderer draws it. No external assets.
 */
(function () {
  const V = (typeof window !== 'undefined') ? (window.VELLUM = window.VELLUM || {})
                                           : (global.VELLUM = global.VELLUM || {});

  // Build a parametric skeleton/figure spec from a character profile + body state.
  V.buildFigure = (char, body, t) => {
    const p = char.proportions || V.CONST.proportion;
    const headH = 0.24; // meters
    const totalH = p.heightHeads * headH;
    const shoulderW = p.shoulderHeads * headH;
    // posture: open => wider shoulders, upright; contracted => narrowed, hunched
    const open = body.postureOpen ?? 0.8;
    const shW = shoulderW * V.util.lerp(0.78, 1.08, open);
    const spineFlex = V.util.lerp(8, -2, open); // degrees forward lean baseline
    const lean = body.lean || 0;
    const headTilt = body.headTilt || 0;
    const shoulderRaise = body.shoulderRaise || 0;
    return {
      totalH, headH, shoulderW: shW,
      spineFlex: spineFlex + lean * 6,
      headTilt,
      shoulderRaiseDeg: shoulderRaise * 12,
      breath: body.breathRate || 12,
      breathAmp: body.breathAmp ?? 0.5
    };
  };

  // Draw a Vellum-compliant head given AU sample + figure, onto a canvas ctx.
  // cx,cy = center of head; R = head radius (px). au = sampled AU vector.
  V.drawHead = (ctx, cx, cy, R, au, fig, opts = {}) => {
    const C = V.CONST;
    const skin = opts.skin || '#c9a98c';
    const skinRgb = V.util.hexToRgb(skin);
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(V.util.deg2rad(fig.headTilt || 0));

    // ---- skull / face base (matte) ----
    const faceGrad = ctx.createRadialGradient(-R * 0.2, -R * 0.2, R * 0.2, 0, 0, R * 1.1);
    faceGrad.addColorStop(0, V.util.rgbToCss(V.util.mix(skinRgb, { r: 255, g: 240, b: 225 }, 0.15)));
    faceGrad.addColorStop(1, V.util.rgbToCss(V.util.mix(skinRgb, { r: 60, g: 40, b: 30 }, 0.18)));
    ctx.fillStyle = faceGrad;
    ctx.beginPath();
    ctx.ellipse(0, 0, R * 0.82, R, 0, 0, Math.PI * 2);
    ctx.fill();

    // ---- VELLUM SUBSURFACE (Rule 3): warm amber only on thin edges ----
    // ears
    for (const s of [-1, 1]) {
      const ex = s * R * 0.82, ey = R * 0.05;
      const g = ctx.createRadialGradient(ex, ey, 0, ex, ey, R * 0.22);
      const sc = V.util.hexToRgb(C.sss.color);
      const inten = V.util.lerp(C.sss.intensity[0], C.sss.intensity[1], 0.5);
      g.addColorStop(0, V.util.rgbToCss(sc, inten));
      g.addColorStop(1, V.util.rgbToCss(sc, 0));
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.ellipse(ex, ey, R * 0.16, R * 0.22, 0, 0, Math.PI * 2); ctx.fill();
    }
    // nose wing + lower lip warm scatter
    const warm = V.util.hexToRgb(C.sss.color);
    const lipG = ctx.createRadialGradient(0, R * 0.55, 0, 0, R * 0.55, R * 0.3);
    lipG.addColorStop(0, V.util.rgbToCss(warm, 0.22));
    lipG.addColorStop(1, V.util.rgbToCss(warm, 0));
    ctx.fillStyle = lipG;
    ctx.beginPath(); ctx.ellipse(0, R * 0.55, R * 0.22, R * 0.16, 0, 0, Math.PI * 2); ctx.fill();

    // ---- EYES (Quiet Eye, Rule 2) ----
    const eyeY = -R * 0.08, eyeDX = R * 0.34, eyeR = R * 0.2;
    const browY = -R * 0.42;
    for (const s of [-1, 1]) {
      const ex = s * eyeDX;
      // sclera (not pure white)
      ctx.fillStyle = '#e8e2da';
      ctx.beginPath(); ctx.ellipse(ex, eyeY, eyeR, eyeR * 0.62, 0, 0, Math.PI * 2); ctx.fill();
      // iris ratio 0.82 of opening (Rule 2) + pupil dilation accent
      const irisR = eyeR * C.quietEye.irisRatio * (au.pupil || 1);
      ctx.fillStyle = '#4a3320';
      ctx.beginPath(); ctx.arc(ex, eyeY, irisR, 0, Math.PI * 2); ctx.fill();
      // limbal ring (soft)
      ctx.strokeStyle = 'rgba(30,20,10,0.5)'; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.arc(ex, eyeY, irisR, 0, Math.PI * 2); ctx.stroke();
      // blink (AU45 = blink 0..1 closes lid)
      const blink = au.blink || 0;
      if (blink > 0) {
        ctx.fillStyle = V.util.rgbToCss(skinRgb);
        ctx.beginPath();
        ctx.ellipse(ex, eyeY, eyeR * 1.02, eyeR * 0.62 * (1 - blink) + 0.5, 0, 0, Math.PI * 2);
        ctx.fill();
      }
      // upper lid raise (AU5) and lid tightener (AU7)
      const lidLift = (au.AU['5'] || 0) * R * 0.08;
      ctx.fillStyle = V.util.rgbToCss(V.util.mix(skinRgb, { r: 60, g: 40, b: 30 }, 0.2));
      ctx.beginPath();
      ctx.ellipse(ex, eyeY - eyeR * 0.62 - lidLift * 0.3, eyeR * 1.05, eyeR * 0.4, 0, 0, Math.PI);
      ctx.fill();

      // ---- BROWS driven by AU1/2 (raise) and AU4 (lower) ----
      const bx = ex, by = browY;
      const raise = ((au.AU['1'] || 0) * 0.5 + (au.AU['2'] || 0) * 0.5);
      const lower = (au.AU['4'] || 0);
      const innerY = by - raise * R * 0.18 + lower * R * 0.16; // inner brow
      const outerY = by - raise * R * 0.10 + lower * R * 0.04;
      ctx.strokeStyle = '#3a2a1c'; ctx.lineWidth = Math.max(2, R * 0.05);
      ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.moveTo(bx - s * R * 0.22, outerY);
      ctx.quadraticCurveTo(bx, by - R * 0.02, bx + s * R * 0.22, innerY);
      ctx.stroke();
    }

    // ---- MOUTH driven by AU12(up)/15(down)/17(chin)/24(press)/25(part)/26(jaw) ----
    const mY = R * 0.5;
    const up = au.AU['12'] || 0, down = au.AU['15'] || 0, chin = au.AU['17'] || 0;
    const press = au.AU['24'] || 0, part = au.AU['25'] || 0, jaw = au.AU['26'] || 0;
    const cornerY = mY + down * R * 0.12 - up * R * 0.12;
    const cornerX = R * 0.26;
    ctx.strokeStyle = '#7a3b30'; ctx.lineWidth = Math.max(2, R * 0.045);
    ctx.beginPath();
    // lips: slight upward/downward corners + press flattens
    const open = part * R * 0.10 + jaw * R * 0.18;
    ctx.moveTo(-cornerX, cornerY - up * R * 0.02);
    ctx.quadraticCurveTo(0, mY + 0.04 * R - press * R * 0.05, cornerX, cornerY - up * R * 0.02);
    ctx.stroke();
    if (open > 1) {
      ctx.fillStyle = '#3a1410';
      ctx.beginPath(); ctx.ellipse(0, mY + R * 0.02, cornerX * 0.5, open, 0, 0, Math.PI * 2); ctx.fill();
    }

    // ---- TEARS (grief) ----
    if (au.tear && au.tear > 0.05) {
      ctx.fillStyle = `rgba(200,225,235,${V.util.clamp(au.tear, 0, 1) * 0.8})`;
      for (const s of [-1, 1]) {
        ctx.beginPath(); ctx.ellipse(s * eyeDX - R * 0.02, eyeY + R * 0.2, R * 0.03, R * 0.07, 0, 0, Math.PI * 2); ctx.fill();
      }
    }

    // ---- VELLUM KICKER (Rule 6): thin rim on the back edge ----
    const kh = V.util.hexToRgb(opts.kickerHue || '#FFB347');
    ctx.strokeStyle = V.util.rgbToCss(kh, 0.55);
    ctx.lineWidth = Math.max(1.5, R * 0.04);
    ctx.beginPath();
    ctx.ellipse(0, 0, R * 0.86, R * 1.04, 0, Math.PI * 0.62, Math.PI * 1.18); // back-ish arc
    ctx.stroke();

    ctx.restore();
  };

  // Draw body (torso + shoulders) under the head — uses figure + body state.
  V.drawBody = (ctx, cx, cy, R, fig, body, opts = {}) => {
    ctx.save();
    ctx.translate(cx, cy + R * 0.9);
    const shW = (fig.shoulderW / (fig.headH || 0.24)) * (2 * R); // shoulderHeads * headHeightPx (Rule 1)
    const raiseY = fig.shoulderRaiseDeg;
    const tension = body.shoulderTension || 0;
    // neck (elongated, Rule 1)
    ctx.fillStyle = opts.skin || '#c9a98c';
    ctx.fillRect(-R * 0.12, -R * 0.55, R * 0.24, R * 0.7);
    // shoulders / torso (open => broader)
    const grad = ctx.createLinearGradient(0, 0, 0, R * 3);
    grad.addColorStop(0, opts.coat || '#6b6258');
    grad.addColorStop(1, '#3a352f');
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.moveTo(-shW / 2, -raiseY);
    ctx.quadraticCurveTo(0, -raiseY - R * 0.2, shW / 2, -raiseY);
    ctx.lineTo(shW * 0.42, R * 3.2);
    ctx.lineTo(-shW * 0.42, R * 3.2);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  };
})();
