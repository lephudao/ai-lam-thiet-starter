# Thư mục này làm video 60 giây giải thích một câu hỏi

Claude Code tự đọc file này mỗi khi mở phiên ở đây. Muốn dặn Claude điều gì lâu dài, cứ thêm vào cuối file.

## File
- `video.json`: kịch bản. Mỗi `shot` là 1 câu thoại (`text`) kèm các nhịp hình (`beats`).
- `voice.yaml`: giọng đọc và từ điển phát âm.
- `lam_video.py`: máy dựng. `--kiem` chỉ kiểm, `--xem` chụp ảnh nháp vào `out/anh-nhap/`, không tham số thì xuất `out/video.mp4`.
- `kiem_kich_ban.py`: bộ kiểm nhanh. Hook trong `.claude/settings.json` tự chạy nó mỗi lần sửa `video.json`.
- `../engine/`: máy dùng chung cho mọi tập. Không sửa.

## Luật kịch bản
- Cả video 50–70 giây, 7–10 câu thoại. Số chữ tùy giọng trong `voice.yaml`: 60 giây ≈ 230 chữ giọng Edge, ≈ 180 chữ giọng Gemini (bộ kiểm tự tính theo giọng đang chọn).
- Mỗi câu tối đa 32 chữ, nói như kể cho bạn bè nghe, xưng "bạn".
- Mỗi câu 1–2 nhịp hình. Nhịp thứ hai có `at` chép nguyên văn một cụm từ trong `text`.
- Chữ trên hình ngắn: mỗi dòng tối đa 5 từ, tối đa 2 dòng.
- Con số và sự kiện phải đúng. Không chắc thì bỏ, không đoán.

## Quy trình
1. Sửa `video.json`. Hook báo lỗi thì sửa cho hết.
2. Chạy `python lam_video.py --xem`, mở từng ảnh trong `out/anh-nhap/` để soi: chữ bị che, tràn mép, đè nhân vật.
3. Báo người dùng thấy gì. Chỉ xuất MP4 (`python lam_video.py`) khi người dùng nói ưng.
