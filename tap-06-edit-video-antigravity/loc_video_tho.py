"""Tập 6 · Bóc lời theo mili-giây, dò khoảng lặng chết & đánh dấu câu nói vấp đọc lại.

    python3 loc_video_tho.py                           # đọc nguyen-lieu/quay_tho.mp4 -> nhap/ban_boc_tho.json
    python3 loc_video_tho.py duong/dan/video_cua_ban.mp4
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent


def _ensure_venv() -> None:
    for base in (REPO, *REPO.parents):
        cand = base / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if cand.exists() and Path(sys.executable).resolve() != cand.resolve():
            os.execv(str(cand), [str(cand), *sys.argv])


_ensure_venv()

WHISPER_CLI = os.environ.get("WHISPER_CLI") or shutil.which("whisper-cli") or "whisper-cli"
WHISPER_MODEL = Path(os.environ.get("WHISPER_MODEL", Path.home() / ".cache/hyperframes/whisper/models/ggml-small.bin"))
# Video mẫu đi kèm bộ code. Thay video mẫu khác thì cập nhật lại 2 số này.
SAMPLE_WORDS_NAME = "quay_tho.words.json"
SAMPLE_VIDEO_BYTES = 2658286
SAMPLE_VIDEO_SHA256 = "e4ca87c383a39df0534c59cf97daac8d75c75285dc1cccc909500a596e79d85c"
RETAKE_MARKERS = ("ủa khoan", "khoan đã", "lộn mục", "lộn nút", "lộn rồi", "nhầm số", "nói nhầm", "nói lại", "đọc lại")
PAUSE_SPLIT_S = 0.55
PAD_IN_S, PAD_OUT_S = 0.08, 0.12


def probe_duration_and_lufs(src: Path) -> tuple[float, float]:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(src)],
        capture_output=True, text=True, check=True,
    )
    dur = float(json.loads(out.stdout)["format"]["duration"])
    ln = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r"\{\s*\"input_i\".*?\}", ln.stderr, re.S)
    lufs = float(json.loads(m.group(0))["input_i"]) if m else -23.0
    return round(dur, 3), round(lufs, 2)


def detect_silences(src: Path, min_dur: float = 0.45) -> list[dict]:
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af", f"silencedetect=noise=-35dB:d={min_dur}", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", res.stderr)]
    ends = re.findall(r"silence_end:\s*([0-9.]+)\s*\|\s*silence_duration:\s*([0-9.]+)", res.stderr)
    out = []
    for s, (e_str, d_str) in zip(starts, ends):
        out.append({"from": round(s, 3), "to": round(float(e_str), 3), "dur": round(float(d_str), 3)})
    return out


def is_sample_video(src: Path) -> bool:
    # So dung lượng trước để khỏi đọc hết một file quay dài vài GB.
    return src.stat().st_size == SAMPLE_VIDEO_BYTES and hashlib.sha256(src.read_bytes()).hexdigest() == SAMPLE_VIDEO_SHA256


def extract_words(src: Path, cache_dir: Path) -> list[dict]:
    fallback = src.with_suffix(".words.json")
    has_cli, has_model = bool(shutil.which(WHISPER_CLI)), WHISPER_MODEL.exists()
    if has_cli and has_model:
        wav16 = cache_dir / "audio_16k.wav"
        prefix = cache_dir / "whisper_vi"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", str(wav16)],
            check=True,
        )
        subprocess.run([WHISPER_CLI, "-m", str(WHISPER_MODEL), "-l", "vi", "-sow", "-oj", "-of", str(prefix), str(wav16)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        raw = json.loads(prefix.with_suffix(".json").read_text(encoding="utf-8"))
        words = []
        for seg in raw.get("transcription", []):
            t = seg.get("text", "").strip()
            if not t or t.startswith("["):
                continue
            words.append({"w": t, "t0": round(seg["offsets"]["from"] / 1000.0, 3), "t1": round(seg["offsets"]["to"] / 1000.0, 3)})
        if words:
            return words
    # Người dùng thường chép đè video của mình lên quay_tho.mp4, lúc đó lời có sẵn vẫn là của video mẫu.
    if fallback.exists() and (fallback.name != SAMPLE_WORDS_NAME or is_sample_video(src)):
        return json.loads(fallback.read_text(encoding="utf-8"))
    if has_cli and has_model:
        raise RuntimeError(f"whisper-cli không nghe được lời nào trong {src.name}. Kiểm tra lại video có tiếng nói không.")
    missing = " và ".join(
        name for name, ok in (("whisper-cli", has_cli), (f"file model {WHISPER_MODEL}", has_model)) if not ok
    )
    raise RuntimeError(f"Chưa bóc lời được {src.name} vì thiếu {missing}. Cách cài: mục 8 trong HUONG-DAN-CAI-DAT.md.")


def group_utterances(words: list[dict], raw_dur: float, silences: list[dict] | None = None) -> list[dict]:
    if not words:
        return []
    # Clamp Whisper's loose first-word onset against real acoustic silences
    for w in words:
        for s in silences or []:
            if s["from"] <= w["t0"] < s["to"] - 0.05 and w["t1"] > s["to"]:
                w["t0"] = round(s["to"], 3)
    groups: list[list[dict]] = [[words[0]]]
    for w in words[1:]:
        gap = w["t0"] - groups[-1][-1]["t1"]
        has_sil = any(s["dur"] >= PAUSE_SPLIT_S and groups[-1][-1]["t0"] < s["to"] and s["from"] < w["t1"] and abs(s["to"] - w["t0"]) < 0.45 for s in (silences or []))
        if gap >= PAUSE_SPLIT_S or has_sil:
            groups.append([w])
        else:
            groups[-1].append(w)
    segs = []
    for idx, g in enumerate(groups, 1):
        text = re.sub(r"\s+([,.?!:;])", r"\1", " ".join(x["w"] for x in g)).strip()
        t0 = round(max(0.0, g[0]["t0"] - PAD_IN_S), 3)
        t1 = round(min(raw_dur, g[-1]["t1"] + PAD_OUT_S), 3)
        for s in silences or []:
            if s["from"] <= t0 < s["to"] and t1 > s["to"] + 0.3:
                t0 = round(max(0.0, s["to"] - 0.05), 3)
            if s["from"] < t1 <= s["to"] + 0.15 and t0 < s["from"] - 0.3:
                t1 = round(min(raw_dur, s["from"] + 0.08), 3)
        low = text.lower()
        reason = next((m for m in RETAKE_MARKERS if m in low), "")
        segs.append({
            "idx": idx, "from": t0, "to": t1, "dur": round(t1 - t0, 3),
            "text": text, "goi_y_bo": bool(reason), "ly_do": f'chứa cụm nói lại "{reason}"' if reason else "",
            "words": g,
        })
    for i in range(len(segs) - 1):
        head_a = re.findall(r"\w+", segs[i]["text"].lower())[:3]
        head_b = re.findall(r"\w+", segs[i + 1]["text"].lower())[:3]
        if len(head_a) == 3 and head_a == head_b and not segs[i]["goi_y_bo"]:
            segs[i]["goi_y_bo"] = True
            segs[i]["ly_do"] = "mở đầu lặp lại ở câu kế tiếp (take nháp)"
    return segs


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "nguyen-lieu" / "quay_tho.mp4"
    if not src.exists():
        print(f"Không tìm thấy video đầu vào: {src}", file=sys.stderr)
        return 1
    out_dir = HERE / "nhap"
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "ban_boc_tho.json"
    dst.unlink(missing_ok=True)  # bóc lời lỗi thì không để bước dựng dùng nhầm bản của video trước
    dur, lufs = probe_duration_and_lufs(src)
    silences = detect_silences(src)
    try:
        words = extract_words(src, out_dir)
    except RuntimeError as err:
        print(err, file=sys.stderr)
        return 1
    segs = group_utterances(words, dur, silences)
    kept_dur = round(sum(s["dur"] for s in segs if not s["goi_y_bo"]), 2)
    silence_total = round(sum(s["dur"] for s in silences if s["dur"] >= PAUSE_SPLIT_S), 2)
    retake_count = sum(1 for s in segs if s["goi_y_bo"])
    report = {
        "source": str(src.relative_to(HERE) if src.is_relative_to(HERE) else src),
        "raw_duration_s": dur, "raw_lufs": lufs,
        "silence_count": len([s for s in silences if s["dur"] >= PAUSE_SPLIT_S]),
        "silence_total_s": silence_total,
        "retake_flagged_count": retake_count,
        "estimated_clean_duration_s": kept_dur,
        "silences": silences, "segments": segs,
    }
    dst.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã bóc {src.name} ({dur}s, âm lượng gốc {lufs} LUFS) -> {dst.relative_to(HERE)}")
    print(f"  • Phát hiện {report['silence_count']} khoảng lặng >= {PAUSE_SPLIT_S}s (tổng {silence_total}s)")
    print(f"  • Đánh dấu {retake_count} đoạn nói vấp/đọc lại · Thời lượng sạch ước tính: ~{kept_dur}s")
    for s in segs:
        tag = f" [BỎ NHÁP: {s['ly_do']}]" if s["goi_y_bo"] else " [GIỮ]"
        print(f"  #{s['idx']:02d} [{s['from']:5.2f}s – {s['to']:5.2f}s]{tag} {s['text']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
