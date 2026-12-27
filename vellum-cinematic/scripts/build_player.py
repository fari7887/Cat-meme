#!/usr/bin/env python3
"""Build player/player.html — a 1080x1920 vertical Canvas preview of the demo.

Self-contained (character poses embedded as data URIs; scene/timing data
embedded as JSON). Silent preview: lip movement is approximated (sine-based
mouth toggle) — the authoritative audio/lip-sync render is out/demo.mp4.
The legacy 960x540 player remains at code/player.html (regression T1).
"""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
POSES = ["idle", "talk-open", "talk-closed", "blink", "gesture", "reaction"]


def pose_data_uri(char: str, pose: str, width: int = 360) -> str:
    p = ROOT / "assets" / "characters" / char / f"{pose}.png"
    im = Image.open(p).convert("RGBA")
    h = int(round(im.height * width / im.width))
    im = im.resize((width, h), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def main() -> int:
    demo = json.loads((ROOT / "examples" / "demo.json").read_text(encoding="utf-8"))
    timing_path = ROOT / "out" / "timing.json"
    timing = json.loads(timing_path.read_text(encoding="utf-8")) if timing_path.exists() else None
    images = {cid: {pose: pose_data_uri(cid, pose) for pose in POSES} for cid in demo["characters"]}

    bg_gradients = {
        "platform_dawn": ["#2b3554", "#e8975a"],
        "street_dusk": ["#33284d", "#e08a4e"],
        "letter_close": ["#5d4034", "#33241e"],
        "sunrise_wide": ["#2f3a63", "#ffb37a"],
    }
    payload_demo = {
        "title": demo["title"],
        "scenes": demo["scenes"],
        "bg": bg_gradients,
    }
    html = TEMPLATE.replace("__PAYLOAD__", json.dumps(payload_demo)).replace("__IMAGES__", json.dumps(images))
    if timing:
        html = html.replace("__TOTAL__", str(timing["total_duration_sec"]))
    else:
        html = html.replace("__TOTAL__", "20.8")
    out = ROOT / "player" / "player.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"[build_player] wrote {out} ({len(html)/1024:.0f} KiB)")
    return 0


TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vellum Vertical Player — __TITLE__</title>
<style>
  body{margin:0;background:#141210;color:#e8e2d8;font-family:Georgia,serif}
  .wrap{max-width:460px;margin:0 auto;padding:14px 12px 26px;text-align:center}
  h1{font-size:15px;letter-spacing:.16em;text-transform:uppercase;color:#d8c9a8;font-weight:normal;margin:2px 0}
  .sub{font-size:12px;color:#9a8f80;font-style:italic;margin-bottom:10px}
  canvas{width:auto;height:min(72vh,1920px);max-width:100%;background:#26221d;border:1px solid #3a352c}
  .bar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;justify-content:center;margin-top:10px}
  button{background:#2c2822;color:#e8e2d8;border:1px solid #574e3e;padding:7px 13px;font-size:13px;cursor:pointer;font-family:inherit}
  button:hover{background:#3a352c}
  #scrub{flex:1 1 160px;accent-color:#ffb347}
  #meta{font-size:12px;color:#b7ab94;margin-top:6px}
  .note{font-size:11.5px;color:#8d8271;line-height:1.5;margin-top:8px}
</style></head>
<body><div class="wrap">
<h1>Vellum Vertical Player</h1>
<div class="sub">1080×1920 · 9:16 · silent Canvas preview — authoritative render: out/demo.mp4</div>
<canvas id="stage" width="1080" height="1920"></canvas>
<div class="bar">
  <button id="playBtn" type="button">▶ Play</button>
  <input id="scrub" type="range" min="0" max="__TOTAL__" step="0.033" value="0">
  <span id="timeLbl">0.0s</span>
</div>
<div id="meta"></div>
<p class="note">Preview approximates lip-sync (mouth toggle) and omits voice/music.
Run <code>python3 scripts/render.py</code> to render the full MP4 with Piper voiceover,
RMS lip-sync, burned Montserrat subtitles and the -14 LUFS master.</p>
</div>
<script>
var DEMO = __PAYLOAD__;
var IMAGES = __IMAGES__;
var canvas = document.getElementById('stage'), ctx = canvas.getContext('2d');
var playBtn = document.getElementById('playBtn'), scrub = document.getElementById('scrub');
var timeLbl = document.getElementById('timeLbl'), meta = document.getElementById('meta');
var TOTAL = parseFloat(scrub.max) || 20.8, W = 1080, H = 1920;
var imgs = {};
Object.keys(IMAGES).forEach(function(cid){
  imgs[cid] = {};
  Object.keys(IMAGES[cid]).forEach(function(pose){
    var im = new Image(); im.src = IMAGES[cid][pose]; imgs[cid][pose] = im;
  });
});
// scene timing (mirrors out/timing.json structure; falls back to even split)
var SCENE_T = [[0,4.92],[4.92,9.59],[9.59,16.57],[16.57,20.81]];
function sceneAt(t){
  for (var i=0;i<SCENE_T.length;i++){ if (t < SCENE_T[i][1]) return {idx:i, start:SCENE_T[i][0]}; }
  return {idx:SCENE_T.length-1, start:SCENE_T[SCENE_T.length-1][0]};
}
function wrapText(text, maxChars){
  var words = text.split(' '), lines = [], cur = '';
  words.forEach(function(w){
    if ((cur + ' ' + w).trim().length > maxChars && cur){ lines.push(cur); cur = w; }
    else cur = (cur + ' ' + w).trim();
  });
  if (cur) lines.push(cur);
  return lines.slice(0,2);
}
function draw(t){
  var at = sceneAt(t), scene = DEMO.scenes[at.idx], ts = t - at.start;
  var grad = ctx.createLinearGradient(0,0,0,H);
  var cols = DEMO.bg[scene.background] || ['#2b3554','#e8975a'];
  grad.addColorStop(0, cols[0]); grad.addColorStop(1, cols[1]);
  ctx.fillStyle = grad; ctx.fillRect(0,0,W,H);
  ctx.fillStyle = 'rgba(40,34,28,0.85)'; ctx.fillRect(0, H*0.74, W, H*0.26);
  if (scene.background === 'sunrise_wide'){
    ctx.fillStyle = '#ffe2a8'; ctx.beginPath();
    ctx.arc(W*0.5, H*0.635, 95, 0, 7); ctx.fill();
  }
  scene.staging.forEach(function(e){
    var pose = 'idle';
    var line = (scene.lines||[])[0];
    var speaking = false;
    if (line && e.role === 'speaker') speaking = true;
    if (speaking){
      if (ts < 0.9) pose = 'gesture';
      else pose = (Math.sin(t*9) > 0) ? 'talk-open' : 'talk-closed';
    }
    var react = scene.listener_reaction;
    if (react && react.character === e.character && ts >= react.at_sec && ts < react.at_sec + react.duration_sec) pose = 'reaction';
    if (pose !== 'reaction' && pose !== 'gesture' && ((t + e.character.length*0.37) % 3.4) < 0.13) pose = 'blink';
    var im = imgs[e.character] && imgs[e.character][pose];
    if (!im || !im.complete) return;
    var th = e.height_frac * H, tw = th * im.width / im.height;
    var x = e.x * W - tw/2, y = e.base_y * H - th;
    if (e.flip < 0){ ctx.save(); ctx.translate(x+tw, y); ctx.scale(-1,1); ctx.drawImage(im,0,0,tw,th); ctx.restore(); }
    else ctx.drawImage(im, x, y, tw, th);
  });
  // subtitle (bottom safe zone: 380px margin like the ASS style)
  var line0 = (scene.lines||[])[0];
  if (line0 && ts >= 0.35){
    ctx.font = '46px "Montserrat ExtraBold", Montserrat, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'bottom';
    var lines = wrapText(line0.text, 30), baseY = H - 380;
    lines.forEach(function(ln, li){
      ctx.lineWidth = 7; ctx.strokeStyle = '#000'; ctx.strokeText(ln, W/2, baseY - (lines.length-1-li)*56);
      ctx.fillStyle = '#fff'; ctx.fillText(ln, W/2, baseY - (lines.length-1-li)*56);
    });
  }
  meta.textContent = scene.id + ' · ' + scene.camera + ' · t=' + t.toFixed(1) + 's / ' + TOTAL.toFixed(1) + 's';
}
var playing = false, tcur = 0, last = 0, raf = null;
function loop(ts2){
  if (!playing) return;
  var dt = last ? (ts2-last)/1000 : 0; last = ts2;
  tcur = Math.min(tcur + dt, TOTAL);
  draw(tcur);
  if (document.activeElement !== scrub) scrub.value = tcur;
  timeLbl.textContent = tcur.toFixed(1) + 's';
  if (tcur >= TOTAL){ playing = false; playBtn.textContent = '▶ Play'; return; }
  raf = requestAnimationFrame(loop);
}
playBtn.onclick = function(){
  if (playing){ playing = false; if (raf) cancelAnimationFrame(raf); playBtn.textContent = '▶ Play'; }
  else { if (tcur >= TOTAL) tcur = 0; playing = true; last = 0; playBtn.textContent = '⏸ Pause'; raf = requestAnimationFrame(loop); }
};
scrub.addEventListener('input', function(){ tcur = parseFloat(scrub.value); draw(tcur); timeLbl.textContent = tcur.toFixed(1)+'s'; });
draw(0);
</script>
</body></html>
"""


if __name__ == "__main__":
    raise SystemExit(main())
