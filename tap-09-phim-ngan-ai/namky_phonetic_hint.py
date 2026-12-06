#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sinh dòng gợi ý phát âm Nam Kỳ cho ĐÚNG các từ khó của một câu thoại (Omni Flash / Flow).

Quy tắc phát âm Nam Kỳ áp dụng:
- Phụ âm đầu `v`, `gi`, `d` đọc thành `y` (việc = yiệc, về = yề, vào = yào, võng = yõng, giữ = yữ, dưới = yưới).
- Phụ âm đầu `r` uốn nhẹ (`light rolled r`), không đọc thành `z`.
- Phụ âm đầu `tr`, `s` uốn lưỡi (`retroflex`), không đọc thành `ch` hay `x`.
- Vần cuối `-n` trôi nhẹ sang `-ng`, `-t` sang `-c` (sau a, ă, â, o, ô, u, ư).
- Thanh hỏi (`?`) và ngã (`~`) gộp thành một thanh trũng; thanh nặng trầm mềm không tắc họng.
- KHÔNG bao giờ viết chữ phiên âm vào dòng `DIALOGUE` (chỉ đặt trong dòng `Delivery:`).

Cách dùng:
  python3 namky_phonetic_hint.py "Tối tới nhớ xếp võng vô nghen con."
  printf 'câu 1\ncâu 2\n' | python3 namky_phonetic_hint.py
"""

from __future__ import annotations

import re
import sys
import unicodedata


def _bare(word: str) -> str:
    """Bỏ dấu thanh và dấu mũ để nhận diện phụ âm đầu."""
    return "".join(
        ch for ch in unicodedata.normalize("NFD", word.lower()) if unicodedata.category(ch) != "Mn"
    )


def _y_respell(word: str) -> str:
    """Đổi phụ âm đầu v/gi/d thành y, giữ nguyên vần và dấu thanh."""
    decomposed = unicodedata.normalize("NFD", word)
    bare = _bare(word)
    # "gi" + another vowel (giữ, giỏi): drop both letters; "gì", "gìn": the i is the vowel, keep it
    cut_len = 2 if bare.startswith("gi") and len(bare) > 2 and bare[2] in "aeiouy" else 1
    out: list[str] = []
    seen_base = 0
    for ch in decomposed:
        if unicodedata.category(ch) == "Mn":
            if seen_base > cut_len:
                out.append(ch)
            continue
        seen_base += 1
        if seen_base <= cut_len:
            continue
        out.append(ch)
    tail = unicodedata.normalize("NFC", "".join(out))
    prefix = "Y" if word and word[0].isupper() else "y"
    return prefix + tail


def count_syllables(line: str) -> int:
    """Đếm số âm tiết (tiếng) trong câu thoại tiếng Việt."""
    words = re.findall(r"[A-Za-zÀ-ỹ]+", line)
    return len(words)


def hint(line: str) -> str:
    """Trả về dòng `Delivery` gợi ý phát âm Nam Kỳ cho đúng các chữ khó trong câu thoại."""
    words = re.findall(r"[A-Za-zÀ-ỹ]+", line)
    seen: set[str] = set()
    v_words: list[str] = []
    gi_words: list[str] = []
    d_words: list[str] = []
    r_words: list[str] = []
    tr_words: list[str] = []
    s_words: list[str] = []

    for w in words:
        key = w.lower()
        if key in seen:
            continue
        seen.add(key)
        bare = _bare(w)
        if bare.startswith("gi"):
            gi_words.append(w)
        elif bare.startswith("tr"):
            tr_words.append(w)
        elif bare.startswith("v"):
            v_words.append(w)
        elif bare.startswith("r"):
            r_words.append(w)
        elif bare.startswith("s"):
            s_words.append(w)
        elif bare.startswith("d"):
            d_words.append(w)

    parts: list[str] = []
    yy = v_words + gi_words + d_words
    if yy:
        examples = ", ".join(f'"{w}" = "{_y_respell(w)}"' for w in yy[:5])
        parts.append(
            f"initial V, GI and D in this line are said like Y, never a Northern V or Z — {examples}"
        )
    if r_words:
        ex_r = ", ".join(f'"{w}"' for w in r_words[:4])
        parts.append(f'initial R is a light rolled r, never "z" ({ex_r})')
    if tr_words or s_words:
        ex_trs = ", ".join(f'"{w}"' for w in (tr_words + s_words)[:4])
        parts.append(f'TR and S are retroflex, never "ch" or "x" ({ex_trs})')

    if not parts:
        return (
            "Southern Mekong Delta cadence: relaxed open vowels; final \"-n\" leans to \"-ng\" "
            'and "-t" to "-c" (after a, ă, â, o, ô, u, ư); hỏi and ngã share one dipping tone; '
            "nặng is low and soft with no throat catch."
        )

    return (
        "Southern pronunciation, word by word: "
        + "; ".join(parts)
        + '. Final "-n" leans to "-ng" and "-t" to "-c" (after a, ă, â, o, ô, u, ư); '
        "hỏi and ngã share one dipping tone; nặng is low and soft with no throat catch."
    )


def format_report(line: str, clip_seconds: float = 8.0) -> str:
    syl = count_syllables(line)
    rate = syl / max(clip_seconds, 1.0)
    status = "OK" if (syl <= 20 and rate <= 2.2) else "QUA_DAI_CAN_TACH_SHOT"
    return (
        f"• [{syl} am tiet | {rate:.2f} am/giay@{clip_seconds:g}s | {status}] {line}\n"
        f"  Delivery: {hint(line)}"
    )


if __name__ == "__main__":
    raw_lines = sys.argv[1:] or [ln.strip() for ln in sys.stdin.read().splitlines() if ln.strip()]
    if not raw_lines:
        print("Cach dung: python3 namky_phonetic_hint.py \"Cau thoai tieng Viet\"")
        sys.exit(0)
    for text in raw_lines:
        print(format_report(text))
        print()
