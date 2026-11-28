"""Real terminal sessions (asciinema .cast) drawn as crisp HTML text instead of a screen video.

Why: a screen capture is 1x pixels; cropping, fitting the stage and zooming upscale it 1.3-2.5x
and the text smears (Ep.02/03). asciinema records the terminal's byte stream with timings, so the
session stays real; pyte replays it into a cols x rows grid, and every distinct screen state becomes
HTML text. Text is sharp at any zoom, and private text is swapped (same width) instead of blurred.

Needs `pyte` (.venv/bin/pip install pyte). Record with `asciinema rec rec/x.cast` (brew install asciinema);
a Claude Code session can be driven for the recording by an `expect` script (episodes/004-…/rec/cast/drive_claude.exp).

    cap = capture("rec/audit.cast", t_from=0, t_to=4.5, redact=[(r"ban@[\\w.-]+", "thiet@may")])
    html = capture_html("b12", cap, font_px=26)
    js = capture_js("b12", cap, t0=31.2, dur=6.0)   # cast span is stretched/squeezed to fit the beat
"""

import json
import re
import socket
from dataclasses import dataclass, field
from pathlib import Path

import pyte

from motion_kit import esc

TERM_BG = "#0B0E1F"
TERM_FG = "#E6EAF5"
CHAR_W_EM = 0.602  # Menlo advance width per em: font size that fits `cols` into a width
LINE_H = 1.28
# 16 ANSI colours tuned for a navy background (pyte names: SGR 30-37 / 90-97).
ANSI = {
    "black": "#3A4060", "red": "#FF5C77", "green": "#3DDC97", "brown": "#FFC83D", "blue": "#5B8CFF",
    "magenta": "#D98CFF", "cyan": "#5CE1E6", "white": "#E6EAF5",
    "brightblack": "#8C93B0", "brightred": "#FF8095", "brightgreen": "#7CF0BE", "brightbrown": "#FFD76E",
    "brightblue": "#8FB0FF", "brightmagenta": "#E7B3FF", "brightcyan": "#9DF0F2", "brightwhite": "#FFFFFF",
}
MIN_CONTRAST = 4.5  # dim grey text (e.g. 38;5;246 on dark grey) is lifted until it reads on video


@dataclass
class Capture:
    cols: int
    rows: int
    states: list = field(default_factory=list)  # [(seconds from t_from, [row html, ...], [row plain text, ...])]
    span: float = 0.0  # t_to - t_from of the cast


def load_events(path: Path):
    """(header, [(absolute seconds, output text)]) for asciinema v2 (absolute) and v3 (interval) files."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    header, events, t = json.loads(lines[0]), [], 0.0
    v3 = header.get("version") == 3
    for line in lines[1:]:
        if not line.strip():
            continue
        stamp, kind, data = json.loads(line)[:3]
        t = t + stamp if v3 else stamp
        if kind == "o":
            events.append((t, data))
    return header, events


def _luminance(hex6: str) -> float:
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex6[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def _readable(color: str) -> str:
    """Mix a colour toward white until it has MIN_CONTRAST against TERM_BG."""
    bg = _luminance(TERM_BG)
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    for _ in range(12):
        hex6 = f"#{r:02X}{g:02X}{b:02X}"
        if (_luminance(hex6) + 0.05) / (bg + 0.05) >= MIN_CONTRAST:
            return hex6
        r, g, b = (round(c + (255 - c) * 0.15) for c in (r, g, b))
    return hex6


def _css_color(value: str, default):
    if value == "default":
        return default
    if value in ANSI:
        return ANSI[value]
    if re.fullmatch(r"[0-9a-fA-F]{6}", value):
        return "#" + value.upper()
    return default


def default_redact() -> list[tuple[str, str]]:
    """Swaps that always apply: this machine's account and host names, e-mail addresses, the home path.

    `user@host:dir` keeps the folder and moves the freed width after it, so a prompt or status line reads
    "thiet@may:quay      [Opus 5.5]" instead of leaving a hole in the middle.
    """
    user = re.escape(Path.home().name)
    host = re.escape(socket.gethostname().split(".")[0])
    return [(rf"{user}@[\w.-]+:(\S*)", r"thiet@may:\1"), (rf"{user}@[\w.-]+", "thiet@may"),
            (r"[\w.+-]+@[\w-]+\.[a-z]{2,}", "ban@email.com"), (rf"/(Users|home)/{user}", "~"),
            (host, "may"), (user, "thiet")]


def _redacted_text(text: str, redact) -> str:
    """Apply (regex, replacement) pairs (\\1 = group); each result is padded/cut to the match width so columns stay put."""
    for pattern, repl in redact:
        text = re.sub(pattern, lambda m: (m.expand(repl) + " " * len(m.group(0)))[:len(m.group(0))], text)
    return text


def _row(screen, y: int, redact, cursor, x_range) -> tuple[str, str]:
    """(html, plain text) of one screen row; redaction runs on the whole row before the column crop."""
    line = screen.buffer[y]
    cells = [line[x] for x in range(screen.columns)]
    # one character per cell (a cell may hold a base letter + combining marks), so match indexes = columns
    base = "".join(c.data[:1] or " " for c in cells)
    swapped = _redacted_text(base, redact) if redact else base
    x0, x1 = x_range
    out, run, run_style = [], [], None
    for x, c in enumerate(cells[:x1 + 1]):
        if x < x0:
            continue
        if c.data == "":  # right half of a wide character
            continue
        ch = swapped[x] if swapped[x] != base[x] else c.data
        fg, bg = _css_color(c.fg, None), _css_color(c.bg, None)
        if c.reverse:
            fg, bg = bg or TERM_BG, fg or TERM_FG
        style = (_readable(fg) if fg else None, bg, c.bold, cursor == (x - x0, y))
        wide = x + 1 < len(cells) and cells[x + 1].data == ""
        glyph = esc(ch) if ord(ch[0]) < 0x2500 or ch == " " else f'<i class="tc-g{" w" if wide else ""}">{esc(ch)}</i>'
        if style != run_style and run:
            out.append(_span(run, run_style))
            run = []
        run_style = style
        run.append(glyph)
    if run:
        out.append(_span(run, run_style))
    return "".join(out).rstrip(), swapped[x0:x1 + 1].rstrip()


def _span(glyphs, style) -> str:
    fg, bg, bold, is_cursor = style
    css = (f"color:{fg};" if fg else "") + (f"background:{bg};" if bg else "") + ("font-weight:700;" if bold else "")
    cls = ' class="tc-cur"' if is_cursor else ""
    body = "".join(glyphs)
    return f'<span{cls} style="{css}">{body}</span>' if css or cls else body


def capture(path, t_from: float = 0.0, t_to: float = None, fps: float = 12, redact=(), rows=None, cols=None) -> Capture:
    """Replay a cast and keep each distinct screen state inside [t_from, t_to], sampled at `fps`.

    `rows` / `cols` = (first, last) screen rows / columns to show, like a crop; default is the whole screen.
    The cursor is kept with its row/column relative to that crop.
    """
    header, events = load_events(path)
    n_cols, n_rows = header["term"]["cols"], header["term"]["rows"]
    t_to = events[-1][0] if t_to is None else t_to
    first, last = rows or (0, n_rows - 1)
    x_range = tuple(cols or (0, n_cols - 1))
    screen = pyte.Screen(n_cols, n_rows)
    stream = pyte.Stream(screen)
    cap, i, prev = Capture(cols=x_range[1] - x_range[0] + 1, rows=last - first + 1, span=t_to - t_from), 0, None
    steps = max(1, int((t_to - t_from) * fps))
    samples = [t_from + k / fps for k in range(steps + 1)]
    if samples[-1] < t_to:  # output printed in the last moments (a command's result at the cast's end) must show
        samples.append(t_to)
    for s in samples:
        while i < len(events) and events[i][0] <= s:
            stream.feed(events[i][1])
            i += 1
        cursor = None if screen.cursor.hidden else (screen.cursor.x - x_range[0], screen.cursor.y)
        rows_out = [_row(screen, y, redact, cursor, x_range) for y in range(first, last + 1)]
        state = [h for h, _ in rows_out]
        if state != prev:
            cap.states.append((round(s - t_from, 3), state, [t for _, t in rows_out]))
            prev = state
    return cap


def font_px_for(cap: Capture, width_px: int, pad_px: int = 28) -> int:
    """Largest whole font size that fits `cols` characters into the window width."""
    return int((width_px - 2 * pad_px) / (cap.cols * CHAR_W_EM))


def capture_html(bid: str, cap: Capture, font_px: int, overlay: str = "") -> str:
    """Every screen state as a hidden text layer; `overlay` (marks) sits in the same zoom layer."""
    frames = []
    for n, (_, state, _text) in enumerate(cap.states):
        rows = "".join(f'<div class="tc-row" data-layout-allow-occlusion>{r or "&nbsp;"}</div>' for r in state)
        frames.append(f'<div id="{bid}-f{n}" class="tc-frame"{" style=\"visibility:visible\"" if n == 0 else ""}>{rows}</div>')
    height = round(cap.rows * font_px * LINE_H)
    return (f'<div class="tc-screen" style="font-size:{font_px}px;height:{height}px">'
            f'<div id="{bid}-z" class="tc-zoom" data-layout-allow-overflow>{"".join(frames)}{overlay}</div></div>')


def zoom_origin(cap: Capture, font_px: int, view_w: int, col: float, row: float, scale: float) -> str:
    """CSS transform-origin (px) that puts terminal cell (col, row) at the middle of the view after `scale`,
    clamped so the zoom never shows past the text's left/top edge. Scaling about P maps x to P + s(x - P)."""
    cw, lh = font_px * CHAR_W_EM, font_px * LINE_H
    view_h = cap.rows * lh

    def axis(c, view, size):
        p = (view / 2 - scale * c) / (1 - scale)
        return min(max(p, 0.0), size)
    return f"{axis(col * cw, view_w, cap.cols * cw):.0f}px {axis(row * lh, view_h, view_h):.0f}px"


def mark_html(mid: str, row: int, n_rows: int, label: str, scale: float = 1.0, label_left_px: float = 0) -> str:
    """Yellow band over whole terminal rows, placed inside the zoom layer so it follows the text.
    The label sits on the band itself (vertically centred, from `label_left_px`), never on the row above;
    it is shrunk by the zoom scale so it lands on screen at the usual 30 px."""
    return (f'<div id="{mid}" class="tc-mark" style="top:{row * LINE_H}em;height:{n_rows * LINE_H}em">'
            f'<span style="font-size:{30 / scale:.1f}px;left:{label_left_px:.0f}px">{esc(label)}</span></div>')


def capture_js(bid: str, cap: Capture, t0: float, dur: float) -> str:
    """Show each state at its time, the cast span mapped linearly onto [t0, t0 + dur]."""
    scale = dur / cap.span if cap.span else 1.0
    js = [f'tl.set("#{bid}-f0", {{ visibility: "visible" }}, {t0:.3f});']
    for n in range(1, len(cap.states)):
        t = t0 + cap.states[n][0] * scale
        js.append(f'tl.set("#{bid}-f{n - 1}", {{ visibility: "hidden" }}, {t:.3f});'
                  f'tl.set("#{bid}-f{n}", {{ visibility: "visible" }}, {t:.3f});')
    return "\n".join(js)


TERMCAST_CSS = f"""
    .tc-screen {{ position: relative; overflow: hidden; background: {TERM_BG}; font-family: Menlo, 'SF Mono', monospace;
      line-height: {LINE_H}; color: {TERM_FG}; padding: 0 28px; }}
    .tc-zoom {{ position: absolute; inset: 0 28px; transform-origin: 0 0; }}
    .tc-frame {{ position: absolute; inset: 0; visibility: hidden; white-space: pre; }}
    .tc-row {{ height: {LINE_H}em; }}
    .tc-g {{ display: inline-block; width: 1ch; text-align: center; font-style: normal; }}
    .tc-g.w {{ width: 2ch; }}
    .tc-cur {{ background: #FFC83D; color: #111427; }}
    .tc-mark {{ position: absolute; left: -28px; right: -28px; opacity: 0; background: rgba(255,200,61,.22);
      border-left: 10px solid #FFC83D; }}
    .tc-mark > span {{ position: absolute; top: 50%; transform: translateY(-50%); white-space: nowrap; background: #FFC83D;
      color: #111427; font-family: 'BeVietnamPro', sans-serif; font-weight: 900; padding: .2em .55em; border-radius: .35em; }}
"""
