---
name: edit-video
description: Tự động cắt khoảng lặng & câu nói vấp từ video quay thô, đo nhịp video mẫu, chèn zoom + thẻ B-roll đồ họa theo từ khóa nói và xuất MP4 16:9 chuẩn YouTube (-16 LUFS).
---

# Quy trình 6 bước tự Edit Video từ bản quay thô (`/edit-video`)

Đọc kỹ `AGENTS.md` và tài liệu mẫu nhịp hình tại [cac-loai-hinh-16x9.md](cac-loai-hinh-16x9.md) trước khi viết `ban_dung.json`.

## Các bước thực hiện
1. **Bóc lời & dò lỗi bản thu thô:** Chạy `python3 loc_video_tho.py` → đọc `nhap/ban_boc_tho.json` để nắm chính xác các đoạn sạch cần giữ (`goi_y_bo: false`), mốc giây từng chữ và các đoạn nói vấp / khoảng lặng chết cần loại bỏ.
2. **Đo nhịp video mẫu (nếu có):** Chạy `python3 do_video_mau.py` → đọc `nhap/thong_so_mau.json` và **mở xem trực tiếp ảnh `nhap/luoi_khung_mau.jpg`** để lấy mục tiêu nhịp chuyển cảnh (`beats_per_min`) và tỷ lệ xen kẽ cảnh màn hình vs thẻ đồ họa.
3. **Thiết kế `ban_dung.json` bằng công cụ sửa file (`write_file` / `edit_file`):**
   - Liệt kê các đoạn sạch vào `"shots"`, mỗi đoạn có `"id"`, `"clip": [from_s, to_s]`, `"text"` (chép lời của đoạn đó từ `ban_boc_tho.json`), `"progress"` (`1..3` tương ứng `"progress_labels"`) và `1–2` nhịp `"beats"`.
   - Với nhịp `"screenrec"`, **bỏ trống `"from"` và `"to"`** để máy tự khóa tốc độ `1:1` khớp tiếng nói; thêm `"zooms"` (`scale` từ `1.3` đến `1.7`) và `"marks"` khoanh đúng khu vực thao tác trên màn hình.
   - Với nhịp thứ 2 trong câu, đặt `"at"` là cụm `2–4` chữ chép nguyên văn từ `"text"` để bật thẻ B-roll (`kpi`, `big_number`, `checklist`, `kinetic`, `flow`) đúng mili-giây người nói đọc tới từ đó.
4. **Dựng bản nháp & kiểm kỹ thuật:** Chạy `python3 dung_video.py --xem` (tự động kiểm `kiem_ban_dung.py`, kiểm `hyperframes check` và chụp từng nhịp ra `out/anh-nhap/`).
5. **Soi từng khung ảnh bằng mắt thật:** Mở đọc **tất cả** file `.png` trong `out/anh-nhap/`. Kiểm tra: (a) khung `marks` có che chữ đang đọc trên màn hình không, (b) tâm `zoom` có cắt mất số quan trọng ở rìa không, (c) chữ trên thẻ B-roll có gọn, dễ đọc không. Phát hiện lỗi thì sửa `ban_dung.json` và chụp lại `--xem`.
6. **Xuất MP4 chuẩn YouTube:** Khi toàn bộ ảnh nháp sạch lỗi, chạy `python3 dung_video.py` để xuất `out/video_da_edit.mp4` (`1920×1080 @ 30fps`, `-16.0 LUFS`) kèm `out/video_da_edit.srt`.
