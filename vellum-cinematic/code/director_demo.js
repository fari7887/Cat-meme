#!/usr/bin/env node
/* DIRECTOR DEMO (doc H): show decideShot/decideSound/reactionPlan outputs.
 * Run: node code/director_demo.js
 */
const path = require('path');
['constants', 'facs', 'body', 'camera', 'lighting', 'character', 'filament', 'director', 'render2d', 'qa', 'compile']
  .forEach(m => require(path.join(__dirname, 'engine', m + '.js')));
const V = global.VELLUM;
const beats = [
  { intention: 'arrival', emotion: 'anticipation', intensity: 0.5 },
  { intention: 'devastating-news', emotion: 'grief', intensity: 0.95 },
  { intention: 'intimate-confession', emotion: 'sadness', intensity: 0.7 },
  { intention: 'isolation-after-loss', emotion: 'grief', intensity: 0.8 },
  { intention: 'farewell', emotion: 'sadness', intensity: 0.6 }
];
for (const b of beats) {
  const d = V.director.decideShot(b);
  console.log(`\nBEAT ${b.intention} (intensity ${b.intensity})`);
  console.log(`  -> ${d.size} @ ${d.lens}mm  angle=${d.angle.type}  move=${d.move.type}${d.move.amount ? ' ' + d.move.amount : ''}`);
  console.log(`  why: ${d.reason}`);
  console.log(`  stillness: ${JSON.stringify(V.director.decideStillness(b))}`);
  console.log(`  sound: ${JSON.stringify(V.director.decideSound(b))}`);
}
const tomas = { reactionDelayMs: 280, facialProfile: { gain: 1.05, strategy: 'show' } };
const plan = V.director.reactionPlan(tomas, 'devastating-news', 0);
console.log('\nREACTION PLAN (Tomas, devastating-news): delaySec=' + plan.delaySec);
plan.faceTrack.forEach((k, i) => console.log(`  face[${i}] t=${k.t.toFixed(2)} AU15=${(k.AU['15'] || 0).toFixed(2)} pupil=${k.pupil || 1}`));
console.log('  body breath modes: ' + plan.bodyTrack.map(b => b.breathMode).join(' -> '));
console.log('\nCONCEALMENT (Mara): ' + JSON.stringify(V.director.decideConcealment({ facialProfile: { strategy: 'conceal' } })));
