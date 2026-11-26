"""2.5D layered SVG stages with editorial lighting pools, wall geometry & parallax for explainer_composer.

Supports both `dark_flat` (legacy v1 baseline) and `editorial_warm` (tuned to Phase-1 Hit metrics:
luma ~131.6, dark_ratio ~0.002, saturation ~0.25, moving_shots ~55%).
"""

from __future__ import annotations

from html import escape as esc

STAGE_POOLS_DARK = {
    "room_night":      ("#1A2238", "#344675", [52, 58]),
    "office_board":    ("#182436", "#2E4F6E", [48, 52]),
    "cafe_table":      ("#241E30", "#5C3D4E", [50, 56]),
    "street_parallax": ("#261F33", "#7A4B3A", [55, 45]),
    "closeup":         ("#1B243B", "#394E7A", [50, 50]),
    "chart":           ("#151B2E", "#28355E", [50, 50]),
}

STAGE_POOLS_WARM = {
    "room_night":      ("#6E7E9C", "#A6B5CE", [52, 46]),
    "office_board":    ("#9B9383", "#D2CABB", [48, 46]),
    "cafe_table":      ("#8E7668", "#C6AE9D", [50, 46]),
    "street_parallax": ("#897C92", "#DAB890", [58, 42]),
    "closeup":         ("#6B7D9C", "#A4B5D0", [50, 48]),
    "closeup_warm":    ("#96836E", "#CCB9A2", [50, 48]),
    "chart":           ("#8A95AB", "#C0C9DA", [50, 48]),
}
STAGE_POOLS = STAGE_POOLS_DARK


def get_pool(stage_kind: str, look: dict) -> tuple[str, str, list[int]]:
    pal = STAGE_POOLS_WARM if look.get("palette") == "editorial_warm" else STAGE_POOLS_DARK
    return pal.get(stage_kind, pal["room_night"])


def _wall_grid(W: int, H: int, fy: int, line_col: str, wainscot_col: str) -> str:
    """Extended architectural wall & plank geometry so camera push/pan moves textured detail cleanly."""
    vlines = "".join(
        f'<line x1="{x}" y1="-180" x2="{x}" y2="{fy}" stroke="{line_col}" stroke-width="2" opacity="0.42"/>'
        for x in range(-240, W + 280, 120)
    )
    hlines = "".join(
        f'<line x1="-260" y1="{y}" x2="{W + 260}" y2="{y}" stroke="{line_col}" stroke-width="2" opacity="0.30"/>'
        for y in range(60, fy, 130)
    )
    wain = int(fy - 110)
    panels = "".join(
        f'<rect x="{x}" y="{wain + 18}" width="170" height="74" rx="6" fill="none" stroke="{line_col}" stroke-width="3" opacity="0.48"/>'
        for x in range(-200, W + 240, 210)
    )
    return (f'{vlines}{hlines}'
            f'<rect x="-260" y="{wain}" width="{W + 520}" height="{fy - wain}" fill="{wainscot_col}" opacity="0.55"/>'
            f'<line x1="-260" y1="{wain}" x2="{W + 260}" y2="{wain}" stroke="{line_col}" stroke-width="4" opacity="0.65"/>'
            f'{panels}')


def _floor(W: int, H: int, fy: int, top_col: str, bot_col: str, plank_col: str = "") -> str:
    planks = ""
    if plank_col:
        planks = "".join(
            f'<line x1="{x}" y1="{fy}" x2="{x + (x - W // 2) // 3}" y2="{H + 180}" stroke="{plank_col}" stroke-width="3" opacity="0.48"/>'
            for x in range(-220, W + 260, 135)
        )
    return (f'<rect x="-260" y="{fy}" width="{W + 520}" height="{H - fy + 200}" fill="{bot_col}"/>'
            f'{planks}'
            f'<line x1="-260" y1="{fy}" x2="{W + 260}" y2="{fy}" stroke="{top_col}" stroke-width="6"/>')


def _tag_pill(x: int, y: int, w: int, text: str, bg: str, border: str, fg: str) -> str:
    if not text:
        return ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="56" rx="14" fill="{bg}" stroke="{border}" stroke-width="3"/>'
            f'<text x="{x + w // 2}" y="{y + 38}" text-anchor="middle" fill="{fg}" font-size="29" font-weight="800">{esc(text)}</text>')


def build_stage_hud(spec: dict, W: int, H: int, warm: bool = False) -> str:
    """Screen-pinned stage HUD pill (outside camera zoom group so labels never clip at frame edges)."""
    kind = spec.get("kind", "room_night")
    px, py = (84, 224) if H > W else (64, 54)
    if kind == "cafe_table":
        sign = spec.get("sign", "CÀ PHÊ ĐẶC SẢN · 75.000đ" if not warm else "CÀ PHÊ ĐẶC SẢN")
        return _tag_pill(px, py, 460, sign, "#4A3835" if warm else "#2D2238", "#7C615A", "#FDE68A")
    if kind in ("room_night", "closeup", "closeup_warm"):
        tag = spec.get("tag", "28 CUỐI THÁNG · 23:40" if (kind == "room_night" and not warm) else "")
        return _tag_pill(px, py, 420, tag, "#2A3654" if warm else "#1E2642", "#4E618D", "#F8FAFC")
    return ""


def build_stage_svg(sid: str, spec: dict, W: int, H: int, t0: float, dur: float, warm: bool = False) -> tuple[str, str]:
    kind = spec.get("kind", "room_night")
    fy = int(H * (0.76 if H > W else 0.80))
    if kind == "office_board":
        return _office_board(sid, spec, W, H, fy, warm), ""
    if kind == "cafe_table":
        return _cafe_table(sid, spec, W, H, fy, warm), ""
    if kind == "street_parallax":
        return _street_parallax(sid, spec, W, H, fy, t0, dur, warm)
    if kind in ("closeup", "closeup_warm"):
        return _closeup(sid, spec, W, H, fy, warm, kind == "closeup_warm"), ""
    return _room_night(sid, spec, W, H, fy, warm), ""


def _room_night(sid: str, spec: dict, W: int, H: int, fy: int, warm: bool) -> str:
    wx, wy, ww, wh = int(W * 0.62), int(H * 0.16), int(W * 0.25), int(H * 0.34)
    dx, dw = int(W * 0.14), int(W * 0.32)
    tag = spec.get("tag", "28 CUỐI THÁNG · 23:40" if not warm else "")
    wall = _wall_grid(W, H, fy, "#556684", "#647595") if warm else ""
    fl = _floor(W, H, fy, "#3F4E6C", "#546380", "#455370") if warm else _floor(W, H, fy, "#2C385C", "#121729")
    win_bg, sky1, sky2, stroke_c = ("#46587A", "#586B8F", "#4D5F82", "#344360") if warm else ("#16213E", "#233156", "#1E2A4A", "#33426B")
    desk_top, desk_leg = ("#7A5E4B", "#4B3D37") if warm else ("#4A3B32", "#2C2523")
    shelf = (
        f'<rect x="{int(W * 0.05)}" y="{int(H * 0.22)}" width="150" height="16" rx="4" fill="#5B6B89"/>'
        f'<rect x="{int(W * 0.06)}" y="{int(H * 0.22) - 48}" width="26" height="48" rx="3" fill="#D97757"/>'
        f'<rect x="{int(W * 0.06) + 32}" y="{int(H * 0.22) - 56}" width="28" height="56" rx="3" fill="#4C7DFF"/>'
        f'<rect x="{int(W * 0.06) + 66}" y="{int(H * 0.22) - 42}" width="24" height="42" rx="3" fill="#EAB308"/>'
    ) if warm else ""
    return "".join([
        wall, fl, shelf,
        f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="10" fill="{win_bg}" stroke="{stroke_c}" stroke-width="6"/>',
        f'<circle cx="{wx + ww - 58}" cy="{wy + 54}" r="24" fill="#FDE68A" opacity="0.9"/>',
        f'<rect x="{wx + 24}" y="{wy + wh - 120}" width="64" height="120" fill="{sky1}"/>',
        f'<rect x="{wx + 102}" y="{wy + wh - 165}" width="78" height="165" fill="{sky2}"/>',
        f'<rect x="{wx + 194}" y="{wy + wh - 95}" width="58" height="95" fill="{sky1}"/>',
        f'<line x1="{wx + ww // 2}" y1="{wy}" x2="{wx + ww // 2}" y2="{wy + wh}" stroke="{stroke_c}" stroke-width="5"/>',
        f'<polygon points="{dx + 90},{fy - 230} {dx - 20},{fy} {dx + 260},{fy}" fill="#FFC83D" opacity="0.16"/>',
        f'<rect x="{dx}" y="{fy - 128}" width="{dw}" height="18" rx="6" fill="{desk_top}" stroke="#263047" stroke-width="4"/>',
        f'<rect x="{dx + 28}" y="{fy - 110}" width="16" height="110" fill="{desk_leg}"/>',
        f'<rect x="{dx + dw - 44}" y="{fy - 110}" width="16" height="110" fill="{desk_leg}"/>',
        f'<rect x="{dx + dw // 2 - 58}" y="{fy - 196}" width="116" height="68" rx="8" fill="#2D3A54" stroke="#64748B" stroke-width="4"/>',
        f'<rect x="{dx + dw // 2 - 48}" y="{fy - 186}" width="96" height="48" rx="4" fill="#60A5FA" opacity="0.55"/>',
    ])


def _office_board(sid: str, spec: dict, W: int, H: int, fy: int, warm: bool) -> str:
    bx, by, bw, bh = int(W * 0.11), int(H * 0.19), int(W * 0.38), int(H * 0.34)
    if H > W:
        bx, by, bw, bh = 96, 336, 796, int(H * 0.22)
    note = esc(spec.get("board_title", "TRƯỢT MỨC SỐNG"))
    wall = _wall_grid(W, H, fy, "#827A6B", "#918979") if warm else ""
    fl = _floor(W, H, fy, "#585247", "#6E675B", "#5D574C") if warm else _floor(W, H, fy, "#2B3F5C", "#111927")
    cab_x = int(W * 0.84) if not (H > W) else int(W * 0.78)
    cab_col, top_col = ("#536178", "#65748E") if warm else ("#243049", "#334155")
    return "".join([
        wall, fl,
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="16" fill="#F6F5F0" stroke="#475569" stroke-width="8"/>',
        f'<text x="{bx + 32}" y="{by + 54}" fill="#232C43" font-size="29" font-weight="900">{note}</text>',
        f'<path d="M {bx + 40} {by + bh - 54} C {bx + bw * 0.4:.0f} {by + bh - 72}, {bx + bw * 0.65:.0f} {by + 115}, {bx + bw - 44} {by + 92}" '
        f'fill="none" stroke="#2563EB" stroke-width="8" stroke-linecap="round"/>',
        f'<path d="M {bx + 40} {by + bh - 54} L {bx + bw - 44} {by + bh - 58}" fill="none" stroke="#E11D48" stroke-width="8" stroke-dasharray="14 10" stroke-linecap="round"/>',
        f'<rect x="{cab_x}" y="{fy - 130}" width="185" height="130" rx="10" fill="{cab_col}" stroke="#252E42" stroke-width="5"/>',
        f'<rect x="{cab_x + 28}" y="{fy - 168}" width="128" height="38" rx="6" fill="{top_col}" stroke="#252E42" stroke-width="4"/>',
        f'<circle cx="{cab_x + 134}" cy="{fy - 149}" r="6" fill="#F59E0B"/>',
    ])


def _cafe_table(sid: str, spec: dict, W: int, H: int, fy: int, warm: bool) -> str:
    cx = W // 2
    wall = _wall_grid(W, H, fy, "#755F53", "#846C5F") if warm else ""
    fl = _floor(W, H, fy, "#523F38", "#68534A", "#57443C") if warm else _floor(W, H, fy, "#4A3548", "#181322")
    return "".join([
        wall, fl,
        f'<line x1="{cx - 190}" y1="-120" x2="{cx - 190}" y2="150" stroke="#574946" stroke-width="4"/>',
        f'<polygon points="{cx - 230},150 {cx - 150},150 {cx - 135},184 {cx - 245},184" fill="#E59A38"/>',
        f'<polygon points="{cx - 190},184 {cx - 340},{fy} {cx - 40},{fy}" fill="#FDE68A" opacity="0.18"/>',
        f'<line x1="{cx + 190}" y1="-120" x2="{cx + 190}" y2="150" stroke="#574946" stroke-width="4"/>',
        f'<polygon points="{cx + 150},150 {cx + 230},150 {cx + 245},184 {cx + 135},184" fill="#E59A38"/>',
        f'<rect x="{cx - 160}" y="{fy - 116}" width="320" height="20" rx="8" fill="#7C5338" stroke="#26202A" stroke-width="4"/>',
        f'<rect x="{cx - 14}" y="{fy - 96}" width="28" height="96" fill="#4A3733"/>',
    ])


def _closeup(sid: str, spec: dict, W: int, H: int, fy: int, warm: bool, amber: bool) -> str:
    cx, cy = W // 2, int(H * 0.52)
    ring_c = "#7E6C59" if amber else "#566888"
    bars = "".join(
        f'<line x1="{x}" y1="-140" x2="{x - 160}" y2="{H + 140}" stroke="{ring_c}" stroke-width="3" opacity="0.32"/>'
        for x in range(-180, W + 320, 150)
    )
    rings = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ring_c}" stroke-width="4" opacity="0.38"/>'
        for r in (210, 340, 480, 640)
    )
    return f"{bars}{rings}"


def _street_parallax(sid: str, spec: dict, W: int, H: int, fy: int, t0: float, dur: float, warm: bool) -> tuple[str, str]:
    sun_x, sun_y = int(W * 0.74), int(H * 0.26)
    far_c = "#70657D" if warm else "#2B243D"
    colors = ("#7E5E63", "#5D6C84", "#886D5B", "#5A737C") if warm else ("#4A3444", "#3B3E59", "#543D3B", "#35495E")
    tree_c, trunk_c = ("#476256", "#4A3C39") if warm else ("#1F2D3A", "#1E1B29")
    fl = _floor(W, H, fy, "#4B4659", "#5D576B", "#4D485B") if warm else _floor(W, H, fy, "#3B334B", "#171421")
    far_blds = "".join(
        f'<rect x="{i * 185 - 220}" y="{fy - h}" width="160" height="{h}" fill="{far_c}"/>'
        for i, h in enumerate((260, 340, 220, 390, 290, 350, 250, 370, 310, 280, 360, 240, 330, 270))
    )
    mid_shops = []
    for i in range(14):
        bx, bh = i * 235 - 240, 195 + (i % 3) * 42
        col = colors[i % len(colors)]
        wins = "".join(
            f'<rect x="{bx + 26 + c * 56}" y="{fy - bh + 32 + r * 58}" width="36" height="38" rx="4" fill="#FDE07B" opacity="0.86"/>'
            for r in range(2) for c in range(3)
        )
        mid_shops.append(f'<rect x="{bx}" y="{fy - bh}" width="214" height="{bh}" fill="{col}" stroke="#2A2638" stroke-width="4"/>{wins}')
    trees = "".join(
        f'<g transform="translate({i * 320 - 160} {fy})"><rect x="-8" y="-95" width="16" height="95" fill="{trunk_c}"/>'
        f'<circle cx="0" cy="-118" r="46" fill="{tree_c}"/><circle cx="-28" cy="-102" r="34" fill="{tree_c}"/>'
        f'<circle cx="28" cy="-102" r="34" fill="{tree_c}"/></g>'
        for i in range(10)
    )
    svg = "".join([
        f'<circle cx="{sun_x}" cy="{sun_y}" r="125" fill="#F59E0B" opacity="0.36"/>',
        f'<circle cx="{sun_x}" cy="{sun_y}" r="68" fill="#FEF08A" opacity="0.78"/>',
        f'<g id="{sid}-far">{far_blds}</g>',
        f'<g id="{sid}-mid">{"".join(mid_shops)}</g>',
        fl,
        f'<g id="{sid}-fg">{trees}</g>',
    ])
    js = (f'tl.fromTo("#{sid}-far", {{x:0}}, {{x:-130, duration:{dur:.2f}, ease:"none"}}, {t0:.3f});'
          f'tl.fromTo("#{sid}-mid", {{x:0}}, {{x:-310, duration:{dur:.2f}, ease:"none"}}, {t0:.3f});'
          f'tl.fromTo("#{sid}-fg", {{x:0}}, {{x:-480, duration:{dur:.2f}, ease:"none"}}, {t0:.3f});')
    return svg, js
