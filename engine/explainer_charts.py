"""Animated SVG + HTML data-storytelling charts for explainer_composer (16:9 and 9:16).

Four primitives measured from Capital Case & Ifverse hit explainers:
1. counter_freeze — ticking salary/savings counter that freezes or flashes alert at a phrase cue.
2. dual_curve     — two diverging SVG curves (e.g. Income up vs Savings flat/down) + pin callout.
3. dot_matrix     — 100-dot grid lighting up by category share as the narrator names each expense.
4. split_verdict  — 2-way comparison (left/right in 16:9, top/bottom in 9:16) with cross-out & winner badge.
"""

from __future__ import annotations

from html import escape as esc

BG_CARD = "#222B45"
BORDER = "#3B4A74"
INK_TEXT = "#F8FAFF"
MUTED = "#B6C2E2"
GOLD = "#FFC83D"
CORAL = "#FF6B81"
TEAL = "#4FD1C5"
COBALT = "#6390FF"


def chart_css() -> str:
    return f"""
    .ex-chart {{ position:absolute; inset:0; display:flex; flex-direction:column; justify-content:center;
      align-items:center; padding:44px 68px; box-sizing:border-box; color:{INK_TEXT}; }}
    .ex-chart.vert {{ padding:190px 150px 380px 80px; }}
    .ex-chart.vert .ex-headline {{ font-size:36px; padding:10px 22px; margin-bottom:20px; max-width:830px; }}
    .ex-chart.vert .ex-card {{ padding:28px 30px; max-width:830px; }}
    .ex-chart.vert .ex-cnt-val {{ min-width:460px; height:112px; }}
    .ex-chart.vert .ex-cnt-step {{ font-size:82px; }}
    .ex-chart.vert .ex-pane {{ padding:26px 28px; max-width:830px; }}
    .ex-chart.vert .ex-pane-big {{ font-size:46px; }}
    .ex-chart.vert .ex-pane-sub {{ font-size:28px; }}
    .ex-kicker {{ font-size:29px; font-weight:800; letter-spacing:2px; color:{MUTED}; text-transform:uppercase;
      margin-bottom:14px; }}
    .ex-headline {{ display:inline-block; background:{BG_CARD}; border:3px solid {BORDER}; border-radius:18px;
      padding:12px 32px; font-size:46px; font-weight:900; text-align:center; margin-bottom:26px; line-height:1.2;
      color:{INK_TEXT}; box-shadow:0 12px 32px rgba(20,26,46,.22); }}
    .ex-card {{ background:{BG_CARD}; border:4px solid {BORDER}; border-radius:26px; padding:38px 48px;
      box-shadow:0 22px 54px rgba(20,26,46,.32); }}
    .ex-cnt-wrap {{ display:flex; align-items:center; gap:52px; }}
    .ex-cnt-wrap.vert {{ flex-direction:column; gap:28px; text-align:center; }}
    .ex-cnt-val {{ position:relative; height:136px; min-width:560px; display:flex; align-items:center; }}
    .ex-cnt-step {{ position:absolute; left:0; right:0; font-size:110px; font-weight:900; letter-spacing:-2px;
      opacity:0; white-space:nowrap; }}
    .ex-badge {{ display:inline-block; margin-top:16px; padding:10px 24px; border-radius:14px; font-size:32px;
      font-weight:900; opacity:0; }}
    .ex-split {{ display:flex; gap:36px; width:100%; max-width:1620px; justify-content:center; }}
    .ex-split.vert {{ flex-direction:column; max-width:920px; gap:30px; }}
    .ex-pane {{ flex:1; position:relative; background:{BG_CARD}; border:4px solid {BORDER}; border-radius:24px;
      padding:36px 40px; box-shadow:0 18px 44px rgba(20,26,46,.28); }}
    .ex-pane-tag {{ font-size:29px; font-weight:800; color:{MUTED}; margin-bottom:12px; }}
    .ex-pane-big {{ font-size:58px; font-weight:900; line-height:1.18; margin-bottom:14px; }}
    .ex-pane-sub {{ font-size:31px; font-weight:700; color:{MUTED}; }}
    .ex-stamp {{ position:absolute; right:26px; top:24px; padding:8px 20px; border-radius:12px; font-size:29px;
      font-weight:900; opacity:0; }}
    """


def build_chart(cid: str, spec: dict, W: int, H: int, t0: float, dur: float,
                resolve_at, events: list[tuple[float, str]]) -> tuple[str, str]:
    vertical = H > W
    kind = spec["kind"]
    if kind == "counter_freeze":
        return _counter_freeze(cid, spec, vertical, t0, dur, resolve_at, events)
    if kind == "dual_curve":
        return _dual_curve(cid, spec, W, H, vertical, t0, dur, resolve_at, events)
    if kind == "dot_matrix":
        return _dot_matrix(cid, spec, vertical, t0, dur, resolve_at, events)
    if kind == "split_verdict":
        return _split_verdict(cid, spec, vertical, t0, dur, resolve_at, events)
    raise ValueError(f"Unknown explainer chart kind: {kind!r}")


def _counter_freeze(cid: str, spec: dict, vertical: bool, t0: float, dur: float,
                    resolve_at, events: list[tuple[float, str]]) -> tuple[str, str]:
    steps: list[str] = spec["steps"]
    freeze_idx = int(spec.get("freeze_idx", len(steps) - 1))
    t_freeze = t0 + resolve_at(spec.get("freeze_at", dur * 0.56))
    span = max(0.45, t_freeze - (t0 + 0.16))
    dt = span / max(1, len(steps) - 1)
    spans_html, js = [], ""
    for i, val in enumerate(steps):
        col = CORAL if (i >= freeze_idx and spec.get("tone") == "danger") else (GOLD if i >= freeze_idx else TEAL)
        init_op = "opacity:1;" if i == 0 else ""
        spans_html.append(f'<span id="{cid}-s{i}" class="ex-cnt-step" style="color:{col};{init_op}">{esc(val)}</span>')
        ti = t0 + 0.16 + i * dt
        if i > 0:
            js += f'tl.set("#{cid}-s{i - 1}", {{opacity:0}}, {ti:.3f});tl.set("#{cid}-s{i}", {{opacity:1}}, {ti:.3f});'
            if i in (1, len(steps) // 2, len(steps) - 1):
                events.append((ti, "tick"))
    badge_bg = CORAL if spec.get("tone") == "danger" else GOLD
    badge_fg = "#111427"
    badge = (f'<div id="{cid}-bdg" class="ex-badge" style="background:{badge_bg};color:{badge_fg}">'
             f'{esc(spec.get("badge", "ĐÓNG BĂNG"))}</div>')
    js += (f'tl.fromTo("#{cid}-bdg", {{opacity:0, scale:1.28}}, {{opacity:1, scale:1, duration:0.30, '
           f'ease:"back.out(2.2)", immediateRender:false}}, {t_freeze + 0.06:.3f});')
    events.append((t_freeze + 0.06, "alert" if spec.get("tone") == "danger" else "pop"))
    vcls = " vert" if vertical else ""
    align = "justify-content:center;" if vertical else ""
    html = f"""<div class="ex-chart{vcls}">
      <div id="{cid}-box" class="ex-card ex-cnt-wrap{vcls}">
        <div>
          <div class="ex-kicker">{esc(spec.get("kicker", "THU NHẬP / THÁNG"))}</div>
          <div class="ex-cnt-val" style="{align}">{''.join(spans_html)}</div>
          {badge}
        </div>
      </div>
    </div>"""
    return html, js


def _dual_curve(cid: str, spec: dict, W: int, H: int, vertical: bool, t0: float, dur: float,
                resolve_at, events: list[tuple[float, str]]) -> tuple[str, str]:
    sw, sh = (760, 560) if vertical else (1360, 580)
    pa = spec.get("path_a", "M 90 485 C 380 445, 680 270, 1240 105")
    pb = spec.get("path_b", "M 90 485 C 380 455, 680 450, 1240 500")
    if vertical:
        pa = spec.get("path_a_v", "M 65 470 C 240 430, 430 260, 700 105")
        pb = spec.get("path_b_v", "M 65 470 C 240 445, 430 440, 700 485")
    t_b = t0 + resolve_at(spec.get("b_at", dur * 0.35))
    t_pin = t0 + resolve_at(spec.get("pin_at", dur * 0.56))
    ax_x2, ax_y = sw - 50, sh - 60
    pin_x, pin_y = (450, 380) if vertical else (860, 395)
    vcls = " vert" if vertical else ""
    html = f"""<div class="ex-chart{vcls}">
      <div class="ex-headline">{esc(spec.get("title", "Thu nhập tăng vọt · Tiền giữ lại đi ngang"))}</div>
      <div class="ex-card" style="padding:26px 34px">
        <svg viewBox="0 0 {sw} {sh}" width="{sw}" height="{sh}">
          <line x1="70" y1="{ax_y}" x2="{ax_x2}" y2="{ax_y}" stroke="{BORDER}" stroke-width="4"/>
          <line x1="70" y1="55" x2="70" y2="{ax_y}" stroke="{BORDER}" stroke-width="4"/>
          <path id="{cid}-ca" d="{pa}" fill="none" stroke="{COBALT}" stroke-width="11" stroke-linecap="round"
            stroke-dasharray="1800" stroke-dashoffset="1800"/>
          <path id="{cid}-cb" d="{pb}" fill="none" stroke="{CORAL}" stroke-width="11" stroke-linecap="round"
            stroke-dasharray="1800" stroke-dashoffset="1800"/>
          <text id="{cid}-la" x="{ax_x2 - 340}" y="92" fill="{COBALT}" font-size="34" font-weight="900">{esc(spec.get("label_a", "Lương: 12tr → 30tr"))}</text>
          <g id="{cid}-pin" opacity="0">
            <circle cx="{pin_x}" cy="{pin_y + 85}" r="13" fill="{GOLD}"/>
            <rect x="{pin_x - 215}" y="{pin_y - 10}" width="430" height="62" rx="14" fill="{GOLD}"/>
            <text x="{pin_x}" y="{pin_y + 32}" text-anchor="middle" fill="#111427" font-size="30" font-weight="900">{esc(spec.get("pin_text", "Cuối tháng: 0 đồng"))}</text>
          </g>
        </svg>
      </div>
    </div>"""
    js = (f'tl.to("#{cid}-ca", {{strokeDashoffset:0, duration:{max(0.5, (t_b - t0) * 0.8):.2f}, ease:"power2.out"}}, {t0 + 0.08:.3f});'
          f'tl.to("#{cid}-cb", {{strokeDashoffset:0, duration:0.75, ease:"power2.out"}}, {t_b:.3f});'
          f'tl.fromTo("#{cid}-pin", {{opacity:0, scale:0.85}}, {{opacity:1, scale:1, duration:0.28, ease:"back.out(2)"}}, {t_pin:.3f});')
    events.extend([(t0 + 0.14, "whoosh"), (t_b, "pop"), (t_pin, "alert")])
    return html, js


def _dot_matrix(cid: str, spec: dict, vertical: bool, t0: float, dur: float,
                resolve_at, events: list[tuple[float, str]]) -> tuple[str, str]:
    groups = spec.get("groups", [
        {"n": 40, "color": COBALT, "label": "40% Nhà mới & hóa đơn", "at": 0.10},
        {"n": 30, "color": GOLD, "label": "30% Ăn ngoài & cà phê", "at": 0.34},
        {"n": 30, "color": CORAL, "label": "30% Kỳ trả góp cố định", "at": 0.56},
    ])
    cols = 10
    cell = 52 if vertical else 46
    gw = cols * cell + 20
    dots, legend, idx, js = [], [], 0, ""
    for gi, g in enumerate(groups):
        tg = t0 + resolve_at(g.get("at", (gi + 0.3) * dur / (len(groups) + 1)))
        cls = f"{cid}-g{gi}"
        for _ in range(int(g["n"])):
            if idx >= 100:
                break
            r, c = divmod(idx, cols)
            cx, cy = 26 + c * cell, 26 + r * cell
            dots.append(f'<circle class="{cls}" cx="{cx}" cy="{cy}" r="15" fill="#323F63" data-col="{g["color"]}"/>')
            idx += 1
        legend.append(f'<div id="{cls}-lg" style="font-size:33px;font-weight:800;margin:12px 0;opacity:0">'
                      f'<span style="display:inline-block;width:24px;height:24px;border-radius:6px;background:{g["color"]};margin-right:14px"></span>'
                      f'{esc(g["label"])}</div>')
        js += (f'tl.to(".{cls}", {{fill:"{g["color"]}", duration:0.24, stagger:0.005}}, {tg:.3f});'
               f'tl.to("#{cls}-lg", {{opacity:1, duration:0.22}}, {tg:.3f});')
        events.append((tg, "pop"))
    zero_t = t0 + dur * 0.68
    legend.append(f'<div id="{cid}-z" style="font-size:36px;font-weight:900;color:{CORAL};margin-top:20px;opacity:0">'
                  f'→ Còn dư: 0 đồng</div>')
    js += f'tl.fromTo("#{cid}-z", {{opacity:0, x:-16}}, {{opacity:1, x:0, duration:0.26}}, {zero_t:.3f});'
    events.append((zero_t, "alert"))
    wrap_style = "display:flex;flex-direction:column;gap:22px;align-items:center" if vertical else "display:flex;gap:54px;align-items:center"
    vcls = " vert" if vertical else ""
    html = f"""<div class="ex-chart{vcls}">
      <div class="ex-headline">{esc(spec.get("title", "100 chấm = 30 triệu tiền lương"))}</div>
      <div class="ex-card" style="{wrap_style}">
        <svg viewBox="0 0 {gw} {gw}" width="{gw}" height="{gw}">{''.join(dots)}</svg>
        <div>{''.join(legend)}</div>
      </div>
    </div>"""
    return html, js


def _split_verdict(cid: str, spec: dict, vertical: bool, t0: float, dur: float,
                   resolve_at, events: list[tuple[float, str]]) -> tuple[str, str]:
    a, b = spec["a"], spec["b"]
    tb = t0 + resolve_at(spec.get("b_at", dur * 0.36))
    ts = t0 + resolve_at(spec.get("stamp_at", dur * 0.60))
    vcls = " vert" if vertical else ""
    html = f"""<div class="ex-chart{vcls}">
      <div class="ex-headline">{esc(spec.get("title", "Hai cách xài lương 30 triệu"))}</div>
      <div class="ex-split{vcls}">
        <div id="{cid}-pa" class="ex-pane">
          <div class="ex-pane-tag">{esc(a.get("tag", "CÁCH CŨ"))}</div>
          <div class="ex-pane-big" style="color:{CORAL}">{esc(a["big"])}</div>
          <div class="ex-pane-sub">{esc(a.get("sub", ""))}</div>
          <div id="{cid}-sa" class="ex-stamp" style="background:{CORAL};color:#111427">✗ TRẮNG TAY</div>
        </div>
        <div id="{cid}-pb" class="ex-pane" style="border-color:{GOLD};opacity:0">
          <div class="ex-pane-tag">{esc(b.get("tag", "TÁCH NGAY KHI LƯƠNG VỀ"))}</div>
          <div class="ex-pane-big" style="color:{GOLD}">{esc(b["big"])}</div>
          <div class="ex-pane-sub">{esc(b.get("sub", ""))}</div>
          <div id="{cid}-sb" class="ex-stamp" style="background:{GOLD};color:#111427">✓ DƯ 6 TRIỆU</div>
        </div>
      </div>
    </div>"""
    js = (f'tl.fromTo("#{cid}-pb", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.32}}, {tb:.3f});'
          f'tl.to("#{cid}-sa", {{opacity:1, duration:0.20}}, {max(t0 + 0.2, tb - 0.12):.3f});'
          f'tl.fromTo("#{cid}-sb", {{opacity:0, scale:1.25}}, {{opacity:1, scale:1, duration:0.28, ease:"back.out(2)"}}, {ts:.3f});')
    events.extend([(t0 + 0.12, "pop"), (tb, "pop"), (ts, "tick")])
    return html, js
