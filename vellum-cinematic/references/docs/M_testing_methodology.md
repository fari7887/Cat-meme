# M. PRACTICAL TESTING & IMPROVEMENT METHODOLOGY

How this system proves — repeatedly and mechanically — that a film is correct
enough to ship, and how it improves without regressing. Implements doc J.

---

## M.1 THE THREE LAYERS (run in this order, every change)

| Layer | Tool | Catches | Gate |
|---|---|---|---|
| 1 Static QA | `node code/qa_harness.js` (23 checks) | Schema, axis/30°/lens/eyeline, AU validity & progression, body clusters, reaction delays, assets anchored/present, light continuity, transitions, audio sync, filament discipline, perspective/clipping, proportions | GATE_COMPILE |
| 2 Render-numeric QA | same harness (`qa.render`) | NaN/∞ in sampled state, kicker hue present, iris ratio = 0.82, determinism (same t ⇒ identical frame) | GATE_RENDER |
| 3 Visual inspection | Contact sheet / player + human or director-LLM review | "Does the face read? Is the camera justified? Does the kicker separate figure from ground?" | GATE_VISUAL (never auto-passed) |

**Discipline (J.5):** fix the *blueprint data*, never patch pixels. Wrong face ⇒
adjust the AU track or `facialProfile`; wrong framing ⇒ adjust the shot/camera spec.

## M.2 WHAT WAS ACTUALLY RUN FOR THIS DELIVERY (2026-12-27)

| Command | Result |
|---|---|
| `node code/qa_harness.js` | **PASS** both films: Lighthouse 46.5 s/10 shots (94 frames sampled), Postcard 17.5 s/4 shots (36 frames); 23/23 checks, 0 errors, 0 warns |
| `node code/failure_injection_test.js` | **5/5 defect classes caught** (M.3) |
| `node code/render_smoke_test.js` | **PASS** — real renderer executed headlessly (mock ctx) at every shot start/mid/end; correct shot sequence both films |
| `node code/director_demo.js` | Decision functions produce justified shot/sound/reaction plans (M.4) |
| `python3 code/build_player.py` + `node --check` on both script blocks | Player builds (87 KiB, zero external refs); syntax clean |

## M.3 FAILURE-INJECTION CATALOG (proof the QA has teeth)

Each defect is injected into a copy of the lighthouse blueprint; QA must ERROR:

| # | Injected defect | Expected catch (verbatim class) |
|---|---|---|
| 1 | Neutral → full grief in 0.05 s | `instant emotion switch … (no anticipation/reaction)` |
| 2 | `axisSide` flipped mid-scene | `crossed 180° axis without declared crossAxis` |
| 3 | Asset with no anchor + absent from shot | `asset has no anchor/parent (floating risk)` + `missing in s2_2` |
| 4 | Reaction 10 ms vs 280 ms baseline | `reaction 10ms < baseline 280ms` |
| 5 | Camera move with `reason` deleted | `camera move 'pushIn' has no reason` |

Add a row here whenever a new real-world bug escapes — the injection test grows with scar tissue.

## M.4 REGRESSION & GOLDEN-FRAME METHOD (Phase 1, doc L)

1. Export approved frames (player contact sheet) → store hash per (shot, t).
2. On any engine change: re-render, compare hashes; intentional changes require
   updating goldens *with a note in the director log* (what changed and why).
3. `qaReport_<film>.json` is diffed in review: new WARNs must be explained, new ERRORs block.

## M.5 VISUAL INSPECTION PROTOCOL (GATE_VISUAL)

For each shot, the inspector answers — in writing, in `qaVisualNotes`:

1. Face: does the expression read as intended *without* the label? Any plastic/cute drift?
2. Body: is the cue a cluster (≥3 coherent signals) or a stray? Feet/props grounded?
3. Camera: can I state why it is here, at this size, moving or still? (Else: Rule 10 violation.)
4. Light: key direction consistent with the scene? Kicker rim visible on the back edge?
5. Edit: does the cut land on the breath / before expectation (Rule 11)? Reaction allowed to play?
6. Motif: filament present only where scripted? Transition invisible within scenes?

A shot ships only when all six are "yes" or the exception is documented in the scene bible.

## M.6 REAL BUG CASE STUDIES FROM THIS BUILD (methodology working as intended)

| Bug | Caught by | Fix (in engine/data, not pixels) |
|---|---|---|
| Eyelines matched wrongly in s3 blocking | `qa_harness` eyelineMatch | Corrected blocking data |
| `lensFor('intimate')` fell through to 40 mm | `director_demo` output review | Synonym-tolerant `lensFor` in `camera.js` |
| Instant-emotion threshold too lax (0.9) | `failure_injection_test` "uncaught" | Threshold → 0.5 @ <120 ms (still zero false positives on both films) |
| Shoulder width ≈3 px in `drawBody` | Code review vs Rule 1 math | Head-relative pixel computation |
| Stray `}` in s3_3 shot object | `node --check` | Data fix; harness now the permanent check |

## M.7 IMPROVEMENT LOOP (per film, forever)

```
write blueprint → qa_harness → fix data → render smoke → watch contact sheet
→ director notes → fix data → re-run ALL (harness + injection + smoke)
→ GATE_VISUAL sign-off → ship + archive qaReport + goldens
```

Never ship on GATE_COMPILE alone. Never weaken a check to make a film pass —
weaken only with a documented L-phase decision and a new injection test proving
the weakened boundary.
