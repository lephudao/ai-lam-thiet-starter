"""Full-body "Thiệt" for no-dialogue animated short films (style: minimal dark "An Animated Short Film").

The channel host rig (ai_host_character/character_rig_parts.py) is a bust. Films need a whole
figure that lies in bed, hunches over a phone, walks and runs, so this module builds one:

* The head and palette come from `film_head` (studio: the real host head, so the film star is
  recognisably Thiệt; the public starter kit swaps in a generic round head).
* Body = short cobalt hoodie + rounded stick limbs. Every joint is a nested <g> whose inner
  group carries `transform="rotate(a)"` around its own origin; GSAP tweens that attribute
  (attr plugin interpolates the number), so poses compose through the hierarchy with no
  transform-origin maths and seek deterministically in HyperFrames.
* `shadow=True` gives the villain "bóng lướt": the same silhouette in black with notification-red
  eyes and a red glow.

Local units: hip = (0, 0), y down, figure ~430 units tall at scale 1 (~40% of a 1080p frame).
"""

from __future__ import annotations

from film_head import (  # character-specific: head art + palette (studio: Thiệt, starter kit: generic)
    ALERT_RED, HOODIE, HOODIE_DARK, NAVY, PANTS, SHADOW, SKIN, YELLOW, head_svg, stroke,
)

HEAD_SCALE = 0.36
TORSO, UARM, FARM, THIGH, SHIN = 104, 52, 48, 62, 60
LIMB_W, OUT_W = 17, 5

JOINTS = ["torso", "head", "uarmL", "farmL", "uarmR", "farmR", "thighL", "shinL", "thighR", "shinR"]

# joint angles in degrees (0 = limb hanging straight down / torso upright); +ve = clockwise
POSES: dict[str, dict[str, float]] = {
    "stand":   {},
    "slump":   {"torso": 12, "head": 14, "uarmL": 8, "uarmR": -6},
    "phone":   {"torso": 10, "head": 12, "uarmR": 12, "farmR": 148, "uarmL": -12, "farmL": -150},  # phone held at chest, head bowed
    "reach":   {"torso": 6, "uarmR": -112, "farmR": -10, "head": -8},
    "box":     {"torso": 30, "head": 10, "uarmR": -70, "farmR": -20, "uarmL": -64, "farmL": -26, "thighL": -12, "thighR": 8},
    "shake":   {"torso": 10, "head": 16, "uarmR": -40, "farmR": -70, "uarmL": -30, "farmL": -80},
    "read":    {"torso": 4, "head": 14, "uarmR": 14, "farmR": 138, "uarmL": -14, "farmL": -140},
    "walkA":   {"thighL": -24, "shinL": 6, "thighR": 22, "shinR": 26, "uarmL": 20, "uarmR": -20, "farmL": -10, "farmR": -14},
    "walkB":   {"thighL": 22, "shinL": 26, "thighR": -24, "shinR": 6, "uarmL": -20, "uarmR": 20, "farmL": -14, "farmR": -10},
    "runA":    {"torso": 12, "thighL": -48, "shinL": 70, "thighR": 34, "shinR": 50, "uarmL": 50, "farmL": -80, "uarmR": -46, "farmR": -90},
    "runB":    {"torso": 12, "thighL": 34, "shinL": 50, "thighR": -48, "shinR": 70, "uarmL": -46, "farmL": -90, "uarmR": 50, "farmR": -80},
    "lie":     {"head": -6, "uarmL": 10, "uarmR": -8},             # pair with root rot=-90
    "victory": {"head": -10, "uarmL": 150, "farmL": 10, "uarmR": -150, "farmR": -10},
}


def _rot(a: float) -> str:
    return f"rotate({a:.1f})"


def _at(x: float, y: float, inner: str) -> str:
    """Static offset to a joint position; the joint's own rotation lives on the inner group."""
    return f'<g transform="translate({x} {y})">{inner}</g>'


def _limb(fid: str, j: str, length: float, color: str, a: float, child: str = "", outline: str = NAVY) -> str:
    """Joint group: outer translate is set by the caller, inner rotate is animated."""
    seg = (f'<line x1="0" y1="0" x2="0" y2="{length}" stroke="{outline}" stroke-width="{LIMB_W + 2 * OUT_W}" stroke-linecap="round"/>'
           f'<line x1="0" y1="0" x2="0" y2="{length}" stroke="{color}" stroke-width="{LIMB_W}" stroke-linecap="round"/>')
    return f'<g id="{fid}-{j}" transform="{_rot(a)}">{seg}{child}</g>'


def figure_svg(fid: str, pose: str = "stand", x: float = 0, y: float = 0, scale: float = 1.0, rot: float = 0,
               expr: str = "neutral", shadow: bool = False, prop: str = "", facing: str = "front") -> str:
    """One figure as an SVG <g>. Place inside an <svg> whose viewBox is the stage in pixels.

    prop: "" | "phone" | "book" — drawn in the right hand (phone screen glows blue).
    facing: "front" | "right" | "left" — side views swap in the profile head and a narrower body
    (shoulders/hips pulled in) so a walking figure looks where it goes; "left" mirrors "right".
    """
    side = facing in ("left", "right")
    sh_x, hip_x = (8, 5) if side else (30, 14)
    p = {**{j: 0.0 for j in JOINTS}, **POSES[pose]}
    skin, hood, hood_d, pants, ol = (SHADOW,) * 4 + (SHADOW,) if shadow else (SKIN, HOODIE, HOODIE_DARK, PANTS, NAVY)
    hand = f'<circle cx="0" cy="{FARM}" r="10" fill="{skin}" stroke="{ol}" stroke-width="4"/>'
    hide_phone = "" if prop == "phone" else ' opacity="0"'
    hide_book = "" if prop == "book" else ' opacity="0"'
    phone = (f'<g id="{fid}-phone"{hide_phone} transform="translate(0 {FARM}) rotate(90)">'
             f'<rect x="-12" y="-20" width="24" height="40" rx="5" fill="#0B0D1A" stroke="{NAVY}" stroke-width="3"/>'
             f'<rect x="-9" y="-16" width="18" height="30" rx="3" fill="#7FB2FF"/></g>')
    book = (f'<g id="{fid}-book"{hide_book} transform="translate(-6 {FARM - 4})">'
            f'<path d="M -30 -18 L 0 -12 L 30 -18 L 30 14 L 0 20 L -30 14 Z" fill="{YELLOW}" stroke="{NAVY}" stroke-width="4"/>'
            f'<line x1="0" y1="-12" x2="0" y2="20" stroke="{NAVY}" stroke-width="3"/></g>')
    farm_r = _limb(fid, "farmR", FARM, skin if shadow else hood, p["farmR"], hand + phone + book, ol)
    farm_l = _limb(fid, "farmL", FARM, skin if shadow else hood, p["farmL"], hand, ol)
    arm_r = _at(sh_x, -TORSO + 14, _limb(fid, "uarmR", UARM, hood, p["uarmR"], _at(0, UARM, farm_r), ol))
    arm_l = _at(-sh_x, -TORSO + 14, _limb(fid, "uarmL", UARM, hood_d, p["uarmL"], _at(0, UARM, farm_l), ol))
    foot = f'<ellipse cx="7" cy="{SHIN}" rx="15" ry="8" fill="{ol}"/>'

    def leg(side: str, dx: float, col: str) -> str:
        shin = _limb(fid, "shin" + side, SHIN, col, p["shin" + side], foot, ol)
        return _at(dx, 0, _limb(fid, "thigh" + side, THIGH, col, p["thigh" + side], _at(0, THIGH, shin), ol))
    hw = 27 if side else 36  # half width of the hoodie: a body seen from the side is narrower
    torso_shape = (f'<path d="M {-hw} 6 C {-hw - 4} -40 {-hw - 4} {-TORSO + 10} {-hw + 14} {-TORSO} L {hw - 14} {-TORSO} C {hw + 4} {-TORSO + 10} {hw + 4} -40 {hw} 6 Z" '
                   f'fill="{hood}" stroke="{ol}" stroke-width="{OUT_W}" stroke-linejoin="round"/>')
    strings = "" if shadow or side else stroke(f"M -6 {-TORSO + 8} L -8 {-TORSO + 40}", YELLOW, 4) + stroke(f"M 6 {-TORSO + 8} L 8 {-TORSO + 40}", YELLOW, 4)
    head_art = head_svg(fid, expr, shadow, side)
    head_g = (f'<g transform="translate(0 {-TORSO + 4})"><g id="{fid}-head" transform="{_rot(p["head"])}">'
              f'<g transform="scale({HEAD_SCALE}) translate(-400 -495)">{head_art}</g></g></g>')
    torso = f'<g id="{fid}-torso" transform="{_rot(p["torso"])}">{arm_l}{torso_shape}{strings}{head_g}{arm_r}</g>'
    glow = ' style="filter:drop-shadow(0 0 14px #FF3B4E) drop-shadow(0 0 4px #FF3B4E)"' if shadow else ""
    root = f'translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({scale:.3f})'
    body = f'{leg("L", -hip_x, pants)}{leg("R", hip_x, pants)}{torso}'
    if facing == "left":
        body = f'<g transform="scale(-1 1)">{body}</g>'
    return f'<g id="{fid}" transform="{root}"{glow}>{body}</g>'


# ---------------------------------------------------------------- GSAP helpers (return JS strings)
def pose_js(fid: str, pose: str, t: float, dur: float = 0.35, ease: str = "power2.inOut") -> str:
    """Tween every joint to `pose` (joints not listed go back to 0)."""
    p = {**{j: 0.0 for j in JOINTS}, **POSES[pose]}
    return "".join(f'tl.to("#{fid}-{j}", {{ attr: {{ transform: "{_rot(a)}" }}, duration: {dur:.2f}, ease: "{ease}" }}, {t:.3f});'
                   for j, a in p.items())


def place_js(fid: str, x: float, y: float, scale: float, rot: float, t: float, dur: float = 0.0, ease: str = "none") -> str:
    tr = f"translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({scale:.3f})"
    if dur <= 0:
        return f'tl.set("#{fid}", {{ attr: {{ transform: "{tr}" }} }}, {t:.3f});'
    return f'tl.to("#{fid}", {{ attr: {{ transform: "{tr}" }}, duration: {dur:.2f}, ease: "{ease}" }}, {t:.3f});'


def cycle_js(fid: str, a: str, b: str, t0: float, t1: float, step: float) -> str:
    """Alternate two poses (walk/run) from t0 to t1."""
    js, t, flip = "", t0, False
    while t < t1 - 1e-3:
        js += pose_js(fid, b if flip else a, t, min(step, t1 - t), "sine.inOut")
        t, flip = t + step, not flip
    return js


def expr_js(fid: str, expr: str, t: float) -> str:
    return (f'tl.set("#{fid} [data-face]", {{ display: "none" }}, {t:.3f});'
            f'tl.set("#{fid}-face-{expr}", {{ display: "inline" }}, {t:.3f});')


def prop_js(fid: str, prop: str, visible: bool, t: float) -> str:
    return f'tl.to("#{fid}-{prop}", {{ opacity: {1 if visible else 0}, duration: 0.15 }}, {t:.3f});'
