"""Checkpoint quiz beat ("quiz") for Format D "Làm cùng Thiệt" (formula.yaml -> format_d_lam_cung_thiet).

One quiz spans two voice lines, so it is two beats that draw the same card:
    {"type": "quiz", "phase": "ask", "num": 1, "question": "…", "options": ["…", "…", "…", "…"], "correct": 2,
     "think_s": 5, "proof": ["dòng chứng minh 1", "dòng 2"], "rule": "pill quy tắc một câu"}
    {"type": "quiz", "phase": "reveal", …same fields…, "tr": "none"}
ask: header, question and the four options pop in; over the last `think_s` seconds of the beat (the silence the
voice line's `pause_after_s` leaves) a ring drains and the big number counts 5 → 1, a tick each second, so the
picture moves the whole time viewers think. reveal: wrong options fade, the right one lights up, the proof panel
and the rule pill come in. The footer keeps its space in both phases, so the cut between them does not jump.
"""

from __future__ import annotations

import math

from motion_kit import GREEN, NAVY, YELLOW, counter_html, counter_js, esc, pop_in_js, rich, words_html

RING_R = 52
RING_C = 2 * math.pi * RING_R
LETTERS = "ABCD"

QUIZ_CSS = f"""
    .qz {{ display: flex; flex-direction: column; gap: 22px; }}
    .qz-top {{ display: flex; align-items: center; justify-content: space-between; }}
    .qz-head {{ background: {YELLOW}; color: {NAVY}; font-size: 34px; font-weight: 900; padding: 8px 22px; border-radius: 999px; }}
    .qz-ring {{ position: relative; width: 132px; height: 132px; }}
    .qz-ring svg {{ width: 132px; height: 132px; transform: rotate(-90deg); }}
    .qz-track {{ fill: none; stroke: #2B3270; stroke-width: 12; }}
    .qz-arc {{ fill: none; stroke: {YELLOW}; stroke-width: 12; stroke-linecap: round; }}
    .qz-n {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
      font-size: 60px; font-weight: 900; color: #FFFFFF; }}
    .qz-q {{ font-size: 44px; font-weight: 900; line-height: 1.28; color: #FFFFFF; }}
    .qz-q .w {{ display: inline-block; margin-right: .26em; }}
    .qz-opts {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
    .qz.tall .qz-opts {{ grid-template-columns: 1fr; }}
    .qz-opt {{ display: flex; align-items: center; gap: 16px; background: #1C2040; border: 3px solid #2B3270;
      border-radius: 18px; padding: 14px 18px; font-size: 32px; font-weight: 700; color: #E6EAF5; line-height: 1.25; }}
    .qz-l {{ flex: 0 0 auto; width: 52px; height: 52px; border-radius: 50%; background: #2B3270; color: #FFFFFF;
      display: flex; align-items: center; justify-content: center; font-weight: 900; }}
    .qz-opt.ok {{ background: #14382F; border-color: {GREEN}; color: #FFFFFF; }}
    .qz-opt.ok .qz-l {{ background: {GREEN}; color: {NAVY}; }}
    .qz-foot {{ display: flex; gap: 20px; align-items: stretch; min-height: 150px; }}
    .qz.tall .qz-foot {{ flex-direction: column; }}
    .qz-proof {{ flex: 1; opacity: 0; background: #0B0E1F; border-left: 8px solid {YELLOW}; border-radius: 14px;
      padding: 14px 20px; font-size: 30px; line-height: 1.35; color: #E6EAF5; }}
    .qz.tall {{ gap: 14px; }}
    .qz.tall .qz-ring, .qz.tall .qz-ring svg {{ width: 100px; height: 100px; }}
    .qz.tall .qz-n {{ font-size: 46px; }}
    .qz.tall .qz-q {{ font-size: 38px; }}
    .qz.tall .qz-opts {{ gap: 10px; }}
    .qz.tall .qz-opt {{ font-size: 30px; padding: 8px 14px; }}
    .qz.tall .qz-l {{ width: 44px; height: 44px; }}
    .qz.tall .qz-foot {{ min-height: 0; gap: 12px; }}
    .qz.tall .qz-proof {{ font-size: 28px; padding: 10px 16px; }}
    .qz.tall .qz-rule {{ font-size: 30px; padding: 8px 18px; max-width: none; }}
    .qz-rule {{ align-self: center; flex: 0 0 auto; opacity: 0; background: {YELLOW}; color: {NAVY}; font-size: 32px; font-weight: 900;
      padding: 12px 24px; border-radius: 999px; max-width: 520px; text-align: center; line-height: 1.25; }}
"""


def quiz(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    t0, dur = ctx["t0"], ctx["dur"]
    sw, sh = ctx["stage"]
    tall = ctx.get("tall", sh > sw)
    options, correct = b["options"], int(b["correct"])
    if len(options) != 4 or not 0 <= correct < 4:
        raise ValueError(f"{b['shot']['id']}: quiz needs 4 options and correct in 0..3")
    reveal = b.get("phase", "ask") == "reveal"
    think = float(b.get("think_s", 5))
    steps = [str(n) for n in range(int(think), 0, -1)]
    counter = "✓" if reveal else counter_html(f"{bid}-n", steps, cls="")
    opts = "".join(f'<div id="{bid}-o{i}" class="qz-opt"><span class="qz-l">{LETTERS[i]}</span><span>{rich(t)}</span></div>'
                   for i, t in enumerate(options))
    proof = "".join(f"<div>{rich(line)}</div>" for line in b.get("proof", []))
    width = sw if tall else min(sw, 1480)
    body = f"""
    <div class="qz{' tall' if tall else ''}" style="width:{width}px">
      <div class="qz-top"><span id="{bid}-hd" class="qz-head">CHECKPOINT {esc(b.get('num', ''))}</span>
        <div class="qz-ring"><svg viewBox="0 0 120 120"><circle class="qz-track" cx="60" cy="60" r="{RING_R}"/>
          <circle id="{bid}-arc" class="qz-arc" cx="60" cy="60" r="{RING_R}" stroke-dasharray="{RING_C:.1f}"
            stroke-dashoffset="{RING_C if reveal else 0:.1f}"/></svg><span class="qz-n">{counter}</span></div></div>
      <div class="qz-q">{words_html(b['question'])}</div>
      <div class="qz-opts">{opts}</div>
      <div class="qz-foot"><div id="{bid}-proof" class="qz-proof">{proof}</div>
        <div id="{bid}-rule" class="qz-rule">{rich(b.get('rule', ''))}</div></div>
    </div>"""

    if not reveal:
        js = pop_in_js(f"#{bid}-hd", t0 + 0.05)
        js += (f'tl.fromTo("#{bid} .qz-q .w", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.26, stagger: 0.05, '
               f'ease: "back.out(1.6)" }}, {t0 + 0.2:.3f});')
        js += pop_in_js(f"#{bid} .qz-opt", t0 + 0.9, stagger=0.16)
        t_count = max(t0 + 1.6, t0 + dur - think - 0.1)
        js += (f'tl.fromTo("#{bid}-arc", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: {RING_C:.1f}, duration: {think:.2f}, '
               f'ease: "none", immediateRender: false }}, {t_count:.3f});')
        js += counter_js(f"{bid}-n", len(steps), t_count, think - 1)
        js += (f'tl.fromTo("#{bid} .qz-ring", {{ scale: 1 }}, {{ scale: 1.08, duration: 0.5, yoyo: true, '
               f'repeat: {max(1, int(think * 2) - 1)}, ease: "sine.inOut", immediateRender: false }}, {t_count:.3f});')
        ctx["events"].extend((t_count + k, "tick") for k in range(1, int(think)))
        return body, js

    js = ""
    for i in range(4):
        if i != correct:
            js += f'tl.to("#{bid}-o{i}", {{ opacity: 0.28, scale: 0.97, duration: 0.3 }}, {t0 + 0.1:.3f});'
    js += (f'tl.set("#{bid}-o{correct}", {{ attr: {{ class: "qz-opt ok" }} }}, {t0 + 0.35:.3f});'
           f'tl.fromTo("#{bid}-o{correct}", {{ scale: 1 }}, {{ scale: 1.05, duration: 0.18, yoyo: true, repeat: 1 }}, {t0 + 0.35:.3f});')
    ctx["events"].append((t0 + 0.35, "pop"))
    t_proof = t0 + min(1.4, dur * 0.25)
    js += f'tl.fromTo("#{bid}-proof", {{ opacity: 0, x: -40 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "power3.out" }}, {t_proof:.3f});'
    if b.get("rule"):
        t_rule = t0 + max(dur * 0.55, t_proof - t0 + 1.0)
        js += (f'tl.fromTo("#{bid}-rule", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.32, '
               f'ease: "back.out(2.2)" }}, {t_rule:.3f});')
        ctx["events"].append((t_rule, "pop"))
    return body, js


QUIZ_SCENES = {"quiz": quiz}
