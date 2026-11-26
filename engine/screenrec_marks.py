"""Yellow marks on screen-recording beats: HTML, GSAP timing and a layout check before anything renders.

Mark fields (fractions of the cropped frame; `at` / `until` are fractions of the beat):
    {"at": 0.1, "until": 0.5, "x": 0.1, "y": 0.6, "w": 0.5, "h": 0.1, "text": "lệnh render"}
    {"at": 0.1, "style": "line", "y": 0.21, "h": 0.03, "lx": 0.27, "text": "17,7 vs 13,2 cắt/phút"}
A box mark puts its label under the box; a line mark spans the full width with its label centred on the
band at `lx`. Without `until` a mark stays until the beat ends.

check_mark_layout() fails the build when two labels that are on screen at the same time overlap, or when a
label leaves the capture view (the view clips with overflow: hidden). Both marks live inside the same zoom
layer, so the check is independent of the zoom level. Ep02 shipped two line labels 0.03 of the frame
apart at the same lx: the second covered half of the first for ~3.4 s.
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

from motion_kit import esc

_FONT = "BeVietnamPro-Black.ttf"
_HERE = Path(__file__).resolve()
# Studio: hyperframes_pilot/assets/fonts. Starter kit (engine/ copied next to assets/): <kit>/assets/fonts.
FONT_PATH = next((p for p in (_HERE.parents[3] / "hyperframes_pilot" / "assets" / "fonts" / _FONT if len(_HERE.parents) > 3 else None,
                              _HERE.parents[1] / "assets" / "fonts" / _FONT) if p and p.exists()),
                 _HERE.parents[1] / "assets" / "fonts" / _FONT)
LABEL_PX, LABEL_PAD_X, LABEL_PAD_Y = 30, 16, 6  # must match `.rec-mark > span` in motion_scenes_footage.FOOTAGE_CSS
BOX_BORDER, LABEL_GAP = 6, 10  # `.rec-mark` border and the label's `top: calc(100% + 10px)`
MIN_CLEARANCE = 4  # px between two labels that are visible together


def _plain(m: dict) -> str:
    return re.sub(r"\[\[|\]\]|\{\{|\}\}", "", m.get("text", ""))  # yellow pill: highlight markers would vanish


def _span(m: dict) -> tuple[float, float]:
    return float(m.get("at", 0.4)), float(m.get("until", 1.0))


@lru_cache(maxsize=1)
def _font() -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_PATH), LABEL_PX)


def label_box(m: dict, win_w: float, view_h: float) -> tuple[float, float, float, float] | None:
    """Label rectangle (x0, y0, x1, y1) in unzoomed view pixels, or None for a mark without text."""
    text = _plain(m)
    if not text:
        return None
    ascent, descent = _font().getmetrics()
    lw, lh = _font().getlength(text) + 2 * LABEL_PAD_X, ascent + descent + 2 * LABEL_PAD_Y
    if m.get("style") == "line":
        x0 = float(m.get("lx", 0.3)) * win_w
        cy = (float(m["y"]) + float(m["h"]) / 2) * view_h
        return x0, cy - lh / 2, x0 + lw, cy + lh / 2
    x0 = float(m["x"]) * win_w
    y0 = (float(m["y"]) + float(m["h"])) * view_h - BOX_BORDER + LABEL_GAP  # border-box: span sits in the padding box
    return x0, y0, x0 + lw, y0 + lh


def check_mark_layout(shot_id: str, marks: list[dict], win_w: float, view_h: float) -> list[str]:
    """Problems that would put unreadable text on screen; empty when the marks are fine."""
    problems, boxes = [], []
    for i, m in enumerate(marks):
        at, until = _span(m)
        if until <= at:
            problems.append(f"{shot_id} mark {i}: until {until} must be after at {at}")
        box = label_box(m, win_w, view_h)
        if box is None:
            continue
        x0, y0, x1, y1 = box
        if x0 < 0 or y0 < 0 or x1 > win_w or y1 > view_h:
            problems.append(f"{shot_id} mark {i} '{_plain(m)}': label leaves the capture view "
                            f"({x0:.0f},{y0:.0f})–({x1:.0f},{y1:.0f}) vs {win_w:.0f}x{view_h:.0f}: move it or shorten the text")
        for j, (bj, (aj, uj)) in enumerate(boxes):
            if bj is None or not (at < uj and aj < until):
                continue
            if x0 < bj[2] + MIN_CLEARANCE and bj[0] < x1 + MIN_CLEARANCE and y0 < bj[3] + MIN_CLEARANCE and bj[1] < y1 + MIN_CLEARANCE:
                problems.append(f"{shot_id} marks {j} '{_plain(marks[j])}' and {i} '{_plain(m)}' overlap while both "
                                f"are visible: separate their lx / rows, or end mark {j} with \"until\" <= {at}")
        boxes.append((box, (at, until)))
    return problems


def marks_html(bid: str, marks: list[dict]) -> str:
    out = ""
    for i, m in enumerate(marks):
        plain = _plain(m)
        label = f"<span>{esc(plain)}</span>" if plain else ""
        cls = "rec-mark line" if m.get("style") == "line" else "rec-mark"
        lx = f'--lx:{float(m.get("lx", 0.3)) * 100:.0f}%;' if m.get("style") == "line" else ""  # label spot inside the bar
        left = 0.0 if m.get("style") == "line" else float(m["x"])  # line marks always span the full width
        width = 1.0 if m.get("style") == "line" else float(m["w"])
        out += (f'<div id="{bid}-m{i}" class="{cls}" style="{lx}left:{left * 100:.2f}%;top:{float(m["y"]) * 100:.2f}%;'
                f'width:{width * 100:.2f}%;height:{float(m["h"]) * 100:.2f}%">{label}</div>')
    return out


def marks_js(bid: str, marks: list[dict], t0: float, dur: float, events: list) -> str:
    """Pop each mark in at `at` (with a pop SFX) and fade it out at `until` when given."""
    js = ""
    for i, m in enumerate(marks):
        at, until = _span(m)
        ta = t0 + dur * at
        js += (f'tl.fromTo("#{bid}-m{i}", {{ opacity: 0, scale: 1.25 }}, {{ opacity: 1, scale: 1, duration: 0.3, '
               f'ease: "back.out(2)", immediateRender: false }}, {ta:.3f});')
        events.append((ta, "pop"))
        if "until" in m:
            js += f'tl.to("#{bid}-m{i}", {{ opacity: 0, duration: 0.25, ease: "power1.in" }}, {t0 + dur * until:.3f});'
    return js
