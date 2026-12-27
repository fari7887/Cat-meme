/* FILM BLUEPRINT 2 — "The Postcard at Dusk" (portability proof, doc K.9)
 * Entirely different story/genre through the SAME Vellum pipeline:
 * a child runs in with a postcard; her grandmother reads words from a lost friend.
 * Different kickerHue/worldAsh overrides; every Rule 1-12 constant unchanged.
 */
(function () {
  const V = (typeof window !== 'undefined') ? (window.VELLUM = window.VELLUM || {})
                                           : (global.VELLUM = global.VELLUM || {});
  const E = V.EXPRESSIONS;
  const au = (name, over) => Object.assign({}, E[name], over || {});
  const fk = (t, expr, extra) => Object.assign({ t, AU: expr }, extra || {});
  const bk = (t, over) => Object.assign({ t }, over || {});

  const blueprint = {
    title: 'The Postcard at Dusk',
    logline: 'Wren, nine, storms the porch with a postcard for Gran — words that travelled forty years to arrive.',
    themes: ['small news, enormous feeling', 'words that travel'],
    vellum: { kickerHue: '#E8A13D', accentPalette: ['#2E6F95'], worldAsh: '#8f867a' },
    characters: {
      Wren: {
        role: 'granddaughter, 9 — kinetic, shows everything instantly (fast reaction, high gain)',
        appearance: { skin: '#d9b48f', coat: '#7a5a68' },
        proportions: { heightHeads: 6.0, neckElong: 1.15, shoulderHeads: 2.0, handSize: 1.05 },
        proportionDeviation: 'child variant: 6.0 heads (documented Vellum youth proportion, character bible)',
        reactionDelayMs: 120,
        facialProfile: { strategy: 'show', gain: 1.1, browBaseline: 0.3 },
        bodyProfile: { baselinePostureOpen: 0.9, breathRateBaseline: 18 },
        arc: 'urgency \u2192 delight \u2192 shared wonder'
      },
      Gran: {
        role: 'grandmother, 78 — slow baseline, deep gain; feeling arrives through stillness',
        appearance: { skin: '#c49a78', coat: '#4f5a63' },
        proportions: { heightHeads: 7.4, neckElong: 1.15, shoulderHeads: 2.05, handSize: 1.05 },
        proportionDeviation: 'slightly narrower shoulders — documented age variant',
        reactionDelayMs: 340,
        facialProfile: { strategy: 'show', gain: 0.9, browBaseline: 0.18 },
        bodyProfile: { baselinePostureOpen: 0.5, breathRateBaseline: 10 },
        arc: 'porch-quiet \u2192 recognition \u2192 tears of joy held still'
      }
    },
    emotionCurve: [
      { beatId: 's1', emotion: 'urgent joy arriving', intensity: 0.65, atSec: 0 },
      { beatId: 's2', emotion: 'recognition \u2192 wonder', intensity: 0.9, atSec: 8 }
    ],
    scenes: [
      { id: 's1_porch', location: 'farmhouse porch, dusk', axisSide: -1, intention: 'Wren bursts in with the postcard', emotionBeat: 'urgent-joy' },
      { id: 's2_porchNight', location: 'porch', axisSide: -1, intention: 'Gran reads; wonder lands; they stay', emotionBeat: 'wonder' }
    ],
    shots: {
      s1_1: { id: 's1_1', sceneId: 's1_porch', size: 'WS', subject: 'Wren', charactersInFrame: ['Wren', 'Gran'], lensIntent: 'environment', axisSide: -1, durationSec: 4,
              move: { type: 'static' }, restraintReason: 'geography of porch + dusk first; her run supplies the motion', lightIntent: 'normal', assets: ['postcard'], filament: false,
              audio: { layers: { ambience: -33, foley: -16, music: -27 }, diegetic: ['running steps', 'screen door'], silenceBeats: [], scoreCues: [] } },
      s1_2: { id: 's1_2', sceneId: 's1_porch', size: 'MCU', subject: 'Gran', charactersInFrame: ['Gran', 'Wren'], lensIntent: 'intimate', axisSide: -1, durationSec: 4.5,
              move: { type: 'static' }, restraintReason: 'slow baseline: hold on Gran while news approaches (reaction delay made visible)', lightIntent: 'normal', assets: ['postcard'], filament: false,
              audio: { layers: { ambience: -34, foley: -20, music: -28 }, diegetic: ['porch creak', 'breath'], silenceBeats: [], scoreCues: [] } },
      s2_1: { id: 's2_1', sceneId: 's2_porchNight', size: 'CU', subject: 'Wren', charactersInFrame: ['Wren'], lensIntent: 'intimate', axisSide: -1, durationSec: 3.5,
              move: { type: 'static' }, restraintReason: 'child delight at peak: still CU, let the grin play', lightIntent: 'soft', assets: [], filament: true,
              audio: { layers: { ambience: -35, foley: -18, music: -30 }, diegetic: ['breath', 'distant crickets'], silenceBeats: [], scoreCues: [] } },
      s2_2: { id: 's2_2', sceneId: 's2_porchNight', size: 'MS', subject: 'Gran', charactersInFrame: ['Gran', 'Wren'], lensIntent: 'normal', axisSide: -1, durationSec: 5.5,
              move: { type: 'static' }, restraintReason: 'shared stillness to close; cut on the breath (Rule 11)', lightIntent: 'soft', assets: ['postcard'], filament: false,
              audio: { layers: { ambience: -33, foley: -20, music: -32 }, diegetic: ['crickets', 'porch'], silenceBeats: [], scoreCues: [{ atSec: 4.8, cue: 'soft resolve' }] } }
    },
    blocking: {
      s1_1: { Wren: { position: [0.30, 0.44], facing: 1, eyeline: 'screenRight', gesture: 'holdsLetter' }, Gran: { position: [0.68, 0.42], facing: -1, eyeline: 'screenLeft', gesture: 'seatedStill' } },
      s1_2: { Gran: { position: [0.56, 0.42], facing: -1, eyeline: 'screenLeft', gesture: 'takesPostcard' }, Wren: { position: [0.34, 0.46], facing: 1, eyeline: 'screenRight', gesture: 'holdsLetter' } },
      s2_1: { Wren: { position: [0.50, 0.42], facing: -1, eyeline: 'screenLeft', gesture: 'watchingGran' } },
      s2_2: { Gran: { position: [0.44, 0.43], facing: 1, eyeline: 'screenRight', gesture: 'holdsPostcardStill' }, Wren: { position: [0.62, 0.45], facing: -1, eyeline: 'screenLeft', gesture: 'leansIn' } }
    },
    faceTracks: {
      s1_1: { Wren: [fk(0, au('joyDuchenne', { 12: 0.6, 6: 0.5 })), fk(4.0, au('joyDuchenne'))],
              Gran: [fk(0, au('neutral')), fk(4.0, au('neutral', { 1: 0.25, 5: 0.3 }))] },
      s1_2: { Gran: [fk(0, au('neutral', { 1: 0.2 })), fk(1.5, au('surprise', { 1: 0.4, 5: 0.4, 25: 0.15 })), fk(3.0, au('joyDuchenne', { 12: 0.6, 6: 0.55 })), fk(4.5, au('joyDuchenne', { 12: 0.7, 6: 0.6 }), { tear: 0.2 })],
              Wren: [fk(0, au('joyDuchenne')), fk(4.5, au('joyDuchenne'))] },
      s2_1: { Wren: [fk(0, au('joyDuchenne')), fk(1.8, au('joyDuchenne', { 12: 0.9, 6: 0.85 })), fk(3.5, au('joyDuchenne'))] },
      s2_2: { Gran: [fk(0, au('joyDuchenne', { 12: 0.6, 6: 0.55 }), { tear: 0.25 }), fk(5.5, au('socialSmile', { 12: 0.5, 6: 0.45 }), { tear: 0.1 })],
              Wren: [fk(0, au('joyDuchenne')), fk(5.5, au('socialSmile', { 12: 0.6, 6: 0.5 }))] }
    },
    bodyTracks: {
      s1_1: { Wren: [bk(0, { postureOpen: 0.9, breathRate: 18, lean: 0.3 }), bk(4.0, { postureOpen: 0.85, breathRate: 17 })],
              Gran: [bk(0, { postureOpen: 0.5, breathRate: 10 }), bk(4.0, { postureOpen: 0.55, lean: 0.2 })] },
      s1_2: { Gran: [bk(0, { postureOpen: 0.5, breathMode: 'hold', breathRate: 4, breathAmp: 0.1 }), bk(2.0, { postureOpen: 0.55, breathMode: 'normal', breathRate: 10 }), bk(4.5, { postureOpen: 0.6, breathRate: 11 })],
              Wren: [bk(0, { postureOpen: 0.9, breathRate: 18 }), bk(4.5, { postureOpen: 0.85, breathRate: 16 })] },
      s2_1: { Wren: [bk(0, { postureOpen: 0.85, breathRate: 17 }), bk(3.5, { postureOpen: 0.8, breathRate: 15 })] },
      s2_2: { Gran: [bk(0, { postureOpen: 0.55, breathMode: 'hold', breathRate: 5, breathAmp: 0.12 }), bk(2.5, { postureOpen: 0.58, breathMode: 'normal', breathRate: 10 }), bk(5.5, { postureOpen: 0.62, breathRate: 11 })],
              Wren: [bk(0, { postureOpen: 0.8, breathRate: 15 }), bk(5.5, { postureOpen: 0.75, breathRate: 13 })] }
    },
    assets: [
      { id: 'postcard', description: 'forty-year-old postcard, faded stamp', anchor: 'Wren.rightHand (holdsLetter) \u2192 Gran hands (s2_2)', must_appear_in: ['s1_1', 's1_2', 's2_2'] }
    ],
    reactions: [
      { for: 'Gran', after: 's1_2 (first words read)', delayMs: 340 },
      { for: 'Wren', after: 's1_2 (Gran tears up)', delayMs: 120 }
    ],
    transitions: [
      { from: 's1_porch', to: 's2_porchNight', type: 'thresholdWipe', note: 'screen-door threshold into night (Rule 12)' }
    ]
  };
  blueprint.scenes[0].shots = ['s1_1', 's1_2'];
  blueprint.scenes[1].shots = ['s2_1', 's2_2'];
  V.FILMS = V.FILMS || {};
  V.FILMS.postcardAtDusk = blueprint;
  if (typeof module !== 'undefined' && module.exports) module.exports = blueprint;
})();
