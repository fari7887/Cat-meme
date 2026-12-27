#!/usr/bin/env node
/* FAILURE-INJECTION TEST (doc M): prove QA catches deliberate blueprint damage.
 * Run: node code/failure_injection_test.js
 * Expected: all injected defects reported as ERRORs, gateCompile=false.
 */
const path = require('path');
['constants', 'facs', 'body', 'camera', 'lighting', 'character', 'filament', 'director', 'render2d', 'qa', 'compile']
  .forEach(m => require(path.join(__dirname, 'engine', m + '.js')));
require(path.join(__dirname, 'films', 'theLighthouseKeeper.js'));
const V = global.VELLUM;

const broken = JSON.parse(JSON.stringify(V.FILMS.lighthouseKeeper));
// 1 instant emotion: neutral -> full grief in 0.05s (violates anticipation/reaction, doc D/E)
broken.faceTracks.s2_2.Tomas = [
  { t: 0, AU: Object.assign({}, V.EXPRESSIONS.neutral) },
  { t: 0.05, AU: Object.assign({}, V.EXPRESSIONS.grief) }
];
// 2 crossed 180 axis mid-scene without declaration (doc C.6)
broken.shots.s2_2.axisSide = -1;
// 3 floating asset: no anchor, must appear but doesn't in shot assets (doc J#3/#15)
broken.assets.push({ id: 'ghostProp', must_appear_in: ['s2_2'] });
// 4 reaction faster than character baseline (doc E.4)
broken.reactions[0].delayMs = 10;
// 5 unmotivated camera move (doc C.3 / Rule 10)
delete broken.shots.s2_1.move.reason;

const r = V.qa.run(broken);
console.log('INJECTED DEFECTS -> QA RESULT');
r.errors.forEach(e => console.log('  ERROR ' + e));
console.log(`\ngateCompile=${r.gateCompile} (expected false)`);
const caught = ['instant emotion switch', 'crossed', 'ghostProp', '< baseline', 'no reason'];
const missing = caught.filter(c => !r.errors.join(' ').includes(c));
console.log(missing.length ? `UNCAUGHT: ${missing.join(', ')}` : 'ALL 5 DEFECT CLASSES CAUGHT');
process.exit(r.gateCompile === false && missing.length === 0 ? 0 : 1);
