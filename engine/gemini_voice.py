"""Gemini TTS (Google) for the starter kit: natural Vietnamese voices, needs a free Gemini API key.

Chosen in voice.yaml with `tts.provider: gemini` (the default stays `edge`, which needs no key). The key is read
from the GEMINI_API_KEY environment variable, else from a `.env` file in the episode folder or the kit root
(`GEMINI_API_KEY=...`). It is never printed, and `.env` is git-ignored. Get a key: https://aistudio.google.com/apikey

Standard library only (urllib), so the kit's requirements do not change.
"""

from __future__ import annotations

import base64
import json
import os
import ssl
import subprocess
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

from sfx_bank import SR

MODEL = "gemini-3.8-flash-tts"
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
ATTEMPTS = 6
NO_KEY = ("Chưa có GEMINI_API_KEY. Tạo key miễn phí ở https://aistudio.google.com/apikey, rồi mở file .env "
          "trong thư mục gốc của bộ code (chép từ .env.example) và dán vào dòng GEMINI_API_KEY=. "
          "Đừng dán key vào khung chat với Claude.")


def load_key(folders: list[Path]) -> str:
    """GEMINI_API_KEY from the environment, else the first .env file found in `folders` (never printed)."""
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"]
    for folder in folders:
        env = folder / ".env"
        if not env.exists():
            continue
        for line in env.read_text(encoding="utf-8").splitlines():
            name, _, value = line.strip().partition("=")
            if name.strip() == "GEMINI_API_KEY" and value.strip().strip("'\""):
                return value.strip().strip("'\"")
    raise SystemExit(NO_KEY)


def _ssl_context() -> ssl.SSLContext:
    """Honor SSL_CERT_FILE/SSL_CERT_DIR when set; otherwise fall back to certifi on macOS python.org builds."""
    if os.environ.get("SSL_CERT_FILE") or os.environ.get("SSL_CERT_DIR"):
        return ssl.create_default_context()
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def _find_audio(node: object) -> tuple[str, str] | None:
    """Depth-first search for the first base64 audio blob in the response: (data, mime)."""
    if isinstance(node, dict):
        data, mime = node.get("data"), str(node.get("mime_type") or node.get("mimeType") or "")
        if isinstance(data, str) and len(data) > 256 and (node.get("type") == "audio" or mime.startswith("audio")):
            return data, mime
        node = list(node.values())
    if isinstance(node, list):
        for child in node:
            if (hit := _find_audio(child)) is not None:
                return hit
    return None


def _request(payload: dict, key: str) -> dict:
    req = urllib.request.Request(URL, data=json.dumps(payload).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=90, context=_ssl_context()) as resp:
        return json.loads(resp.read())


def tts_gemini(text: str, voice: str, style: str, dst_wav: Path, key: str, log=print) -> None:
    """Speak `text` verbatim with a prebuilt Gemini voice; `style` describes the delivery (never spoken)."""
    content: dict = {"type": "text", "text": text}
    if style:
        content["annotations"] = [{"type": "speech_metadata", "style": style}]
    payload = {"model": MODEL, "input": [{"type": "user_input", "content": [content]}],
               "response_format": {"type": "audio"}, "generation_config": {"speech_config": [{"voice": voice}]}}
    for attempt in range(1, ATTEMPTS + 1):
        try:
            hit = _find_audio(_request(payload, key))
            if hit is None:
                raise RuntimeError("Gemini trả về không có tiếng")
            break
        except urllib.error.HTTPError as err:
            if err.code in (400, 401, 403):
                raise SystemExit(f"Gemini từ chối key (mã {err.code}). Kiểm lại dòng GEMINI_API_KEY trong file .env.")
            if attempt == ATTEMPTS:
                raise SystemExit(f"Gemini báo lỗi {err.code} sau {ATTEMPTS} lần (429 là hết lượt miễn phí trong phút/ngày). "
                                 "Chờ một lúc rồi chạy lại: các câu đã đọc xong được giữ trong .cache/.")
            log(f"    Gemini chưa trả tiếng (mã {err.code}), thử lại ({attempt}/{ATTEMPTS - 1})…")
            time.sleep(min(5.0 * attempt, 30.0))
        except (urllib.error.URLError, RuntimeError, TimeoutError) as err:
            if attempt == ATTEMPTS:
                raise SystemExit(f"Không gọi được Gemini: {err}. Kiểm mạng rồi chạy lại.")
            log(f"    Gemini chưa trả tiếng, thử lại ({attempt}/{ATTEMPTS - 1})…")
            time.sleep(min(3.0 * attempt, 15.0))
    audio, mime = base64.b64decode(hit[0]), hit[1].lower()
    src = dst_wav.with_suffix(".gemini")
    if audio[:4] != b"RIFF" and ("pcm" in mime or "l16" in mime):  # headerless 24 kHz 16-bit mono
        with wave.open(str(src), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(audio)
    else:
        src.write_bytes(audio)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ar", str(SR), "-ac", "1", str(dst_wav)], check=True)
    src.unlink(missing_ok=True)
