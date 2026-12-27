/* FILM BLUEPRINT — "The Lighthouse Keeper's Letter" (doc K)
 * Original short film. Mara already knows her brother Eli's boat did not return;
 * she brings the confirmation letter to Tomas, the keeper (her father), who
 * receives the news on screen — the doc D.2 devastating-news worked example.
 * Data only: compile() -> timeline -> render2d -> qa. No rendering calls here.
 */
(function () {
  const V = (typeof window !== 'undefined') ? (window.VELLUM = window.VELLUM || {})
                                           : (global.VELLUM = global.VELLUM || {});
  const E = V.EXPRESSIONS;
  const au = (name, over) => Object.assign({}, E[name], over || {});
  const fk = (t, expr, extra) => Object.assign({ t, AU: expr }, extra || {});
  const bk = (t, over) => Object.assign({ t }, over || {});

  const blueprint = {
    title: "The Lighthouse Keeper's Letter",
    logline: "A keeper's daughter brings the letter she has already read: the sea kept her brother. Her father reads it standing still.",
    themes: ['grief carried quietly', 'the pause before news becomes real', 'thresholds between keeping and letting go'],
    vellum: { kickerHue: '#FFB347', accentPalette: ['#C0392B', '#2E6F95'], worldAsh: '#9a8f80' },

    characters: {
      Mara: {
        role: 'keeper\u2019s daughter, 38 — already knows; conceals to deliver the news gently',
        appearance: { skin: '#c9a98c', coat: '#5d6b5a' },
        proportions: { heightHeads: 7.5, neckElong: 1.15, shoulderHeads: 2.2, handSize: 1.05 },
        reactionDelayMs: 120,
        facialProfile: { strategy: 'conceal', gain: 0.75, browBaseline: 0.12, leakChannel: 'body (lip press AU24, shoulder tension)' },
        bodyProfile: { baselinePostureOpen: 0.62, breathRateBaseline: 13 },
        arc: 'practised calm \u2192 leak \u2192 shared grief \u2192 steadiness for two'
      },
      Tomas: {
        role: 'lighthouse keeper, 72 — receives the news on screen; shows everything late and fully',
        appearance: { skin: '#b98f6e', coat: '#6b6258' },
        proportions: { heightHeads: 7.3, neckElong: 1.15, shoulderHeads: 2.0, handSize: 1.05 },
        proportionDeviation: 'narrower shoulders, slightly reduced height — documented age variant (character bible)',
        reactionDelayMs: 280,
        facialProfile: { strategy: 'show', gain: 1.05, browBaseline: 0.22, leakChannel: 'face first, body follows ~200ms later' },
        bodyProfile: { baselinePostureOpen: 0.55, breathRateBaseline: 11 },
        arc: 'vigil-hope \u2192 shock \u2192 grief \u2192 quiet acceptance'
      }
    },

    emotionCurve: [
      { beatId: 's1', emotion: 'anticipation (Mara dreads delivering)', intensity: 0.5, atSec: 0 },
      { beatId: 's2', emotion: 'devastating news \u2192 held breath \u2192 grief', intensity: 0.95, atSec: 13.5 },
      { beatId: 's3', emotion: 'acceptance, steadiness', intensity: 0.55, atSec: 30.5 }
    ],

    scenes: [
      { id: 's1_cliffPath', location: 'cliff path below the light, dawn', axisSide: 1, intention: 'Mara arrives carrying what Tomas does not yet know', emotionBeat: 'anticipation' },
      { id: 's2_doorTerrace', location: 'lighthouse door terrace, sea below', axisSide: 1, intention: 'the letter changes hands; Tomas reads; the world stops', emotionBeat: 'devastating-news' },
      { id: 's3_lampRoom', location: 'lamp room threshold, light turning', axisSide: 1, intention: 'two people remain, smaller than the light; acceptance', emotionBeat: 'acceptance' }
    ],

    shots: {
      s1_1: { id: 's1_1', sceneId: 's1_cliffPath', size: 'WS', subject: 'Mara', charactersInFrame: ['Mara'], lensIntent: 'environment', axisSide: 1, durationSec: 4.5,
              move: { type: 'static' }, restraintReason: 'establishing stillness: geography and smallness first (C.1)', lightIntent: 'normal', assets: [], filament: false,
              audio: { layers: { ambience: -32, foley: -20, music: -28 }, diegetic: ['waves', 'wind', 'gravel steps'], silenceBeats: [], scoreCues: [] } },
      s1_2: { id: 's1_2', sceneId: 's1_cliffPath', size: 'MS', subject: 'Tomas', charactersInFrame: ['Tomas'], lensIntent: 'normal', axisSide: 1, durationSec: 4,
              move: { type: 'static' }, restraintReason: 'a vigil is stillness; camera waits with him (Rule 10)', lightIntent: 'normal', assets: ['lantern'], filament: false,
              audio: { layers: { ambience: -34, foley: -24, music: -30 }, diegetic: ['waves', 'lantern creak'], silenceBeats: [], scoreCues: [] } },
      s1_3: { id: 's1_3', sceneId: 's1_cliffPath', size: 'TWOSHOT', subject: 'Mara', charactersInFrame: ['Mara', 'Tomas'], lensIntent: 'normal', axisSide: 1, durationSec: 5,
              move: { type: 'static' }, restraintReason: 'relationship geography held before the news breaks it', lightIntent: 'normal', assets: ['lantern'], filament: false,
              audio: { layers: { ambience: -32, foley: -20, music: -27 }, diegetic: ['waves', 'breath'], silenceBeats: [], scoreCues: [{ atSec: 3.2, cue: 'single string note, anticipatory' }] } },

      s2_1: { id: 's2_1', sceneId: 's2_doorTerrace', size: 'MCU', subject: 'Mara', charactersInFrame: ['Mara', 'Tomas'], lensIntent: 'intimate', axisSide: 1, durationSec: 4.5,
              move: { type: 'pushIn', amount: 0.06, reason: 'the truth approaches at the speed of her courage (earned move)' }, lightIntent: 'dramatic', assets: ['letter'], filament: false,
              audio: { layers: { ambience: -33, foley: -18, music: -26 }, diegetic: ['paper', 'waves'], silenceBeats: [], scoreCues: [] } },
      s2_2: { id: 's2_2', sceneId: 's2_doorTerrace', size: 'CU', subject: 'Tomas', charactersInFrame: ['Tomas'], lensIntent: 'intimate', axisSide: 1, durationSec: 5,
              move: { type: 'static' }, restraintReason: 'reaction > dialogue: hold still CU, face carries the beat (Rules 10\u201311)', lightIntent: 'dramatic', assets: ['letter'], filament: true,
              audio: { layers: { ambience: -36, foley: -22, music: -60 }, diegetic: ['breath'], silenceBeats: ['full'], scoreCues: [] } },
      s2_3: { id: 's2_3', sceneId: 's2_doorTerrace', size: 'ECU', subject: 'Tomas', charactersInFrame: ['Tomas'], lensIntent: 'intimate', axisSide: 1, durationSec: 3.5,
              camera: { azimuth: 35 }, move: { type: 'static' }, restraintReason: 'the catch lives in the eyes; one step closer at peak only', lightIntent: 'dramatic', assets: [], filament: false,
              audio: { layers: { ambience: -38, foley: -26, music: -60 }, diegetic: ['held breath'], silenceBeats: ['full'], scoreCues: [] } },
      s2_4: { id: 's2_4', sceneId: 's2_doorTerrace', size: 'MCU', subject: 'Mara', charactersInFrame: ['Mara', 'Tomas'], lensIntent: 'intimate', axisSide: 1, durationSec: 4.5,
              move: { type: 'static' }, restraintReason: 'her practiced face + leaking body is the counter-shot', lightIntent: 'dramatic', assets: [], filament: false,
              audio: { layers: { ambience: -35, foley: -20, music: -34 }, diegetic: ['waves return'], silenceBeats: [], scoreCues: [] } },

      s3_1: { id: 's3_1', sceneId: 's3_lampRoom', size: 'WS', subject: 'Tomas', charactersInFrame: ['Tomas', 'Mara'], lensIntent: 'environment', axisSide: 1, durationSec: 5,
              move: { type: 'pullOut', amount: 0.10, reason: 'isolation-after-loss: frame leaves them behind in the light (C.3)' }, lightIntent: 'soft', assets: ['lantern'], filament: false,
              audio: { layers: { ambience: -32, foley: -22, music: -29 }, diegetic: ['waves', 'lamp mechanism'], silenceBeats: [], scoreCues: [] } },
      s3_2: { id: 's3_2', sceneId: 's3_lampRoom', size: 'MCU', subject: 'Mara', charactersInFrame: ['Mara'], lensIntent: 'intimate', axisSide: 1, durationSec: 5,
              move: { type: 'static' }, restraintReason: 'let the tear play out; do not cut the reaction (Rule 11)', lightIntent: 'soft', assets: [], filament: true,
              audio: { layers: { ambience: -35, foley: -24, music: -38 }, diegetic: ['breath steadies'], silenceBeats: [], scoreCues: [] } },
      s3_3: { id: 's3_3', sceneId: 's3_lampRoom', size: 'MS', subject: 'Tomas', charactersInFrame: ['Tomas', 'Mara'], lensIntent: 'normal', axisSide: 1, durationSec: 5.5,
              move: { type: 'static' }, restraintReason: 'acceptance is stillness shared; end on held two-shot (Rule 11 Negative Cut)', lightIntent: 'soft', assets: [], filament: false,
              audio: { layers: { ambience: -33, foley: -21, music: -31 }, diegetic: ['waves', 'lamp mechanism'], silenceBeats: [], scoreCues: [{ atSec: 4.6, cue: 'resolve, single warm tone' }] } }
    },

    blocking: {
      s1_1: { Mara: { position: [0.42, 0.45], facing: 1, eyeline: 'screenRight', gesture: 'walksPath' } },
      s1_2: { Tomas: { position: [0.58, 0.42], facing: -1, eyeline: 'screenLeft', gesture: 'waitsAtDoor' } },
      s1_3: { Mara: { position: [0.36, 0.44], facing: 1, eyeline: 'screenRight', gesture: 'approaches' },
              Tomas: { position: [0.64, 0.42], facing: -1, eyeline: 'screenLeft', gesture: 'waitsAtDoor' } },
      s2_1: { Mara: { position: [0.40, 0.44], facing: 1, eyeline: 'screenRight', gesture: 'holdsLetter' },
              Tomas: { position: [0.62, 0.42], facing: -1, eyeline: 'screenLeft', gesture: 'reachesForLetter' } },
      s2_2: { Tomas: { position: [0.50, 0.42], facing: -1, eyeline: 'screenLeft', gesture: 'readsLetter' } },
      s2_3: { Tomas: { position: [0.50, 0.42], facing: -1, eyeline: 'screenLeft', gesture: 'readsLetter' } },
      s2_4: { Mara: { position: [0.42, 0.44], facing: 1, eyeline: 'screenRight', gesture: 'handsEmptyNow' },
              Tomas: { position: [0.66, 0.46], facing: -1, eyeline: 'screenLeft', gesture: 'letterLowered' } },
      s3_1: { Tomas: { position: [0.44, 0.44], facing: 1, eyeline: 'screenRight', gesture: 'standsAtLamp' },
              Mara: { position: [0.60, 0.46], facing: -1, eyeline: 'screenLeft', gesture: 'standsNear' } },
      s3_2: { Mara: { position: [0.48, 0.42], facing: -1, eyeline: 'screenLeft', gesture: 'still' } },
      s3_3: { Tomas: { position: [0.42, 0.44], facing: 1, eyeline: 'screenRight', gesture: 'handOnShoulder' },
              Mara: { position: [0.60, 0.46], facing: -1, eyeline: 'screenLeft', gesture: 'leaningSlightlyIn' } }
    },

    faceTracks: {
      s1_1: { Mara: [fk(0, au('neutral', { 1: 0.15, 4: 0.2 })), fk(2.2, au('concentration', { 1: 0.18, 4: 0.3 })), fk(4.5, au('neutral', { 1: 0.2, 4: 0.35 }))] },
      s1_2: { Tomas: [fk(0, au('neutral', { 1: 0.3, 2: 0.15, 5: 0.25 })), fk(2.0, au('neutral', { 1: 0.38, 2: 0.2, 5: 0.3 })), fk(4.0, au('neutral', { 1: 0.42, 2: 0.22, 5: 0.32 }))] },
      s1_3: { Mara: [fk(0, au('concealMask', { 1: 0.1 })), fk(2.5, au('concealMask', { 1: 0.18, 24: 0.5 })), fk(5.0, au('concealMask', { 1: 0.22, 24: 0.55 }))],
              Tomas: [fk(0, au('socialSmile', { 1: 0.3, 5: 0.25 })), fk(2.5, au('neutral', { 1: 0.35, 12: 0.25 })), fk(5.0, au('neutral', { 1: 0.4, 4: 0.15 }))] },
      // Mara delivers: conceal strategy — face masked, leak is in the body track
      s2_1: { Mara: [fk(0, au('concealMask', { 1: 0.2, 24: 0.45 })), fk(2.2, au('concealMask', { 1: 0.28, 24: 0.6, 17: 0.15 })), fk(4.5, au('concealMask', { 1: 0.3, 24: 0.5 }))],
              Tomas: [fk(0, au('neutral', { 1: 0.35, 5: 0.3 })), fk(4.5, au('neutral', { 1: 0.3, 4: 0.2 }))] },
      // Tomas receives (doc D.2 Stages 0-3): listening -> catch -> grief onset -> held grief
      s2_2: { Tomas: [fk(0.0, au('neutral', { 1: 0.3, 5: 0.3 }), { pupil: 1.0 }),
                      fk(0.9, au('surprise', { 1: 0.45, 5: 0.45, 25: 0.15, 26: 0.15 }), { pupil: 1.10 }),
                      fk(1.8, au('sadness', { 1: 0.5, 4: 0.45, 15: 0.55, 17: 0.25 }), { pupil: 1.16, tear: 0.15 }),
                      fk(3.2, au('grief', { 15: 0.8 }), { pupil: 1.18, tear: 0.4 }),
                      fk(5.0, au('grief', { 15: 0.7 }), { pupil: 1.1, tear: 0.3 })] },
      s2_3: { Tomas: [fk(0.0, au('grief'), { tear: 0.45, pupil: 1.18 }),
                      fk(1.6, au('grief', { 5: 0.3 }), { tear: 0.55, pupil: 1.14, blink: 0.9 }),
                      fk(3.5, au('grief', { 15: 0.65 }), { tear: 0.4, pupil: 1.08 })] },
      // Mara counter-shot: mask slips only in brows/lips; tears held back (conceal-with-leak)
      s2_4: { Mara: [fk(0.0, au('concealMask', { 1: 0.3, 24: 0.55 })), fk(2.2, au('sadness', { 1: 0.35, 4: 0.25, 15: 0.3, 24: 0.4 })), fk(4.5, au('sadness', { 1: 0.3, 15: 0.35, 24: 0.35 }), { tear: 0.15 })],
              Tomas: [fk(0.0, au('grief')), fk(4.5, au('grief', { 15: 0.6 }))] },
      s3_1: { Tomas: [fk(0.0, au('grief', { 15: 0.6 })), fk(5.0, au('sadness', { 15: 0.5 }))],
              Mara: [fk(0.0, au('sadness', { 15: 0.4 })), fk(5.0, au('sadness', { 15: 0.35 })) ] },
      s3_2: { Mara: [fk(0.0, au('sadness', { 15: 0.45 }), { tear: 0.2 }), fk(2.5, au('grief', { 15: 0.7 }), { tear: 0.6 }), fk(5.0, au('sadness', { 15: 0.45 }), { tear: 0.3 })] },
      s3_3: { Tomas: [fk(0.0, au('sadness', { 15: 0.5 })), fk(3.0, au('sadness', { 15: 0.4, 12: 0.08 })), fk(5.5, au('neutral', { 15: 0.3, 12: 0.1 }))],
              Mara: [fk(0.0, au('sadness', { 15: 0.4 })), fk(5.5, au('neutral', { 15: 0.25, 12: 0.12 }))] }
    },

    bodyTracks: {
      s1_1: { Mara: [bk(0, { postureOpen: 0.6, breathRate: 13 }), bk(2.2, { postureOpen: 0.55, shoulderTension: 0.35, breathRate: 14 }), bk(4.5, { postureOpen: 0.55, shoulderTension: 0.4 })] },
      s1_2: { Tomas: [bk(0, { postureOpen: 0.6, breathRate: 11 }), bk(4.0, { postureOpen: 0.58, lean: 0.15 })] },
      s1_3: { Mara: [bk(0, { postureOpen: 0.55, shoulderTension: 0.4 }), bk(5.0, { postureOpen: 0.5, shoulderTension: 0.5, gazeAversion: 0.3 })],
              Tomas: [bk(0, { postureOpen: 0.65, shoulderRaise: 0.15 }), bk(5.0, { postureOpen: 0.6, lean: 0.2 })] },
      s2_1: { Mara: [bk(0, { postureOpen: 0.5, shoulderTension: 0.5, breathMode: 'hold', breathRate: 5, breathAmp: 0.1 }),
                     bk(2.2, { postureOpen: 0.48, shoulderTension: 0.6, breathMode: 'hold', breathRate: 4, breathAmp: 0.08, selfTouch: 0.2 }),
                     bk(4.5, { postureOpen: 0.52, shoulderTension: 0.45, breathMode: 'normal', breathRate: 12 })],
              Tomas: [bk(0, { postureOpen: 0.62, lean: 0.2 }), bk(4.5, { postureOpen: 0.6, lean: 0.3 })] },
      s2_2: { Tomas: [bk(0.0, { postureOpen: 0.6, breathRate: 11, breathMode: 'normal' }),
                      bk(0.7, { postureOpen: 0.58, breathRate: 4, breathAmp: 0.08, breathMode: 'hold' }),
                      bk(1.6, { postureOpen: 0.5, shoulderTension: 0.55, shoulderRaise: 0.3, breathMode: 'tremor', breathRate: 16, breathAmp: 0.75 }),
                      bk(3.2, { postureOpen: 0.38, shoulderTension: 0.4, gazeAversion: 0.55, breathMode: 'tremor', breathRate: 14 }),
                      bk(5.0, { postureOpen: 0.35, shoulderTension: 0.3, gazeAversion: 0.4, breathMode: 'normal', breathRate: 10, breathAmp: 0.35 })] },
      s2_3: { Tomas: [bk(0.0, { postureOpen: 0.38, breathMode: 'hold', breathRate: 5, breathAmp: 0.1 }),
                      bk(1.6, { postureOpen: 0.36, breathMode: 'shudder', breathRate: 15, shoulderTension: 0.5 }),
                      bk(3.5, { postureOpen: 0.4, breathMode: 'normal', breathRate: 10, breathAmp: 0.4 })] },
      s2_4: { Mara: [bk(0.0, { postureOpen: 0.48, shoulderTension: 0.55, breathMode: 'hold', breathRate: 5, breathAmp: 0.1 }),
                     bk(2.2, { postureOpen: 0.45, shoulderTension: 0.6, selfTouch: 0.45, gazeAversion: 0.35, breathMode: 'tremor' }),
                     bk(4.5, { postureOpen: 0.5, shoulderTension: 0.45, breathMode: 'normal', breathRate: 12 })],
              Tomas: [bk(0.0, { postureOpen: 0.38, breathMode: 'tremor' }), bk(4.5, { postureOpen: 0.42, breathMode: 'normal', breathRate: 10 })] },
      s3_1: { Tomas: [bk(0, { postureOpen: 0.45, breathRate: 10 }), bk(5.0, { postureOpen: 0.5, breathRate: 11 })],
              Mara: [bk(0, { postureOpen: 0.52, shoulderTension: 0.35 }), bk(5.0, { postureOpen: 0.55, breathRate: 12 })] },
      s3_2: { Mara: [bk(0, { postureOpen: 0.5, breathMode: 'tremor', shoulderTension: 0.4 }), bk(2.5, { postureOpen: 0.45, breathMode: 'shudder', shoulderTension: 0.5 }), bk(5.0, { postureOpen: 0.52, breathMode: 'normal', breathRate: 11, breathAmp: 0.4 })] },
      s3_3: { Tomas: [bk(0, { postureOpen: 0.48, breathRate: 10 }), bk(5.5, { postureOpen: 0.58, shoulderTension: 0.2, breathRate: 11 })],
              Mara: [bk(0, { postureOpen: 0.52, breathRate: 11 }), bk(5.5, { postureOpen: 0.6, shoulderTension: 0.2, breathRate: 12 })] }
    },

    light: {}, // per-shot rigs derived by LIGHT.build(shot, vellum) — see compile/render

    assets: [
      { id: 'letter', description: 'sealed harbour-master letter, cream paper', anchor: 'Mara.rightHand (gesture holdsLetter, s2_1) \u2192 Tomas hands (s2_2)', must_appear_in: ['s2_1', 's2_2'] },
      { id: 'lantern', description: 'storm lantern on terrace post', anchor: 'terrace post beside door (static set dressing)', must_appear_in: ['s1_2', 's1_3', 's3_1'] }
    ],

    reactions: [
      { for: 'Tomas', after: 's2_1 (handing over / first words read)', delayMs: 280 },
      { for: 'Mara', after: 's1_3 (Tomas greets her, unaware)', delayMs: 120 }
    ],

    transitions: [
      { from: 's1_cliffPath', to: 's2_doorTerrace', type: 'thresholdWipe', note: 'doorway of light (Rule 12)' },
      { from: 's2_doorTerrace', to: 's3_lampRoom', type: 'thresholdWipe', note: 'through the lamp-room door; invisible within scenes' }
    ]
  };

  // scene shot lists (compile order)
  blueprint.scenes[0].shots = ['s1_1', 's1_2', 's1_3'];
  blueprint.scenes[1].shots = ['s2_1', 's2_2', 's2_3', 's2_4'];
  blueprint.scenes[2].shots = ['s3_1', 's3_2', 's3_3'];

  V.FILMS = V.FILMS || {};
  V.FILMS.lighthouseKeeper = blueprint;
  if (typeof module !== 'undefined' && module.exports) module.exports = blueprint;
})();
