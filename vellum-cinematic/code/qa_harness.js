#!/usr/bin/env node
/* VELLUM QA HARNESS — doc J.
 * Usage:  node code/qa_harness.js [filmName]
 *   filmName: lighthouseKeeper (gn) | postcardAtDusk — default: run BOTH.
 * Exit code 0 = GATE_COMPILE + GATE_RENDER pass (GATE_VISUAL is human, J.4).
 * Loads engine modules in dependency order (same order as player.html).
 */
const fs = require('fs');
const path = require('path');
const root = __dirname;
const order = ['constants', 'facs', 'body', 'camera', 'lighting', 'character', 'filament', 'director', 'render2d', 'qa', 'compile'];
for (const m of order) require(path.join(root, 'engine', m + '.js'));
require(path.join(root, 'films', 'theLighthouseKeeper.js'));
require(path.join(root, 'films', 'thePostcardAtDusk.js'));
const V = global.VELLUM;

function runFilm(key) {
  const bp = V.FILMS[key];
  console.log('\n============================================================');
  console.log(`FILM: ${bp.title}  (${key})`);
  console.log('============================================================');
  const res = V.qa.run(bp);
  console.log(`Duration: ${res.film.duration.toFixed(1)}s | Shots: ${res.film.timeline.length} | Frames sampled (render QA): ${res.film.duration ? Math.floor(res.film.duration / 0.5) + 1 : 0}`);
  console.log('\n-- CHECKS --');
  for (const c of res.checks) console.log(`  [${c.status.padEnd(5)}] ${c.id}${c.detail ? ' — ' + c.detail : ''}`);
  if (res.warns.length) { console.log('\n-- WARNINGS (logged, non-gating) --'); for (const w of res.warns) console.log('  WARN ' + w); }
  if (res.errors.length) { console.log('\n-- ERRORS --'); for (const e of res.errors) console.log('  ERROR ' + e); }
  console.log(`\nGATE_COMPILE: ${res.gateCompile ? 'PASS' : 'FAIL'}  GATE_RENDER: ${res.gateRender ? 'PASS' : 'FAIL'}  GATE_VISUAL: PENDING (human/director frame inspection, J.4)`);
  // write machine-readable report next to harness output
  const report = { film: key, title: bp.title, durationSec: res.film.duration, gateCompile: res.gateCompile, gateRender: res.gateRender, gateVisual: 'pending-human-inspection', errors: res.errors, warns: res.warns, checks: res.checks };
  const outPath = path.join(root, 'films', `qaReport_${key}.json`);
  fs.writeFileSync(outPath, JSON.stringify(report, null, 2));
  console.log(`Report written: ${outPath}`);
  return res.pass;
}

const arg = process.argv[2];
let ok = true;
if (arg) {
  if (!V.FILMS[arg]) { console.error(`Unknown film '${arg}'. Available: ${Object.keys(V.FILMS).join(', ')}`); process.exit(2); }
  ok = runFilm(arg);
} else {
  for (const k of Object.keys(V.FILMS)) ok = runFilm(k) && ok;
}
console.log('\n============================================================');
console.log(ok ? 'OVERALL: PASS (compile + render gates)' : 'OVERALL: FAIL — fix blueprint data, re-run (doc J.5 loop)');
console.log('============================================================');
process.exit(ok ? 0 : 1);
