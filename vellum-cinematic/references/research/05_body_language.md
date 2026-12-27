# Research Wave 3: Body Language & Nonverbal Communication (verified)

## CORE SCIENCE
Sources: Psychology Town (Decoding Non-Verbal Cues; Detecting Deception), Cold Reading (signals), Dark Psychology (Body Language Science), RD.com (How to Read Body Language).

- Nonverbal = facial expression + posture + gesture + gaze + proxemics + autonomic responses. Largely automatic/unconscious → read as "more honest" than words when verbal/nonverbal conflict.
- Mehrabian: ~93% emotional meaning is nonverbal (often-cited; caveat: NOT universal to all communication — only emotional/affective content).
- Ekman cross-cultural studies (incl. Fore people, PNG): 6 universal emotions recognized across cultures — anger, fear, disgust, happiness, sadness, surprise. (Note: "contempt" often added as 7th in later work.)
- Brain reads facial emotional state in ~200 ms (Glasgow study).
- **Micro-expressions**: involuntary flashes lasting 1/25–1/5 sec (Ekman), revealing suppressed emotion. BUT strong caveats: METT training showed no better than chance; micro-expressions only ~2% of facial movements; not reliable as deception indicators. Use as ACCENT, not proof.

## KEY NONVERBAL CLUSTERS (translatable to code)
- **Eyebrows/forehead**: inner brow raise (AU1) = surprise/interest/appeal; brow lowerer (AU4) = anger/concentration/sadness; "eye blocking" (rubbing/covering eyes) = wish to exclude unwanted info (survival mechanism).
- **Eye contact / gaze**:
  - Sustained = engagement/confidence OR dominance challenge (context).
  - Aversion = discomfort/shyness/cultural/power-submission. **Gaze aversion is NOT diagnostic of lying** (Vrij, Portsmouth; 80%+ deception researchers agree).
  - Upward break = visual thinking; downward break = emotional processing.
  - High-status: looks more when speaking, less when listening.
  - Pupils dilate involuntarily with interest/arousal (Hess) — can't be faked → code as autonomic accent.
  - Rapid blink = stress/discomfort.
- **Head**: instinctive pull-back from uncomfortable message = creating distance. "Look out!" → shoulders raise, head pulls down between them (flinch/startle).
- **Shoulders**:
  - Raise = "I don't know"/uncertainty; shrug = uncertainty/deception-min minimization.
  - Square to you = engagement; turned away = partial disengagement/preparing to exit.
  - Tense/raised = stress/defensiveness. **Shoulders often more honest than face in polite contexts.**
- **Arms/torso**:
  - Crossed arms = defensive/cold/habitual — NOT deterministic; context required.
  - Physical contraction (rounded shoulders, caved chest, elbows tucked) = insecure/weak/vulnerable/ashamed/guilty (Goman).
  - Open posture = availability/warmth.
- **Hands/self-touch**: self-adaptors (touching, adjusting clothing, scratching) increase under cognitive load / high stakes → nervousness OR lying OR stress. Higher frequency + longer gaze aversion under pressure = cluster.
- **Touch**: non-romantic touch (arm/shoulder) = care/concern/connection (needs corroborating signals).
- **Nodding** while other speaks = engagement; **forward lean** = interest/intensity.

## CRITICAL METHOD RULE (for our system)
- NEVER read a single cue in isolation. Read **clusters of ≥3 thematically-related cues** triggered by a specific stimulus.
- Establish a **baseline** per character (their neutral/resting posture & gesture vocabulary) → deviations = meaning.
- Culture/personality/context modulate everything. The system must encode per-character baselines and per-scene context.
- Verbal/nonverbal incongruence is the richest signal: a character who says "I'm fine" with tight jaw + raised shoulders + averted gaze → trust body, not words.

## CODE MAPPING
- Body state = vector of params: postureOpen[0..1], shoulderTension[0..1], lean[−1..1], gazeTarget(x,y,z or 'away'), gazeAversion[0..1], headTilt, armCross[0..1], selfTouch[bool/freq], blinkRate, pupilDilate[0..1].
- Reaction timing: gaze aversion onset ~120–300ms after stimulus; shoulder raise ~80–150ms; full posture shift 200–600ms.
- Cluster validation: `emotionScore = sum(weighted cues)` against baseline; flag if single-cue.
