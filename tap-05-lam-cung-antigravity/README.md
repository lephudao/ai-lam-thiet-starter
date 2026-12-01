# Tập 5 · Làm cùng Thiệt: Dùng Google Antigravity + Gemini 4 làm Shorts 9:16 (Không cần mở Terminal)

Đi kèm video **Tập 05** của kênh **AI Làm Thiệt**. Mở thư mục này ngay trong **Google Antigravity App** (giao diện **Knowledge Work** không cần cửa sổ dòng lệnh, dùng tài khoản Google miễn phí chạy `Gemini 4 Hydrogen` hoặc gói Pro chạy `Orchestrator`), cuối buổi bạn có ngay **1 video Shorts dọc `9:16` (`1080×1920`) dài ~60 giây** sẵn sàng đăng YouTube Shorts & Facebook Reels!

| File / Thư mục | Chức năng |
|---|---|
| `AGENTS.md` | Luật của thư mục — Antigravity tự nạp mỗi khi mở dự án |
| `.agents/hooks.json` | Máy kiểm tự động của Antigravity (`PreToolUse` chặn cửa `edit_file\|write_file` + `Stop` kiểm cuối lượt) |
| `.agents/skills/lam-shorts-60s/` | Quy trình 7 bước làm video Shorts 9:16 có kiểm chứng nguồn, gọi bằng `/lam-shorts-60s` |
| `video.json` | Kịch bản Shorts dọc (kèm sẵn mẫu *"Vì sao ngáp lại lây?"* để thử ngay) |
| `voice.yaml` | Chọn giọng `edge` (miễn phí, khỏi cần key) hoặc `gemini` (giọng Sài Gòn tự nhiên, lấy key ở `HUONG-DAN-CAI-DAT.md` mục 7) |
| `lam_video.py` | Máy dựng một lệnh (tự nhận `.venv` của bộ code, không cần gõ `activate` tay!) |
| `kiem_kich_ban.py` | Bộ kiểm vùng an toàn Shorts `9:16`, độ dài câu, tỉ lệ chữ `"bạn"` và luật chữ `"thiệt"` |

---

## Bước 0 · Chuẩn bị một lần
1. Cài **Python 3.10+**, **Node.js 22+**, **FFmpeg**, **Google Chrome** theo [HUONG-DAN-CAI-DAT.md](../HUONG-DAN-CAI-DAT.md) và cài thư viện Python ở thư mục gốc (`python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt` — chỉ làm đúng 1 lần đầu).
2. Tải **Google Antigravity App** tại https://antigravity.google/download, đăng nhập tài khoản Google cá nhân.
3. Vào **Settings → General → Interface Layout**, chọn **Knowledge Work** (ẩn toàn bộ thanh Git và cửa sổ Terminal). Giữ chế độ quyền ở **Auto** (không gạt sang *Turbo*).
4. Bấm **New Project (+)** ở cột trái → trỏ vào đúng thư mục `tap-05-lam-cung-antigravity` này.
   - Tài khoản miễn phí: chọn mô hình **Gemini 4 Hydrogen**.
   - Tài khoản Google AI Pro: khuyên chọn **Orchestrator** (`Gemini 4 Neon` làm Sếp lập kế hoạch + `Gemini 4 Hydrogen` làm Thợ thi công để tiết kiệm hạn mức).

---

## 5 câu nhắc dán thẳng vào Antigravity App

### 1. Chạy thử bản mẫu có sẵn để kiểm máy
```text
Đọc AGENTS.md rồi chạy thử bản xem nháp của video.json hiện có, mở 2 ảnh nháp đầu tiên trong out/anh-nhap/ cho mình coi máy đã chạy ngon chưa.
```

### 2. Dùng `/grill-me` hỏi ngược chốt ý tưởng Shorts triệu view
```text
/grill-me Mình muốn làm một video Shorts dọc 60 giây trả lời câu hỏi: "Vì sao robot AI giờ biết lộn nhào như vận động viên mà cầm một quả trứng hay cài cái nút áo vẫn thua đứa trẻ lên 5?". Đọc AGENTS.md và hỏi ngược mình 4 câu ngắn để chốt phong cách, giọng đọc và tên kênh trước khi viết.
```

### 3. Dùng `/browser` kiểm chứng số liệu khoa học gốc & dựng Shorts `v1 → v2`
*(Nếu muốn dùng giọng Gemini tự nhiên: dán `GEMINI_API_KEY=...` vào file `.env` ở thư mục gốc trước, không dán key vào khung chat.)*
```text
/lam-shorts-60s Vì sao robot AI biết lộn nhào như vận động viên mà cầm quả trứng vẫn thua đứa trẻ lên 5? Hãy mở trình duyệt tra cứu số lượng xương bàn tay người, bậc tự do và số thụ thể xúc giác trên bàn tay từ nguồn khoa học uy tín, ghi rõ nguồn rồi dựng bản nháp và soi từng ảnh trong out/anh-nhap/.
```

### 4. Thử "bấm chuông báo cháy" kiểm tra máy dò `.agents/hooks.json`
```text
Thử kiểm tra xem máy kiểm tự động trong .agents/hooks.json có gác cửa thiệt không: hãy dùng công cụ sửa file đổi câu đầu tiên trong video.json thành một câu dài khoảng 38 chữ xem máy kiểm chặn và báo lỗi gì, sau đó trả lại câu đúng chuẩn.
```

### 5. Xuất MP4 chuẩn YouTube Shorts + Reels
```text
Ảnh nháp ổn hết rồi, xuất file MP4 cuối cùng cho mình.
```
→ File thành phẩm nằm tại `out/video.mp4` (`1080×1920 @ 30fps`, `-14,8 LUFS`, có phụ đề ngắn nằm gọn trong vùng an toàn Shorts) kèm `out/video.srt`!
