# Thư mục này tự động cắt ghép video quay thô & đắp B-roll đồ họa chuẩn YouTube 16:9

Trợ lý AI (Google Antigravity lẫn Claude Code) tự nạp file luật này mỗi khi mở thư mục. Khi chủ kênh góp ý sửa bản dựng, hãy lưu bài học kèm ngày vào mục **Nhật ký luật riêng** cuối file để lần sau không lặp lại lỗi cũ.

## Các công cụ trong thư mục
- `nguyen-lieu/quay_tho.mp4`: video quay màn hình + thu âm thô cần edit (có khoảng lặng chết và câu nói vấp đọc lại).
- `nguyen-lieu/video_mau_nhip.mp4`: video mẫu để đo nhịp chuyển cảnh và bố cục tham khảo.
- `loc_video_tho.py`: chạy `python3 loc_video_tho.py` để bóc từng chữ theo mili-giây, dò khoảng lặng chết và đánh dấu câu nói nháp ra `nhap/ban_boc_tho.json`.
- `do_video_mau.py`: chạy `python3 do_video_mau.py` để đo nhịp đổi cảnh/phút, âm lượng LUFS và trích lưới 12 khung hình `nhap/luoi_khung_mau.jpg`.
- `ban_dung.json`: kịch bản dựng video (chỉ giữ các đoạn sạch `[giây_đầu, giây_cuối]` từ video gốc, gắn `zooms`, `marks` và thẻ B-roll đồ họa neo theo từ khóa nói).
- `kiem_ban_dung.py`: máy kiểm tự động chặn ngay nếu còn sót câu nói vấp, còn khoảng lặng chết `>= 0,95s`, nhãn `marks` đè nhau hoặc sai cấu trúc.
- `dung_video.py`: `--kiem` kiểm nhanh, `--xem` chụp ảnh nháp `out/anh-nhap/`, không tham số thì xuất `out/video_da_edit.mp4` (`1920×1080 @ 30fps`, `-16 LUFS` chuẩn YouTube) + `out/video_da_edit.srt`.

## Luật dựng video 16:9 (bắt buộc)
1. **Không bao giờ cắt mù không đọc bảng bóc lời:** Luôn chạy `python3 loc_video_tho.py` trước để đọc `nhap/ban_boc_tho.json`. Loại bỏ 100% các đoạn `goi_y_bo: true` (câu nói vấp/đọc lại) và các khoảng lặng chết.
2. **Đo video mẫu bằng số và mắt thật:** Nếu có video mẫu, chạy `python3 do_video_mau.py` và mở xem trực tiếp ảnh `nhap/luoi_khung_mau.jpg` để học nhịp đổi hình (mục tiêu `12–18` nhịp/phút, trung bình `3,5–5` giây đổi góc nhìn một lần).
3. **Xen kẽ video thật (`screenrec`) và thẻ B-roll đồ họa:**
   - Giữ cảnh `screenrec` ở đầu mỗi ý để khán giả thấy thao tác thật (có `zooms` phóng cận vùng đang nói và `marks` khoanh vàng). Không cần tự điền `"from"`/`"to"` trên `screenrec`: `dung_video.py` tự khóa khớp `1:1` theo giọng nói!
   - Ở nửa sau câu nói (neo bằng `"at": "<cụm 2–4 chữ có trong text>"`), chuyển sang thẻ B-roll (`kpi`, `big_number`, `checklist`, `kinetic`, `flow`) để găm con số/quy tắc vào mắt người xem.
4. **Từ vựng trên thẻ đồ họa:** Dùng chữ **"thiệt"** thay cho **"thật"** trên mọi chữ tự viết thêm (trừ *"sự thật"*, *"chân thật"*, *"thành thật"*).
5. **Quy tắc công cụ & soi mắt:**
   - Luôn sửa `ban_dung.json` bằng công cụ sửa file (`write_file`/`edit_file` hoặc `Write`/`Edit`), **cấm** ghi đè bằng lệnh shell để máy kiểm tự động gác cửa.
   - Chạy `python3 dung_video.py --xem`, mở **từng ảnh** trong `out/anh-nhap/` kiểm tra xem khung zoom hay nhãn vàng có che mất nút bấm/chữ quan trọng không, rồi mới chạy `python3 dung_video.py` xuất MP4 cuối.

## Nhật ký luật riêng (tự cập nhật sau mỗi lần sửa)
- *(Chưa có ghi chú mới)*
