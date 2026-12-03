# Tập 7 · Bộ Skill Antigravity: Tự Thiết Kế Bối Cảnh 3D & Dựng Shorts Kiểu Rick's Clips ("1-of-1 Painted 3D World")

Trợ lý AI (Google Antigravity lẫn Claude Code) tự nạp file luật này mỗi khi mở thư mục. Khi chủ kênh góp ý sửa ảnh nháp, hãy ghi bài học kèm ngày vào mục **Nhật ký luật riêng** cuối file để lần sau không lặp lại lỗi cũ.

## Kiến trúc thực chiến 2 tầng (áp vào chủ đề nào cũng ra bối cảnh 3D riêng)
1. **Tầng Lõi Khóa Sẵn (`ve_vat_lieu_3d.py` + `san_khau_ricks_3d.py` + `dung_phim.py` — KHÔNG CẦN SỬA):**
   - Lo trọn phần khó nhất: WebGL `Three.js` offline (`655 KB`), `ACESFilmicToneMapping`, sương mù chiều sâu `FogExp2`, đom đóm bokeh, hệ diễn viên 2D nét mực đa nhân vật đi bộ & cầm đạo cụ có bóng chân trên sàn, phụ đề bật nảy `2–4` chữ viền mực đen dày, màn mở/khép `Ink-Circle Iris` và xuất chuẩn YouTube Shorts `-15 LUFS`.
2. **Tầng Sáng Tạo Mở (`boi_canh_rieng.js` + `kich_ban_3d.json` — VIẾT MỚI THEO CHỦ ĐỀ CỦA BẠN):**
   - Khi chủ kênh nêu bất kỳ câu chuyện nào (quán cà phê, phòng ngủ, bệnh viện, nhà tù, ngân hàng, lớp học...), hãy đọc `.agents/skills/dung-3d/SKILL.md` để **tự dựng các bối cảnh 3D riêng trong `boi_canh_rieng.js`** rồi đạo diễn cảnh & góc máy trong `kich_ban_3d.json`.

## 4 nguyên tắc bắt buộc (được `kiem_du_an.py` gác cửa tự động trong `.agents/hooks.json`)
1. **Quy tắc 1-of-1 (Không tải tài nguyên mạng, không xài lại phòng lệch chủ đề):** Mọi bối cảnh trong `boi_canh_rieng.js` dựng 100% bằng hình học `Three.js` + chất liệu vẽ cọ `kit.*` offline, thiết kế riêng cho câu chuyện đang kể.
2. **Kiến trúc lai "Phòng 3D Kín 3 Vách + Nhân Vật 2D Nét Mực":** Dùng `kit.buildRoom3D(...)` để phòng có chiều sâu góc tường & ánh sáng thật; đặt mặt sàn ở `y = 0` và giữ bàn/quầy phía trước nhân vật cao `<= 1.05` để không che mặt.
3. **Ngôn ngữ camera điện ảnh & văn phong:** Mỗi cảnh di chuyển camera `>= 0.75`; giữ cùng phòng qua vết cắt phải nhảy góc `>= 0.85`; câu thoại `<= 34` chữ, xưng `"bạn"` `>= 3` lần/100 từ, dùng chữ **"thiệt"** thay **"thật"**.
4. **Chỉ xuất MP4 sau khi bảng QA 16 khung đạt 100%:** Luôn chạy `python3 dung_phim.py --xem`, mở xem trực tiếp `out/anh-nhap-3d/qa_sheet_16_khung.jpg` (chụp đầu & cuối mọi cú máy) để xác nhận sạch lỗi che mặt / lệch sàn rồi mới chạy `python3 dung_phim.py`.

## Nhật ký luật riêng (tự cập nhật sau mỗi lần sửa)
- `[2026-12-02]` Khi vẽ bóng má bằng `Canvas2D` (`g.clip()` + `g.arc()`), luôn khai báo lại `g.beginPath(); g.ellipse(...)` sau `g.restore()` trước khi `g.stroke()`; giữ vật cản tiền cảnh (thùng việc, quầy bàn, ly cốc lớn) thấp dưới vai nhân vật (`y <= 1.32`) để lộ trọn biểu cảm mặt; luôn mở soi bảng `qa_sheet_16_khung.jpg` ở cả đầu lẫn cuối quỹ đạo máy quay trước khi render bản chính.
