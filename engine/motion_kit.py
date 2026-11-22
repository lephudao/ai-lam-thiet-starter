"""Shared building blocks for the beat-based motion engine (typing, counters, cursor, icons).

Every helper returns plain HTML strings or GSAP timeline lines that use ABSOLUTE
timeline seconds, because HyperFrames seeks one paused GSAP timeline frame by frame.
Per-frame callbacks (onUpdate) are avoided on purpose: typing and counting are built
from staggered `set`/`to` tweens so any seek position renders deterministically.
"""

from __future__ import annotations

import html
import re

NAVY = "#111427"
CARD = "#1C2040"
BORDER = "#2B3270"
COBALT = "#2D5BFF"
YELLOW = "#FFC83D"
RED = "#FF5C77"
GREEN = "#3DDC97"
WHITE = "#FFFFFF"
MUTED = "#C8D0EA"


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def rich(text: str) -> str:
    """Escape text, then turn [[good]] into a yellow highlight and {{bad}} into a red one."""
    out = esc(text)
    out = re.sub(r"\[\[(.+?)\]\]", r'<span class="hl">\1</span>', out)
    out = re.sub(r"\{\{(.+?)\}\}", r'<span class="hl-bad">\1</span>', out)
    # Spaces touching a highlight span become NBSP: the HyperFrames runtime drops them otherwise.
    return out.replace(" <span", "&nbsp;<span").replace("</span> ", "</span>&nbsp;")


def words_html(text: str, cls: str = "w") -> str:
    """Split a rich line into word spans (highlight groups stay one unit) for word-by-word reveal."""
    parts = re.findall(r"\S*(?:\[\[.+?\]\]|\{\{.+?\}\})\S*|\S+", text)
    # Word gaps come from CSS margin, not whitespace nodes: the HyperFrames runtime rewrites the
    # last inter-word space of a line (widow control), which glued the final two words together.
    # <wbr> restores the line-break opportunity that the removed spaces used to provide.
    return "<wbr>".join(f'<span class="{cls}">{rich(p)}</span>' for p in parts)


def typed_html(text: str) -> str:
    """One span per character; characters keep their layout slot so wrapping never jumps."""
    return "".join(f'<span class="ch">{esc(c)}</span>' for c in text)


def type_js(selector: str, n_chars: int, t: float, max_dur: float, cps: float = 34.0) -> tuple[str, float]:
    """Reveal `selector .ch` one by one. Returns (js, finish_time)."""
    if n_chars <= 0:
        return "", t
    dur = min(max_dur, n_chars / cps)
    each = dur / n_chars
    js = f'tl.to("{selector} .ch", {{ opacity: 1, duration: 0.001, stagger: {each:.4f} }}, {t:.3f});'
    return js, t + dur


def counter_html(cid: str, steps: list[str], cls: str = "count") -> str:
    """Stack every displayed value as its own span; only one is visible at a time."""
    spans = "".join(
        f'<span id="{cid}-{i}" class="cstep" style="{"" if i == 0 else "display:none"}">{esc(v)}</span>'
        for i, v in enumerate(steps)
    )
    return f'<span id="{cid}" class="{cls}">{spans}</span>'


def counter_js(cid: str, n_steps: int, t: float, dur: float) -> str:
    """Flip through counter spans evenly across `dur` seconds starting at `t`."""
    if n_steps <= 1:
        return ""
    each = dur / (n_steps - 1)
    lines = []
    for i in range(1, n_steps):
        at = t + each * i
        lines.append(f'tl.set("#{cid}-{i - 1}", {{ display: "none" }}, {at:.3f});')
        lines.append(f'tl.set("#{cid}-{i}", {{ display: "inline" }}, {at:.3f});')
    return "".join(lines)


def cursor_html(cid: str, x: float, y: float) -> str:
    """Big presentation cursor placed in its parent's pixel coordinates."""
    return (
        f'<svg id="{cid}" class="cursor" style="left:{x:.0f}px;top:{y:.0f}px" viewBox="0 0 48 48" width="58" height="58">'
        '<path d="M8 6 L38 22 L24 27 L19 41 Z" fill="#FFFFFF" stroke="#111427" stroke-width="3.5" stroke-linejoin="round"/>'
        "</svg>"
    )


def cursor_move_js(cid: str, dx: float, dy: float, t: float, dur: float = 0.6, click: bool = False) -> str:
    """Glide the cursor by (dx, dy) px from its CSS start position (transform only, no layout snapping)."""
    js = f'tl.to("#{cid}", {{ x: {dx:.0f}, y: {dy:.0f}, duration: {dur:.2f}, ease: "power2.inOut" }}, {t:.3f});'
    if click:
        js += f'tl.to("#{cid}", {{ scale: 0.78, duration: 0.08, yoyo: true, repeat: 1 }}, {t + dur:.3f});'
    return js


def press_js(selector: str, t: float, glow: str = YELLOW) -> str:
    """Button press: squash + glow ring."""
    return (
        f'tl.to("{selector}", {{ scale: 0.93, duration: 0.08, yoyo: true, repeat: 1 }}, {t:.3f});'
        f'tl.to("{selector}", {{ boxShadow: "0 0 0 6px {glow}", duration: 0.18 }}, {t + 0.08:.3f});'
    )


def pop_in_js(selector: str, t: float, stagger: float = 0.12, y: int = 26) -> str:
    return (
        f'tl.fromTo("{selector}", {{ opacity: 0, y: {y}, scale: 0.94 }}, '
        f'{{ opacity: 1, y: 0, scale: 1, duration: 0.34, stagger: {stagger:.3f}, ease: "back.out(1.6)" }}, {t:.3f});'
    )


def stamp_js(selector: str, t: float) -> str:
    return (
        f'tl.fromTo("{selector}", {{ opacity: 0, scale: 2.2, rotation: -14 }}, '
        f'{{ opacity: 1, scale: 1, rotation: -8, duration: 0.26, ease: "power3.in" }}, {t:.3f});'
    )


def window_bar(title: str, dark: bool = True) -> str:
    return (
        f'<div class="win-bar {"" if dark else "light"}"><span class="dot r"></span><span class="dot y"></span>'
        f'<span class="dot g"></span><span class="win-title">{esc(title)}</span></div>'
    )


# Minimal flat icons (24x24 viewBox, stroke = currentColor) used by flow/checklist/kpi scenes.
_ICON_PATHS = {
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "code": '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
    "browser": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18"/>',
    "film": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 5v14M17 5v14M3 12h18"/>',
    "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
    "eye": '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "coin": '<circle cx="12" cy="12" r="9"/><path d="M12 7v10M9 9.5h4.5a1.5 1.5 0 0 1 0 3h-3a1.5 1.5 0 0 0 0 3H15"/>',
    "folder": '<path d="M3 6h6l2 2h10v11H3z"/>',
    "file": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/>',
    "wave": '<path d="M3 12h2M7 8v8M11 5v14M15 9v6M19 11v2"/>',
    "check": '<path d="M5 12l5 5 9-10"/>',
    "x": '<path d="M6 6l12 12M18 6L6 18"/>',
    "bolt": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    "music": '<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/>',
    "mute": '<path d="M4 9h4l5-4v14l-5-4H4zM17 9l4 6M21 9l-4 6"/>',
    "cursor": '<path d="M5 3l14 8-6 2-3 7z"/>',
    "spark": '<path d="M12 3v5M12 16v5M3 12h5M16 12h5M6 6l3 3M15 15l3 3M18 6l-3 3M9 15l-3 3"/>',
    "robot": '<rect x="5" y="8" width="14" height="11" rx="2"/><path d="M12 4v4M9 13h.01M15 13h.01M9 16h6"/>',
    "phone": '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>',
}


def icon(name: str, size: int = 64, color: str = "currentColor") -> str:
    path = _ICON_PATHS.get(name, _ICON_PATHS["spark"])
    return (
        f'<svg class="ico" viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" '
        f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{path}</svg>'
    )
