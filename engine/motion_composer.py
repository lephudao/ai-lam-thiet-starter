"""Beat-based HyperFrames composer for AI Làm Thiệt (engine "motion_v2").

One voice line (shot) is split into several visual beats. Each beat gets its own scene type,
section background, transition and host staging, so the picture changes every 2–5 s instead of
one card per sentence. Beat start times are anchored to phrases of the voice line: the position
of the phrase in the text is mapped proportionally onto the measured voice duration (TTS speaks
at an even rate, so this lands within a few hundred ms without word-level alignment).
"""

from __future__ import annotations

from typing import Any

from asr_words import phrase_time
from host_arm_rig import POSES as ARM_POSES, pose_js
from host_rig import build_lip_sync_rig_svg
from motion_kit import esc, rich
from motion_scenes_compare import COMPARE_CSS, COMPARE_SCENES
from motion_scenes_course import COURSE_CSS, COURSE_SCENES
from motion_scenes_footage import FOOTAGE_CSS, FOOTAGE_SCENES
from motion_scenes_graphic import GRAPHIC_SCENES
from motion_scenes_screen import SCREEN_SCENES
from motion_scenes_termcast import TERMCAST_SCENE_CSS, TERMCAST_SCENES
from motion_styles import TALL_CAPTION_TOP, TALL_SAFE_INSET, TALL_TOP_BAND, motion_css
from shorts_safe_area import safe_box

SCENES = {**SCREEN_SCENES, **GRAPHIC_SCENES, **FOOTAGE_SCENES, **COMPARE_SCENES, **TERMCAST_SCENES, **COURSE_SCENES}
ALL_MOUTHS = ("v0", "v1", "v2")
SCREEN_TYPES = set(SCREEN_SCENES)
DEFAULT_HOST_POS = {
    "kinetic": "right", "chapter": "none", "big_number": "left", "flow": "none", "checklist": "right",
    "kpi": "none", "retention": "corner", "demo3": "none", "compare": "none", "film": "full",
    "layer_map": "right", "quiz": "corner", "do_step": "corner",
}
TRANSITION_SFX = {"cut": "tick", "wipe": "whoosh", "zoom": "whoosh", "slide": "whoosh"}  # "none": silent continuation
WIPE_COLORS = {"yellow": "#FFC83D", "cobalt": "#2D5BFF", "red": "#FF5C77", "navy": "#111427"}
STEP_LABELS = ["1 KHÓA TIẾNG", "2 SỬA SỐNG", "3 GIỮ NHỊP"]  # default progress pills; episode.json "progress_labels" overrides
MIN_BEAT_S = 1.1


def _layout(width: int, height: int, captions: bool = False) -> dict[str, dict[str, Any]]:
    """Host box + content stage + speech-bubble anchor for each staging preset.

    captions=True (9:16 with burned-in Shorts captions) ends every stage above the caption band, keeps speech
    bubbles below it and gives "center" the standard big host (the larger centre host's head reaches the band).
    """
    if height > width:  # 9:16
        # Stacked layout: content fills the top half, a big host stands in the bottom half. A small host
        # docked in a corner (the 16:9 habit) leaves the middle of a phone screen empty and reads unbalanced.
        # "right"/"left" only nudge the host off-centre so position changes still give a visible cut.
        # Stages and bubbles stay inside the Shorts safe area (shorts_safe_area.py), inset so the slow push-in on
        # every beat cannot carry text under the player UI; the brand/step row sits above the stage.
        sx0, sy0, sx1, sy1 = safe_box(width, height, inset=TALL_SAFE_INSET)
        top = sy0 + TALL_TOP_BAND
        big = {"top": height - 800, "w": 760, "h": 855}
        floor = TALL_CAPTION_TOP - 10 if captions else None  # stages stop above the caption band
        stacked = (sx0, top, sx1, floor or 1110)
        bub = (1150, 1150, 1150) if captions else (1150, 1110, 1040)
        center_host = {**big, "left": 160} if captions else {"left": 120, "top": height - 900, "w": 840, "h": 945}
        return {
            "right": {"host": {**big, "left": 250}, "stage": stacked, "bubble": f"left:{sx0}px;top:{bub[0]}px"},
            "corner": {"host": {**big, "left": 160}, "stage": stacked, "bubble": f"left:{sx0}px;top:{bub[1]}px"},
            "left": {"host": {**big, "left": 70}, "stage": stacked, "bubble": f"right:{width - sx1}px;top:{bub[0]}px"},
            "center": {"host": center_host, "stage": (sx0, top, sx1, floor or 1010), "bubble": f"left:{sx0}px;top:{bub[2]}px"},
            "none": {"host": None, "stage": (sx0, top, sx1, floor or sy1), "bubble": ""},
            "full": {"host": None, "stage": (0, 0, width, height), "bubble": ""},
        }
    return {
        "right": {"host": {"left": 1450, "top": height - 465, "w": 440, "h": 495}, "stage": (80, 90, 1420, 1000), "bubble": "right:430px;top:560px"},
        "left": {"host": {"left": 30, "top": height - 465, "w": 440, "h": 495}, "stage": (500, 90, 1840, 1000), "bubble": "left:420px;top:560px"},
        "corner": {"host": {"left": 1610, "top": height - 318, "w": 300, "h": 338}, "stage": (90, 90, 1590, 1010), "bubble": "right:300px;top:700px"},
        "center": {"host": {"left": 660, "top": height - 640, "w": 600, "h": 675}, "stage": (110, 70, 1810, 470), "bubble": "left:1230px;top:470px"},
        "none": {"host": None, "stage": (100, 90, 1820, 1000), "bubble": ""},
        "full": {"host": None, "stage": (0, 0, width, height), "bubble": ""},  # film beats: video edge to edge
    }


def _anchor_time(shot: dict, at: Any) -> float:
    """Relative seconds for a beat anchor: number = seconds, text = when the phrase is heard in the voice line.

    With whisper word timings (shot["asr_words"], see asr_words.py) the beat starts on the heard word;
    without them, or when the phrase cannot be timed, it falls back to the phrase's character position.
    """
    if at in (None, 0, "0"):
        return 0.0
    if isinstance(at, (int, float)):
        return float(at)
    text = shot["text"]
    idx = text.find(at)
    if idx < 0:
        raise ValueError(f"{shot['id']}: anchor phrase not found in text: {at!r}")
    if shot.get("asr_words"):
        heard = phrase_time(text, shot["asr_words"], at)
        if heard is not None:
            return heard
    return shot.get("voice_lead", 0.08) + shot["voice_dur"] * idx / max(1, len(text))


def plan_beats(shots: list[dict]) -> list[dict]:
    """Flatten shots into beats with absolute t0/dur and fully resolved staging."""
    beats: list[dict] = []
    for shot in shots:
        raw = shot.get("beats") or [{"type": "kinetic", "lines": [shot.get("subtitle", shot["text"])]}]
        starts = [_anchor_time(shot, b.get("at")) for b in raw]
        for i in range(1, len(starts)):
            starts[i] = max(starts[i], starts[i - 1] + MIN_BEAT_S)
        for i, b in enumerate(raw):
            rel = starts[i]
            end = starts[i + 1] if i + 1 < len(raw) else shot["duration"]
            beat = dict(b)
            beat["shot"] = shot
            beat["t0"] = round(shot["start"] + rel, 3)
            beat["dur"] = round(max(0.6, end - rel), 3)
            host = {"pos": DEFAULT_HOST_POS.get(b["type"], "corner"), "face": shot.get("expression", "neutral"),
                    "arm": shot.get("pose", "idle")}
            host.update(b.get("host", {}))
            beat["host"] = host
            beat.setdefault("bg", shot.get("bg", "ink" if b["type"] in ("terminal", "code_edit", "screenrec", "termcast", "film") else "navy"))
            beat.setdefault("tr", "cut")
            beat["progress"] = b.get("progress", shot.get("progress"))
            beats.append(beat)
    return beats


def _transition_js(cur: str, prev: str, t: float, kind: str, color: str) -> str:
    if kind == "wipe":
        return (
            f'tl.set("#wipe", {{ display: "block", backgroundColor: "{color}" }}, {t - 0.24:.3f});'
            f'tl.fromTo("#wipe", {{ xPercent: -101 }}, {{ xPercent: 0, duration: 0.24, ease: "power2.in", immediateRender: false }}, {t - 0.24:.3f});'
            f'tl.set("#{cur}", {{ display: "block" }}, {t:.3f});tl.set("#{prev}", {{ display: "none" }}, {t:.3f});'
            f'tl.to("#wipe", {{ xPercent: 101, duration: 0.28, ease: "power2.out" }}, {t:.3f});'
            f'tl.set("#wipe", {{ display: "none" }}, {t + 0.3:.3f});'
        )
    if kind == "zoom":
        return (
            f'tl.set("#{cur}", {{ display: "block" }}, {t - 0.22:.3f});'
            f'tl.fromTo("#{cur}", {{ scale: 0.55, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.38, ease: "power3.out", immediateRender: false }}, {t - 0.22:.3f});'
            f'tl.to("#{prev}", {{ scale: 1.6, opacity: 0, duration: 0.3, ease: "power2.in" }}, {t - 0.22:.3f});'
            f'tl.set("#{prev}", {{ display: "none" }}, {t + 0.12:.3f});'
        )
    if kind == "slide":
        return (
            f'tl.set("#{cur}", {{ display: "block" }}, {t - 0.18:.3f});'
            f'tl.fromTo("#{cur}", {{ xPercent: 100 }}, {{ xPercent: 0, duration: 0.42, ease: "power3.out", immediateRender: false }}, {t - 0.18:.3f});'
            f'tl.to("#{prev}", {{ xPercent: -35, opacity: 0, duration: 0.4, ease: "power3.out" }}, {t - 0.18:.3f});'
            f'tl.set("#{prev}", {{ display: "none" }}, {t + 0.24:.3f});'
        )
    if kind == "none":  # same picture continues across a voice-line boundary
        return f'tl.set("#{cur}", {{ display: "block" }}, {t:.3f});tl.set("#{prev}", {{ display: "none" }}, {t:.3f});'
    return (
        f'tl.set("#{cur}", {{ display: "block" }}, {t:.3f});tl.set("#{prev}", {{ display: "none" }}, {t:.3f});'
        f'tl.fromTo("#{cur}", {{ scale: 1.04 }}, {{ scale: 1, duration: 0.3, ease: "power2.out", immediateRender: false }}, {t:.3f});'
    )


def _resolve_jointed_arm(arm: str, pos: str, tall: bool = False) -> str:
    """Aim `point` toward the actual content region (`point_tall` on 9:16, `point_corner` from bottom corner)."""
    if arm != "point":
        return arm
    if tall:
        return "point_tall"
    return "point_corner" if pos == "corner" else "point"


def _host_js(beat: dict, prev_host: dict | None, lay: dict, t: float, host_arms: str = "static",
             tall: bool = False) -> str:
    """Move / restyle the single host rig for this beat (snap on the cut, then a small hop).

    Jointed arms (host_arm_rig) move to the new pose over ~0.4 s instead of swapping drawings on the cut.
    """
    h = beat["host"]
    box = lay[h["pos"]]["host"]
    js = ""
    for part, key in (("face", "face"), ("arm", "arm")):
        old = prev_host.get(key) if prev_host else None
        if key == "arm" and host_arms == "jointed":
            if h[key] not in ARM_POSES:
                raise ValueError(f"{beat['shot']['id']}: jointed arms have no pose {h[key]!r} ({sorted(ARM_POSES)})")
            new_arm = _resolve_jointed_arm(h[key], h["pos"], tall=tall)
            old_arm = _resolve_jointed_arm(old, prev_host.get("pos", ""), tall=tall) if old and prev_host else None
            if old_arm != new_arm:
                js += pose_js("#thiet", old_arm, new_arm, t, hold_s=float(beat.get("dur", 0.0)))
            continue
        if old != h[key]:
            if old:
                js += f'tl.set("#thiet [data-part=\\"{part}-{old}\\"]", {{ display: "none" }}, {t:.3f});'
            js += f'tl.set("#thiet [data-part=\\"{part}-{h[key]}\\"]", {{ display: "inline" }}, {t:.3f});'
    if box is None:
        return js + f'tl.set("#thiet", {{ display: "none" }}, {t:.3f});'
    if prev_host is None or prev_host["pos"] != h["pos"]:
        flip = -1 if h["pos"] in ("right", "corner") else 1
        js += (
            f'tl.set("#thiet", {{ display: "block", left: {box["left"]}, top: {box["top"]}, width: {box["w"]}, height: {box["h"]} }}, {t:.3f});'
            f'tl.set("#thiet-flip", {{ scaleX: {flip} }}, {t:.3f});'
            f'tl.fromTo("#thiet", {{ y: 72 }}, {{ y: 0, duration: 0.34, ease: "power3.out", immediateRender: false }}, {t:.3f});'
        )
    return js


def build_motion_html(shots: list[dict], width: int, height: int, title: str = "AI Làm Thiệt",
                      brand: str = "AI LÀM THIỆT", host_arms: str = "static",
                      captions: list[tuple[float, float, str]] | None = None,
                      progress_labels: list[str] | None = None) -> tuple[str, list[tuple[float, str]]]:
    """Return (index.html, sfx events) for the whole episode.

    captions: [(t0, t1, text)] burned into a 9:16 Shorts (ignored for 16:9, which ships its captions as .srt only).
    progress_labels: the pills a shot/beat "progress": n lights up (Format D uses them as the layer mini-map).
    """
    labels = progress_labels or STEP_LABELS
    beats = plan_beats(shots)
    captions = captions if height > width else None
    lay = _layout(width, height, captions=bool(captions))
    total = round(sum(float(s["duration"]) for s in shots), 3)
    mini_host = build_lip_sync_rig_svg(initial_expr="happy", initial_pose="idle")
    events: list[tuple[float, str]] = []
    scenes, js = [], []
    prev_host: dict | None = None
    prev_progress = None

    for n, beat in enumerate(beats):
        bid = f"b{n:03d}"
        h = beat["host"]
        x0, y0, x1, y1 = lay[h["pos"]]["stage"]
        sw, sh = x1 - x0, y1 - y0

        def fit(w: float, hh: float, sw: float = sw, sh: float = sh) -> str:
            k = min(1.0, sw / w, sh / hh)
            return f"width:{w:.0f}px;height:{hh:.0f}px;transform:scale({k:.3f})"

        # "tall" = the canvas is 9:16 even when captions leave a stage wider than it is high
        ctx = {"t0": beat["t0"], "dur": beat["dur"], "fit": fit, "events": events, "mini_host": mini_host, "stage": (sw, sh),
               "tall": height > width}
        body, scene_js = SCENES[beat["type"]](bid, beat, ctx)
        bubble = ""
        if h.get("bubble") and lay[h["pos"]]["bubble"]:
            bubble = f'<div id="{bid}-bub" class="bubble" style="{lay[h["pos"]]["bubble"]}">{rich(h["bubble"])}</div>'
            scene_js += (
                f'tl.fromTo("#{bid}-bub", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.3, '
                f'ease: "back.out(2)" }}, {beat["t0"] + 0.25:.3f});'
            )
        style = "display:block;" if n == 0 else ""
        scenes.append(
            f'<div id="{bid}" class="scene bg-{beat["bg"]}" style="{style}">'
            f'<div id="{bid}-st" class="stage" style="left:{x0}px;top:{y0}px;width:{sw}px;height:{sh}px">{body}</div>{bubble}</div>'
        )
        # Slow camera push-in on every beat: the frame never sits fully still, even after a scene's own moves end.
        scene_js += (f'tl.fromTo("#{bid}-st", {{ scale: 1 }}, {{ scale: 1.035, duration: {beat["dur"]:.2f}, ease: "none", '
                     f'immediateRender: false }}, {beat["t0"]:.3f});')

        t = beat["t0"]
        if n > 0:
            js.append(_transition_js(bid, f"b{n - 1:03d}", t, beat["tr"], WIPE_COLORS.get(beat.get("wipe", "yellow"), "#FFC83D")))
            if beat["tr"] in TRANSITION_SFX:
                events.append((t - (0.2 if beat["tr"] != "cut" else 0.0), TRANSITION_SFX[beat["tr"]]))
        js.append(_host_js(beat, prev_host, lay, t, host_arms, tall=height > width))
        if h.get("face_at"):
            rel, face = h["face_at"]
            ta = t + beat["dur"] * float(rel)
            js.append(f'tl.set("#thiet [data-part=\\"face-{h["face"]}\\"]", {{ display: "none" }}, {ta:.3f});'
                      f'tl.set("#thiet [data-part=\\"face-{face}\\"]", {{ display: "inline" }}, {ta:.3f});'
                      f'tl.fromTo("#thiet-bob", {{ scale: 1.08 }}, {{ scale: 1, duration: 0.3, immediateRender: false }}, {ta:.3f});')
            events.append((ta, "pop"))
            h = {**h, "face": face}
        prev_host = h

        if beat["progress"] != prev_progress:
            if beat["progress"]:
                js.append(f'tl.set("#steps", {{ display: "flex" }}, {t:.3f});')
                for k in range(1, len(labels) + 1):
                    js.append(f'tl.set("#st{k}", {{ attr: {{ class: "step{" on" if k == beat["progress"] else ""}" }} }}, {t:.3f});')
            else:
                js.append(f'tl.set("#steps", {{ display: "none" }}, {t:.3f});')
            prev_progress = beat["progress"]
        js.append(scene_js)

    # Audio-driven lip sync per voice line + idle blink + breathing bob.
    for shot in shots:
        for rel_t, vis in shot.get("lip_events", []):
            at = round(float(shot["start"]) + float(rel_t), 3)
            if at <= 0:
                continue
            for m in ALL_MOUTHS:
                js.append(f'tl.set("#thiet [data-part=\\"mouth-{m}\\"]", {{ display: "{"inline" if m == vis else "none"}" }}, {at:.3f});')
    tb = 2.4
    while tb < total - 0.5:
        js.append(f'tl.set("#thiet [data-part=\\"face-blink\\"]", {{ display: "inline" }}, {tb:.3f});'
                  f'tl.set("#thiet [data-part=\\"face-blink\\"]", {{ display: "none" }}, {tb + 0.14:.3f});')
        tb += 3.4
    for i, (c0, c1, _text) in enumerate(captions or []):  # one cue on screen at a time, on the spoken words
        js.append(f'tl.set("#sc{i}", {{ display: "flex" }}, {c0:.3f});tl.set("#sc{i}", {{ display: "none" }}, {c1:.3f});')
    js.append(f'tl.to("#thiet-bob", {{ y: -8, duration: 1.4, repeat: {max(1, int(total / 2.8))}, yoyo: true, ease: "sine.inOut" }}, 0.05);')

    brand_head, _, brand_tail = brand.rpartition(" ")  # last word of the corner logo is highlighted
    first = beats[0]["host"]
    init_arm = _resolve_jointed_arm(first["arm"], first["pos"], tall=height > width) if host_arms == "jointed" else first["arm"]
    box0 = lay[first["pos"]]["host"] or {"left": -999, "top": 0, "w": 10, "h": 10}
    steps = "".join(f'<div id="st{k}" class="step">{esc(lbl)}</div>' for k, lbl in enumerate(labels, 1))
    steps_cls = ' class="many"' if len(labels) > 3 else ""  # 9:16 shows only the lit pill when more than 3 do not fit
    has_phone = any(b.get("type") == "phone" for b in beats)
    html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <title>{esc(title)}</title>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
  <style>{motion_css(width, height, has_phone=has_phone)}{FOOTAGE_CSS}{COMPARE_CSS}{TERMCAST_SCENE_CSS}{COURSE_CSS}</style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="{width}" data-height="{height}">
    <!-- untimed on purpose: timed <video> clips (screenrec) must not sit inside a timed wrapper -->
    <div id="main-stage">
      {"".join(scenes)}
      <div id="thiet" data-layout-ignore style="left:{box0['left']}px;top:{box0['top']}px;width:{box0['w']}px;height:{box0['h']}px;{'' if lay[first['pos']]['host'] else 'display:none'}">
        <div id="thiet-flip"><div id="thiet-bob">{build_lip_sync_rig_svg(initial_expr=first['face'], initial_pose=init_arm, arms=host_arms)}</div></div></div>
      <div id="steps"{steps_cls}>{steps}</div>
      <div class="brand">{esc(brand_head)}&nbsp;<span>{esc(brand_tail)}</span></div>
      {"".join(f'<div id="sc{i}" class="scap"><span>{esc(text)}</span></div>' for i, (_a, _b, text) in enumerate(captions or []))}
      <div id="wipe" data-layout-ignore></div>
    </div>
  </div>
  <script>
    (function () {{
      gsap.ticker.lagSmoothing(0);
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {"".join(js)}
      tl.to({{}}, {{ duration: {total:.3f} }}, 0);
      window.__timelines["main"] = tl;
    }})();
  </script>
</body>
</html>
"""
    events.sort()
    return html, events
