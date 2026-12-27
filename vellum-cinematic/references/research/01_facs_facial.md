# Research Wave 1: Facial Expression Science (FACS)

## Source Set
- [FACS Wikipedia](https://en.wikipedia.org/wiki/Facial_Action_Coding_System)
- [Paul Ekman Group – FACS](https://www.paulekman.com/facial-action-coding-system/)
- [Cohn (2007) Observer-Based Measurement of Facial Expression](http://www.jeffcohn.net/wp-content/uploads/2020/01/Cohn-chapter-2007.pdf)
- [Noldus – FaceReader and FACS](https://noldus.com/shared/resources/book/noldus-white-papers-resources/chapter/facereader/page/facereader-and-the-facial-action-coding-system-facs)
- [Miami SAGE Encyclopedia FACS chapter](https://local.psy.miami.edu/faculty/dmessinger/c_c/rsrcs/rdgs/emot/FACSChapter_SAGEEncyclopedia.pdf)

## Verified Facts
- FACS (Ekman & Friesen, 1978; revised 2002 with Hager) taxonomizes facial movement into **Action Units (AUs)**.
- AUs are based on muscle contractions; 27-30 facial AUs (Ekman counted 44 total codes incl. head/eye/visibility), 9 upper-face + 18 lower-face in 2002 edition.
- Intensity is coded A–E (A trace → E maximum). Lowercase e.g. AU1A = weakest trace.
- FACS is **descriptive, not interpretive**: it does not assign emotion. Interpretation lives in EMFACS / FACSAID.
- Key AUs:
  - AU1 Inner brow raiser (frontalis medialis)
  - AU2 Outer brow raiser (frontalis lateralis)
  - AU4 Brow lowerer (corrugator, depressor supercilii, depressor glabellae)
  - AU5 Upper lid raiser (levator palpebrae)
  - AU6 Cheek raiser / orbicularis oculi orbitalis (true smile "Duchenne" marker: AU6 + AU12)
  - AU7 Lid tightener (orbicularis oculi palpebralis)
  - AU9 Nose wrinkler
  - AU10 Upper lip raiser
  - AU12 Lip corner puller (zygomaticus major — social smile)
  - AU15 Lip corner depressor (depressor anguli oris)
  - AU17 Chin raiser (mentalis)
  - AU20 Lip stretcher (risorius)
  - AU23 Lip tightener
  - AU24 Lip pressor (orbicularis oris)
  - AU25 Lips part
  - AU26 Jaw drop
  - AU45 (not in main list above but standard) Blink
- Combinations can be **additive** (AU1+2) or **non-additive** (modify each other).
- Reliability note: AU7 (lid tighten) and AU22 (lip funneler, in newer) had lower coder reliability; similar AUs confuse.
- FACS requires frame-by-frame + slow-motion viewing to identify AUs.

## Professional Translation
Use AUs as a parameter vocabulary for facial rigs. Each AU = one driven parameter in [0..1] (or A-E mapped to 0..1). Build expressions as AU combinations. This gives verifiable, anatomy-based control instead of "make him sad."

## Code Mapping
Facial rig = object of AU parameters:
```
face.AU = {1:0, 2:0, 4:0, 5:0, 6:0, 7:0, 9:0, 10:0, 12:0, 15:0, 17:0, 20:0, 23:0, 24:0, 25:0, 26:0}
```
A "sad" base = {1:0.3, 4:0.4, 15:0.5, 17:0.2}. A "Duchenne smile" = {6:0.8, 12:0.8}. Animator interpolates these over time for emotional beats.
