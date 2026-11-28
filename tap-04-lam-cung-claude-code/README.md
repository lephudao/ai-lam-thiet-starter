# Tập 4 · Làm cùng Thiệt: Claude Code làm video từ A–Z

Đi kèm video **"Làm cùng Thiệt #1"** của kênh **AI Làm Thiệt**. Làm theo video từng chặng, cuối cùng bạn có **video 60 giây "Vì sao pin điện thoại bị chai?"** (hoặc câu hỏi của bạn), do Claude Code viết và dựng trên máy bạn.
Chặng 1–2 **không cần API key** (giọng Edge miễn phí); từ Chặng 3 chuyển sang giọng Gemini, cần một key miễn phí của Google (mục 7 của HUONG-DAN-CAI-DAT.md). Claude Code thì cần tài khoản Claude gói Pro trở lên (gói miễn phí không dùng được).

| Trong thư mục này | Dùng để làm gì |
|---|---|
| `video.json` | Kịch bản. Mẫu có sẵn: "Vì sao bầu trời màu xanh?" (~50 giây) |
| `voice.yaml` | Giọng đọc và từ điển phát âm |
| `lam_video.py` | Máy dựng một lệnh: `--kiem` kiểm, `--xem` chụp ảnh nháp, không tham số thì xuất MP4 |
| `kiem_kich_ban.py` | Bộ kiểm nhanh kịch bản (độ dài, mốc thời gian, chữ có vừa khung không) |
| `CLAUDE.md` | Luật của thư mục. Claude Code tự đọc mỗi lần mở phiên |
| `.claude/settings.json` | Hook: mỗi lần Claude sửa `video.json` là bộ kiểm tự chạy |
| `.claude/skills/lam-video-60s/` | Skill: quy trình làm một video 60 giây, gọi bằng `/lam-video-60s` |

---

## Chặng 0 · Chuẩn bị (một lần, khoảng 15 phút)

1. Cài Python, Node.js 22+, FFmpeg, Chrome và Claude Code theo [HUONG-DAN-CAI-DAT.md](../HUONG-DAN-CAI-DAT.md).
2. Mở terminal ở **thư mục gốc** của bộ code, rồi chạy:
   ```
   python3 -m venv .venv
   source .venv/bin/activate          # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   cd tap-04-lam-cung-claude-code
   claude
   ```
3. **Bạn phải thấy:** Claude Code hỏi có tin thư mục này không, kèm cảnh báo thư mục có hook. Mặc định đang chọn **No, exit**: bấm **↓** chọn **Yes, I trust this folder** rồi Enter.
4. **Bạn phải thấy:** màn chào ghi tên model và gói, ví dụ `Opus 5.5 · Claude Pro`. Nếu câu đầu tiên báo `out of usage credits`, gõ `/model` rồi chọn Opus hoặc Sonnet (cả hai có sẵn trong gói Pro).

> Bật `.venv` **trước** khi gõ `claude`. Khi đó Claude và hook dùng đúng Python đã cài thư viện.

## Chặng 1 · Claude làm việc ra sao: vòng lặp và context

Dán vào Claude:
```
Đọc README.md và video.json. Kể ngắn cho mình nghe thư mục này có những file gì và một video được dựng ra sao.
```
**Bạn phải thấy:** trước khi trả lời, Claude gọi công cụ để đọc file (các dòng bắt đầu bằng `⏺`, như `Reading 2 files…`, `Listing 2 directories…` hoặc `Bash(cat …)`). Nó chỉ biết những gì đã đọc vào context.
Gõ thêm `/context`: bạn sẽ thấy `CLAUDE.md` đã nằm sẵn trong context, dù bạn chưa nhắc tới.

## Chặng 2 · Công cụ, quyền và hook

Dán:
```
Chạy python lam_video.py --xem cho video mẫu, rồi mở 3 ảnh nháp đầu tiên cho mình xem.
```
**Bạn phải thấy:** Claude chạy lệnh qua công cụ `Bash(python lam_video.py --xem …)`, dưới lệnh có dòng `Allowed by auto mode`. Claude Code mặc định ở **auto mode** (dòng `⏵⏵ auto mode on` dưới ô gõ): việc nó xét là an toàn thì tự chạy, việc rủi ro mới hỏi bạn. Muốn tự duyệt từng lệnh thì bấm **Shift+Tab** để chuyển chế độ. Ảnh nháp nằm trong `out/anh-nhap/`.
Rồi dán: `Xuất MP4 đi.` → có `out/video.mp4`, video mẫu khoảng 50 giây.

## Chặng 3 · Dặn một lần, nhớ mãi: CLAUDE.md, skill và bộ kiểm tự động

1. Lấy key Gemini để dùng giọng Gemini (nghe tự nhiên hơn giọng Edge): làm theo mục 7 của [HUONG-DAN-CAI-DAT.md](../HUONG-DAN-CAI-DAT.md). Key dán vào file `.env` ở thư mục gốc, **không dán vào khung chat**. Rồi dán cho Claude:
   ```
   Thêm vào CLAUDE.md: luôn dùng giọng Gemini Aoede, và tên kênh trên hình là [tên kênh của bạn]. Sửa luôn voice.yaml và video.json cho khớp.
   ```
   **Bạn phải thấy:** Claude sửa 3 file (`voice.yaml` chuyển `provider: gemini`). Nếu Claude thử dò file `.env` và gặp dòng `Blocked by auto mode` thì đúng rồi: `.env` chứa key, auto mode chặn là phải. Để ý cách nó sửa: nếu là lệnh terminal (dòng `Bash(cat >> …)`, `sed`, `python …`) thay vì `Update(...)`, thì **bộ kiểm tự động không chạy**. Bộ kiểm này (gọi là *hook*) như máy dò ở cửa sân bay: nó chỉ đứng ở cửa "công cụ sửa file" (`Edit|Write` trong `.claude/settings.json`). Sửa bằng lệnh terminal là đi cửa sau.
2. Gọi skill bằng lệnh:
   ```
   /lam-video-60s Vì sao pin điện thoại bị chai?
   ```
   **Bạn phải thấy:** Claude tìm ý kèm nguồn, viết lại `video.json`; lúc bộ kiểm chạy, dòng chờ hiện `Kiểm video.json…`. Xong nó chạy `--xem`, soi ảnh nháp, sửa chỗ hỏng rồi báo bạn. Bước này mất khoảng 5–10 phút.
3. Dặn Claude luôn đi cửa chính. Dán:
   ```
   Thêm vào cuối CLAUDE.md luật này: sửa video.json thì luôn dùng công cụ sửa file, không dùng lệnh terminal, để bộ kiểm tự chạy.
   ```
   **Bạn phải thấy:** `Update(CLAUDE.md)` thêm mục mới ở cuối file.
4. Thử máy dò ở một phiên mới (luật trong CLAUDE.md được đọc lúc mở phiên). Bấm **Ctrl+C** hai lần để thoát, gõ lại `claude`, rồi dán:
   ```
   Thử xem bộ kiểm tự động có chạy không: sửa câu đầu trong video.json thành một câu dài khoảng 40 chữ, xem bộ kiểm báo gì, rồi sửa lại cho đúng luật.
   ```
   **Bạn phải thấy:** `PostToolUse:Edit hook reported a problem` và dòng `câu dài … chữ (tối đa 32) → tách làm 2 câu`. Claude đọc lỗi, sửa lại, bộ kiểm chạy lần nữa và đạt.

## Chặng 4 · Claude không tự biết mình sai: kiểm chứng

Dán:
```
Mở từng ảnh trong out/anh-nhap/, chỉ ra chỗ nào chữ tràn, bị che hoặc đè lên nhân vật. Sửa rồi chụp lại.
```
Ưng rồi thì dán: `Xuất MP4.` → `out/video.mp4` (khoảng 60 giây) và phụ đề `out/video.srt`, tải lên YouTube được ngay.

Muốn làm câu hỏi khác: `/lam-video-60s <câu hỏi của bạn>`.

---

## Gặp lỗi

| Lỗi | Cách sửa |
|---|---|
| `No module named ...` | Chưa bật `.venv`: thoát Claude, chạy `source ../.venv/bin/activate`, rồi gõ lại `claude` |
| `Edge chưa trả tiếng, thử lại…` | Dịch vụ giọng miễn phí đang chập chờn, máy tự thử lại. Hết lượt thì chờ vài phút rồi chạy lại; các câu đã đọc được giữ trong `.cache/` |
| `npx: command not found` / `ffmpeg: not found` | Thiếu Node.js hoặc FFmpeg: cài theo HUONG-DAN-CAI-DAT.md rồi mở lại terminal |
| Hook không chạy | Bạn mở `claude` sai thư mục: phải mở ngay trong `tap-04-lam-cung-claude-code/` |
| `Chưa có GEMINI_API_KEY` | Chưa có file `.env` hoặc chưa dán key: làm lại mục 7 của HUONG-DAN-CAI-DAT.md |
| `Gemini báo lỗi 429` | Hết lượt miễn phí trong phút/ngày: chờ một lúc rồi chạy lại. Gấp thì đổi `provider: edge` trong voice.yaml |
| `You're out of usage credits. Switch to another model` | Model đang chọn cần credit riêng, không nằm trong gói: gõ `/model`, chọn Opus hoặc Sonnet |
| Lỗi khác | Copy nguyên dòng lỗi dán cho Claude: "Lỗi này là gì, sửa giùm mình" |
