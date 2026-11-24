"""Set pieces for the minimal dark short film (bed, phone, clock, box, book shelf, window, hill + sunrise).

Same drawing rules as film_rig: flat fills, one navy outline, very few objects per scene (the
reference films keep 1–3 props on a near-black stage). Every prop is an SVG <g> positioned in
stage pixels; ids are `<pid>-<part>` so film scenes can animate parts (screen glow, sun rise…).
"""

from __future__ import annotations

from film_rig import ALERT_RED, NAVY, YELLOW

BG = "#0B0B10"
FLOOR = "#2A2C3A"
FURN = "#3A3F66"
FURN_LIGHT = "#5A6190"
SCREEN_BLUE = "#7FB2FF"
WARM = "#FFB25C"


def _g(pid: str, x: float, y: float, scale: float, body: str, extra: str = "") -> str:
    return f'<g id="{pid}" transform="translate({x:.1f} {y:.1f}) scale({scale:.3f})"{extra}>{body}</g>'


def floor(pid: str, y: float, width: float) -> str:
    """Thin horizon line the figures stand on (the only 'set' in many reference shots)."""
    return f'<line id="{pid}" x1="0" y1="{y:.1f}" x2="{width:.1f}" y2="{y:.1f}" stroke="{FLOOR}" stroke-width="4"/>'


def bed(pid: str, x: float, y: float, scale: float = 1.0) -> str:
    """Bed seen from the side; (x, y) = floor point under the headboard. Mattress top at y-120."""
    body = (f'<rect x="0" y="-210" width="26" height="210" rx="8" fill="{FURN}" stroke="{NAVY}" stroke-width="5"/>'
            f'<rect x="10" y="-125" width="470" height="70" rx="16" fill="{FURN_LIGHT}" stroke="{NAVY}" stroke-width="5"/>'
            f'<rect x="10" y="-60" width="470" height="24" rx="6" fill="{FURN}" stroke="{NAVY}" stroke-width="5"/>'
            f'<rect x="460" y="-150" width="22" height="150" rx="8" fill="{FURN}" stroke="{NAVY}" stroke-width="5"/>'
            f'<rect x="38" y="-150" width="110" height="34" rx="14" fill="#C9CEE6" stroke="{NAVY}" stroke-width="5"/>')
    blanket = (f'<path id="{pid}-blanket" d="M 150 -128 C 220 -150 380 -150 470 -128 L 470 -70 L 150 -70 Z" '
               f'fill="#2D3A80" stroke="{NAVY}" stroke-width="5"/>')
    return _g(pid, x, y, scale, body + blanket)


def phone_glow(pid: str, x: float, y: float, r: float = 260) -> str:
    """Cold blue light pool from a phone screen (animate opacity / scale for flicker)."""
    return (f'<g id="{pid}"><defs><radialGradient id="{pid}-grad"><stop offset="0" stop-color="{SCREEN_BLUE}" stop-opacity="0.55"/>'
            f'<stop offset="1" stop-color="{SCREEN_BLUE}" stop-opacity="0"/></radialGradient></defs>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#{pid}-grad)"/></g>')


def clock(pid: str, x: float, y: float, text: str = "1:47", scale: float = 1.0) -> str:
    """Bedside digital clock; the time is a <text> so scenes can swap it (1:47 → 2:58)."""
    body = (f'<rect x="-90" y="-52" width="180" height="104" rx="16" fill="#141522" stroke="{FURN_LIGHT}" stroke-width="5"/>'
            f'<text id="{pid}-time" x="0" y="20" text-anchor="middle" font-family="BVP, monospace" font-weight="900" '
            f'font-size="58" fill="{ALERT_RED}">{text}</text>')
    return _g(pid, x, y, scale, body)


def phone_box(pid: str, x: float, y: float, scale: float = 1.0) -> str:
    """Shoebox-sized wooden box with a hinged lid (`<pid>-lid` rotates open around its back edge)."""
    body = (f'<rect x="-90" y="-80" width="180" height="80" rx="8" fill="#8A5A3C" stroke="{NAVY}" stroke-width="5"/>'
            f'<line x1="-90" y1="-40" x2="90" y2="-40" stroke="{NAVY}" stroke-width="3" opacity=".5"/>'
            f'<g transform="translate(-90 -80)"><g id="{pid}-lid" transform="rotate(0)">'
            f'<rect x="0" y="-20" width="180" height="20" rx="6" fill="#A06C4A" stroke="{NAVY}" stroke-width="5"/></g></g>')
    return _g(pid, x, y, scale, body)


def window(pid: str, x: float, y: float, w: float = 260, h: float = 300, night: bool = True) -> str:
    """Window on the back wall; `<pid>-sky` colour and `<pid>-orb` (moon/sun) animate night → dawn."""
    sky = "#121A3A" if night else "#F7B267"
    orb = "#E8ECFF" if night else "#FFF2C4"
    return (f'<g id="{pid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{FURN}" stroke="{NAVY}" stroke-width="6"/>'
            f'<rect id="{pid}-sky" x="{x + 14}" y="{y + 14}" width="{w - 28}" height="{h - 28}" rx="4" fill="{sky}"/>'
            f'<circle id="{pid}-orb" cx="{x + w * 0.68}" cy="{y + h * 0.32}" r="{w * 0.11}" fill="{orb}"/>'
            f'<line x1="{x + w / 2}" y1="{y + 14}" x2="{x + w / 2}" y2="{y + h - 14}" stroke="{FURN}" stroke-width="8"/>'
            f'<line x1="{x + 14}" y1="{y + h / 2}" x2="{x + w - 14}" y2="{y + h / 2}" stroke="{FURN}" stroke-width="8"/></g>')


def hill_sunrise(pid: str, width: float, height: float, peak_x: float, peak_y: float) -> str:
    """Final act: dark hill silhouette against a dawn gradient; `<pid>-sun` rises from behind it."""
    return (f'<g id="{pid}"><defs><linearGradient id="{pid}-sky" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#0B0B10"/><stop offset="0.55" stop-color="#3B2340"/>'
            f'<stop offset="1" stop-color="{WARM}"/></linearGradient></defs>'
            f'<rect id="{pid}-skyrect" x="0" y="0" width="{width}" height="{height}" fill="url(#{pid}-sky)" opacity="0"/>'
            f'<circle id="{pid}-sun" cx="{peak_x + width * 0.18}" cy="{height * 0.95}" r="{height * 0.11}" fill="#FFE7A3"/>'
            f'<path d="M 0 {height} L 0 {peak_y + height * 0.22} C {peak_x * 0.5} {peak_y + height * 0.12} {peak_x - 160} {peak_y} {peak_x} {peak_y} '
            f'C {peak_x + 180} {peak_y} {width * 0.8} {peak_y + height * 0.2} {width} {peak_y + height * 0.28} L {width} {height} Z" fill="#06060A"/></g>')


def screen_time_card(pid: str, x: float, y: float, value: str = "7 giờ 12 phút", scale: float = 1.0) -> str:
    """Phone 'Screen time' readout; `<pid>-val` text is swapped as the days pass."""
    body = (f'<rect x="-230" y="-70" width="460" height="140" rx="22" fill="#141522" stroke="{FURN_LIGHT}" stroke-width="4"/>'
            f'<text x="-200" y="-18" font-family="BVP" font-weight="700" font-size="30" fill="#A6B0D4">Thời gian dùng điện thoại</text>'
            f'<text id="{pid}-val" x="-200" y="42" font-family="BVP" font-weight="900" font-size="52" fill="{YELLOW}">{value}</text>')
    return _g(pid, x, y, scale, body)


def notif_bubbles(pid: str, x: float, y: float, n: int = 5) -> str:
    """Red notification badges that swarm around the shadow (animate each `<pid>-b<i>`)."""
    out = []
    for i in range(n):
        dx, dy = (i % 3 - 1) * 70 + (i * 23) % 31, -(i // 3) * 70 - (i * 17) % 40
        out.append(f'<g id="{pid}-b{i}" transform="translate({x + dx:.0f} {y + dy:.0f})" opacity="0">'
                   f'<circle r="22" fill="{ALERT_RED}"/><text y="10" text-anchor="middle" font-family="BVP" '
                   f'font-weight="900" font-size="26" fill="#fff">{(i * 7) % 9 + 1}</text></g>')
    return f'<g id="{pid}">{"".join(out)}</g>'
