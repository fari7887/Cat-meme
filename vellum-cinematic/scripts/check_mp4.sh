#!/usr/bin/env bash
# check_mp4.sh — verify a rendered MP4 against the Vellum vertical spec.
# Usage: bash scripts/check_mp4.sh [out/demo.mp4] [out/timing.json]
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MP4="${1:-$ROOT/out/demo.mp4}"
TIMING="${2:-$ROOT/out/timing.json}"

# locate ffprobe/ffmpeg without assuming PATH (static_ffmpeg / imageio-ffmpeg fallbacks)
FFPROBE="${FFPROBE:-$(command -v ffprobe || true)}"
FFMPEG="${FFMPEG:-$(command -v ffmpeg || true)}"
if [ -z "$FFPROBE" ] || [ -z "$FFMPEG" ]; then
  eval "$(python3 - <<'PY'
from pathlib import Path
try:
    import static_ffmpeg
    b = Path(static_ffmpeg.__file__).resolve().parent / "bin" / "linux"
    print(f"FFPROBE={b/'ffprobe'}")
    print(f"FFMPEG={b/'ffmpeg'}")
except Exception:
    try:
        import imageio_ffmpeg
        print(f"FFMPEG={imageio_ffmpeg.get_ffmpeg_exe()}")
    except Exception:
        pass
PY
)"
fi
echo "ffprobe: $FFPROBE"
echo "ffmpeg:  $FFMPEG"
[ -n "$FFPROBE" ] && [ -f "$MP4" ] || { echo "FAIL: missing ffprobe or mp4 ($MP4)"; exit 1; }

FAIL=0
check() { # name, condition(0=pass)
  if [ "$2" -eq 0 ]; then echo "PASS  $1"; else echo "FAIL  $1"; FAIL=1; fi
}

probe() { "$FFPROBE" -hide_banner -select_streams "$1" -show_entries stream="$2" -of csv=p=0 "$MP4" 2>/dev/null | head -n 1; }
W=$(probe v:0 width); H=$(probe v:0 height)
VCODEC=$(probe v:0 codec_name); PIX=$(probe v:0 pix_fmt)
ACODEC=$(probe a:0 codec_name); ASR=$(probe a:0 sample_rate)
FPS=$("$FFPROBE" -hide_banner -select_streams v:0 -show_entries stream=avg_frame_rate -of csv=p=0 "$MP4" 2>/dev/null | head -n 1)
DUR=$(python3 -c "
import json,subprocess,os
fp=os.environ.get('FFPROBE','$FFPROBE')
o=subprocess.run([fp,'-hide_banner','-show_entries','format=duration','-of','json','$MP4'],capture_output=True,text=True)
print(json.loads(o.stdout)['format']['duration'])" 2>/dev/null)
echo "video: ${W}x${H} fps=${FPS} codec=${VCODEC} pix=${PIX} | audio: ${ACODEC} ${ASR} Hz | duration=${DUR}s"

[ "$W" = "1080" ] && [ "$H" = "1920" ]; check "T3a dimensions 1080x1920" $?
[ "$VCODEC" = "h264" ]; check "T3b video codec h264" $?
[ "$PIX" = "yuv420p" ]; check "T3c pix_fmt yuv420p" $?
[ "$ACODEC" = "aac" ]; check "T3d audio codec aac" $?
[ "$ASR" = "48000" ]; check "T3e audio sample rate 48000" $?

# T4 duration vs timing.json (within 0.1s)
python3 - "$DUR" "$TIMING" <<'PY'
import json,sys
dur=float(sys.argv[1]); timing=json.load(open(sys.argv[2]))
exp=float(timing["total_duration_sec"])
diff=abs(dur-exp)
print(f"T4 timing: mp4 {dur:.3f}s vs timing.json {exp:.3f}s diff={diff:.3f}s -> {'PASS' if diff<=0.1 else 'FAIL'}")
sys.exit(0 if diff<=0.1 else 1)
PY
[ $? -eq 0 ]; check "T4 duration within 0.1s of timing.json" $?

# T7 loudness: integrated LUFS -14 +/-1, true peak <= -1 dBTP
LOUD=$("$FFMPEG" -hide_banner -i "$MP4" -vn -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null - 2>&1 | python3 -c "
import sys,re,json
txt=sys.stdin.read()
m=re.findall(r'\{[^{}]*\"input_i\"[^{}]*\}',txt)
d=json.loads(m[-1]) if m else {}
print(d.get('input_i',''), d.get('input_tp',''))" 2>/dev/null)
echo "loudnorm measured (I, TP): $LOUD"
python3 - "$LOUD" <<'PY'
import sys
parts=sys.argv[1].split()
ok=False; detail="unparsed"
if len(parts)>=2:
    try:
        i,tp=float(parts[0]),float(parts[1])
        ok = abs(i-(-14.0))<=1.0 and tp<=-1.0
        detail=f"I={i} LUFS (target -14±1), TP={tp} dBTP (<= -1)"
    except ValueError: pass
print(f"T7 loudness: {detail} -> {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
PY
[ $? -eq 0 ]; check "T7 -14 LUFS ±1 and TP<=-1" $?

echo "---"
if [ "$FAIL" -eq 0 ]; then echo "check_mp4: ALL PASS"; else echo "check_mp4: FAILURES PRESENT"; fi
exit "$FAIL"
