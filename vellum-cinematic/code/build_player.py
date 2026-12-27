#!/usr/bin/env python3
"""Build code/player.html — a single self-contained file (no external assets,
works offline / in Claude artifacts). Concatenates engine + film blueprints
in the same load order as qa_harness.js, then appends the player UI.

Run:  python3 code/build_player.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
ENGINE = ["constants", "facs", "body", "camera", "lighting", "character",
          "filament", "director", "render2d", "qa", "compile"]
FILMS = ["theLighthouseKeeper", "thePostcardAtDusk"]

parts = []
for name in ENGINE:
    parts.append(f"/* ===== engine/{name}.js ===== */\n" + (ROOT / "engine" / f"{name}.js").read_text())
for name in FILMS:
    parts.append(f"/* ===== films/{name}.js ===== */\n" + (ROOT / "films" / f"{name}.js").read_text())
engine_js = "\n".join(parts)
assert "</script" not in engine_js.lower(), "engine sources must not contain a script-close tag"

UI_JS = r"""
(function () {
  var V = window.VELLUM;
  var canvas = document.getElementById('stage');
  var playBtn = document.getElementById('playBtn');
  var soundBtn = document.getElementById('soundBtn');
  var scrub = document.getElementById('scrub');
  var timeLbl = document.getElementById('timeLbl');
  var shotLbl = document.getElementById('shotLbl');
  var titleLbl = document.getElementById('titleLbl');
  var filmSel = document.getElementById('filmSel');
  var qaBadge = document.getElementById('qaBadge');

  var compiled = {
    lighthouseKeeper: V.compile(V.FILMS.lighthouseKeeper),
    postcardAtDusk: V.compile(V.FILMS.postcardAtDusk)
  };
  var curKey = 'lighthouseKeeper';
  var cur = compiled[curKey];
  var player = V.createPlayer(canvas, cur);

  function fmt(s) { s = Math.max(0, s); var m = Math.floor(s / 60), ss = Math.floor(s % 60); return m + ':' + (ss < 10 ? '0' : '') + ss; }
  function updateQA() {
    var r = V.qa.run(curKey === 'lighthouseKeeper' ? V.FILMS.lighthouseKeeper : V.FILMS.postcardAtDusk);
    qaBadge.textContent = 'QA  GATE_COMPILE: ' + (r.gateCompile ? 'PASS' : 'FAIL') +
      '  ·  GATE_RENDER: ' + (r.gateRender ? 'PASS' : 'FAIL') +
      '  ·  GATE_VISUAL: pending human inspection (doc J.4)' +
      '  ·  errors: ' + r.errors.length + '  ·  warns: ' + r.warns.length;
    qaBadge.style.color = r.errors.length ? '#ff9d8a' : '#b7e3b0';
  }
  function refreshMeta() {
    titleLbl.textContent = cur.title;
    scrub.max = cur.duration; scrub.value = 0;
    timeLbl.textContent = fmt(0) + ' / ' + fmt(cur.duration);
  }
  function currentShot() { return V.shotAt(cur, player.time()); }

  /* --- procedural ambience (research/09): filtered noise waves/wind bed,
         gain follows the current shot's ambience layer (dBFS). --- */
  var actx = null, gainNode = null, audioOn = false;
  function dbToGain(db) { var g = Math.pow(10, db / 20) * 2.2; return Math.max(0.0, Math.min(0.4, g)); }
  function slotDb() {
    var s = V.shotAt(cur, player.time()).shot;
    return (s.audio && s.audio.layers && typeof s.audio.layers.ambience === 'number') ? s.audio.layers.ambience : -34;
  }
  soundBtn.onclick = function () {
    try {
      if (!actx) {
        actx = new (window.AudioContext || window.webkitAudioContext)();
        var len = actx.sampleRate * 2;
        var buf = actx.createBuffer(1, len, actx.sampleRate);
        var d = buf.getChannelData(0), last = 0;
        for (var i = 0; i < len; i++) { var w = Math.random() * 2 - 1; last = (last + 0.02 * w) / 1.02; d[i] = last * 3.2; } // brown-ish
        var src = actx.createBufferSource(); src.buffer = buf; src.loop = true;
        var filt = actx.createBiquadFilter(); filt.type = 'lowpass'; filt.frequency.value = 420;
        gainNode = actx.createGain(); gainNode.gain.value = 0;
        src.connect(filt); filt.connect(gainNode); gainNode.connect(actx.destination); src.start();
      }
      audioOn = !audioOn;
      if (audioOn) { actx.resume(); gainNode.gain.setTargetAtTime(dbToGain(slotDb()), actx.currentTime, 0.3); }
      else gainNode.gain.setTargetAtTime(0, actx.currentTime, 0.15);
      soundBtn.textContent = audioOn ? '🔊 Sound on' : '🔇 Sound off';
    } catch (e) { soundBtn.textContent = 'Sound unavailable'; }
  };

  playBtn.onclick = function () {
    if (player.playing()) { player.pause(); playBtn.textContent = '▶ Play'; }
    else { player.play(); playBtn.textContent = '⏸ Pause'; }
  };
  scrub.addEventListener('input', function () { player.seek(parseFloat(scrub.value)); });
  filmSel.onchange = function () {
    curKey = filmSel.value; cur = compiled[curKey];
    player.pause(); playBtn.textContent = '▶ Play';
    player.setFilm(cur); refreshMeta(); updateQA();
  };
  setInterval(function () {
    if (document.activeElement !== scrub) scrub.value = player.time();
    timeLbl.textContent = fmt(player.time()) + ' / ' + fmt(cur.duration);
    var at = currentShot();
    shotLbl.textContent = at.seg.shotId + ' · ' + at.shot.size + ' · ' +
      (at.shot.move && at.shot.move.type ? at.shot.move.type : 'static');
    if (audioOn && gainNode) gainNode.gain.setTargetAtTime(dbToGain(slotDb()), actx.currentTime, 0.4);
    if (player.time() >= cur.duration && playBtn.textContent !== '▶ Play') playBtn.textContent = '▶ Play';
  }, 150);

  refreshMeta(); updateQA();
})();
"""

html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vellum Player — Cinematic Code-to-Video System</title>
<style>
  body {{ margin:0; background:#141210; color:#e8e2d8; font-family:Georgia,'Times New Roman',serif; }}
  .wrap {{ max-width:1020px; margin:0 auto; padding:18px 16px 30px; }}
  h1 {{ font-size:20px; font-weight:normal; letter-spacing:.14em; text-transform:uppercase; color:#d8c9a8; margin:4px 0 2px; }}
  .sub {{ font-size:13px; color:#9a8f80; margin-bottom:12px; font-style:italic; }}
  #titleLbl {{ font-size:17px; color:#f0e6d2; margin:10px 0 8px; }}
  canvas {{ width:100%; height:auto; display:block; background:#26221d; border:1px solid #3a352c; }}
  .bar {{ display:flex; gap:10px; align-items:center; flex-wrap:wrap; margin-top:10px; }}
  button, select {{ background:#2c2822; color:#e8e2d8; border:1px solid #574e3e; padding:8px 14px; font-size:14px; cursor:pointer; font-family:inherit; }}
  button:hover, select:hover {{ background:#3a352c; }}
  #scrub {{ flex:1 1 220px; accent-color:#ffb347; }}
  #timeLbl, #shotLbl {{ font-size:13px; color:#b7ab94; min-width:96px; }}
  #shotLbl {{ min-width:180px; }}
  #qaBadge {{ margin-top:12px; font-size:12.5px; padding:9px 12px; background:#1c1915; border:1px solid #3a352c; line-height:1.5; }}
  .note {{ margin-top:10px; font-size:12.5px; color:#8d8271; line-height:1.55; }}
  code {{ color:#d8c9a8; }}
</style></head>
<body><div class="wrap">
  <h1>Vellum Player</h1>
  <div class="sub">Substrate Realism for code-driven cinema — deterministic Canvas rendering of compiled blueprints (docs B, G).</div>
  <div id="titleLbl"></div>
  <canvas id="stage" width="960" height="540"></canvas>
  <div class="bar">
    <button id="playBtn" type="button">▶ Play</button>
    <button id="soundBtn" type="button">🔇 Sound off</button>
    <input id="scrub" type="range" min="0" max="46.5" step="0.05" value="0">
    <span id="timeLbl">0:00 / 0:00</span>
    <span id="shotLbl"></span>
    <select id="filmSel">
      <option value="lighthouseKeeper">The Lighthouse Keeper's Letter (46.5s)</option>
      <option value="postcardAtDusk">The Postcard at Dusk (17.5s)</option>
    </select>
  </div>
  <div id="qaBadge">Running QA…</div>
  <p class="note">Every frame is data: camera, face (FACS AU vectors), body, light and sound cues are sampled from the
  blueprint by <code>engine/render2d.js</code> — no video files. Re-run the headless checks with
  <code>node code/qa_harness.js</code> and prove failure detection with <code>node code/failure_injection_test.js</code>.
  Sound is a procedural Web Audio waves/wind bed following each shot's ambience layer (research/09) — enable it after pressing Play.</p>
</div>
<script>
{engine_js}
</script>
<script>
{UI_JS}
</script>
</body></html>
"""

out = ROOT / "player.html"
out.write_text(html)
print(f"Wrote {out} ({len(html)/1024:.0f} KiB)")
