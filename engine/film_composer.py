"""film.json → HyperFrames index.html for no-dialogue animated short films (minimal dark style).

Unlike motion_composer (timed by TTS lines), a film is a list of scenes with fixed durations.
Each scene = one <svg> stage (props + full-body actors from film_rig) inside a camera group,
plus HTML text cards. Scenes are toggled with tl.set(display) like motion_v2, and every action
is a GSAP tween on one paused timeline, so HyperFrames can seek any frame deterministically.

Coordinates are fractions of the stage (x, y in 0..1), so the same film.json renders 16:9 and 9:16.
16:9: x*W, y*H, sizes x1. 9:16 (see _Frame): y keeps the 16:9 proportions inside a band 1080*S tall
centred in the frame and sizes are x S, so feet stay on the floor line and the cast fills a phone screen;
x spreads around the centre by `xspread`. A scene may carry "v": {...} overrides (actors, props, text,
camera) that apply only when height > width — the vertical cut is re-laid out, not cropped.

Scene schema (all times relative to the scene start, seconds):
  {"id": "s01", "dur": 6.0, "in": "cut|fade", "bg": "#0B0B10",
   "camera": {"cx": .5, "cy": .55, "from": 1.0, "to": 1.06, "ease": "sine.inOut"},
   "props":  [{"type": "bed", "id": "bed", "x": .30, "y": .78, "scale": 1}],
   "actors": [{"id": "t", "pose": "lie", "x": .40, "y": .66, "scale": 1, "rot": -90, "expr": "skeptical", "prop": "phone"}],
   "text":   [{"t": .5, "dur": 3, "text": "NGÀY 1", "style": "day"}],
   "actions":[{"t": 1, "actor": "t", "do": "pose", "pose": "reach", "dur": .4},
              {"t": 2, "actor": "t", "do": "walk", "x": .7, "dur": 2.4},
              {"t": 2, "do": "tween", "sel": "@box-lid", "vars": {"attr": {"transform": "rotate(-75)"}}, "dur": .4}],
   "sfx":    [{"t": 1, "name": "pop"}]}
"""

from __future__ import annotations

import json
import re
from html import escape as esc

import film_props as P
from film_rig import ALERT_RED, cycle_js, expr_js, figure_svg, place_js, pose_js, prop_js
from shorts_safe_area import safe_box

TEXT_CSS = {
    "day": "left:{l}px;top:{t}px;font-size:{s}px;font-weight:800;letter-spacing:3px;color:#E8ECFF;",
    "line": "left:{lx}px;right:{rx}px;top:{t}px;text-align:center;font-size:{s}px;font-weight:700;color:#FFFFFF;",
    "whisper": "left:{lx}px;right:{rx}px;top:{t}px;text-align:center;font-size:{s}px;font-weight:900;color:" + ALERT_RED + ";",
    "title": "left:{lx}px;right:{rx}px;top:{t}px;text-align:center;font-size:{s}px;font-weight:900;color:#FFFFFF;letter-spacing:4px;"
             "text-decoration:underline;text-decoration-color:" + ALERT_RED + ";text-decoration-thickness:10px;text-underline-offset:22px;",
    "sub": "left:{lx}px;right:{rx}px;top:{t}px;text-align:center;font-size:{s}px;font-weight:700;color:#C9CEE6;line-height:1.5;",
}
TEXT_SIZE = {"day": 34, "line": 46, "whisper": 54, "title": 118, "sub": 44}
# 9:16 is watched full screen on a phone: small captions need a bigger boost than the 2-line title.
TEXT_V_SCALE = {"day": 1.6, "line": 1.4, "whisper": 1.4, "title": 1.15, "sub": 1.35}
V_DEFAULT = {"scale": 1.4, "xspread": 1.3}
TEXT_SAFE_INSET = 16  # px inside the Shorts safe area for 9:16 captions, day labels and titles


class _Frame:
    """Stage fraction -> pixel mapping. 16:9 is a plain stretch; 9:16 lays a scaled 16:9-proportioned band
    (height 1080*S) across the middle of the tall frame. Stretching y to 1920 px while sizes stay 1080-based
    would float every actor above the floor line (feet sit a fixed pixel offset below the actor's y)."""

    def __init__(self, W: int, H: int, v: dict):
        self.W, self.H, self.vertical = W, H, H > W
        if self.vertical:
            self.k, self.xs = float(v["scale"]), float(v["xspread"])
            self.oy = (H - 1080 * self.k) / 2
        else:
            self.k, self.xs, self.oy = 1.0, 1.0, 0.0

    def x(self, fx: float) -> float:
        return fx * self.W if not self.vertical else self.W / 2 + (fx - .5) * self.W * self.xs

    def y(self, fy: float) -> float:
        return fy * self.H if not self.vertical else self.oy + fy * 1080 * self.k



def _rich(text: str) -> str:
    """Escape, then [[word]] -> red accent span, | -> line break (title tagline 'Lấy lại đi.')."""
    out = re.sub(r"\[\[(.+?)\]\]", lambda m: f'<span style="color:{ALERT_RED}">{m.group(1)}</span>', esc(text))
    return out.replace("|", "<br>")


def _v(obj: dict, vertical: bool) -> dict:
    return {**obj, **obj.get("v", {})} if vertical else obj


def _prop_svg(pid: str, p: dict, F: _Frame) -> str:
    W, H, k = F.W, F.H, F.k
    x, y, s = F.x(p.get("x", .5)), F.y(p.get("y", .5)), p.get("scale", 1) * k
    t = p["type"]
    if t == "floor":
        return P.floor(pid, y, W)
    if t == "bed":
        return P.bed(pid, x, y, s)
    if t == "glow":
        return P.phone_glow(pid, x, y, p.get("r", 260) * k)
    if t == "clock":
        return P.clock(pid, x, y, p.get("text", "1:47"), s)
    if t == "box":
        return P.phone_box(pid, x, y, s)
    if t == "window":
        return P.window(pid, x, y, p.get("w", 260) * k, p.get("h", 300) * k, p.get("night", True))
    if t == "hill":
        return P.hill_sunrise(pid, W, H, x, y)
    if t == "screentime":
        return P.screen_time_card(pid, x, y, p.get("text", "7 giờ 12 phút"), s)
    if t == "notifs":
        return P.notif_bubbles(pid, x, y, p.get("n", 5))
    raise ValueError(f"unknown prop type {t!r}")


def _bg(sc: dict, film: dict, look: dict) -> str:
    """Flat colour (v1) or a soft light pool behind the action (look.pool) so the frame is not 95% black.

    With a pool, ONE shared #pool layer carries the gradient and is re-set per scene: dozens of
    radial-gradient elements make HyperFrames capture black frames.
    """
    base = sc.get("bg", film.get("bg", P.BG))
    pool = sc.get("pool", look.get("pool"))
    if not pool:
        return base
    px, py = sc.get("pool_at", look.get("pool_at", [50, 62]))
    return f"radial-gradient(ellipse 70% 75% at {px}% {py}%, {pool} 0%, {base} 72%)"


def _grain_js(total: float, step: float = 1 / 12) -> str:
    """Hand-made film grain: jump the noise tile to a new pseudo-random offset 12x per second (deterministic)."""
    out, t, n = [], 0.0, 0
    while t < total:
        x, y = (n * 137) % 256, (n * 89 + 41) % 256
        out.append(f'tl.set("#grain", {{ backgroundPosition: "{x}px {y}px" }}, {t:.3f});')
        t, n = t + step, n + 1
    return "".join(out)


def _facing(actor: dict, sc: dict) -> str:
    """Explicit "facing", else face the way the actor walks/runs in this scene (front if it never moves)."""
    if actor.get("facing"):
        return actor["facing"]
    for act in sc.get("actions", []):
        if act.get("actor") == actor["id"] and act["do"] in ("walk", "run") and "x" in act:
            return "right" if act["x"] >= actor.get("x", .5) else "left"
    return "front"


def _cam(cx: float, cy: float, z: float) -> str:
    return f"translate({cx:.1f} {cy:.1f}) scale({z:.4f}) translate({-cx:.1f} {-cy:.1f})"


def build_film_html(film: dict, W: int, H: int) -> tuple[str, list[tuple[float, str]]]:
    vertical = H > W
    look = film.get("look", {})
    F = _Frame(W, H, {**V_DEFAULT, **film.get("vertical", {})})
    k = F.k
    drift = float(look.get("drift", 0))
    pooled = bool(look.get("pool"))
    scenes_html, js, events = [], [], []
    t0 = 0.0
    for n, raw in enumerate(film["scenes"]):
        sc = _v(raw, vertical)
        sid, dur = sc["id"], float(sc["dur"])
        cam = _v(sc.get("camera", {"from": 1.0, "to": 1.0 + drift}), vertical)
        cx, cy = F.x(cam.get("cx", .5)), F.y(cam.get("cy", .5))
        props = "".join(_prop_svg(f"{sid}-{p.get('id', p['type'] + str(i))}", _v(p, vertical), F)
                        for i, p in enumerate(sc.get("props", [])))
        state: dict[str, list[float]] = {}
        actors = ""
        for a in sc.get("actors", []):
            a = _v(a, vertical)
            fid = f"{sid}-{a['id']}"
            state[a["id"]] = [F.x(a.get("x", .5)), F.y(a.get("y", .7)), a.get("scale", 1) * k, a.get("rot", 0)]
            actors += figure_svg(fid, a.get("pose", "stand"), *state[a["id"]], expr=a.get("expr", "neutral"),
                                 shadow=a.get("shadow", False), prop=a.get("prop", ""), facing=_facing(a, sc))
        texts = ""
        for i, tx in enumerate(sc.get("text", [])):
            tx = _v(tx, vertical)
            style = tx.get("style", "line")
            size = round(tx.get("size", TEXT_SIZE[style]) * (TEXT_V_SCALE[style] if vertical else 1))
            left, top = round(tx.get("x", .045) * W), round(tx.get("y", .07 if style == "day" else .14) * H)
            lx = rx = 0
            if vertical:  # Shorts: keep every caption out from under the player UI (shorts_safe_area.py)
                sx0, sy0, sx1, _sy1 = safe_box(W, H, inset=TEXT_SAFE_INSET)
                left, top, lx, rx = max(left, sx0), max(top, sy0), sx0, W - sx1
            css = TEXT_CSS[style].format(l=left, t=top, s=size, lx=lx, rx=rx)
            texts += f'<div id="{sid}-tx{i}" class="ftext" style="{css}">{_rich(tx["text"])}</div>'
            ta = t0 + float(tx.get("t", 0))
            js.append(f'tl.fromTo("#{sid}-tx{i}", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out", immediateRender: false }}, {ta:.3f});')
            if tx.get("dur"):
                js.append(f'tl.to("#{sid}-tx{i}", {{ opacity: 0, duration: 0.3 }}, {ta + float(tx["dur"]):.3f});')
        scenes_html.append(
            f'<div id="{sid}" class="fscene" style="background:{"transparent" if pooled else _bg(sc, film, look)}">'
            f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}"><g id="{sid}-cam" transform="{_cam(cx, cy, cam.get("from", 1))}">'
            f'{props}{actors}</g></svg>{texts}</div>')

        # scene on/off + transition
        js.append(f'tl.set("#{sid}", {{ display: "block" }}, {t0:.3f});')
        if pooled:
            js.append(f'tl.set("#pool", {{ background: "{_bg(sc, film, look)}" }}, {t0:.3f});')
        if n > 0:
            js.append(f'tl.set("#{film["scenes"][n - 1]["id"]}", {{ display: "none" }}, {t0:.3f});')
        if sc.get("in") == "fade" and n > 0:
            js.append(f'tl.fromTo("#fade", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, immediateRender: false }}, {t0 - 0.3:.3f});'
                      f'tl.to("#fade", {{ opacity: 0, duration: 0.35 }}, {t0:.3f});')
        if cam.get("to", cam.get("from", 1)) != cam.get("from", 1):
            js.append(f'tl.to("#{sid}-cam", {{ attr: {{ transform: "{_cam(cx, cy, cam["to"])}" }}, duration: {dur:.2f}, '
                      f'ease: "{cam.get("ease", "sine.inOut")}" }}, {t0:.3f});')

        for act in sc.get("actions", []):
            act = _v(act, vertical)
            ta, d = t0 + float(act.get("t", 0)), float(act.get("dur", 0.35))
            fid = f"{sid}-{act.get('actor', '')}"
            do = act["do"]
            if do == "pose":
                js.append(pose_js(fid, act["pose"], ta, d, act.get("ease", "power2.inOut")))
            elif do in ("move", "walk", "run"):
                s = state[act["actor"]]
                s[:] = [F.x(act["x"]) if "x" in act else s[0], F.y(act["y"]) if "y" in act else s[1],
                        act["scale"] * k if "scale" in act else s[2], act.get("rot", s[3])]
                js.append(place_js(fid, *s, ta, d, act.get("ease", "none" if do != "move" else "power2.inOut")))
                if do != "move":
                    a_, b_ = ("walkA", "walkB") if do == "walk" else ("runA", "runB")
                    js.append(cycle_js(fid, a_, b_, ta, ta + d, act.get("step", 0.42 if do == "walk" else 0.26)))
                    js.append(pose_js(fid, act.get("end_pose", "stand"), ta + d, 0.25))
            elif do == "expr":
                js.append(expr_js(fid, act["expr"], ta))
            elif do == "prop":
                js.append(prop_js(fid, act["prop"], act.get("show", True), ta))
            elif do == "tween":
                sel = "#" + sid + "-" + act["sel"][1:] if act["sel"].startswith("@") else act["sel"]
                vars_ = {**act["vars"], "duration": d, "ease": act.get("ease", "power2.inOut")}
                js.append(f'tl.to("{sel}", {json.dumps(vars_, ensure_ascii=False)}, {ta:.3f});')
            else:
                raise ValueError(f"{sid}: unknown action {do!r}")
        events += [(t0 + float(e["t"]), e["name"]) for e in sc.get("sfx", [])]
        t0 += dur

    total = round(t0, 3)
    grain = float(look.get("grain", 0))
    if grain:
        js.append(_grain_js(total))
    grain_op = grain
    pool_div = (f'<div id="pool" data-layout-ignore style="position:absolute;inset:0;'
                f'background:{_bg(film["scenes"][0], film, look)}"></div>') if pooled else ""
    html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <title>{esc(film.get("title", "film"))}</title>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
  <style>
    @font-face {{ font-family: 'BVP'; src: url('assets/fonts/BeVietnamPro-Bold.ttf') format('truetype'); font-weight: 700; }}
    @font-face {{ font-family: 'BVP'; src: url('assets/fonts/BeVietnamPro-ExtraBold.ttf') format('truetype'); font-weight: 800; }}
    @font-face {{ font-family: 'BVP'; src: url('assets/fonts/BeVietnamPro-Black.ttf') format('truetype'); font-weight: 900; }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: {P.BG}; font-family: 'BVP', sans-serif; }}
    #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: {P.BG}; }}
    .fscene {{ position: absolute; inset: 0; display: none; overflow: hidden; }}
    .fscene svg {{ position: absolute; inset: 0; display: block; }}
    .ftext {{ position: absolute; opacity: 0; }}
    #fade {{ position: absolute; inset: 0; background: #000; opacity: 0; pointer-events: none; }}
    #grain {{ position: absolute; inset: 0; pointer-events: none; opacity: {grain_op}; mix-blend-mode: screen;
      background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='256' height='256'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.9 0'/></filter><rect width='256' height='256' filter='url(%23n)'/></svg>"); }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="{W}" data-height="{H}">
    {pool_div}
    {"".join(scenes_html)}
    <div id="fade" data-layout-ignore></div>
    <div id="grain" data-layout-ignore></div>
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
