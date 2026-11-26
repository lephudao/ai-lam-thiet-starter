"""Generic 2D robot host for the starter kit (stand-in for the channel's own mascot).

Same contract as the channel rig: one SVG (viewBox 0 0 800 900) whose layers are tagged
data-part="face-<expr>" / "mouth-v0|v1|v2" / "arm-<pose>", so motion_composer can switch
expressions, poses and lip-sync visemes with plain GSAP `set` calls.
Swap this file for your own character later — keep the data-part names.
"""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

INK, BODY, SCREEN, GLOW, ACCENT = "#111427", "#2D5BFF", "#0B0E1F", "#7CF5FF", "#FFC83D"


def _eye(cx: int, kind: str) -> str:
    if kind == "open":
        return f'<circle cx="{cx}" cy="350" r="30" fill="{GLOW}"/>'
    if kind == "wide":
        return f'<circle cx="{cx}" cy="350" r="40" fill="{GLOW}"/><circle cx="{cx}" cy="350" r="14" fill="{SCREEN}"/>'
    if kind == "happy":
        return f'<path d="M {cx - 32} 362 Q {cx} 318 {cx + 32} 362" fill="none" stroke="{GLOW}" stroke-width="14" stroke-linecap="round"/>'
    if kind == "flat":
        return f'<path d="M {cx - 32} 352 L {cx + 32} 352" stroke="{GLOW}" stroke-width="14" stroke-linecap="round"/>'
    if kind == "up":
        return f'<circle cx="{cx + 8}" cy="336" r="26" fill="{GLOW}"/>'
    return f'<path d="M {cx - 30} 352 L {cx + 30} 352" stroke="{GLOW}" stroke-width="10" stroke-linecap="round"/>'  # closed


FACES = {  # expression -> (left eye, right eye)
    "neutral": ("open", "open"), "happy": ("happy", "happy"), "shocked": ("wide", "wide"),
    "thinking": ("up", "up"), "wink": ("happy", "open"), "skeptical": ("flat", "open"),
}
MOUTHS = {
    "v0": f'<path d="M 360 450 L 440 450" stroke="{GLOW}" stroke-width="12" stroke-linecap="round"/>',
    "v1": f'<ellipse cx="400" cy="452" rx="26" ry="14" fill="{GLOW}"/>',
    "v2": f'<ellipse cx="400" cy="456" rx="34" ry="26" fill="{GLOW}"/>',
}
ARMS = {
    "idle": f'<rect x="150" y="640" width="70" height="230" rx="35" fill="{BODY}" stroke="{INK}" stroke-width="10"/>'
            f'<rect x="580" y="640" width="70" height="230" rx="35" fill="{BODY}" stroke="{INK}" stroke-width="10"/>',
    "point": f'<rect x="150" y="640" width="70" height="230" rx="35" fill="{BODY}" stroke="{INK}" stroke-width="10"/>'
             f'<path d="M 615 680 Q 690 640 720 560" fill="none" stroke="{INK}" stroke-width="84" stroke-linecap="round"/>'
             f'<path d="M 615 680 Q 690 640 720 560" fill="none" stroke="{BODY}" stroke-width="64" stroke-linecap="round"/>'
             f'<circle cx="724" cy="548" r="34" fill="{ACCENT}" stroke="{INK}" stroke-width="10"/>',
    "chin": f'<rect x="580" y="640" width="70" height="230" rx="35" fill="{BODY}" stroke="{INK}" stroke-width="10"/>'
            f'<path d="M 185 700 Q 230 560 330 540" fill="none" stroke="{INK}" stroke-width="84" stroke-linecap="round"/>'
            f'<path d="M 185 700 Q 230 560 330 540" fill="none" stroke="{BODY}" stroke-width="64" stroke-linecap="round"/>'
            f'<circle cx="338" cy="536" r="34" fill="{ACCENT}" stroke="{INK}" stroke-width="10"/>',
}
ARMS["coffee"] = ARMS["idle"]


def _frame() -> str:
    return (
        f'<rect x="200" y="600" width="400" height="320" rx="80" fill="{BODY}" stroke="{INK}" stroke-width="12"/>'
        f'<rect x="330" y="680" width="140" height="60" rx="18" fill="{ACCENT}" stroke="{INK}" stroke-width="8"/>'
        f'<line x1="400" y1="170" x2="400" y2="110" stroke="{INK}" stroke-width="12"/>'
        f'<circle cx="400" cy="96" r="26" fill="{ACCENT}" stroke="{INK}" stroke-width="10"/>'
        f'<rect x="190" y="170" width="420" height="400" rx="90" fill="#E9EDFA" stroke="{INK}" stroke-width="12"/>'
        f'<rect x="232" y="246" width="336" height="270" rx="56" fill="{SCREEN}"/>'
    )


def build_lip_sync_rig_svg(initial_expr: str = "neutral", initial_pose: str = "idle", arms: str = "static") -> str:
    """Robot host SVG. `arms` mirrors the studio signature; the robot only has static arm drawings."""
    def layer(part: str, content: str, visible: bool) -> str:
        hidden = "" if visible else ' display="none"'
        return f'<g data-part="{part}"{hidden}>{content}</g>'

    faces = [layer(f"face-{e}", _eye(330, l) + _eye(470, r), e == initial_expr) for e, (l, r) in FACES.items()]
    faces.append(layer("face-blink", f'<rect x="250" y="300" width="300" height="100" fill="{SCREEN}"/>' + _eye(330, "closed") + _eye(470, "closed"), False))
    mouths = [layer(f"mouth-{v}", svg, v == "v0") for v, svg in MOUTHS.items()]
    arms = [layer(f"arm-{p}", svg, p == initial_pose) for p, svg in ARMS.items()]
    return (
        '<svg viewBox="0 0 800 900" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block">'
        + "".join(arms) + _frame() + "".join(faces) + "".join(mouths) + "</svg>"
    )


def extract_lip_sync_events(wav_path: Path, lead_s: float = 0.08, step_s: float = 0.085) -> list[tuple[float, str]]:
    """(relative_sec, viseme) cues from a 16-bit mono WAV by RMS loudness bands."""
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32767.0
    if len(pcm) == 0:
        return [(0.0, "v0")]
    win = max(1, int(round(sr * step_s)))
    rms = [float(np.sqrt(np.mean(pcm[i : i + win] ** 2))) for i in range(0, len(pcm), win)]
    peak = max(float(np.percentile(rms, 92)), 0.025)
    events, last = [(0.0, "v0")], "v0"
    for i, val in enumerate(rms):
        vis = "v2" if val / peak > 0.56 else ("v1" if val / peak > 0.16 else "v0")
        if vis != last:
            events.append((round(lead_s + i * step_s, 3), vis))
            last = vis
    if last != "v0":
        events.append((round(lead_s + len(pcm) / sr, 3), "v0"))
    return events
