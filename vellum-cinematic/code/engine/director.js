/* VELLUM ENGINE — director.js
 * Film-direction intelligence (doc H decision protocol, §10 of brief).
 * Pure decision functions: beat intention IN -> justified shot/camera OUT.
 * Every output carries a `reason` string — no unmotivated choices (Rule 10).
 */
(function () {
  const V = (typeof window !== 'undefined') ? (window.VELLUM = window.VELLUM || {})
                                           : (global.VELLUM = global.VELLUM || {});

  V.director = {
    /* Decide shot size + lens intent + move from a beat.
     * beat: {intention, emotion, intensity(0..1), powerRelation, subjectCount}
     * intention examples: 'arrival','realization','devastating-news','intimate-confession',
     *                     'isolation-after-loss','confrontation','farewell','wonder'
     */
    decideShot(beat) {
      const I = beat.intensity ?? 0.5;
      const why = [];
      let size = 'MS', lensIntent = 'normal', move = { type: 'static' };
      const setMove = (type, extra, reason) => { move = Object.assign({ type, reason }, extra || {}); why.push(reason); };

      switch (beat.intention) {
        case 'arrival':
          size = 'WS'; lensIntent = 'environment';
          why.push('wide establishes geography + smallness against environment (C.1)');
          break;
        case 'realization':
          size = I > 0.75 ? 'CU' : 'MCU'; lensIntent = 'intimate';
          if (I > 0.6) setMove('pushIn', { amount: 0.06 }, 'slow push-in narrows world to the realization (earned move, Rule 10)');
          else why.push('holds still so the thought, not the camera, moves');
          break;
        case 'devastating-news':
          size = 'CU'; lensIntent = 'intimate';
          why.push('reaction > dialogue: hold a still CU and let the face carry the beat (Rule 10/11)');
          break;
        case 'intimate-confession':
          size = 'MCU'; lensIntent = 'intimate';
          why.push('85mm compression + shallow intimacy without voyeurism');
          break;
        case 'isolation-after-loss':
          size = 'WS'; lensIntent = 'environment';
          setMove('pullOut', { amount: 0.10 }, 'pull-out leaves the character behind in frame (C.3)');
          break;
        case 'confrontation':
          size = beat.powerRelation && beat.powerRelation !== 'equal' ? 'MCU' : 'MS';
          lensIntent = 'normal';
          why.push('matched lens for both sides unless powerShift is declared (C.6 lens rule)');
          break;
        case 'farewell':
          size = 'MWS';
          why.push('medium-wide keeps both figures + threshold in frame; stillness honors the beat');
          break;
        case 'wonder':
          size = 'WS'; lensIntent = 'wide';
          why.push('wide lens + deep focus: scale is the emotion');
          break;
        default:
          why.push('default: medium shot, normal lens, still — escalate only with cause (Rule 10)');
      }
      if (beat.subjectCount > 1 && (size === 'CU' || size === 'ECU')) {
        size = 'MCU'; why.push('two subjects present: stepped back to MCU to keep the relationship readable');
      }
      if (I > 0.85 && beat.intention !== 'arrival' && beat.intention !== 'wonder') {
        why.push('peak intensity licenses one step closer (C.1 escalation)');
        const ladder = ['WS', 'MWS', 'MS', 'MCU', 'CU', 'ECU'];
        const i = ladder.indexOf(size);
        if (i > -1 && i < ladder.length - 1) size = ladder[i + 1];
      }
      const angleRelation = beat.powerRelation === 'dominant' ? 'dominant'
        : beat.powerRelation === 'submissive' ? 'submissive'
        : beat.emotion === 'unease' || beat.emotion === 'fear' ? 'unease' : 'equal';
      const moveOut = move.type === 'static'
        ? { type: 'static', reason: move.reason || 'restraint: stillness is the decision (Rule 10)' }
        : move;
      return {
        size, lensIntent, lens: V.lensFor(lensIntent),
        angle: V.angleFor(angleRelation), angleRelation,
        move: moveOut, reason: why.join(' ')
      };
    },

    /* When is stillness more powerful than movement? (brief §10) */
    decideStillness(beat) {
      const still = ['devastating-news', 'realization', 'farewell', 'intimate-confession'].indexOf(beat.intention) > -1
        || (beat.intensity != null && beat.intensity > 0.8 && beat.intention !== 'arrival');
      return {
        still,
        reason: still
          ? 'hold still: movement would comment on the emotion instead of letting it play (Rules 10–11)'
          : 'camera may move: beat is geographic/kinetic, not a held reaction'
      };
    },

    /* Silence vs score (research/09, Rule 11 companion). */
    decideSound(beat) {
      if (beat.intention === 'devastating-news' || beat.intention === 'realization') {
        return { music: 'drop-to-silence', silenceBeats: ['full'], reason: 'silence after impact lets the reaction register; music would tell the audience what to feel' };
      }
      if (beat.intensity != null && beat.intensity > 0.8) {
        return { music: 'thin-diegetic-only', silenceBeats: [], reason: 'strip score, keep room tone/foley close' };
      }
      return { music: 'present-soft', silenceBeats: [], reason: 'score supports, does not lead; dialogue/ambience own the mix' };
    },

    /* Reaction plan: staged AU/body track for a stimulus, per character profile (doc D.2/D.5). */
    reactionPlan(char, stimulus, t0 = 0) {
      const delay = (char.reactionDelayMs || 200) / 1000;
      const gain = (char.facialProfile && char.facialProfile.gain) || 1;
      const E = V.EXPRESSIONS;
      const scaleAU = (au, g) => { const o = {}; for (const k in au) o[k] = V.util.clamp(au[k] * g, 0, 1); return o; };
      const target = stimulus === 'devastating-news' ? E.grief
        : stimulus === 'good-news' ? E.joyDuchenne
        : stimulus === 'shock' ? E.fear : E.surprise;
      const body = (over) => Object.assign(V.emptyBody(), over || {});
      return {
        delaySec: delay,
        faceTrack: [
          { t: t0, AU: scaleAU(E.neutral, gain) },
          { t: t0 + delay, AU: scaleAU(E.neutral, gain), blink: 0 },              // Stage 0: still listening
          { t: t0 + delay + 0.15, AU: scaleAU(E.surprise, gain * 0.55), pupil: 1.12 }, // Stage 1: catch
          { t: t0 + delay + 0.55, AU: scaleAU(target, gain), pupil: 1.18, tear: stimulus === 'devastating-news' ? 0.25 : 0 } // Stage 2–3
        ],
        bodyTrack: [
          body({ breathMode: 'normal' }),
          body({ breathMode: 'hold', breathRate: 4, breathAmp: 0.08 }),            // held breath (Rule 9)
          body({ breathMode: stimulus === 'devastating-news' ? 'tremor' : 'normal', shoulderTension: 0.55, postureOpen: 0.55, gazeAversion: 0.35 })
        ]
      };
    },

    /* Show vs conceal (doc D.4): concealers get a mask + leak, never a flat face. */
    decideConcealment(char) {
      if (char.facialProfile && char.facialProfile.strategy === 'conceal') {
        return {
          mode: 'conceal-with-leak',
          maskAU: V.EXPRESSIONS.concealMask,
          leak: { channel: 'body', detail: 'lip press (AU24) + shoulder tension carry what the upper face hides' },
          reason: 'character hides feeling: face stays near-neutral/concealMask while body leaks it (D.4)'
        };
      }
      return { mode: 'show', reason: 'character shows feeling directly through the AU cascade (D.4)' };
    }
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = V;
})();
