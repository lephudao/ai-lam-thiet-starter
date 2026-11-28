"""Terminal-recording beat ("termcast") for motion_v2: a real asciinema session redrawn as crisp HTML text.

The channel's standard for every terminal scene from Ep.04 (style.yaml -> terminal_as_text): the .cast is the
proof (kept in episodes/<ep>/rec/cast/), termcast.py replays it, and this beat shows it inside the window chrome
with guided zooms and yellow marks. Text stays sharp at any zoom; private text is swapped, never blurred.

Beat fields (`at` / `until` / `play` are fractions of the beat; `col` / `row` / `lx` count terminal cells of the
shown window, i.e. after the `rows` / `cols` crop):
    {"type": "termcast", "cast": "rec/cast/rec02-audit.cast", "from": 0.0, "to": 2.75,
     "title": "Terminal · claude_diet audit", "rows": [0, 16], "cols": [0, 79], "play": 0.6,
     "redact": [["Opus 5\\.5", "Opus"]],
     "zooms": [{"at": 0.55, "col": 36, "row": 6, "scale": 1.5, "hold": 1.2}],
     "marks": [{"at": 0.6, "until": 0.9, "row": 5, "rows": 1, "lx": 44, "text": "phí vào cửa mỗi phiên"}]}
`from`/`to` = seconds of the cast. That span plays over the first `play` of the beat (default: all but the last
2 s, so zooms and marks land on a still screen), sped up to fit (never slowed: a short span plays at real speed, then holds); a "⏩ xN" badge shows from x1.5.
termcast.default_redact() (account, host, e-mail, home path) always applies; `redact` adds (regex, replacement) pairs.
`cast` is relative to the episode folder; prepare_termcasts() resolves it before the HTML is built.
"""

from __future__ import annotations

import math
from pathlib import Path

from motion_kit import NAVY, YELLOW, esc, window_bar
from screenrec_marks import _font
from termcast import (CHAR_W_EM, LINE_H, TERMCAST_CSS, capture, capture_html, capture_js, default_redact,
                      mark_html, zoom_origin)

BAR_H, PAD = 64, 28  # window bar height (motion_styles .win-bar) and the terminal's side padding (.tc-screen)
MAX_RATE = 30.0  # text replays have no decoder limit; past x30 a session reads as a flicker
MIN_ZOOMED_PX = 28  # channel rule: on-screen text >= 28 px at 1080p, at least once the beat has zoomed in
HOLD_END_S = 2.0
ZOOM_IN_S, ZOOM_OUT_S = 0.55, 0.45
LABEL_PAD = (0.55, 0.2)  # em padding of `.tc-mark > span` (x, y)
ROW_SLACK = 0.25  # share of a neighbouring row a label may overlap (line-height leading, no glyphs)

TERMCAST_SCENE_CSS = TERMCAST_CSS + f"""
    .tc-wrap {{ position: relative; overflow: hidden; }}
    .tc-badge {{ margin-left: auto; background: rgba(5,6,13,.78); color: #fff; font-size: 28px; font-weight: 900;
      padding: 4px 14px; border-radius: 8px; }} .tc-badge b {{ color: #FF4D6A; }}
    .tc-speed {{ margin-left: 12px; background: {YELLOW}; color: {NAVY}; font-size: 28px; font-weight: 900;
      padding: 4px 14px; border-radius: 8px; }}
"""


def prepare_termcasts(shots: list[dict], media_root: Path) -> int:
    """Resolve every recording a beat reads (termcast `cast`, do_step `expect.cast`) against the episode folder;
    fail early on a missing file."""
    n = 0
    for shot in shots:
        for beat in shot.get("beats", []):
            spec = beat if beat.get("type") == "termcast" else (beat.get("expect") or {})
            if "cast" not in spec:
                continue
            path = (media_root / spec["cast"]).resolve()
            if not path.exists():
                raise FileNotFoundError(f"{shot['id']}: terminal recording not found: {path}")
            spec["_cast"] = str(path)
            n += 1
    return n


def _scale_at(zooms: list[dict], at: float, dur: float) -> tuple[float, dict | None]:
    """Zoom scale (and the zoom) in effect at beat fraction `at`; a zoom with `hold` is undone after it."""
    current = (1.0, None)
    for z in zooms:
        start = float(z["at"])
        if start <= at:
            done = z.get("hold") is not None and at >= start + (ZOOM_IN_S + float(z["hold"])) / dur
            current = (1.0, None) if done else (float(z.get("scale", 1.6)), z)
    return current


def _label_box(m: dict, scale: float, cw: float, lh: float) -> tuple[float, float, float, float]:
    """Label rectangle in unzoomed text-layer px: centred on the band, starting at column `lx`."""
    px = 30 / scale
    ascent, descent = _font().getmetrics()
    w = (_font().getlength(m["text"]) / 30 + 2 * LABEL_PAD[0]) * px
    h = ((ascent + descent) / 30 + 2 * LABEL_PAD[1]) * px
    x0 = float(m.get("lx", 0)) * cw
    cy = (int(m["row"]) + int(m.get("rows", 1)) / 2) * lh
    return x0, cy - h / 2, x0 + w, cy + h / 2


def check_termcast_marks(b: dict, cap, font_px: int, view_w: float, dur: float, t_map) -> list[str]:
    """Problems that would put a label over terminal text or off screen; empty when the marks are fine.

    A label must sit on blank cells in every screen state shown while it is up (so it never hides output, the
    Ep.04 preview put it over the row above), inside the zoomed view, and clear of other visible labels.
    """
    sid, cw, lh = b["shot"]["id"], font_px * CHAR_W_EM, font_px * LINE_H
    view_h = cap.rows * lh
    problems, boxes = [], []
    for i, m in enumerate(b.get("marks", [])):
        at, until = float(m.get("at", 0.4)), float(m.get("until", 1.0))
        if not m.get("text"):
            continue
        scale, z = _scale_at(b.get("zooms", []), at, dur)
        x0, y0, x1, y1 = box = _label_box(m, scale, cw, lh)
        name = f"{sid} termcast mark {i} '{m['text']}'"
        if z is not None:  # visible part of the text layer while zoomed about origin P: [P - P/s, P + (W - P)/s]
            px, py = (float(v[:-2]) for v in zoom_origin(cap, font_px, view_w, z["col"], z["row"], scale).split())
            vis = (px - px / scale, py - py / scale, px + (view_w - px) / scale, py + (view_h - py) / scale)
        else:
            vis = (0, 0, view_w, view_h)
        slack = 0.15 * lh  # the label's padding may graze the view edge; its text may not
        if x0 < vis[0] - slack or y0 < vis[1] - slack or x1 > vis[2] + slack or y1 > vis[3] + slack:
            problems.append(f"{name}: label leaves the {'zoomed ' if z else ''}view; move lx/row or shorten the text")
        c0, c1 = int(x0 // cw), int(math.ceil(x1 / cw))
        # the 30 px label is a little taller than a text row: brushing a neighbour's leading is fine, covering glyphs is not
        r0, r1 = max(0, int((y0 + ROW_SLACK * lh) // lh)), min(cap.rows - 1, int((y1 - ROW_SLACK * lh) // lh))
        for n, (st, _html, texts) in enumerate(cap.states):
            shown_from = t_map(st)
            shown_to = t_map(cap.states[n + 1][0]) if n + 1 < len(cap.states) else math.inf
            if shown_to <= at or shown_from >= until:
                continue
            hit = [r for r in range(r0, r1 + 1) if texts[r][c0:c1].strip()]
            if hit:
                problems.append(f"{name}: label covers text on row {hit[0]} (cols {c0}-{c1}); "
                                f"put lx past column {len(texts[hit[0]].rstrip())} or pick a blank area")
                break
        for j, (bj, (aj, uj)) in enumerate(boxes):
            if at < uj and aj < until and x0 < bj[2] and bj[0] < x1 and y0 < bj[3] and bj[1] < y1:
                problems.append(f"{name}: overlaps the label of mark {j} while both are visible")
        boxes.append((box, (at, until)))
    return problems


def termcast(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Window chrome around the replayed session; the cast span is fitted into the beat."""
    t0, dur = ctx["t0"], ctx["dur"]
    sid = b["shot"]["id"]
    span = float(b["to"]) - float(b["from"])
    window = dur * float(b["play"]) if "play" in b else max(dur * 0.5, dur - HOLD_END_S)
    rate = max(1.0, span / window)  # never slowed down: a short session plays at real speed, then holds
    if rate > MAX_RATE:
        raise ValueError(f"{sid}: termcast span {span:.1f}s does not fit a {window:.1f}s play window "
                         f"(speed x{rate:.1f} > x{MAX_RATE:.0f}): shorten from/to, raise play or move the anchor")
    play = span / rate
    fps = max(0.5, min(12.0, 15.0 / rate))  # at most ~15 visible screen changes per second of video
    redact = default_redact() + [tuple(p) for p in b.get("redact", [])]
    cap = capture(b["_cast"], t_from=float(b["from"]), t_to=float(b["to"]), fps=fps, redact=redact,
                  rows=b.get("rows"), cols=b.get("cols"))

    sw, sh = ctx["stage"]
    font_px = int(min((sw - 2 * PAD) / (cap.cols * CHAR_W_EM), (sh - BAR_H - 6) / (cap.rows * LINE_H)))
    win_w = int(min(sw, cap.cols * font_px * CHAR_W_EM + 2 * PAD + 2))
    view_w = win_w - 2 * PAD
    zooms = b.get("zooms", [])
    top = max([font_px] + [font_px * float(z.get("scale", 1.6)) for z in zooms])
    if top < MIN_ZOOMED_PX:
        raise ValueError(f"{sid}: termcast text is {font_px}px and never zooms past {top:.0f}px (< {MIN_ZOOMED_PX}px): "
                         f"crop rows/cols or add a zoom")

    def t_map(st: float) -> float:  # cast seconds (from `from`) -> fraction of the beat
        return min(st / rate, play) / dur

    problems = check_termcast_marks(b, cap, font_px, view_w, dur, t_map)
    if problems:
        raise ValueError("termcast marks would hide terminal text:\n  " + "\n  ".join(problems))

    cw = font_px * CHAR_W_EM
    # the band starts PAD left of column 0 (it spans the window), so the label offset adds PAD to land on column lx
    overlay = "".join(mark_html(f"{bid}-m{i}", int(m["row"]), int(m.get("rows", 1)), m.get("text", ""),
                                scale=_scale_at(zooms, float(m.get("at", 0.4)), dur)[0],
                                label_left_px=float(m.get("lx", 0)) * cw + PAD)
                      for i, m in enumerate(b.get("marks", [])))
    speed = f'<span class="tc-speed">⏩ x{rate:.0f}</span>' if rate >= 1.5 else ""
    bar = window_bar(b.get("title", "Terminal")).replace(
        "</div>", f'<span class="tc-badge"><b>●</b> {esc(b.get("badge", "GHI THIỆT TỪ TERMINAL"))}</span>{speed}</div>', 1)
    body = (f'<div class="win rec-win" style="width:{win_w}px">{bar}'
            f'<div class="tc-wrap">{capture_html(bid, cap, font_px, overlay)}</div></div>')

    js = capture_js(bid, cap, t0, play)
    for z in zooms:
        ta = t0 + dur * float(z["at"])
        scale = float(z.get("scale", 1.6))
        js += (f'tl.set("#{bid}-z", {{ transformOrigin: "{zoom_origin(cap, font_px, view_w, z["col"], z["row"], scale)}" }}, {ta:.3f});'
               f'tl.to("#{bid}-z", {{ scale: {scale:.2f}, duration: {ZOOM_IN_S}, ease: "power2.inOut" }}, {ta:.3f});')
        if z.get("hold") is not None:
            js += (f'tl.to("#{bid}-z", {{ scale: 1, duration: {ZOOM_OUT_S}, ease: "power2.inOut" }}, '
                   f'{ta + ZOOM_IN_S + float(z["hold"]):.3f});')
        ctx["events"].append((ta, "whoosh"))
    for i, m in enumerate(b.get("marks", [])):
        ta = t0 + dur * float(m.get("at", 0.4))
        js += f'tl.to("#{bid}-m{i}", {{ opacity: 1, duration: 0.3 }}, {ta:.3f});'
        ctx["events"].append((ta, "pop"))
        if "until" in m:
            js += f'tl.to("#{bid}-m{i}", {{ opacity: 0, duration: 0.25 }}, {t0 + dur * float(m["until"]):.3f});'
    return body, js


TERMCAST_SCENES = {"termcast": termcast}
