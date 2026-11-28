---
name: lam-video-60s
description: Viết và dựng video 60 giây giải thích một câu hỏi (ví dụ "vì sao pin điện thoại bị chai") trong thư mục này - tìm ý đúng, viết video.json, kiểm, chụp ảnh nháp, soi ảnh, xuất MP4. Dùng khi người dùng muốn làm video mới hoặc đổi chủ đề video.
argument-hint: "[câu hỏi của video]"
---

# Làm video 60 giây: $ARGUMENTS

1. **Tìm ý đúng.** Liệt kê 4–6 ý chính trả lời câu hỏi, mỗi ý kèm nguồn uy tín (trang của hãng, trường đại học, bách khoa). Con số nào không có nguồn thì bỏ.
2. **Dàn ý 7–10 câu.** Câu 1 nêu câu hỏi gây tò mò. Các câu giữa giải thích từng bước, mỗi câu một ý. Câu cuối tóm lại trong một câu và rủ người xem làm một việc.
3. **Viết lại `video.json`.** Đổi `title`, giữ `brand`. Chọn loại hình cho từng nhịp theo [cac-loai-hinh.md](cac-loai-hinh.md). Đổi loại hình liên tục, đừng để 3 nhịp `kinetic` liền nhau.
4. **Sửa theo hook.** Mỗi lần ghi `video.json`, hook chạy `kiem_kich_ban.py`. Có lỗi thì sửa tới khi hết.
5. **Soi ảnh nháp.** Chạy `python lam_video.py --xem`. Đọc cảnh báo `line_unread` của HyperFrames (chữ hiện quá ngắn, không kịp đọc): dời `at` sớm hơn hoặc gộp nhịp. Rồi mở **từng** ảnh trong `out/anh-nhap/`, ghi lại chỗ hỏng (chữ tràn, bị che, đè lên nhân vật, số chưa kịp hiện, khung trống), sửa, chạy lại.
6. **Báo người dùng.** Gửi độ dài video, nguồn của từng con số, 2–3 ảnh nháp tiêu biểu. Hỏi họ có ưng không.
7. **Xuất video.** Chỉ khi người dùng nói ưng mới chạy `python lam_video.py`, ra `out/video.mp4` và phụ đề `out/video.srt`.
