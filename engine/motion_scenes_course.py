"""Course beats for Format D "Làm cùng Thiệt": layer map and follow-along step (the checkpoint quiz lives in
motion_scenes_course_quiz.py). Same contract as the other scene modules: build(bid, beat, ctx) -> (html, js).

layer_map — the episode's layers built from the bottom up, each with an icon and a one-line promise:
    {"type": "layer_map", "title": "TOKEN CHẢY QUA 4 TẦNG",
     "layers": [{"name": "NỀN NẠP SẴN", "promise": "phí vào cửa mỗi câu", "icon": "file"}, …],   # bottom layer first
     "reveal": [None, 0.05, 2, 2],   # optional, per layer: fraction of the beat when it slides in; None = already on screen
                                     # (a map continued across voice lines, no re-animation); > 1 = still hidden in this beat
     "focus": 2,                     # optional: light one layer (1-based), grey the others
     "collapse": true}               # optional: the map shrinks into the top-left corner at the end, where the
                                     # mini-map (episode.json "progress_labels" + shot "progress") takes over
do_step — one thing the viewer does now, readable on a phone:
    {"type": "do_step", "step": "BƯỚC 1", "where": "Terminal", "prompt": "$", "cmd": "python3 claude_diet.py audit",
     "expect": {"lines": ["1) NỀN NẠP SẴN …"]}            # or {"cast": "rec/cast/x.cast", "rows": [4, 8], "cols": [0, 60]}
     "expect_title": "Bạn phải thấy", "if_error": {"err": "python3: command not found", "fix": "dán nguyên dòng lỗi cho Claude"},
     "pause": true}                  # "TẠM DỪNG" pill when the step takes the viewer longer than the beat
An expect taken from a cast is the real terminal screen when the recording ends, or at second `t` (private text
swapped like termcast); a blank snippet stops the build.
"""

from __future__ import annotations

from motion_kit import NAVY, RED, YELLOW, esc, icon, pop_in_js, rich, type_js, typed_html, words_html
from motion_scenes_course_quiz import QUIZ_CSS, QUIZ_SCENES
from termcast import CHAR_W_EM, capture, default_redact

MIN_EXPECT_PX = 28  # channel floor for on-screen text at 1080p (style.yaml): crop the snippet's cols instead

COURSE_CSS = QUIZ_CSS + f"""
    .lm {{ display: flex; flex-direction: column; align-items: center; gap: 26px; }}
    .lm-title {{ font-size: 46px; font-weight: 900; color: #FFFFFF; }}
    .lm-stack {{ display: flex; flex-direction: column-reverse; align-items: center; gap: 14px; width: 100%; }}
    .lm-layer {{ display: flex; align-items: center; gap: 22px; background: #1C2040; border: 3px solid #2B3270;
      border-radius: 20px; padding: 16px 26px; color: #FFFFFF; }}
    .lm-layer.on {{ border-color: {YELLOW}; box-shadow: 0 0 26px rgba(255,200,61,.35); }}
    .lm-layer.on .lm-name {{ color: {YELLOW}; }}
    .lm-layer.dim {{ filter: saturate(.25) brightness(.55); }}
    .lm-num {{ flex: 0 0 auto; width: 58px; height: 58px; border-radius: 50%; background: {YELLOW}; color: {NAVY};
      font-size: 34px; font-weight: 900; display: flex; align-items: center; justify-content: center; }}
    .lm-layer .ico {{ flex: 0 0 auto; color: {YELLOW}; }}
    .lm-name {{ font-size: 42px; font-weight: 900; line-height: 1.1; }}
    .lm-promise {{ font-size: 30px; font-weight: 600; color: #C8D0EA; }}
    .ds {{ display: flex; flex-direction: column; gap: 20px; }}
    .ds-head {{ display: flex; gap: 14px; align-items: center; }}
    .ds-step {{ background: {YELLOW}; color: {NAVY}; font-size: 32px; font-weight: 900; padding: 6px 20px; border-radius: 999px; }}
    .ds-where {{ font-size: 30px; font-weight: 800; color: #C8D0EA; }}
    .ds-cmd {{ padding: 22px 28px; }}
    .ds-line {{ font-family: Menlo, 'SF Mono', monospace; font-size: 36px; line-height: 1.4; color: #FFFFFF;
      white-space: pre-wrap; word-break: break-word; }}
    .ds-prompt {{ color: {YELLOW}; margin-right: .6em; }}
    .ds-cur {{ display: inline-block; width: .6em; height: 1.1em; vertical-align: -0.15em; background: {YELLOW}; }}
    .ds-row {{ display: flex; gap: 20px; align-items: stretch; }}
    .ds-card {{ border-radius: 18px; padding: 16px 22px; }}
    .ds-card-t {{ font-size: 30px; font-weight: 900; margin-bottom: 10px; }}
    .ds-expect {{ flex: 1.6; background: #0B0E1F; border: 3px solid #3DDC97; }}
    .ds-expect .ds-card-t {{ color: #3DDC97; }}
    .ds-term {{ font-family: Menlo, 'SF Mono', monospace; line-height: 1.28; color: #E6EAF5; white-space: pre; overflow: hidden; }}
    .ds-error {{ flex: 1; background: #2A1020; border: 3px solid {RED}; color: #FFFFFF; }}
    .ds-error .ds-card-t {{ color: {RED}; }}
    .ds-err {{ font-family: Menlo, 'SF Mono', monospace; font-size: 28px; color: #FFB3C0; margin-bottom: 8px; }}
    .ds-fix {{ font-size: 30px; font-weight: 800; line-height: 1.3; }}
    .ds-pause {{ align-self: flex-start; background: {YELLOW}; color: {NAVY}; font-size: 34px; font-weight: 900;
      padding: 10px 26px; border-radius: 999px; opacity: 0; }}
    .tall .ds-row, .ds-row.stack {{ flex-direction: column; }}
"""


def layer_map(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    t0, dur = ctx["t0"], ctx["dur"]
    sw, sh = ctx["stage"]
    layers, focus = b["layers"], b.get("focus")
    n = len(layers)
    width = min(sw, 1300)
    rows = []
    for i, layer in enumerate(layers):
        cls = "" if focus is None else (" on" if focus == i + 1 else " dim")
        rows.append(f'<div id="{bid}-l{i}" class="lm-layer{cls}" style="width:{100 - (n - 1 - i) * 5}%">'
                    f'<span class="lm-num">{i + 1}</span>{icon(layer.get("icon", "spark"), 60)}'
                    f'<div><div class="lm-name">{rich(layer["name"])}</div>'
                    f'<div class="lm-promise">{rich(layer.get("promise", ""))}</div></div></div>')
    title = f'<div class="lm-title">{words_html(b["title"])}</div>' if b.get("title") else ""
    body = f'<div id="{bid}-lm" class="lm" style="width:{width}px">{title}<div class="lm-stack">{"".join(rows)}</div></div>'

    reveal = b.get("reveal") or [0.08 + 0.62 * i / max(1, n - 1) for i in range(n)]
    # a map continued across voice lines ("tr": "none") keeps its title still instead of re-revealing it
    js = pop_in_js(f"#{bid} .lm-title .w", t0 + 0.05, stagger=0.06) if title and b.get("tr") != "none" else ""
    for i, frac in enumerate(reveal):
        if frac is None:
            continue
        ti = t0 + dur * float(frac)
        js += (f'tl.fromTo("#{bid}-l{i}", {{ opacity: 0, y: 36 }}, {{ opacity: 1, y: 0, duration: 0.36, '
               f'ease: "back.out(1.4)" }}, {ti:.3f});')
        if float(frac) <= 1:
            ctx["events"].append((ti, "pop"))
    if b.get("collapse"):
        tc = t0 + dur - 0.65
        js += (f'tl.to("#{bid}-lm", {{ scale: 0.18, x: {-0.42 * sw:.0f}, y: {-0.45 * sh:.0f}, opacity: 0, duration: 0.55, '
               f'ease: "power2.in" }}, {tc:.3f});')
        ctx["events"].append((tc, "whoosh"))
    return body, js


def _expect_rows(b: dict) -> tuple[list[str], int]:
    """(html rows, columns) of the "Bạn phải thấy" snippet: literal lines or the real screen of a cast."""
    exp = b["expect"]
    if "cast" in exp:
        t_to = float(exp["t"]) if "t" in exp else None  # default: the screen when the recording ends
        cap = capture(exp["_cast"], t_from=0.0, t_to=t_to, redact=default_redact() + [tuple(p) for p in exp.get("redact", [])],
                      rows=exp.get("rows"), cols=exp.get("cols"))
        rows, cols = cap.states[-1][1], cap.cols
        if not any(text.strip() for text in cap.states[-1][2]):  # e.g. `t` set before the output was printed
            raise ValueError(f"{b['shot']['id']}: 'Bạn phải thấy' is blank: rows {exp.get('rows')} of {exp['cast']} "
                             f"show nothing at t={t_to}; drop `t` (end of the recording) or pick other rows")
    else:
        rows, cols = [esc(line) for line in exp["lines"]], max(len(line) for line in exp["lines"])
    return rows, cols


def _font_for(cols: int, width_px: float) -> int:
    return int(min(30, (width_px - 50) / (cols * CHAR_W_EM)))


def do_step(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    t0, dur = ctx["t0"], ctx["dur"]
    sw, sh = ctx["stage"]
    tall = ctx.get("tall", sh > sw)
    width = sw  # the whole stage: a terminal table needs every pixel to stay >= 28 px (host "none" widens it)
    err = b.get("if_error")
    stacked = tall or not err
    cards = ""
    if b.get("expect"):
        rows, cols = _expect_rows(b)
        font = _font_for(cols, width if stacked else width * 1.6 / 2.6 - 10)
        if font < MIN_EXPECT_PX and not stacked:  # a wide terminal table gets the full width, error card below it
            stacked, font = True, _font_for(cols, width)
        if font < MIN_EXPECT_PX:
            raise ValueError(f"{b['shot']['id']}: 'Bạn phải thấy' is {cols} columns wide, {font}px on screen "
                             f"(< {MIN_EXPECT_PX}px): crop its cols or shorten the lines")
        term = "".join(f"<div>{r or '&nbsp;'}</div>" for r in rows)
        cards += (f'<div id="{bid}-exp" class="ds-card ds-expect"><div class="ds-card-t">✓ {esc(b.get("expect_title", "Bạn phải thấy"))}</div>'
                  f'<div class="ds-term" style="font-size:{font}px">{term}</div></div>')
    if err:
        cards += (f'<div id="{bid}-err" class="ds-card ds-error"><div class="ds-card-t">Nếu lỗi</div>'
                  f'<div class="ds-err">{esc(err["err"])}</div><div class="ds-fix">→ {rich(err["fix"])}</div></div>')
    prompt = b.get("prompt", "$" if b.get("where", "Terminal") == "Terminal" else "❯")
    pause = f'<div id="{bid}-pause" class="ds-pause">⏸ {esc(b.get("pause_text", "TẠM DỪNG · làm xong rồi xem tiếp"))}</div>' if b.get("pause") else ""
    body = f"""
    <div class="ds{' tall' if tall else ''}" style="width:{width:.0f}px">
      <div class="ds-head"><span class="ds-step">{esc(b.get('step', 'LÀM CÙNG'))}</span><span class="ds-where">{esc(b.get('where', 'Terminal'))}</span></div>
      <div id="{bid}-win" class="win ds-cmd"><div class="ds-line"><span class="ds-prompt">{esc(prompt)}</span><span id="{bid}-cmd">{typed_html(b['cmd'])}</span><span id="{bid}-cur" class="ds-cur"></span></div></div>
      <div class="ds-row{' stack' if stacked else ''}">{cards}</div>{pause}
    </div>"""

    js = pop_in_js(f"#{bid} .ds-head > *", t0 + 0.05) + pop_in_js(f"#{bid}-win", t0 + 0.15)
    type_code, t_typed = type_js(f"#{bid}-cmd", len(b["cmd"]), t0 + 0.45, max_dur=max(0.6, dur * 0.3), cps=40)
    js += type_code
    js += (f'tl.to("#{bid}-cur", {{ opacity: 0, duration: 0.01, repeat: {max(1, int((dur - 0.5) / 0.5))}, yoyo: true, '
           f'repeatDelay: 0.49 }}, {t0 + 0.5:.3f});')
    ctx["events"].append((t0 + 0.45, "keys"))
    t_card = min(t_typed + 0.35, t0 + dur * 0.6)
    if b.get("expect"):
        js += pop_in_js(f"#{bid}-exp", t_card)
        ctx["events"].append((t_card, "pop"))
    if err:
        js += pop_in_js(f"#{bid}-err", t_card + 0.7)
        ctx["events"].append((t_card + 0.7, "alert"))
    if b.get("pause"):
        tp = t0 + max(dur * 0.7, t_card - t0 + 1.4)
        js += (f'tl.fromTo("#{bid}-pause", {{ opacity: 0, scale: 0.7 }}, {{ opacity: 1, scale: 1, duration: 0.3, '
               f'ease: "back.out(2)" }}, {tp:.3f});'
               f'tl.to("#{bid}-pause", {{ scale: 1.06, duration: 0.45, yoyo: true, repeat: {max(1, int((t0 + dur - tp) / 0.45) - 1)}, '
               f'ease: "sine.inOut" }}, {tp + 0.3:.3f});')
        ctx["events"].append((tp, "pop"))
    return body, js


COURSE_SCENES = {"layer_map": layer_map, "do_step": do_step, **QUIZ_SCENES}
