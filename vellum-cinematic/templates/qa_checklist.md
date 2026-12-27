# QA CHECKLIST — copy per film, tick in order (docs J + M)

## Automated (must all pass before visual review)
- [ ] `node --check` on every touched JS file
- [ ] `node code/qa_harness.js <film>` → **GATE_COMPILE ✅ GATE_RENDER ✅**, 0 ERRORs
- [ ] `node code/render_smoke_test.js` → PASS (both films, correct shot sequence)
- [ ] `node code/failure_injection_test.js` → 5/5 defect classes still caught
- [ ] `qaReport_<film>.json` reviewed: every WARN explained in one line

## Visual — GATE_VISUAL (doc M.5, six questions per shot)
- [ ] Face reads without its label; no plastic/cute drift (quiet eye, matte skin)
- [ ] Body cue is a cluster vs that character's baseline; props grounded/anchored
- [ ] Camera: size + stillness/movement stateable in one sentence each (Rule 10)
- [ ] Light: key consistent per scene; kicker rim visible; skin protected from grade
- [ ] Edit: cut on breath/before expectation; reaction allowed to play (Rule 11)
- [ ] Motif: filament only where scripted; transitions invisible within scenes

## Ship
- [ ] Bibles + asset registry updated from `templates/`
- [ ] `python3 code/build_player.py` rebuilt; player watched start→finish once
- [ ] Director notes resolved or exceptions documented in scene bible
