"""Graphic beat scenes: kinetic headline, chapter card, big counting number, flow diagram,
checklist / poll, KPI scoreboard, retention drop chart, micro-motion demo trio.

Same contract as the screen scenes: `build(bid, beat, ctx) -> (html, js)`, absolute times.
"""

from __future__ import annotations

from motion_kit import (
    counter_html,
    counter_js,
    esc,
    icon,
    pop_in_js,
    rich,
    stamp_js,
    words_html,
)


def kinetic(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Headline revealed word by word; [[x]] yellow, {{x}} red; optional kicker chip + big side number."""
    t0, dur = ctx["t0"], ctx["dur"]
    size = b.get("size", "l")
    kicker = f'<div class="kicker">{rich(b["kicker"])}</div>' if b.get("kicker") else ""
    big = f'<div id="{bid}-big" class="kin-big">{esc(b["big"])}</div>' if b.get("big") else ""
    lines = "".join(f'<div class="kin-line">{words_html(ln)}</div>' for ln in b["lines"])
    body = f"""
    <div class="kin kin-{size} align-{b.get('align', 'left')}">
      {kicker}<div class="kin-text">{lines}</div>{big}
    </div>"""
    n_words = sum(len(ln.split()) for ln in b["lines"])
    reveal = min(dur * 0.55, 0.28 * n_words)
    js = pop_in_js(f"#{bid} .kicker", t0 + 0.05) if b.get("kicker") else ""
    js += (
        f'tl.fromTo("#{bid} .w", {{ opacity: 0, y: 34 }}, {{ opacity: 1, y: 0, duration: 0.3, '
        f'stagger: {reveal / max(1, n_words):.3f}, ease: "back.out(1.7)" }}, {t0 + 0.15:.3f});'
    )
    if any("[[" in ln or "{{" in ln for ln in b["lines"]):
        js += f'tl.fromTo("#{bid} .hl, #{bid} .hl-bad", {{ backgroundSize: "0% 100%" }}, {{ backgroundSize: "100% 100%", duration: 0.35 }}, {t0 + 0.2 + reveal:.3f});'
    if b.get("big"):
        js += stamp_js(f"#{bid}-big", t0 + 0.3 + reveal * 0.7)
        ctx["events"].append((t0 + 0.3 + reveal * 0.7, "pop"))
    return body, js


def chapter(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Full-bleed chapter card: giant step number slams in, title words follow, a line sweeps under."""
    t0 = ctx["t0"]
    body = f"""
    <div class="chap">
      <div id="{bid}-num" class="chap-num">{esc(b['num'])}</div>
      <div class="chap-title">{words_html(b['title'])}</div>
      <div id="{bid}-rule" class="chap-rule"></div>
      {f'<div class="chap-sub">{rich(b["sub"])}</div>' if b.get('sub') else ''}
    </div>"""
    js = f'tl.fromTo("#{bid}-num", {{ opacity: 0, scale: 2.6 }}, {{ opacity: 1, scale: 1, duration: 0.32, ease: "power4.in" }}, {t0 + 0.05:.3f});'
    js += f'tl.fromTo("#{bid} .w", {{ opacity: 0, x: -40 }}, {{ opacity: 1, x: 0, duration: 0.3, stagger: 0.07, ease: "power3.out" }}, {t0 + 0.35:.3f});'
    js += f'tl.fromTo("#{bid}-rule", {{ width: 0 }}, {{ width: 520, duration: 0.5, ease: "power2.out" }}, {t0 + 0.55:.3f});'
    js += pop_in_js(f"#{bid} .chap-sub", t0 + 0.8) if b.get("sub") else ""
    ctx["events"].append((t0 + 0.3, "pop"))
    return body, js


def big_number(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Huge number that counts through `steps`, with icon, label and a tone colour (good/bad/neutral)."""
    t0, dur = ctx["t0"], ctx["dur"]
    steps = b["steps"]
    tone = b.get("tone", "neutral")
    body = f"""
    <div class="bign tone-{tone}">
      <div class="bign-ico">{icon(b.get('icon', 'clock'), 120)}</div>
      <div class="bign-col"><div class="bign-label">{rich(b.get('label', ''))}</div>
        <div class="bign-num">{counter_html(f"{bid}-n", steps, "bign-val")}</div>
        <div class="bign-sub">{rich(b.get('sub', ''))}</div></div>
    </div>"""
    run = dur * float(b.get("run", 0.6))
    js = pop_in_js(f"#{bid} .bign-ico, #{bid} .bign-label", t0 + 0.05, stagger=0.1)
    js += counter_js(f"{bid}-n", len(steps), t0 + 0.25, run)
    js += f'tl.to("#{bid} .bign-ico", {{ rotation: 360, duration: {run:.2f}, ease: "none" }}, {t0 + 0.25:.3f});' if b.get("spin") else ""
    js += f'tl.fromTo("#{bid} .bign-num", {{ scale: 1.25 }}, {{ scale: 1, duration: 0.35, ease: "back.out(3)" }}, {t0 + 0.25 + run:.3f});'
    js += pop_in_js(f"#{bid} .bign-sub", t0 + 0.4 + run)
    ctx["events"].append((t0 + 0.25 + run, "tick"))
    return body, js


def flow(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Icon nodes joined by arrows; nodes pop in order and a glowing packet travels along the line."""
    t0, dur = ctx["t0"], ctx["dur"]
    nodes = b["nodes"]
    parts = []
    for i, n in enumerate(nodes):
        if i:
            parts.append(f'<div class="fl-arrow"><div id="{bid}-a{i}" class="fl-arrow-fill"></div></div>')
        hot = " fl-hot" if n.get("hot") else ""
        parts.append(
            f'<div id="{bid}-n{i}" class="fl-node{hot}">{icon(n.get("icon", "spark"), 72)}'
            f'<div class="fl-lbl">{esc(n["label"])}</div><div class="fl-sub">{rich(n.get("sub", ""))}</div></div>'
        )
    body = f'<div class="flow-row">{"".join(parts)}</div>'
    if b.get("title"):
        body = f'<div class="flow-col"><div class="kin-m-title">{words_html(b["title"])}</div>{body}</div>'
    each = dur * 0.7 / max(1, len(nodes))
    js = pop_in_js(f"#{bid} .w", t0 + 0.05, stagger=0.06) if b.get("title") else ""
    for i in range(len(nodes)):
        ti = t0 + 0.2 + each * i
        js += pop_in_js(f"#{bid}-n{i}", ti)
        ctx["events"].append((ti, "pop"))
        if i:
            js += f'tl.fromTo("#{bid}-a{i}", {{ width: "0%" }}, {{ width: "100%", duration: {each * 0.8:.2f} }}, {ti - each * 0.8:.3f});'
    return body, js


def checklist(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Rows tick (✓), cross (✗) or number in as the voice lists them; `poll` mode adds a hovering cursor."""
    t0, dur = ctx["t0"], ctx["dur"]
    items = b["items"]
    rows = []
    for i, it in enumerate(items):
        ok = it.get("ok")
        mark = "✓" if ok is True else ("✗" if ok is False else str(i + 1))
        cls = "ok" if ok is True else ("bad" if ok is False else "num")
        rows.append(f'<div id="{bid}-i{i}" class="ck-row ck-{cls}"><span class="ck-mark">{mark}</span><span>{rich(it["t"])}</span></div>')
    title = f'<div class="ck-title">{rich(b["title"])}</div>' if b.get("title") else ""
    body = f'<div class="ck tone-{b.get("tone", "neutral")}">{title}<div class="ck-list">{"".join(rows)}</div></div>'
    js = pop_in_js(f"#{bid} .ck-title", t0 + 0.05) if b.get("title") else ""
    each = dur * 0.75 / max(1, len(items))
    for i, it in enumerate(items):
        ti = t0 + 0.3 + each * i
        js += pop_in_js(f"#{bid}-i{i}", ti, y=20)
        js += f'tl.fromTo("#{bid}-i{i} .ck-mark", {{ scale: 0 }}, {{ scale: 1, duration: 0.3, ease: "back.out(3)" }}, {ti + 0.15:.3f});'
        ctx["events"].append((ti + 0.15, "alert" if it.get("ok") is False else "pop"))
        if b.get("poll"):
            js += f'tl.to("#{bid}-i{i}", {{ borderColor: "#FFC83D", scale: 1.03, duration: 0.2, yoyo: true, repeat: 1 }}, {ti + 0.4:.3f});'
    return body, js


def kpi(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Scoreboard of 2–3 cards whose values count through their steps one card after another."""
    t0, dur = ctx["t0"], ctx["dur"]
    items = b["items"]
    max_chars = max((len(str(s)) for it in items for s in it["steps"]), default=4)
    budget_px = 580 if len(items) <= 2 else 390
    val_px = max(54, min(96, int(budget_px / max(1.0, 0.61 * max_chars))))
    val_style = f' style="font-size:{val_px}px"' if val_px < 96 else ""
    cards = "".join(
        f'<div id="{bid}-k{i}" class="kpi-card"><div class="kpi-lbl">{rich(it["label"])}</div>'
        f'<div class="kpi-val"{val_style}>{counter_html(f"{bid}-v{i}", it["steps"], "kpi-num")}</div>'
        f'<div class="kpi-sub">{rich(it.get("sub", ""))}</div></div>'
        for i, it in enumerate(items)
    )
    title = f'<div class="kin-m-title">{words_html(b["title"])}</div>' if b.get("title") else ""
    body = f'<div class="kpi-col">{title}<div class="kpi-row">{cards}</div></div>'
    js = pop_in_js(f"#{bid} .w", t0 + 0.05, stagger=0.06) if b.get("title") else ""
    each = dur * 0.8 / max(1, len(items))
    for i, it in enumerate(items):
        ti = t0 + 0.25 + each * i
        js += pop_in_js(f"#{bid}-k{i}", ti)
        js += counter_js(f"{bid}-v{i}", len(it["steps"]), ti + 0.15, each * 0.6)
        ctx["events"].append((ti + 0.15 + each * 0.6, "tick"))
    return body, js


def retention(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Audience-retention line drawn left to right that cliffs right after the 3-second mark."""
    t0, dur = ctx["t0"], ctx["dur"]
    path = "M 0 40 L 260 52 L 300 60 L 340 250 L 420 300 L 900 330"
    body = f"""
    <div class="ret">
      <div class="ret-title">{words_html(b.get('title', 'Người xem còn lại'))}</div>
      <svg class="ret-svg" viewBox="-20 0 940 380" width="1100" height="440">
        <line x1="0" y1="360" x2="900" y2="360" stroke="#2B3270" stroke-width="4"/>
        <line id="{bid}-mk" x1="300" y1="0" x2="300" y2="360" stroke="#FFC83D" stroke-width="4" stroke-dasharray="12 10"/>
        <text x="312" y="34" fill="#FFC83D" font-size="34" font-weight="900">{esc(b.get('mark', '3 giây đứng im'))}</text>
        <path id="{bid}-line" d="{path}" fill="none" stroke="#FF5C77" stroke-width="12" stroke-linecap="round"
          stroke-dasharray="1400" stroke-dashoffset="1400"/>
      </svg>
      <div id="{bid}-drop" class="ret-drop">{rich(b.get('drop', '{{−60%}} người xem'))}</div>
    </div>"""
    js = pop_in_js(f"#{bid} .w", t0 + 0.05, stagger=0.06)
    js += f'tl.to("#{bid}-line", {{ strokeDashoffset: 0, duration: {dur * 0.6:.2f}, ease: "power1.in" }}, {t0 + 0.3:.3f});'
    js += pop_in_js(f"#{bid}-drop", t0 + 0.4 + dur * 0.55)
    ctx["events"].append((t0 + 0.4 + dur * 0.55, "alert"))
    return body, js


def demo3(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Three mini cards each performing the micro-motion they name: cursor slide, number jump, button glow."""
    t0, dur = ctx["t0"], ctx["dur"]
    labels = b.get("items", ["Con trỏ trượt", "Số nhảy", "Nút bật sáng"])
    nums = ["0", "12", "48", "97", "100"]
    body = f"""
    <div class="demo3">
      <div id="{bid}-d0" class="d3-card"><div class="d3-stage"><div id="{bid}-cur" class="d3-cur">{icon('cursor', 60, '#FFFFFF')}</div></div><div class="d3-lbl">{esc(labels[0])}</div></div>
      <div id="{bid}-d1" class="d3-card"><div class="d3-stage">{counter_html(f"{bid}-num", nums, "d3-num")}</div><div class="d3-lbl">{esc(labels[1])}</div></div>
      <div id="{bid}-d2" class="d3-card"><div class="d3-stage"><div id="{bid}-btn" class="d3-btn">BẤM</div></div><div class="d3-lbl">{esc(labels[2])}</div></div>
    </div>"""
    seg = dur / 3.2
    js = pop_in_js(f"#{bid}-d0", t0 + 0.05)
    js += f'tl.fromTo("#{bid}-cur", {{ x: -110, y: 30 }}, {{ x: 110, y: -20, duration: {seg:.2f}, ease: "power2.inOut" }}, {t0 + 0.2:.3f});'
    js += pop_in_js(f"#{bid}-d1", t0 + seg)
    js += counter_js(f"{bid}-num", len(nums), t0 + seg + 0.2, seg)
    js += pop_in_js(f"#{bid}-d2", t0 + seg * 2)
    js += f'tl.to("#{bid}-btn", {{ boxShadow: "0 0 46px 10px #FFC83D", scale: 1.12, duration: 0.3, yoyo: true, repeat: 3 }}, {t0 + seg * 2 + 0.25:.3f});'
    for k in range(3):
        ctx["events"].append((t0 + 0.05 + seg * k, "pop"))
    return body, js


GRAPHIC_SCENES = {
    "kinetic": kinetic,
    "chapter": chapter,
    "big_number": big_number,
    "flow": flow,
    "checklist": checklist,
    "kpi": kpi,
    "retention": retention,
    "demo3": demo3,
}
