"""Simulated-screen beat scenes: chat with Claude, terminal, code edit, export dialog, NLE timeline,
video player, phone, browser, file list, snapshot grid.

Everything is drawn in HTML (large readable type) but animated like real work: characters get
typed, commands print output, the cursor travels and clicks. Each builder has the signature
`build(bid, beat, ctx) -> (html, js)` where ctx carries t0 (absolute beat start), dur and fit().
"""

from __future__ import annotations

from motion_kit import (
    counter_html,
    counter_js,
    cursor_html,
    cursor_move_js,
    esc,
    icon,
    pop_in_js,
    press_js,
    rich,
    stamp_js,
    type_js,
    typed_html,
    window_bar,
)


def chat(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Prompt typed into "Nhắn cho Claude…", cursor clicks send, reply bubble answers."""
    t0, dur = ctx["t0"], ctx["dur"]
    w, h = 1200, 600
    prompt, reply = b["prompt"], b.get("reply", "")
    reply_cls = "reply-ok" if b.get("reply_ok", True) else "reply-bad"
    reply_html = (
        f'<div id="{bid}-rep" class="bubble-ai {reply_cls}"><span class="ai-badge">✳ Claude</span>{rich(reply)}</div>'
        if reply else ""
    )
    stamp = f'<div id="{bid}-stamp" class="stamp-bad">{esc(b["stamp"])}</div>' if b.get("stamp") else ""
    body = f"""
    <div class="win chat-win" style="{ctx['fit'](w, h)}">
      {window_bar('Claude')}
      <div class="chat-log">
        <div id="{bid}-usr" class="bubble-user">{esc(prompt)}</div>
        <div id="{bid}-dots" class="typing-dots"><i></i><i></i><i></i></div>
        {reply_html}
      </div>
      <div class="chat-input"><div id="{bid}-in" class="chat-text">{typed_html(prompt)}</div>
        <span class="ph">Nhắn cho Claude…</span>
        <div id="{bid}-send" class="send-btn">↑</div></div>
      {cursor_html(f"{bid}-cur", 760, 640)}
      {stamp}
    </div>"""
    # Fast enough that the reply lands inside short beats: typing <= 32% of the beat.
    js, t_typed = type_js(f"#{bid}-in", len(prompt), t0 + 0.25, max_dur=max(0.8, dur * 0.32), cps=48)
    js += f'tl.set("#{bid} .ph", {{ display: "none" }}, {t0 + 0.25:.3f});'
    ctx["events"].append((t0 + 0.25, "keys"))
    t_send = t_typed + 0.25
    js += cursor_move_js(f"{bid}-cur", 1108 - 760, 500 - 640, t_typed - 0.15, dur=0.35, click=True)
    ctx["events"].append((t_send, "click"))
    js += press_js(f"#{bid}-send", t_send)
    js += f'tl.set("#{bid}-in .ch", {{ opacity: 0 }}, {t_send + 0.1:.3f});'
    js += pop_in_js(f"#{bid}-usr", t_send + 0.1)
    if reply:
        js += f'tl.set("#{bid}-dots", {{ display: "flex" }}, {t_send + 0.2:.3f});'
        js += f'tl.set("#{bid}-dots", {{ display: "none" }}, {t_send + 0.5:.3f});'
        js += pop_in_js(f"#{bid}-rep", t_send + 0.5)
        ctx["events"].append((t_send + 0.5, "pop"))
    if b.get("stamp"):
        js += stamp_js(f"#{bid}-stamp", min(t0 + dur - 0.6, t_send + 0.9))
    return body, js


def terminal(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Commands typed after a prompt, output lines printed; supports ok / err / warn / prog lines."""
    t0, dur = ctx["t0"], ctx["dur"]
    lines = b["lines"]
    w = 1200
    h = max(380, 150 + 74 * len(lines))
    rows, js = [], ""
    n_cmd = sum(1 for ln in lines if ln["k"] == "cmd")
    budget = dur * 0.8
    per_cmd = budget / max(1, n_cmd + 0.6 * (len(lines) - n_cmd))
    t = t0 + 0.3
    for i, ln in enumerate(lines):
        rid = f"{bid}-l{i}"
        kind, text = ln["k"], ln["t"]
        if kind == "cmd":
            rows.append(f'<div id="{rid}" class="t-row t-cmd"><span class="t-ps">$</span><span class="t-txt">{typed_html(text)}</span></div>')
            js += f'tl.set("#{rid}", {{ opacity: 1 }}, {t:.3f});'
            ctx["events"].append((t, "keys"))
            line_js, t = type_js(f"#{rid}", len(text), t, max_dur=per_cmd * 0.75, cps=38)
            js += line_js
            t += 0.2
        elif kind == "prog":
            steps = [f"[{'█' * k}{'░' * (10 - k)}] {k * 10}%" for k in range(11)]
            rows.append(f'<div id="{rid}" class="t-row t-out">{counter_html(f"{rid}-c", steps, "t-prog")} {esc(text)}</div>')
            js += f'tl.set("#{rid}", {{ opacity: 1 }}, {t:.3f});' + counter_js(f"{rid}-c", len(steps), t, per_cmd * 1.2)
            t += per_cmd * 1.2 + 0.15
        else:
            mark = {"ok": "✓ ", "err": "✗ ", "warn": "! ", "out": ""}[kind]
            rows.append(f'<div id="{rid}" class="t-row t-{kind}">{esc(mark)}{rich(text)}</div>')
            js += f'tl.set("#{rid}", {{ opacity: 1 }}, {t:.3f});'
            if kind == "err":
                js += f'tl.fromTo("#{rid}", {{ x: -10 }}, {{ x: 0, duration: 0.3, ease: "elastic.out(1, 0.3)" }}, {t:.3f});'
            t += per_cmd * 0.6
    body = f"""
    <div class="win term-win" style="{ctx['fit'](w, h)}">
      {window_bar(b.get('title', 'zsh — claude-code'))}
      <div class="t-body">{''.join(rows)}</div>
    </div>"""
    return body, js


def code_edit(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Editor with numbered lines; either types every line, or edits one token (old struck, new typed)."""
    t0, dur = ctx["t0"], ctx["dur"]
    lines, edit = b["lines"], b.get("edit")
    with_preview = bool(b.get("preview"))
    w = 1300 if with_preview else 1200
    h = max(400, 150 + 66 * len(lines))
    rows, js = [], ""
    type_all = b.get("type_all", False)
    t = t0 + 0.3
    for i, ln in enumerate(lines):
        rid = f"{bid}-c{i}"
        if edit and edit["line"] == i:
            pre, post = ln.split(edit["old"], 1)
            content = (
                f'{esc(pre)}<span id="{bid}-old" class="tok-old">{esc(edit["old"])}</span>'
                f'<span id="{bid}-new" class="tok-new">{typed_html(edit["new"])}</span>{esc(post)}'
            )
        else:
            content = typed_html(ln) if type_all else esc(ln)
        rows.append(f'<div id="{rid}" class="c-row"><span class="c-no">{i + 1}</span><span class="c-txt">{content}</span></div>')
        if type_all:
            line_js, t = type_js(f"#{rid}", len(ln), t, max_dur=dur * 0.7 / max(1, len(lines)), cps=40)
            js += line_js
    if edit:
        te = t0 + dur * float(edit.get("at", 0.35))
        js += f'tl.to("#{bid}-c{edit["line"]}", {{ backgroundColor: "rgba(255,200,61,0.16)", duration: 0.25 }}, {te - 0.3:.3f});'
        js += f'tl.to("#{bid}-old", {{ textDecoration: "line-through", color: "#FF5C77", duration: 0.01 }}, {te:.3f});'
        js += f'tl.to("#{bid}-old", {{ opacity: 0, width: 0, duration: 0.25 }}, {te + 0.35:.3f});'
        line_js, t_done = type_js(f"#{bid}-new", len(edit["new"]), te + 0.45, max_dur=0.9)
        js += line_js
        js += f'tl.set("#{bid}-saved", {{ display: "inline-block" }}, {t_done + 0.25:.3f});'
        js += pop_in_js(f"#{bid}-saved", t_done + 0.25)
        ctx["events"].append((t_done + 0.25, "pop"))
    preview = ""
    if with_preview:
        p = b["preview"]
        preview = f"""
        <div class="pv-pane"><div class="pv-tag">● LIVE PREVIEW</div>
          <div class="pv-box"><div id="{bid}-pv0" class="pv-state">{rich(p['from'])}</div>
          <div id="{bid}-pv1" class="pv-state pv-new" style="display:none">{rich(p['to'])}</div></div>
          <div class="pv-zero">⚡ 0,0 giây chờ</div></div>"""
        if edit:
            js += f'tl.set("#{bid}-pv0", {{ display: "none" }}, {t_done + 0.3:.3f});'
            js += f'tl.set("#{bid}-pv1", {{ display: "flex" }}, {t_done + 0.3:.3f});'
            js += pop_in_js(f"#{bid}-pv1", t_done + 0.3)
    body = f"""
    <div class="code-wrap" style="{ctx['fit'](w, h)}">
      <div class="win code-win">
        {window_bar(b.get('file', 'episode.json'))}
        <div class="c-body">{''.join(rows)}</div>
        <div id="{bid}-saved" class="saved-chip" style="display:none">✓ Đã lưu</div>
      </div>{preview}
    </div>"""
    return body, js


def export(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Video-editor export dialog: progress crawls, percent counts, then stalls or finishes; optional toast."""
    t0, dur = ctx["t0"], ctx["dur"]
    w, h = 1150, 520
    steps = b.get("steps", ["0%", "18%", "41%", "63%", "82%", "94%", "97%", "98%", "99%"])
    target = float(steps[-1].rstrip("%"))
    toast = b.get("toast")
    toast_html = f'<div id="{bid}-toast" class="toast-bad">⚠ {rich(toast)}</div>' if toast else ""
    done = f'<div id="{bid}-done" class="done-chip">✓ {esc(b["done"])}</div>' if b.get("done") else ""
    body = f"""
    <div class="win export-win" style="{ctx['fit'](w, h)}">
      {window_bar('Xuất video · ' + b.get('file', 'BAI_HUONG_DAN_FINAL.mp4'))}
      <div class="ex-row"><div class="ex-label">Đang xuất…</div><div class="ex-eta">{esc(b.get('eta', 'Còn khoảng 8 phút'))}</div></div>
      <div class="ex-shell"><div id="{bid}-bar" class="ex-fill"></div></div>
      <div class="ex-pct">{counter_html(f"{bid}-pct", steps, "ex-num")}</div>
      {done}{toast_html}
    </div>"""
    run = dur * float(b.get("run", 0.62))
    js = f'tl.fromTo("#{bid}-bar", {{ width: "0%" }}, {{ width: "{target}%", duration: {run:.2f}, ease: "power1.out" }}, {t0 + 0.2:.3f});'
    js += counter_js(f"{bid}-pct", len(steps), t0 + 0.2, run)
    if b.get("done"):
        js += pop_in_js(f"#{bid}-done", t0 + 0.3 + run)
        ctx["events"].append((t0 + 0.3 + run, "tick"))
    if toast:
        tt = t0 + min(dur - 0.8, 0.45 + run)
        js += f'tl.fromTo("#{bid}-toast", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)" }}, {tt:.3f});'
        ctx["events"].append((tt, "alert"))
    return body, js


def timeline(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """NLE timeline: labelled tracks with clips (percent positions), moving playhead, callout marks."""
    t0, dur = ctx["t0"], ctx["dur"]
    w = 1300
    tracks = b["tracks"]
    h = 170 + 104 * len(tracks)
    rows, js = [], ""
    if b.get("marks"):
        h += 64
    for ti, tr in enumerate(tracks):
        clips = "".join(
            f'<div id="{bid}-k{ti}-{ci}" class="clip {c[3] if len(c) > 3 else ""}" '
            f'style="left:{c[0]}%;width:{c[1]}%;background:{tr.get("color", "#2D5BFF")}">{rich(c[2]) if len(c) > 2 else ""}</div>'
            for ci, c in enumerate(tr.get("clips", []))
        )
        gaps = "".join(
            f'<div id="{bid}-m{ti}-{gi}" class="mute-gap" style="left:{g[0]}%;width:{g[1]}%">{icon("mute", 34)}</div>'
            for gi, g in enumerate(tr.get("muted", []))
        )
        rows.append(f'<div class="trk"><div class="trk-lbl">{esc(tr["label"])}</div><div class="trk-lane">{clips}{gaps}</div></div>')
    marks = "".join(
        f'<div id="{bid}-mk{i}" class="tl-mark {"bad" if m.get("bad") else ""}" style="left:{m["at"]}%">'
        f'<span>{rich(m["text"])}</span></div>'
        for i, m in enumerate(b.get("marks", []))
    )
    ph = b.get("playhead", [0, 100])
    body = f"""
    <div class="win tl-win" style="{ctx['fit'](w, h)}">
      {window_bar(b.get('title', 'Timeline · Dự án dựng video'))}
      <div class="tl-ruler">{''.join(f'<span>{i}:00</span>' for i in range(0, 6))}</div>
      <div class="tl-tracks {"with-marks" if b.get("marks") else ""}">{''.join(rows)}<div class="tl-over"><div id="{bid}-ph" class="playhead" style="left:{ph[0]}%"></div>{marks}</div></div>
    </div>"""
    js += pop_in_js(f"#{bid} .clip", t0 + 0.15, stagger=0.05, y=12)
    lane_px = w - 230  # .tl-over spans the lanes: window width minus label column and padding
    js += f'tl.to("#{bid}-ph", {{ x: {(ph[1] - ph[0]) / 100 * lane_px:.0f}, duration: {dur * 0.9:.2f}, ease: "none" }}, {t0 + 0.1:.3f});'
    for i, m in enumerate(b.get("marks", [])):
        tm = t0 + dur * float(m.get("t", 0.5))
        js += pop_in_js(f"#{bid}-mk{i}", tm)
        ctx["events"].append((tm, "alert" if m.get("bad") else "pop"))
    for ti, tr in enumerate(tracks):
        for gi, _ in enumerate(tr.get("muted", [])):
            js += pop_in_js(f"#{bid}-m{ti}-{gi}", t0 + dur * 0.35)
    return body, js


def player(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Video player showing a frame with a burned-in subtitle; wrong words get a red ring."""
    t0, dur = ctx["t0"], ctx["dur"]
    w, h = 1150, 640
    words = []
    for wd in b["caption"].split(" "):
        cls = "bad-word" if wd.strip(",.!?") in b.get("bad_words", []) else ""
        words.append(f'<span class="{cls}">{esc(wd)}</span>')
    body = f"""
    <div class="win player-win" style="{ctx['fit'](w, h)}">
      {window_bar(b.get('title', 'Xem lại · BAI_HUONG_DAN_FINAL.mp4'))}
      <div class="pl-frame {"pl-ai" if b.get('ai') else ""}">
        <div class="pl-sun"></div><div class="pl-hill"></div><div class="pl-person"></div>
        <div class="pl-sub">{' '.join(words)}</div>
        {f'<div class="pl-tag">{esc(b["tag"])}</div>' if b.get('tag') else ''}
      </div>
      <div class="pl-bar"><span class="pl-play">▶</span><div class="pl-seek"><div id="{bid}-seek" class="pl-pos"></div></div>
        <span class="pl-time">{esc(b.get('time', '00:12'))} / 05:00</span></div>
    </div>"""
    js = f'tl.fromTo("#{bid}-seek", {{ width: "2%" }}, {{ width: "{b.get("seek", 6)}%", duration: {dur * 0.8:.2f}, ease: "none" }}, {t0:.3f});'
    if b.get("bad_words"):
        tr = t0 + dur * float(b.get("ring_at", 0.4))
        js += f'tl.to("#{bid} .bad-word", {{ color: "#FF5C77", boxShadow: "0 0 0 5px #FF5C77", duration: 0.2, stagger: 0.25 }}, {tr:.3f});'
        ctx["events"].append((tr, "alert"))
    return body, js


def phone(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Phone playing a raw screen recording with unreadable tiny text; a magnifier sweeps across it."""
    t0, dur = ctx["t0"], ctx["dur"]
    w, h = 1250, 640
    tiny = "".join(f'<i style="width:{30 + (i * 37) % 60}%"></i>' for i in range(34))
    body = f"""
    <div class="phone-wrap" style="{ctx['fit'](w, h)}">
      <div class="phone"><div class="phone-screen"><div class="tiny-ui"><div class="tiny-side"></div><div class="tiny-lines">{tiny}</div></div>
        <div id="{bid}-lens" class="lens"><div class="tiny-lines lens-in">{tiny}</div></div></div></div>
      <div class="phone-note"><div id="{bid}-n1" class="ph-l">{rich(b['label'])}</div>
        <div id="{bid}-n2" class="ph-s">{rich(b.get('sub', ''))}</div></div>
    </div>"""
    js = f'tl.fromTo("#{bid}-lens", {{ x: 0, y: 0 }}, {{ x: 130, y: 260, duration: {dur * 0.7:.2f}, ease: "sine.inOut" }}, {t0 + 0.3:.3f});'
    js += pop_in_js(f"#{bid}-n1" + (f", #{bid}-n2" if b.get("sub") else ""), t0 + 0.4, stagger=0.5)
    return body, js


def browser(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Browser tab whose page IS a tiny copy of this video; optional devtools strip reveals the HTML."""
    t0, dur = ctx["t0"], ctx["dur"]
    w, h = 1250, 640
    tags = b.get("tags", ['<div class="scene">', '<h1>Chữ là HTML</h1>', '<svg id="thiet">…</svg>'])
    dev = "".join(f'<div class="dev-row">{esc(tg)}</div>' for tg in tags)
    body = f"""
    <div class="win browser-win" style="{ctx['fit'](w, h)}">
      {window_bar('AI Làm Thiệt — preview', dark=False)}
      <div class="url-bar">🔒 {esc(b.get('url', 'localhost:3002/index.html'))}</div>
      <div class="br-page"><div class="mini-scene"><div class="mini-card"><b>{rich(b.get('mini_title', 'VIDEO = TRANG WEB'))}</b><i></i><i></i></div>
        <div class="mini-host">{ctx['mini_host']}</div></div>
        <div id="{bid}-live" class="live-badge">● {esc(b.get('badge', 'ĐANG CHẠY BẰNG HTML'))}</div>
        <div id="{bid}-dev" class="devtools"><div class="dev-tab">Elements</div>{dev}</div></div>
    </div>"""
    js = f'tl.to("#{bid}-live", {{ opacity: 0.35, duration: 0.5, yoyo: true, repeat: {max(1, int(dur / 0.5))} }}, {t0 + 0.4:.3f});'
    if b.get("devtools", True):
        td = t0 + dur * 0.45
        js += f'tl.fromTo("#{bid}-dev", {{ yPercent: 100 }}, {{ yPercent: 0, duration: 0.45, ease: "power3.out" }}, {td:.3f});'
        js += pop_in_js(f"#{bid}-dev .dev-row", td + 0.3, stagger=0.2, y=10)
        ctx["events"].append((td, "whoosh"))
    return body, js


def files(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Finder-style folder listing; rows pop in one by one, optional download badge."""
    t0, dur = ctx["t0"], ctx["dur"]
    items = b["items"]
    w, h = 1100, max(420, 190 + 76 * len(items))
    rows = "".join(
        f'<div class="f-row">{icon("folder" if it.get("kind") == "folder" else ("wave" if it.get("kind") == "wav" else "file"), 40)}'
        f'<span class="f-name">{esc(it["name"])}</span><span class="f-note">{rich(it.get("note", ""))}</span></div>'
        for it in items
    )
    badge = f'<div id="{bid}-badge" class="dl-badge">{rich(b["badge"])}</div>' if b.get("badge") else ""
    body = f"""
    <div class="win files-win" style="{ctx['fit'](w, h)}">
      {window_bar(b.get('root', 'du-an/'))}
      <div class="f-body">{rows}</div>{badge}
    </div>"""
    js = pop_in_js(f"#{bid} .f-row", t0 + 0.25, stagger=min(0.35, dur * 0.5 / max(1, len(items))), y=14)
    if b.get("badge"):
        js += stamp_js(f"#{bid}-badge", t0 + dur * 0.6)
    return body, js


def snapshots(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Row/grid of still frames with timestamps; bad frames get a red ring + note, good ones a tick."""
    t0, dur = ctx["t0"], ctx["dur"]
    frames = b["frames"]
    cols = b.get("cols", len(frames))
    fw = 380 if cols <= 3 else 280
    rows_n = (len(frames) + cols - 1) // cols
    w, h = cols * (fw + 30), rows_n * (fw * 0.66 + 90) + 40
    cards = []
    for i, fr in enumerate(frames):
        bad = fr.get("bad")
        note = f'<div class="snap-note">{rich(bad)}</div>' if bad else ""
        cards.append(
            f'<div id="{bid}-s{i}" class="snap" style="width:{fw}px">'
            f'<div class="snap-img" style="height:{fw * 0.56:.0f}px"><i class="si-card"></i><i class="si-text {"si-collide" if bad else ""}"></i><i class="si-host"></i>'
            f'<div id="{bid}-r{i}" class="snap-ring {"ring-bad" if bad else "ring-ok"}"></div></div>'
            f'<div class="snap-cap">{esc(fr["t"])} {"" if bad else "✓"}</div>{note}</div>'
        )
    lens = f'<div id="{bid}-lens" class="eye-lens">{icon("eye", 70)}</div>' if b.get("lens") else ""
    body = f"""
    <div class="snap-grid" style="{ctx['fit'](w, h)};grid-template-columns:repeat({cols}, {fw}px)">{''.join(cards)}{lens}</div>"""
    js = pop_in_js(f"#{bid} .snap", t0 + 0.2, stagger=min(0.25, dur * 0.3 / max(1, len(frames))))
    tr = t0 + dur * float(b.get("ring_at", 0.5))
    js += f'tl.fromTo("#{bid} .snap-ring", {{ opacity: 0, scale: 1.4 }}, {{ opacity: 1, scale: 1, duration: 0.3, stagger: 0.2 }}, {tr:.3f});'
    js += pop_in_js(f"#{bid} .snap-note", tr + 0.3) if any(fr.get("bad") for fr in frames) else ""
    if any(fr.get("bad") for fr in frames):
        ctx["events"].append((tr, "alert"))
    if b.get("lens"):
        js += f'tl.fromTo("#{bid}-lens", {{ x: 0, y: 0 }}, {{ x: {w - 140:.0f}, y: {h - 160:.0f}, duration: {dur * 0.8:.2f}, ease: "sine.inOut" }}, {t0 + 0.2:.3f});'
    return body, js


SCREEN_SCENES = {
    "chat": chat,
    "terminal": terminal,
    "code_edit": code_edit,
    "export": export,
    "timeline": timeline,
    "player": player,
    "phone": phone,
    "browser": browser,
    "files": files,
    "snapshots": snapshots,
}
