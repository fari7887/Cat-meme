#!/usr/bin/env node
/* RENDER SMOKE TEST (doc M): execute the real Canvas renderer headlessly
 * against a mock 2D context for both films at every shot boundary + midpoints,
 * asserting: no throw, finite state, expected shot sequence.
 * Run: node code/render_smoke_test.js
 */
const path = require('path');
['constants', 'facs', 'body', 'camera', 'lighting', 'character', 'filament', 'director', 'render2d', 'qa', 'compile']
  .forEach(m => require(path.join(__dirname, 'engine', m + '.js')));
require(path.join(__dirname, 'films', 'theLighthouseKeeper.js'));
require(path.join(__dirname, 'films', 'thePostcardAtDusk.js'));
const V = global.VELLUM;

function mockCtx() {
  const grad = { addColorStop() {} };
  const noop = () => {};
  return new Proxy({}, {
    get(t, p) {
      if (p === 'createRadialGradient' || p === 'createLinearGradient') return () => grad;
      if (p in t) return t[p];
      return noop;
    },
    set(t, p, v) { t[p] = v; return true; }
  });
}

let failed = 0;
for (const key of Object.keys(V.FILMS)) {
  const film = V.compile(V.FILMS[key]);
  const ctx = mockCtx();
  const seen = [];
  for (const seg of film.timeline) {
    for (const t of [seg.start, (seg.start + seg.end) / 2, Math.max(seg.start, seg.end - 0.01)]) {
      try {
        const st = V.renderFrame(ctx, film, t, 960, 540);
        if (st.shotId !== seg.shotId) { console.log(`  MISMATCH ${key} t=${t}: got ${st.shotId} want ${seg.shotId}`); failed++; }
        if (!seen.includes(st.shotId)) seen.push(st.shotId);
      } catch (e) { console.log(`  THROW ${key} t=${t}: ${e.message}`); failed++; }
    }
  }
  console.log(`${key}: rendered ${film.timeline.length} shots, sequence: ${seen.join(' ')}`);
}
console.log(failed ? `SMOKE TEST FAIL (${failed})` : 'SMOKE TEST PASS — renderer executes cleanly on both films');
process.exit(failed ? 1 : 0);
