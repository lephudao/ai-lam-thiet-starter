"""Tập 7 · Máy dựng một lệnh phim Shorts 3D kiểu Rick's Clips (kiến trúc mở 1-of-1 `boi_canh_rieng.js`).

    python3 dung_phim.py --kiem      # kiểm đồng bộ boi_canh_rieng.js & kich_ban_3d.json (< 0,3s)
    python3 dung_phim.py --xem       # chụp bộ ảnh từng cảnh + bảng QA dày 16 khung (qa_sheet_16_khung.jpg)
    python3 dung_phim.py             # xuất out/phim_ricks_3d_9x16.mp4 (1080x1920 @ 30fps, -15 LUFS) + .srt
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent


def _ensure_venv() -> None:
    for base in (REPO, *REPO.parents):
        cand = base / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if cand.exists() and Path(sys.executable).resolve() != cand.resolve():
            os.execv(str(cand), [str(cand), *sys.argv])


_ensure_venv()
sys.path.insert(0, str(REPO / "engine"))
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import yaml  # noqa: E402
from edge_voice import voice_shots, write_wav  # noqa: E402
from kiem_du_an import check_3d, extract_worlds_from_js  # noqa: E402
from san_khau_ricks_3d import build_ricks_3d_html  # noqa: E402
from sfx_bank import SR, sfx_bank  # noqa: E402
from ve_vat_lieu_3d import write_painted_kit_js  # noqa: E402


def _find_fonts_src() -> Path:
    for base in (HERE, Path.cwd(), REPO, *REPO.parents):
        for rel in ("assets/fonts", "hyperframes_pilot/assets/fonts"):
            cand = base / rel
            if cand.exists():
                return cand
    return REPO / "assets" / "fonts"


def _load_dotenv_into_env() -> None:
    for base in (HERE, Path.cwd(), REPO, *REPO.parents):
        for fname in (".env", ".env.local"):
            f = base / fname
            if f.exists():
                for line in f.read_text(encoding="utf-8", errors="ignore").splitlines():
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    if not os.environ.get("GEMINI_API_KEY") and os.environ.get("GOOGLE_API_KEY"):
        os.environ["GEMINI_API_KEY"] = os.environ["GOOGLE_API_KEY"]


HYPERFRAMES = ["npx", "--yes", "hyperframes@0.9.71"]
FONTS_SRC = _find_fonts_src()
THREE_SRC = HERE / "assets" / "vendor" / "three.module.min.js"
WORLDS_JS = HERE / "boi_canh_rieng.js"
SFX_GAIN = {"whoosh": 0.24, "pop": 0.25, "tick": 0.16, "click": 0.18}


def build_word_pop_captions(timed: list[dict], max_words: int = 4) -> list[tuple[float, float, str, str]]:
    """Tách lời thoại thành các cụm 2–4 chữ bật nảy liên hồi chuẩn nhịp Rick's Clips, giữ trọn cụm từ khóa."""
    cues: list[tuple[float, float, str, str]] = []
    for shot in timed:
        txt = shot["text"].strip()
        kw = str(shot.get("highlight") or "")
        if not txt:
            continue
        protected = txt.replace(kw, kw.replace(" ", "\u00a0")) if kw and " " in kw else txt
        tokens = [t for t in protected.split(" ") if t]
        t0 = float(shot["start"]) + float(shot.get("voice_lead", 0.06))
        dur = max(0.45, float(shot["voice_dur"]) + 0.12)
        total_chars = max(1, sum(len(w) for w in tokens))

        chunks, cur = [], []
        for idx, tok in enumerate(tokens):
            cur.append(tok)
            word_cnt = sum(len(x.split("\u00a0")) for x in cur)
            rem = len(tokens) - (idx + 1)
            is_punct = tok[-1:] in ".?!,;:"
            if rem == 0 or (rem >= 2 and (word_cnt >= max_words or (is_punct and word_cnt >= 2))):
                chunks.append(" ".join(cur).replace("\u00a0", " "))
                cur = []
        pos = t0
        for k, ch in enumerate(chunks):
            ch_chars = sum(len(w) for w in ch.split())
            seg = (t0 + dur - pos) if k + 1 == len(chunks) else dur * (ch_chars / total_chars)
            cues.append((round(pos, 3), round(pos + max(0.24, seg), 3), ch, kw))
            pos += seg
    return cues


def build_dense_qa_sheet(snaps_dir: Path, dst_jpg: Path) -> None:
    """Ghép bảng kiểm QA 16 khung (4x4) có đóng dấu giây để AI bắt mọi lỗi che mặt/cắt vật thể trước khi xuất MP4."""
    from PIL import Image, ImageDraw

    pngs = sorted(snaps_dir.glob("frame-*.png"))[:16]
    if not pngs:
        return
    tw, th = 270, 480
    cols = 4
    rows = (len(pngs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), (16, 14, 24))
    dr = ImageDraw.Draw(sheet)
    for idx, p in enumerate(pngs):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        ox, oy = (idx % cols) * tw, (idx // cols) * th
        sheet.paste(im, (ox, oy))
        # Vẽ khung vùng an toàn YouTube Shorts (x: 65..950, y: 154..1574 trên 1080x1920 -> tỉ lệ 0.25 trên 270x480)
        sx0, sy0, sx1, sy1 = ox + round(65 * 0.25), oy + round(154 * 0.25), ox + round(950 * 0.25), oy + round(1574 * 0.25)
        dr.rectangle([sx0, sy0, sx1, sy1], outline=(56, 189, 248), width=1)
        m = re.search(r"at-([0-9.]+)s", p.name)
        lbl = f"#{idx + 1:02d} · {m.group(1)}s" if m else f"#{idx + 1:02d}"
        dr.rectangle([ox + 8, oy + 8, ox + 118, oy + 34], fill=(12, 10, 18))
        dr.text((ox + 16, oy + 14), lbl, fill=(255, 200, 61))
    sheet.save(dst_jpg, quality=90)


def synth_warm_bed(duration_s: float) -> np.ndarray:
    n = int(round(duration_s * SR))
    t = np.arange(n, dtype=np.float32) / SR
    beat_s = 60.0 / 94.0
    bar = (t / (beat_s * 4.0)).astype(np.int32) % 4
    pluck = np.exp(-6.2 * ((t % beat_s) / beat_s)).astype(np.float32)
    chords = [(130.81, 164.81, 196.0), (110.0, 130.81, 164.81), (87.31, 110.0, 130.81), (98.0, 123.47, 146.83)]
    sig = np.zeros(n, dtype=np.float32)
    for idx, (r, m3, fifth) in enumerate(chords):
        m = bar == idx
        tm = t[m]
        sig[m] = 0.15 * (np.sin(2 * np.pi * r * tm) + 0.6 * np.sin(2 * np.pi * m3 * tm) + 0.45 * np.sin(2 * np.pi * fifth * tm))
        sig[m] += 0.17 * np.sin(2 * np.pi * (r * 2.0) * tm) * pluck[m]
    return sig * 0.10


def mix_and_normalize(voice: np.ndarray, events: list[tuple[float, str]], dst: Path) -> float:
    bed = synth_warm_bed(len(voice) / SR)
    mix = voice * 0.94 + bed[: len(voice)]
    bank = sfx_bank()
    for at, name in events:
        if name in bank and 0 <= int(at * SR) < len(mix):
            i0 = int(at * SR)
            seg = bank[name][: len(mix) - i0]
            mix[i0 : i0 + len(seg)] += seg * SFX_GAIN.get(name, 0.20)
    raw = dst.with_name("mix_raw.wav")
    write_wav(raw, mix)
    probe = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw),
         "-af", "loudnorm=I=-15.0:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r"\{\s*\"input_i\".*?\}", probe.stderr, re.S)
    if m:
        st = json.loads(m.group(0))
        af = (f"loudnorm=I=-15.0:TP=-1.5:LRA=11:measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
              f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:offset={st['target_offset']}:linear=true")
    else:
        af = "loudnorm=I=-15.0:TP=-1.5:LRA=11"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", af, "-ar", "48000", "-ac", "2", str(dst)], check=True)
    raw.unlink(missing_ok=True)
    chk = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(dst), "-af", "loudnorm=I=-15:TP=-1.5:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    m2 = re.search(r"\{\s*\"input_i\".*?\}", chk.stderr, re.S)
    return round(float(json.loads(m2.group(0))["input_i"]), 2) if m2 else -15.0


def build_film(xem_only: bool, out_name: str = "phim_ricks_3d_9x16") -> dict:
    _load_dotenv_into_env()
    t_start = time.perf_counter()
    if not WORLDS_JS.exists():
        raise SystemExit("✕ Không tìm thấy boi_canh_rieng.js")
    worlds, js_errs = extract_worlds_from_js(WORLDS_JS.read_text(encoding="utf-8"))
    spec = json.loads((HERE / "kich_ban_3d.json").read_text(encoding="utf-8"))
    errs = js_errs + check_3d(spec, worlds)
    if errs:
        raise SystemExit("✕ Dự án 3D chưa qua kiem_du_an.py:\n- " + "\n- ".join(errs))

    voice_cfg = yaml.safe_load((HERE / "voice.yaml").read_text(encoding="utf-8"))
    if os.environ.get("TAP07_VOICE_PROVIDER"):
        voice_cfg.setdefault("tts", {})["provider"] = os.environ["TAP07_VOICE_PROVIDER"]

    cache_dir = HERE / ".cache" / "voice_ricks"
    timed_shots, voice_arr, srt_text = voice_shots(spec["shots"], voice_cfg, cache_dir)
    total_dur = float(timed_shots[-1]["start"]) + float(timed_shots[-1]["duration"])

    build_dir = HERE / "nhap" / "build_ricks_3d"
    out_dir = HERE / "out"
    (build_dir / "assets" / "vendor").mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    if FONTS_SRC.exists():
        shutil.copytree(FONTS_SRC, build_dir / "assets" / "fonts", dirs_exist_ok=True)
    shutil.copy2(THREE_SRC, build_dir / "assets" / "vendor" / "three.module.min.js")
    shutil.copy2(WORLDS_JS, build_dir / "assets" / "boi_canh_rieng.js")
    write_painted_kit_js(build_dir / "assets" / "painted_kit.js")

    caps = build_word_pop_captions(timed_shots)
    html_doc, events = build_ricks_3d_html(spec, timed_shots, caps)
    # Thêm tiếng pop khẽ vào các cụm từ khóa được tô vàng
    for c0, _c1, c_txt, kw in caps:
        if kw and kw.lower() in c_txt.lower():
            events.append((round(c0, 3), "pop"))
    mix_wav = build_dir / "mix.wav"
    lufs = mix_and_normalize(voice_arr, events, mix_wav)
    (build_dir / "index.html").write_text(html_doc, encoding="utf-8")
    (build_dir / "hyperframes.json").write_text(json.dumps({"paths": {"assets": "assets"}, "media": {"autoProxy": False}}), encoding="utf-8")

    subprocess.run(HYPERFRAMES + ["check", str(build_dir)], check=True)
    # Chụp 15 mốc trải đều (cả đầu và cuối quỹ đạo camera mỗi cảnh) -> 16 khung cùng frame kết
    pts = []
    for s in timed_shots:
        pts.append(f"{float(s['start']) + float(s['duration']) * 0.22:.2f}")
        pts.append(f"{float(s['start']) + float(s['duration']) * 0.78:.2f}")
    pts = sorted({p for p in pts if float(p) < total_dur - 0.15}, key=float)[:15]

    snaps_dir = out_dir / "anh-nhap-3d"
    if snaps_dir.exists():
        shutil.rmtree(snaps_dir)
    subprocess.run(HYPERFRAMES + ["snapshot", str(build_dir), "--at", ",".join(pts), "-o", str(snaps_dir)], check=True)
    qa_sheet = snaps_dir / "qa_sheet_16_khung.jpg"
    build_dense_qa_sheet(snaps_dir, qa_sheet)

    if xem_only:
        elapsed = round(time.perf_counter() - t_start, 2)
        print(f"✓ Đã kiểm & ghép bảng QA 16 khung ({elapsed}s) -> {qa_sheet}")
        return {"shots": len(timed_shots), "duration_s": round(len(voice_arr) / SR, 2), "draft_sec": elapsed, "qa_sheet": str(qa_sheet)}

    t_render0 = time.perf_counter()
    silent_mp4 = build_dir / "silent.mp4"
    subprocess.run(HYPERFRAMES + ["render", str(build_dir), "-o", str(silent_mp4), "--fps", "30", "--crf", "15", "--sdr", "--quiet"], check=True)

    final_mp4 = out_dir / f"{out_name}.mp4"
    final_srt = out_dir / f"{out_name}.srt"
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(silent_mp4), "-i", str(mix_wav),
        "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level:v", "4.1",
        "-pix_fmt", "yuv420p", "-r", "30", "-fps_mode", "cfr",
        "-g", "15", "-keyint_min", "15", "-sc_threshold", "0", "-bf", "2", "-flags", "+cgop",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest", str(final_mp4),
    ], check=True)
    silent_mp4.unlink(missing_ok=True)
    final_srt.write_text(srt_text, encoding="utf-8")
    render_sec = round(time.perf_counter() - t_render0, 2)
    total_sec = round(time.perf_counter() - t_start, 2)
    dur_s = round(len(voice_arr) / SR, 2)
    res = {"mp4": str(final_mp4), "duration_s": dur_s, "lufs": lufs, "render_sec": render_sec, "total_sec": total_sec, "shots": len(timed_shots)}
    (HERE / "nhap" / "ket_qua_chay.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✓ Xuất xong {final_mp4.name} ({dur_s}s · {lufs} LUFS · render {render_sec}s)")
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kiem", action="store_true")
    ap.add_argument("--xem", action="store_true")
    ap.add_argument("--ten", default="phim_ricks_3d_9x16", help="Tên file MP4 đầu ra trong out/")
    args = ap.parse_args()
    if args.kiem:
        return subprocess.run([sys.executable, str(HERE / "kiem_du_an.py")]).returncode
    build_film(args.xem, args.ten)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
