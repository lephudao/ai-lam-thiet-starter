# Cài công cụ từ số 0 (làm một lần, khoảng 15 phút)

Bạn cần 4 công cụ miễn phí: **Python**, **Node.js**, **FFmpeg**, **Google Chrome**. Tập 2 cần thêm 2 công cụ đo phim (mục 6, chỉ khi muốn tự đo).
Sau mỗi bước có **lệnh kiểm tra**: gõ vào terminal, thấy số phiên bản là cài đúng.

> **Terminal là gì?** Cửa sổ gõ lệnh.
> - macOS: bấm `Cmd + Space`, gõ **Terminal**, Enter.
> - Windows: bấm phím Windows, gõ **PowerShell**, Enter.
>
> Gõ (hoặc dán) lệnh rồi bấm Enter. Cài xong công cụ nào thì **đóng terminal và mở lại** để máy nhận công cụ mới.

---

## 1. Python (3.10 trở lên)

- **macOS:** tải bản "macOS 64-bit universal installer" ở https://www.python.org/downloads/ → mở file `.pkg` → Continue tới hết.
- **Windows:** tải ở https://www.python.org/downloads/ → mở file → **tích ô "Add python.exe to PATH"** ở màn hình đầu (quan trọng) → Install Now.

Kiểm tra:
```
python3 --version
```
(Windows gõ `python --version`.) Thấy `Python 3.10` trở lên là được.

## 2. Node.js (22 trở lên)

Vào https://nodejs.org → tải bản **LTS** (22 trở lên) → mở file → Next tới hết (cả macOS và Windows).
Máy đang có Node 18 hoặc 20 thì cài đè bản mới: HyperFrames (máy dựng hình) cần Node 22.

Kiểm tra:
```
node --version
npx --version
```

## 3. FFmpeg (xử lý âm thanh và video)

- **macOS:** cài Homebrew trước (dán lệnh ở trang https://brew.sh vào terminal, Enter, nhập mật khẩu máy khi được hỏi), rồi:
  ```
  brew install ffmpeg
  ```
- **Windows:** mở PowerShell và gõ:
  ```
  winget install Gyan.FFmpeg
  ```

Kiểm tra:
```
ffmpeg -version
```

## 4. Google Chrome

Tải ở https://www.google.com/chrome và cài như bình thường. HyperFrames dùng Chrome để "chụp" từng khung hình thành video.

## 5. Claude Code (khuyên dùng nếu bạn không biết code)

Claude Code đọc README, tự chạy lệnh, tự sửa lỗi; bạn chỉ cần nói bằng tiếng Việt. Cần tài khoản Claude (gói trả phí Pro trở lên, hoặc tài khoản API).

Cài bằng bộ cài chính thức (theo https://code.claude.com/docs/en/setup):
```
# macOS
curl -fsSL https://claude.ai/install.sh | bash

# Windows (PowerShell)
irm https://claude.ai/install.ps1 | iex
```
Gói miễn phí của claude.ai không dùng được Claude Code. Windows nên cài thêm Git for Windows để Claude chạy lệnh bằng Git Bash.
Kiểm tra: `claude --version`. Cách dùng: mở terminal trong thư mục bộ code, gõ `claude`, rồi dán câu lệnh mẫu trong README.md.

> Ai dùng VS Code thì cài extension **Claude Code** trong VS Code cũng được, dùng y như vậy.

**Nhờ Claude cài giùm luôn mấy bước trên:** sau khi có Claude Code, mở terminal, gõ `claude`, rồi dán:
```
Máy mình là [macOS/Windows]. Kiểm tra giùm mình đã có Python 3.10+, Node.js 22+, FFmpeg và Google Chrome chưa. Thiếu cái nào thì cài giùm hoặc chỉ mình từng bước, xong chạy lệnh kiểm tra cho mình xem.
```

## 6. (Chỉ tập 2, khi muốn tự đo phim) rea-video + yt-dlp

- **rea-video:** công cụ mã nguồn mở tách cảnh và đo video (https://github.com/JuneYaooo/rea-video).
- **yt-dlp:** tải video YouTube về máy để đo.

Cài **sau khi** đã bật môi trường `.venv` của bộ code (xem README tập 2):
```
pip install "rea-video[ocr] @ git+https://github.com/JuneYaooo/rea-video" yt-dlp
```
Kiểm tra:
```
rea-video --help
yt-dlp --version
```

> Không tự đo cũng được: tập 2 đã kèm sẵn bảng số đo thiệt của 15 phim (`so-do-15-phim.json`).

---

## 7. (Tập 4, Chặng 3) Gemini API key cho giọng đọc Gemini

Giọng Edge (mặc định) miễn phí và không cần key. Giọng Gemini nghe tự nhiên hơn, cần một key miễn phí của Google:
1. Vào https://aistudio.google.com/apikey, đăng nhập Google, bấm tạo API key, copy key.
2. Trong thư mục gốc của bộ code (thư mục có README.md), chép file `.env.example` thành `.env`:
   ```
   cp .env.example .env          # Windows: copy .env.example .env
   ```
3. Mở `.env` bằng trình soạn thảo, dán key ngay sau `GEMINI_API_KEY=`, lưu lại.

> Key là mật khẩu: **không dán key vào khung chat với Claude**, không gửi cho ai. File `.env` đã nằm trong `.gitignore` nên không bị đưa lên GitHub.
> Gói miễn phí có giới hạn số lần gọi mỗi phút và mỗi ngày (xem trong AI Studio). Gặp lỗi 429 thì chờ một lúc rồi chạy lại: câu nào đọc xong rồi được giữ trong `.cache/`.

---

## Bật môi trường Python của bộ code (mỗi lần mở terminal mới)

Trong thư mục bộ code (thư mục có README.md):
```
python3 -m venv .venv                 # chỉ lần đầu (Windows: python -m venv .venv)
source .venv/bin/activate             # Windows: .venv\Scripts\activate
pip install -r requirements.txt       # chỉ lần đầu
```
Thấy chữ `(.venv)` ở đầu dòng lệnh là đã bật. Mở terminal mới thì chạy lại dòng `activate`.
