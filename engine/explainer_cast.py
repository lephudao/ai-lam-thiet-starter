"""Multi-character cast & 3 swappable Style Packs for explainer_composer.

Style packs (switched by one field `"style_pack"` in explainer.json):
- "vault_capsule"   : Ifverse / Vault-inspired 2.5D dark sphere head + glowing capsule torso.
- "flat_office"     : Capital Case-inspired warm shaded round head, hair/glasses, collared office attire.
- "thiet_signature" : Channel host Thiệt (reusing film_rig) + matching thick-outline supporting cast.
"""

from __future__ import annotations

from film_rig import JOINTS, POSES as BASE_POSES, figure_svg as thiet_figure_svg

OUTLINE = "#14182B"
GOLD = "#FFC83D"
SKIN_TONES = {"main": "#F4CAA8", "peer": "#ECC09B", "expert": "#F6D5B8"}
OUTFITS = {
    "vault_capsule": {"main": "#2CC990", "peer": "#4C8DFF", "expert": "#F5B841"},
    "flat_office":   {"main": "#3B76F6", "peer": "#D97757", "expert": "#2FA37C"},
    "thiet_signature": {"main": "#2D5BFF", "peer": "#FFC83D", "expert": "#38B2AC"},
}

POSES: dict[str, dict[str, float]] = {
    **BASE_POSES,
    "talk":   {"torso": 2, "uarmR": -58, "farmR": -48, "uarmL": 14, "farmL": -18},
    "point":  {"torso": 3, "uarmR": -98, "farmR": -12, "uarmL": 12, "head": -4},
    "shrug":  {"uarmL": 64, "farmL": 62, "uarmR": -64, "farmR": -62, "head": 6},
    "coffee": {"uarmR": -44, "farmR": -92, "uarmL": 10},
    "stress": {"torso": 8, "head": 10, "uarmL": 135, "farmL": 45, "uarmR": -135, "farmR": -45},
    "sit":    {"thighL": -78, "shinL": 78, "thighR": -72, "shinR": 74, "uarmR": -32, "farmR": -56},
}
BASE_POSES.update(POSES)

EXPRS = ("neutral", "happy", "shocked", "skeptical", "thinking")


def shared_defs_svg() -> str:
    """Single shared <defs> per stage so radial gradients never multiply across scenes."""
    return """<defs>
      <radialGradient id="ex-cap-head" cx="35%" cy="30%" r="70%">
        <stop offset="0%" stop-color="#333B5C"/><stop offset="65%" stop-color="#121626"/><stop offset="100%" stop-color="#090B14"/>
      </radialGradient>
      <radialGradient id="ex-skin-head" cx="38%" cy="32%" r="70%">
        <stop offset="0%" stop-color="#FFE3CA"/><stop offset="100%" stop-color="#E6B28A"/>
      </radialGradient>
    </defs>"""


def _rot(a: float) -> str:
    return f"rotate({a:.1f})"


def _prop_svg(fid: str, prop: str) -> str:
    p_hide = lambda name: "" if prop == name else ' opacity="0"'  # noqa: E731
    return (
        f'<g id="{fid}-phone"{p_hide("phone")} transform="translate(0 46) rotate(85)">'
        f'<rect x="-11" y="-19" width="22" height="38" rx="5" fill="#0D1120" stroke="{OUTLINE}" stroke-width="3"/>'
        f'<rect x="-8" y="-14" width="16" height="28" rx="3" fill="#68A8FF"/></g>'
        f'<g id="{fid}-coffee"{p_hide("coffee")} transform="translate(4 44)">'
        f'<path d="M -13 -14 L 13 -14 L 10 16 L -10 16 Z" fill="#F4F6FF" stroke="{OUTLINE}" stroke-width="3"/>'
        f'<rect x="-12" y="-5" width="24" height="10" fill="#C97A40"/></g>'
        f'<g id="{fid}-card"{p_hide("card")} transform="translate(6 44) rotate(-12)">'
        f'<rect x="-22" y="-14" width="44" height="28" rx="5" fill="#FFC83D" stroke="{OUTLINE}" stroke-width="3"/>'
        f'<line x1="-14" y1="0" x2="14" y2="0" stroke="{OUTLINE}" stroke-width="4"/></g>'
    )


def _capsule_or_office_head(fid: str, style_pack: str, role: str, expr: str, side: bool) -> str:
    capsule = style_pack == "vault_capsule"
    r = 46
    fill = "url(#ex-cap-head)" if capsule else "url(#ex-skin-head)"
    rim = "#6E7DB8" if capsule else OUTLINE
    fg = "#F8FAFF" if capsule else OUTLINE
    ex_x = 14 if side else 0
    hair = ""
    if not capsule:
        if role == "main":
            hair = f'<path d="M -44 -8 C -46 -52 46 -54 44 -8 C 26 -24 -20 -24 -44 -8 Z" fill="#1E243B" stroke="{OUTLINE}" stroke-width="4"/>'
        elif role == "peer":
            hair = f'<path d="M -46 -4 C -48 -56 48 -56 46 -2 L 38 -20 L -36 -18 Z" fill="#5B3A29" stroke="{OUTLINE}" stroke-width="4"/>'
        else:
            hair = f'<path d="M -44 -10 C -40 -50 40 -50 44 -10 C 20 -26 -20 -26 -44 -10 Z" fill="#CBD5E1" stroke="{OUTLINE}" stroke-width="4"/>'
    glasses = ""
    if role == "expert":
        glasses = (f'<circle cx="{-15 + ex_x * 0.5:.1f}" cy="-4" r="13" fill="none" stroke="{ GOLD if capsule else OUTLINE }" stroke-width="4"/>'
                   f'<circle cx="{15 + ex_x * 0.5:.1f}" cy="-4" r="13" fill="none" stroke="{ GOLD if capsule else OUTLINE }" stroke-width="4"/>'
                   f'<line x1="{-2 + ex_x * 0.5:.1f}" y1="-4" x2="{2 + ex_x * 0.5:.1f}" y2="-4" stroke="{ GOLD if capsule else OUTLINE }" stroke-width="4"/>')
    layers = []
    for e in EXPRS:
        hide = "" if e == expr else ' display="none"'
        lx, rx = (-15 + ex_x * 0.6, 15 + ex_x * 0.6) if not side else (14, 28)
        if e == "happy":
            eyes = (f'<path d="M {lx - 7} -4 Q {lx} -13 {lx + 7} -4" fill="none" stroke="{fg}" stroke-width="5" stroke-linecap="round"/>'
                    f'<path d="M {rx - 7} -4 Q {rx} -13 {rx + 7} -4" fill="none" stroke="{fg}" stroke-width="5" stroke-linecap="round"/>')
            mouth = f'<path d="M {-12 + ex_x * 0.5} 15 Q {ex_x * 0.5} 28 {12 + ex_x * 0.5} 15" fill="none" stroke="{fg}" stroke-width="5" stroke-linecap="round"/>'
            brows = ""
        elif e == "shocked":
            eyes = f'<circle cx="{lx}" cy="-5" r="7" fill="{fg}"/><circle cx="{rx}" cy="-5" r="7" fill="{fg}"/>'
            mouth = f'<ellipse cx="{ex_x * 0.5}" cy="19" rx="9" ry="11" fill="none" stroke="{fg}" stroke-width="5"/>'
            brows = f'<path d="M {lx - 9} -20 L {lx + 7} -24 M {rx - 7} -24 L {rx + 9} -20" stroke="{fg}" stroke-width="4" stroke-linecap="round"/>'
        elif e == "skeptical":
            eyes = f'<circle cx="{lx}" cy="-4" r="5.5" fill="{fg}"/><circle cx="{rx}" cy="-4" r="5.5" fill="{fg}"/>'
            mouth = f'<path d="M {-11 + ex_x * 0.5} 20 L {11 + ex_x * 0.5} 16" stroke="{fg}" stroke-width="5" stroke-linecap="round"/>'
            brows = f'<path d="M {lx - 9} -16 L {lx + 8} -12 M {rx - 8} -19 L {rx + 9} -15" stroke="{fg}" stroke-width="4.5" stroke-linecap="round"/>'
        else:
            eyes = f'<circle cx="{lx}" cy="-4" r="5.5" fill="{fg}"/><circle cx="{rx}" cy="-4" r="5.5" fill="{fg}"/>'
            mouth = f'<path d="M {-9 + ex_x * 0.5} 18 Q {ex_x * 0.5} 22 {9 + ex_x * 0.5} 18" fill="none" stroke="{fg}" stroke-width="4.5" stroke-linecap="round"/>'
            brows = f'<path d="M {lx - 8} -17 L {lx + 8} -17 M {rx - 8} -17 L {rx + 8} -17" stroke="{fg}" stroke-width="4" stroke-linecap="round"/>'
        layers.append(f'<g id="{fid}-face-{e}" data-face{hide}>{eyes}{brows}{mouth}</g>')
    return (f'<g transform="translate(0 -152)"><g id="{fid}-head" transform="rotate(0)">'
            f'<circle cx="0" cy="0" r="{r}" fill="{fill}" stroke="{rim}" stroke-width="5"/>'
            f'{hair}{glasses}{"".join(layers)}</g></g>')


def actor_svg(fid: str, style_pack: str = "vault_capsule", role: str = "main", pose: str = "stand",
              x: float = 0, y: float = 0, scale: float = 1.0, expr: str = "neutral",
              prop: str = "", facing: str = "front") -> str:
    """Render one actor in the chosen style_pack with identical joint IDs (#fid-torso, #fid-uarmR, etc.)."""
    if style_pack == "thiet_signature" and role == "main" and pose in BASE_POSES:
        return thiet_figure_svg(fid, pose=pose, x=x, y=y, scale=scale, expr=expr,
                                prop=prop if prop in ("phone", "book") else "", facing=facing)

    side = facing in ("left", "right")
    p = {**{j: 0.0 for j in JOINTS}, **POSES.get(pose, {})}
    shirt = OUTFITS.get(style_pack, OUTFITS["vault_capsule"]).get(role, "#2CC990")
    limb_col = "#6C7BA8" if style_pack == "vault_capsule" else "#8896BF"
    hand_col = "#E2E8F0" if style_pack == "vault_capsule" else SKIN_TONES.get(role, "#F4CAA8")

    def limb(j: str, length: float, col: str, child: str = "") -> str:
        return (f'<g id="{fid}-{j}" transform="{_rot(p[j])}">'
                f'<line x1="0" y1="0" x2="0" y2="{length}" stroke="{OUTLINE}" stroke-width="23" stroke-linecap="round"/>'
                f'<line x1="0" y1="0" x2="0" y2="{length}" stroke="{col}" stroke-width="15" stroke-linecap="round"/>{child}</g>')

    hand = f'<circle cx="0" cy="46" r="9" fill="{hand_col}" stroke="{OUTLINE}" stroke-width="3.5"/>'
    sh_x, hip_x = (10, 6) if side else (28, 13)
    hw = 24 if side else 32
    farm_l = f'<g transform="translate(0 50)">{limb("farmL", 46, shirt, hand)}</g>'
    farm_r = f'<g transform="translate(0 50)">{limb("farmR", 46, shirt, hand + _prop_svg(fid, prop))}</g>'
    arm_l = f'<g transform="translate({-sh_x} -92)">{limb("uarmL", 50, shirt, farm_l)}</g>'
    arm_r = f'<g transform="translate({sh_x} -92)">{limb("uarmR", 50, shirt, farm_r)}</g>'
    foot = f'<ellipse cx="6" cy="58" rx="14" ry="7" fill="{OUTLINE}"/>'
    shin_l = f'<g transform="translate(0 60)">{limb("shinL", 58, limb_col, foot)}</g>'
    shin_r = f'<g transform="translate(0 60)">{limb("shinR", 58, limb_col, foot)}</g>'
    leg_l = f'<g transform="translate({-hip_x} 0)">{limb("thighL", 60, limb_col, shin_l)}</g>'
    leg_r = f'<g transform="translate({hip_x} 0)">{limb("thighR", 60, limb_col, shin_r)}</g>'
    collar = "" if style_pack == "vault_capsule" else (
        f'<polygon points="-12,-102 0,-84 12,-102" fill="#F8FAFF" stroke="{OUTLINE}" stroke-width="3"/>'
        f'<line x1="0" y1="-84" x2="0" y2="-44" stroke="{OUTLINE}" stroke-width="5"/>'
    )
    torso_box = f'<rect x="{-hw}" y="-104" width="{2 * hw}" height="108" rx="{hw}" fill="{shirt}" stroke="{OUTLINE}" stroke-width="5"/>{collar}'
    head_svg = _capsule_or_office_head(fid, style_pack, role, expr, side)
    torso = f'<g id="{fid}-torso" transform="{_rot(p["torso"])}">{arm_l}{torso_box}{head_svg}{arm_r}</g>'
    inner = f"{leg_l}{leg_r}{torso}"
    if facing == "left":
        inner = f'<g transform="scale(-1 1)">{inner}</g>'
    return f'<g id="{fid}" transform="translate({x:.1f} {y:.1f}) scale({scale:.3f})">{inner}</g>'


def pose_tween_js(fid: str, pose: str, t: float, dur: float = 0.35) -> str:
    p = {**{j: 0.0 for j in JOINTS}, **POSES.get(pose, {})}
    return "".join(
        f'tl.to("#{fid}-{j}", {{attr:{{transform:"{_rot(a)}"}}, duration:{dur:.2f}, ease:"power2.inOut"}}, {t:.3f});'
        for j, a in p.items()
    )


def walk_tween_js(fid: str, x_to: float, y: float, scale: float, t0: float, dur: float) -> str:
    js, cur, flip, step = "", t0, False, 0.28
    while cur < t0 + dur - 1e-3:
        js += pose_tween_js(fid, "walkB" if flip else "walkA", cur, min(step, t0 + dur - cur))
        cur, flip = cur + step, not flip
    js += pose_tween_js(fid, "stand", t0 + dur, 0.2)
    js += f'tl.to("#{fid}", {{attr:{{transform:"translate({x_to:.1f} {y:.1f}) scale({scale:.3f})"}}, duration:{dur:.2f}, ease:"none"}}, {t0:.3f});'
    return js


def face_tween_js(fid: str, expr: str, t: float) -> str:
    return (f'tl.set("#{fid} [data-face]", {{display:"none"}}, {t:.3f});'
            f'tl.set("#{fid}-face-{expr}", {{display:"inline"}}, {t:.3f});')
