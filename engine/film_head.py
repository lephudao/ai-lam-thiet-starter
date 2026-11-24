"""Head + palette of the film figure: a generic round-head character (starter kit version).

film_rig.py builds the body and gets everything character-specific from this module, so you can
make the film star your own: change the colours below or redraw head_svg(). Keep the contract:

* head drawn on an 800x900 canvas, neck at (400, 495), face looking at the camera;
* each front expression is a layer `<g id="{fid}-face-{expr}" data-face>` (film_rig switches them);
* side=True draws the profile facing RIGHT (film_rig mirrors it when walking left).
"""

from __future__ import annotations

NAVY = "#1A1D3A"          # outline
SKIN = "#F3E6D3"
HOODIE = "#FF8A3D"        # orange hoodie (change me)
HOODIE_DARK = "#D96A22"
PANTS = "#A6B0D4"
YELLOW = "#FFC83D"        # hoodie strings, book
SHADOW = "#050509"        # the villain silhouette
ALERT_RED = "#FF3B4E"     # villain eyes, whispers
HAIR = "#2A2238"
LW = 6

EXPRESSIONS = ["neutral", "happy", "shocked", "skeptical", "thinking", "wink", "blink"]
_HEAD = '<circle cx="400" cy="320" r="178" fill="{fill}" stroke="{ol}" stroke-width="6"/>'
_HAIR = "M 226 300 C 220 150 330 118 400 120 C 480 118 590 160 574 300 C 540 236 470 214 400 220 C 330 214 262 236 226 300 Z"


def stroke(d: str, color: str = NAVY, w: int = LW) -> str:
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def _eye(cx: int, kind: str) -> str:
    cy = 330
    if kind == "closed":
        return stroke(f"M {cx - 26} {cy} Q {cx} {cy + 12} {cx + 26} {cy}", NAVY, 9)
    if kind == "happy":
        return stroke(f"M {cx - 26} {cy + 8} Q {cx} {cy - 20} {cx + 26} {cy + 8}", NAVY, 9)
    if kind == "big":
        return f'<circle cx="{cx}" cy="{cy}" r="26" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{cx}" cy="{cy}" r="11" fill="{NAVY}"/>'
    if kind == "half":
        return f'<circle cx="{cx}" cy="{cy + 4}" r="15" fill="{NAVY}"/>' + stroke(f"M {cx - 26} {cy - 6} L {cx + 26} {cy - 6}", NAVY, 8)
    dy = -8 if kind == "up" else 0
    return f'<circle cx="{cx}" cy="{cy + dy}" r="16" fill="{NAVY}"/><circle cx="{cx - 5}" cy="{cy + dy - 6}" r="5" fill="#fff"/>'


_FACES = {  # (left eye, right eye, mouth path)
    "neutral": ("dot", "dot", "M 370 420 Q 400 438 430 420"),
    "happy": ("happy", "happy", "M 356 410 Q 400 462 444 410"),
    "shocked": ("big", "big", None),
    "skeptical": ("half", "half", "M 372 428 L 430 420"),
    "thinking": ("up", "up", "M 380 426 L 424 426"),
    "wink": ("happy", "dot", "M 362 414 Q 400 450 438 414"),
    "blink": ("closed", "closed", "M 374 424 Q 400 434 426 424"),
}


def _face(expr: str) -> str:
    left, right, mouth = _FACES[expr]
    art = _eye(330, left) + _eye(470, right)
    art += f'<ellipse cx="400" cy="432" rx="22" ry="28" fill="{NAVY}"/>' if mouth is None else stroke(mouth, NAVY, 8)
    return art + f'<ellipse cx="300" cy="392" rx="22" ry="11" fill="#F2A08B" opacity=".5"/><ellipse cx="500" cy="392" rx="22" ry="11" fill="#F2A08B" opacity=".5"/>'


def head_svg(fid: str, expr: str = "neutral", shadow: bool = False, side: bool = False) -> str:
    fill = SHADOW if shadow else SKIN
    ol = SHADOW if shadow else NAVY
    if side:  # profile facing right: round head, small nose, one eye, hair cap at the back
        nose = f'<path d="M 570 330 Q 600 350 572 372" fill="{fill}" stroke="{ol}" stroke-width="6"/>'
        eye = f'<circle cx="512" cy="326" r="{24 if shadow else 15}" fill="{ALERT_RED if shadow else NAVY}"/>'
        hair = "" if shadow else f'<path d="M 230 330 C 214 170 330 120 410 122 C 500 120 560 170 560 236 C 500 214 440 230 400 250 C 330 270 280 290 250 360 Z" fill="{HAIR}"/>'
        return _HEAD.format(fill=fill, ol=ol) + nose + hair + eye
    if shadow:
        return (_HEAD.format(fill=fill, ol=ol) + f'<g id="{fid}-eyes"><circle cx="330" cy="330" r="28" fill="{ALERT_RED}"/>'
                f'<circle cx="470" cy="330" r="28" fill="{ALERT_RED}"/></g>')
    faces = ""
    for e in EXPRESSIONS:
        hide = "" if e == expr else ' display="none"'
        faces += f'<g id="{fid}-face-{e}" data-face{hide}>{_face(e)}</g>'
    return _HEAD.format(fill=fill, ol=ol) + f'<path d="{_HAIR}" fill="{HAIR}"/>' + faces
