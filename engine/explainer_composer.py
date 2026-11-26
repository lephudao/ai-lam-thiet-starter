"""Audio-synced multi-scene explainer composer (`explainer.json` → HyperFrames `index.html`).

Each spoken line (`lines[]`) contains 1 or more visual sub-scenes (`scenes[]`), anchored to spoken
phrases (`at: "ba mươi triệu"`) so charts, counters, camera moves and 2–3 actors stay locked to the
voiceover in both 16:9 (`1920x1080`) and re-laid-out 9:16 (`1080x1920` via `"v"` overrides).
"""

from __future__ import annotations

from html import escape as esc
from typing import Any

from explainer_cast import actor_svg, face_tween_js, pose_tween_js, shared_defs_svg, walk_tween_js
from explainer_charts import build_chart, chart_css
from explainer_stage import build_stage_hud, build_stage_svg, get_pool


def _v(obj: dict, vertical: bool) -> dict:
    return {**obj, **obj.get("v", {})} if vertical else obj


def _phrase_sec(line: dict, at: Any, span_dur: float | None = None) -> float:
    """Resolve `at` (None, float fraction/seconds, or Vietnamese substring) to relative seconds."""
    if at in (None, 0, "0"):
        return 0.0
    if isinstance(at, (int, float)):
        val = float(at)
        base = span_dur if span_dur is not None else float(line["dur"])
        return val * base if 0.0 < val < 1.0 and span_dur is not None else val
    txt = line["text"]
    idx = txt.lower().find(str(at).lower())
    if idx < 0:
        raise ValueError(f"{line['id']}: phrase anchor {at!r} not found in {txt!r}")
    return float(line.get("voice_lead", 0.14)) + float(line["voice_dur"]) * idx / max(1, len(txt))


def _cam_transform(cx: float, cy: float, z: float, dx: float = 0.0) -> str:
    return f"translate({cx + dx:.1f} {cy:.1f}) scale({z:.4f}) translate({-cx:.1f} {-cy:.1f})"


def _pool_css(stage_kind: str, look: dict) -> str:
    if not look.get("pool", True):
        return look.get("flat_bg", "#0B0E1A")
    base, glow, (px, py) = get_pool(stage_kind, look)
    return f"radial-gradient(ellipse 74% 76% at {px}% {py}%, {glow} 0%, {base} 78%)"


def expand_visual_scenes(timed_lines: list[dict]) -> list[dict]:
    """Flatten each timed voice line into 1+ visual sub-scenes with exact `[t0, dur]`."""
    out: list[dict] = []
    for ln in timed_lines:
        raw_scenes = ln.get("scenes") or [ln["scene"]]
        rels = [_phrase_sec(ln, s.get("at")) for s in raw_scenes]
        for i in range(1, len(rels)):
            rels[i] = max(rels[i], rels[i - 1] + 1.2)
        for i, s in enumerate(raw_scenes):
            r0 = rels[i]
            r1 = rels[i + 1] if i + 1 < len(raw_scenes) else float(ln["dur"])
            out.append({
                **s,
                "id": f"{ln['id']}_s{i + 1}",
                "line": ln,
                "t0": round(float(ln["start"]) + r0, 3),
                "dur": round(max(0.8, r1 - r0), 3),
            })
    return out


def build_explainer_html(spec: dict, timed_lines: list[dict], W: int, H: int) -> tuple[str, list[tuple[float, str]]]:
    vertical = H > W
    k = min(W, H) / 1080.0
    style_pack = spec.get("style_pack", "vault_capsule")
    look = spec.get("look", {})
    warm = look.get("palette") == "editorial_warm"
    fy = int(H * (0.76 if vertical else 0.80))
    vscenes = expand_visual_scenes(timed_lines)

    scenes_html: list[str] = []
    js: list[str] = []
    events: list[tuple[float, str]] = []

    for idx, raw_sc in enumerate(vscenes):
        sc = _v(raw_sc, vertical)
        sid, t0, dur = sc["id"], sc["t0"], sc["dur"]
        ln = raw_sc["line"]
        mode = sc.get("mode", "stage")
        stage_kind = "chart" if mode == "chart" else sc.get("stage", {}).get("kind", "room_night")
        init_cls = ' style="display:block"' if idx == 0 else ""

        js.append(f'tl.set("#{sid}", {{display:"block"}}, {t0:.3f});')
        js.append(f'tl.set("#pool", {{background:"{_pool_css(stage_kind, look)}"}}, {t0:.3f});')
        if idx > 0:
            js.append(f'tl.set("#{vscenes[idx - 1]["id"]}", {{display:"none"}}, {t0:.3f});')
            if sc.get("cut_sfx"):
                events.append((t0 + 0.03, sc["cut_sfx"]))

        def resolve_rel(at_val: Any, _ln=ln, _t0=t0, _dur=dur) -> float:
            if isinstance(at_val, str):
                abs_t = float(_ln["start"]) + _phrase_sec(_ln, at_val)
                return max(0.08, min(_dur - 0.25, abs_t - _t0))
            return _phrase_sec(_ln, at_val, span_dur=_dur)

        if mode == "chart":
            ch_html, ch_js = build_chart(sid, _v(sc["chart"], vertical), W, H, t0, dur, resolve_rel, events)
            scenes_html.append(f'<div id="{sid}" class="ex-scene"{init_cls}>{ch_html}</div>')
            js.append(ch_js)
        else:
            st_spec = _v(sc.get("stage", {"kind": "room_night"}), vertical)
            bg_svg, st_js = build_stage_svg(sid, st_spec, W, H, t0, dur, warm=warm)
            hud_svg = build_stage_hud(st_spec, W, H, warm=warm)
            js.append(st_js)

            actors_svg = []
            actor_pos: dict[str, tuple[float, float, float]] = {}
            is_cu = stage_kind.startswith("closeup")
            for a in sc.get("actors", []):
                a = _v(a, vertical)
                aid = a["id"]
                fid = f"{sid}-{aid}"
                asc = a.get("scale", 1.55 if is_cu else 1.0) * k
                default_y = (H * 0.68) if is_cu else (fy - 116.0 * asc)
                ax = a.get("x", 0.5) * W
                ay = a["y"] * H if "y" in a else default_y
                actor_pos[aid] = (ax, ay, asc)
                actors_svg.append(actor_svg(
                    fid, style_pack=style_pack, role=a.get("role", "main"), pose=a.get("pose", "stand"),
                    x=ax, y=ay, scale=asc, expr=a.get("expr", "neutral"),
                    prop=a.get("prop", ""), facing=a.get("facing", "front"),
                ))

            cam = _v(sc.get("camera", {"from": 1.0, "to": 1.0}), vertical)
            cx, cy = cam.get("cx", 0.5) * W, cam.get("cy", 0.54) * H
            z0, z1 = float(cam.get("from", 1.0)), float(cam.get("to", 1.0))
            pan_dx = float(cam.get("pan_x", 0.0)) * W
            ease_name = cam.get("ease", "none" if warm else "sine.inOut")
            if z1 != z0 or abs(pan_dx) > 1:
                js.append(
                    f'tl.to("#{sid}-cam", {{attr:{{transform:"{_cam_transform(cx, cy, z1, pan_dx)}"}}, '
                    f'duration:{dur:.2f}, ease:"{ease_name}"}}, {t0:.3f});'
                )

            cap_html = ""
            if sc.get("caption"):
                cap = _v(sc["caption"], vertical) if isinstance(sc["caption"], dict) else {"text": sc["caption"]}
                ct = t0 + resolve_rel(cap.get("at", 0.06))
                top_px = int(cap.get("y", 0.865 if not vertical else 0.715) * H)
                lr = "left:80px;right:145px;" if vertical else "left:0;right:0;"
                cap_html = (f'<div id="{sid}-cap" class="ex-cap" style="top:{top_px}px;{lr}">'
                            f'<span>{esc(cap["text"])}</span></div>')
                js.append(f'tl.fromTo("#{sid}-cap", {{opacity:0, y:14}}, {{opacity:1, y:0, duration:0.26, immediateRender:false}}, {ct:.3f});')
                if cap.get("sfx"):
                    events.append((ct, cap["sfx"]))

            for act in sc.get("actions", []):
                act = _v(act, vertical)
                ta = t0 + resolve_rel(act.get("at", 0.25))
                fid = f"{sid}-{act['actor']}"
                kind = act["do"]
                if kind == "pose":
                    js.append(pose_tween_js(fid, act["pose"], ta, float(act.get("dur", 0.35))))
                elif kind == "expr":
                    js.append(face_tween_js(fid, act["expr"], ta))
                elif kind == "walk":
                    _, ay, asc = actor_pos[act["actor"]]
                    wd = min(float(act.get("dur", dur * 0.75)), max(0.4, t0 + dur - ta - 0.1))
                    js.append(walk_tween_js(fid, float(act["x"]) * W, ay, asc, ta, wd))
                if act.get("sfx"):
                    events.append((ta, act["sfx"]))

            scenes_html.append(
                f'<div id="{sid}" class="ex-scene"{init_cls}>'
                f'<svg data-layout-allow-overflow viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
                f'<g id="{sid}-cam" transform="{_cam_transform(cx, cy, z0)}">{bg_svg}{"".join(actors_svg)}</g>'
                f'{hud_svg}</svg>{cap_html}</div>'
            )

        for e in sc.get("sfx", []):
            events.append((t0 + resolve_rel(e.get("at", 0.1)), e["name"]))

    total_dur = round(vscenes[-1]["t0"] + vscenes[-1]["dur"], 3)
    first_bg = _pool_css(
        "chart" if vscenes[0].get("mode") == "chart" else vscenes[0].get("stage", {}).get("kind", "room_night"),
        look,
    )
    root_bg = "#7D889E" if warm else "#111526"
    html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <title>{esc(spec.get("title", "Explainer"))}</title>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
  <style>
    @font-face {{ font-family:'BVP'; src:url('assets/fonts/BeVietnamPro-Bold.ttf') format('truetype'); font-weight:700; }}
    @font-face {{ font-family:'BVP'; src:url('assets/fonts/BeVietnamPro-ExtraBold.ttf') format('truetype'); font-weight:800; }}
    @font-face {{ font-family:'BVP'; src:url('assets/fonts/BeVietnamPro-Black.ttf') format('truetype'); font-weight:900; }}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    html, body, #root {{ width:{W}px; height:{H}px; overflow:hidden; background:{root_bg}; font-family:'BVP',sans-serif; }}
    #root {{ position:relative; }}
    #pool {{ position:absolute; inset:0; background:{first_bg}; }}
    .ex-scene {{ position:absolute; inset:0; display:none; overflow:hidden; }}
    .ex-scene > svg {{ position:absolute; inset:0; display:block; }}
    .ex-cap {{ position:absolute; left:0; right:0; text-align:center; opacity:0; pointer-events:none; }}
    .ex-cap span {{ display:inline-block; background:#222B45; border:3px solid #4A5B88; color:#F8FAFF;
      font-size:{34 if vertical else 38}px; font-weight:900; padding:10px 24px; border-radius:15px;
      box-shadow:0 10px 26px rgba(20,26,46,.28); }}
    {chart_css()}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{total_dur:.3f}" data-width="{W}" data-height="{H}">
    <svg width="0" height="0" style="position:absolute;pointer-events:none" aria-hidden="true">{shared_defs_svg()}</svg>
    <div id="pool" data-layout-ignore></div>
    {"".join(scenes_html)}
  </div>
  <script>
    (function () {{
      gsap.ticker.lagSmoothing(0);
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {"".join(js)}
      tl.to({{}}, {{ duration: {total_dur:.3f} }}, 0);
      window.__timelines["main"] = tl;
    }})();
  </script>
</body>
</html>"""
    events.sort()
    return html, events
