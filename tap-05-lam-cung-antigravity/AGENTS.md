# Thư mục này làm video Shorts dọc 9:16 (60 giây) giải thích một câu hỏi

Google Antigravity (cả Antigravity App lẫn CLI `agy`) tự nạp file `AGENTS.md` này mỗi khi mở dự án. Muốn dặn thêm luật riêng của bạn (giọng đọc, tên kênh, phong cách), cứ ghi nối vào cuối file.

## Các file trong thư mục
- `video.json`: kịch bản Shorts 9:16. Mỗi `shot` là 1 câu thoại (`text`) kèm các nhịp hình (`beats`).
- `voice.yaml`: cấu hình giọng đọc (`edge` miễn phí không cần key, hoặc `gemini` giọng Sài Gòn tự nhiên đọc `.env` ở thư mục gốc) và từ điển phát âm.
- `lam_video.py`: máy dựng một lệnh (`--kiem` kiểm kịch bản, `--xem` chụp ảnh nháp `out/anh-nhap/`, không tham số thì xuất `out/video.mp4` 1080×1920 chuẩn YouTube Shorts + `out/video.srt`).
- `kiem_kich_ban.py`: máy kiểm tự động khung dọc 9:16. Được gắn trong `.agents/hooks.json` để chặn lỗi ngay lúc sửa `video.json`.
- `.agents/skills/lam-shorts-60s/`: quy trình 7 bước làm một video Shorts 60 giây, gọi bằng `/lam-shorts-60s`.
- `../engine/`: thư viện dựng hình dùng chung của bộ code. Không sửa thư mục này.

## Luật kịch bản Shorts 9:16 (bắt buộc)
- Thời lượng toàn video: **50–70 giây**, gồm **7–10 câu thoại** (`~190–245` chữ nếu dùng giọng `edge`, `~155–200` chữ nếu dùng giọng `gemini`).
- Mỗi câu thoại tối đa **30 chữ**, văn phong tự nhiên như kể cho bạn bè nghe, xưng **"bạn"** ít nhất 3 lần trên 100 chữ.
- Dùng chữ **"thiệt"** thay cho **"thật"** (chỉ giữ từ ghép cố định như *"sự thật"*, *"chân thật"*, *"thành thật"*).
- Mọi con số, mốc đo hay sự kiện khoa học đều phải kiểm chứng từ nguồn uy tín. Số nào không chắc thì bỏ, không đoán.
- Mỗi câu có 1–2 nhịp hình (`beats`). Nhịp thứ hai trở đi bắt buộc có `"at"` chép nguyên văn một cụm từ trong `"text"`.
- **Luật vùng an toàn Shorts 9:16 (`1080×1920`):**
  - Chỉ dùng 4 loại nhịp hình vừa khít khung dọc: `kinetic` (luôn đặt `"align": "center"`, tối đa 3 dòng ngắn), `big_number`, `kpi` (**tối đa 2 ô**), `chapter`.
  - Không dùng `flow`, `checklist` hoặc `kpi` 3 ô vì dễ chạm vùng phụ đề và giao diện của YouTube Shorts / Reels.

## Quy tắc công cụ & kiểm chứng
1. Luôn sửa `video.json` bằng công cụ sửa file (`write_file` hoặc `edit_file`), **tuyệt đối không** ghi đè `video.json` bằng lệnh terminal (`cat`, `python -c`, `sed`), để máy kiểm trong `.agents/hooks.json` tự động kiểm tra.
2. Sau khi `video.json` đạt máy kiểm, chạy `python3 lam_video.py --xem` và mở **từng ảnh** trong `out/anh-nhap/` để soi bằng mắt xem chữ có tràn mép, đè phụ đề hay che mặt nhân vật không.
3. Chỉ chạy `python3 lam_video.py` xuất MP4 cuối cùng khi ảnh nháp đã sạch lỗi.
