---
name: lam-shorts-60s
description: Viết và dựng video Shorts dọc 9:16 (1080x1920, khoảng 60 giây) giải thích một câu hỏi hấp dẫn — tự kiểm chứng số liệu từ nguồn uy tín, viết video.json, qua máy kiểm vùng an toàn Shorts, chụp và soi ảnh nháp 9:16, xuất MP4 chuẩn YouTube Shorts kèm phụ đề.
---

# Làm video Shorts 9:16 (60 giây)

Áp dụng quy trình 7 bước dưới đây cho câu hỏi hoặc chủ đề người dùng yêu cầu:

1. **Chốt yêu cầu ngắn gọn.** Nếu người dùng chưa nói rõ giọng đọc (`edge` miễn phí hay `gemini` tự nhiên) hoặc góc tiếp cận (đời thường dễ hiểu hay chuyên sâu kỹ thuật), hỏi nhanh 2–3 câu trước khi viết. Nếu người dùng đã chốt sẵn (ví dụ qua `/grill-me`), bắt tay làm ngay.
2. **Kiểm chứng số liệu gốc.** Tìm 4–6 ý cốt lõi trả lời câu hỏi từ nguồn chính thống (bài báo khoa học, đại học, tài liệu hãng, kỷ lục Guinness). Có thể dùng trình duyệt tích hợp (`/browser`) hoặc công cụ tìm kiếm web. Ghi nhớ nguồn của từng con số để báo lại cho người dùng; con số nào không đối chiếu được thì bỏ.
3. **Dàn ý 8–9 câu thoại nhịp nhanh.**
   - Câu 1 (0–5 giây): nêu nghịch lý hoặc câu hỏi gây tò mò ngay lập tức.
   - Các câu giữa: bóc tách nguyên nhân từng tầng kèm 2–3 con số đắt giá nhất.
   - Câu cuối: chốt lại quy tắc 1 câu gọn gàng và rủ người xem bình luận/chia sẻ.
   - Tuân thủ nghiêm `AGENTS.md`: mỗi câu tối đa 30 chữ, xưng `"bạn"`, dùng `"thiệt"` thay `"thật"`.
4. **Viết `video.json` bằng công cụ sửa file (`write_file` / `edit_file`).**
   - Xem mẫu nhịp hình khung dọc 9:16 trong [cac-loai-hinh.md](cac-loai-hinh.md).
   - Chỉ dùng `kinetic` (`"align": "center"`), `big_number`, `kpi` (tối đa 2 ô), `chapter`. Đổi nhịp hình liên tục mỗi 2–4 giây, không đặt 3 nhịp giống hệt nhau liền kề.
   - Nếu máy kiểm `.agents/hooks.json` chặn lưu và báo lỗi, đọc kỹ từng dòng lỗi và sửa ngay cho tới khi được phép lưu.
5. **Dựng nháp và soi từng khung 9:16 bằng mắt.**
   - Chạy `python3 lam_video.py --xem` (máy tự nhận `.venv` nếu đã cài ở thư mục gốc).
   - Kiểm tra dòng cảnh báo của HyperFrames (nếu có chữ hiện quá ngắn `line_unread`, dời cụm `"at"` sớm hơn).
   - Dùng công cụ đọc file ảnh mở **từng tấm ảnh** trong `out/anh-nhap/` để kiểm tra trực quan: chữ có bị cắt mép, quá sát hai biên, đè lên dải phụ đề hay che mặt nhân vật không. Phát hiện lỗi thì sửa `video.json` và chạy lại `--xem`.
6. **Báo cáo kết quả nháp.** Cho người dùng biết tổng thời lượng đo thiệt, danh sách nguồn kiểm chứng cho các con số trong bài và kết quả soi bộ ảnh nháp `out/anh-nhap/`.
7. **Xuất thành phẩm MP4 chuẩn YouTube Shorts.** Khi người dùng yêu cầu xuất luôn hoặc xác nhận ưng ý, chạy `python3 lam_video.py` để tạo `out/video.mp4` (`1080×1920 @ 30fps`, âm lượng chuẩn YouTube, in sẵn phụ đề ngắn trong vùng an toàn) và `out/video.srt`.
