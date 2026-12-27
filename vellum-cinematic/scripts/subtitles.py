#!/usr/bin/env python3
"""Timed subtitles (ASS for burn-in + SRT sidecar) for Vellum vertical videos.

Spec (references/subtitles.md):
  PlayRes 1080x1920 · Montserrat ExtraBold · white on 7px black outline ·
  bottom-centered · max 2 lines · ~30 chars/line · bottom safe margin 380px ·
  no subtitle content in the top 250px (single bottom-aligned style).

Long spoken lines are split into sequential cues of at most 2 wrapped lines;
cue times are allocated proportionally to character count across the line's
known speech window from timing.json.
"""
from __future__ import annotations

import json
import textwrap
from pathlib import Path

WRAP_WIDTH = 30          # max chars per line
MAX_CHARS_PER_CUE = 58   # two lines of ~29


def ass_timestamp(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600); m = int((sec % 3600) // 60); s = sec % 60
    cs = int(round((s - int(s)) * 100))
    if cs == 100:
        s += 1; cs = 0
    return f"{h}:{m:02d}:{int(s):02d}.{cs:02d}"


def srt_timestamp(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600); m = int((sec % 3600) // 60); s = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    if ms == 1000:
        s += 1; ms = 0
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def wrap_text(text: str, width: int = WRAP_WIDTH) -> list[str]:
    return textwrap.wrap(text.strip(), width=width, break_long_words=False, break_on_hyphens=False)


def split_cues(text: str, start: float, end: float) -> list[dict]:
    """Split a spoken line into balanced <=2-line cues timed proportionally to characters."""
    wrapped = wrap_text(text)
    if len(wrapped) <= 2:
        chunks = [text.strip()]
    else:
        import math as _math
        n_chunks = int(_math.ceil(len(wrapped) / 2))
        target = len(text) / n_chunks
        words = text.split()
        chunks = []
        cur: list[str] = []
        for w in words:
            cur.append(w)
            joined = " ".join(cur)
            if len(chunks) < n_chunks - 1 and len(joined) >= target and len(wrap_text(joined)) <= 2:
                chunks.append(joined); cur = []
        if cur:
            chunks.append(" ".join(cur))
    # hard guarantee: no cue exceeds 2 wrapped lines; greedy fallback if needed
    if any(len(wrap_text(c)) > 2 for c in chunks):
        chunks = []
        cur = []
        for w in text.split():
            trial = " ".join(cur + [w])
            if cur and (len(trial) > MAX_CHARS_PER_CUE or len(wrap_text(trial)) > 2):
                chunks.append(" ".join(cur)); cur = [w]
            else:
                cur.append(w)
        if cur:
            chunks.append(" ".join(cur))
    total_chars = sum(len(c) for c in chunks) or 1
    cues = []
    t = start
    for i, chunk in enumerate(chunks):
        dur = (end - start) * (len(chunk) / total_chars)
        cue_end = end if i == len(chunks) - 1 else t + dur
        cues.append({"start": round(t, 3), "end": round(cue_end, 3), "text": chunk,
                     "lines": wrap_text(chunk)})
        t = cue_end
    return cues


ASS_HEADER = """[Script Info]
Title: {title}
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Montserrat ExtraBold,46,&H00FFFFFF,&H00FFFFFF,&HFF000000,&H96000000,0,0,0,0,100,100,0,0,1,7,1,2,70,70,380,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def build_events(timing: dict) -> list[dict]:
    events: list[dict] = []
    for line in timing.get("lines", []):
        for cue in split_cues(line["text"], float(line["start_sec"]), float(line["end_sec"])):
            cue = dict(cue)
            cue["line_id"] = line["id"]
            cue["character"] = line.get("character")
            events.append(cue)
    events.sort(key=lambda e: e["start"])
    return events


def write_ass(path: Path, timing: dict, events: list[dict], width: int = 1080, height: int = 1920) -> None:
    out = [ASS_HEADER.format(title=timing.get("title", "Vellum"), width=width, height=height)]
    for ev in events:
        text = "\\N".join(ev["lines"])
        out.append(f'Dialogue: 0,{ass_timestamp(ev["start"])},{ass_timestamp(ev["end"])},Default,,0,0,0,,{text}')
    Path(path).write_text("\n".join(out) + "\n", encoding="utf-8")


def write_srt(path: Path, events: list[dict]) -> None:
    blocks = []
    for i, ev in enumerate(events, 1):
        blocks.append(f'{i}\n{srt_timestamp(ev["start"])} --> {srt_timestamp(ev["end"])}\n' +
                      "\n".join(ev["lines"]))
    Path(path).write_text("\n\n".join(blocks) + "\n", encoding="utf-8")


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Generate ASS + SRT from timing.json")
    ap.add_argument("--timing", default=str(Path(__file__).resolve().parents[1] / "out" / "timing.json"))
    ap.add_argument("--ass", default=str(Path(__file__).resolve().parents[1] / "out" / "demo.ass"))
    ap.add_argument("--srt", default=str(Path(__file__).resolve().parents[1] / "out" / "demo.srt"))
    args = ap.parse_args()
    timing = json.loads(Path(args.timing).read_text(encoding="utf-8"))
    events = build_events(timing)
    write_ass(Path(args.ass), timing, events)
    write_srt(Path(args.srt), events)
    print(f"[subtitles] {len(events)} cues -> {args.ass} + {args.srt}")
    for ev in events:
        print(f"  {ev['start']:.2f}-{ev['end']:.2f}s  {' / '.join(ev['lines'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
