# Tập 3 · Làm video giải thích có lời + đồ thị sống bằng Claude Code

Đi kèm video **"Làm Video Giải Thích Triệu View Bằng Claude Code (Đo Số Thiệt)"** của kênh **AI Làm Thiệt**.
Trong thư mục này có sẵn **video giải thích mẫu 2 phút "Bẫy Lương 30 Triệu Ở Sài Gòn"** (36 cảnh xen kẽ, 4 loại đồ thị nhảy khớp từng chữ trong câu nói, 3 nhân vật diễn chung, tự dàn lại khung dọc `9:16` cho Shorts) cùng **bộ số đo thiệt của 14 video giải thích**.

| Trong thư mục này | Dùng để làm gì |
|---|---|
| `explainer_demo.json` | Kịch bản + 36 cảnh hình + 4 loại đồ thị + thông số dọc `"v"` |
| `build_explainer.py` | Máy dựng một lệnh: tạo giọng đọc miễn phí → kiểm lỗi → chụp ảnh nháp → xuất MP4 `16:9` hoặc `9:16` |
| `so-do-14-video.json` | Số đo thiệt của 14 video tham khảo (8 trúng, 4 flop cùng kênh, 1 dọc, 1 demo gốc) |
| `danh-sach-video.txt` | Danh sách 14 mã video YouTube đã đo |
| `do_video_giai_thich.py` | Script rút bảng quy luật và chấm khoảng cách (`gap`) video của bạn so với nhóm trúng |

---

## Mức 1 · Chạy thử video mẫu (1 lệnh, không cần khoá API trả phí)

1. Ở thư mục gốc của bộ code, bật môi trường Python (nếu đã làm ở Tập 1 hoặc Tập 2 thì chỉ cần `source .venv/bin/activate`):
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Chạy kiểm tra + chụp lưới ảnh nháp trước khi xuất video (~1 phút):
   ```bash
   cd tap-03-video-giai-thich
   python build_explainer.py --xem
   ```
   Mở `out/anh-canh/contact-sheet-1.jpg` xem bằng mắt để chắc chắn không có chữ đè hay lệch khung.
3. Xuất thành phẩm MP4 `16:9` (hoặc thêm `--doc` để xuất bản dọc `9:16` đăng Shorts):
   ```bash
   python build_explainer.py
   python build_explainer.py --doc
   ```

---

## Mức 2 · Đổi sang chủ đề & gói nhân vật riêng của kênh bạn

Mở `explainer_demo.json`, đổi đúng 1 dòng `"style_pack"` ở đầu file để chọn ngoại hình nhân vật:
- `"vault_capsule"` — Đầu cầu tối 2.5D + thân phát sáng (hợp Tài chính, Kinh tế, Giả định)
- `"flat_office"` — Nhân vật công sở có tóc, kính, cổ áo (hợp Công sở, Tâm lý hành vi)
- `"thiet_signature"` — Nét vẽ viền đậm hoạt hình (bản starter dùng nhân vật áo cam chung, bạn tuỳ biến thoải mái ở `engine/film_head.py`)

**4 loại đồ thị sống có sẵn (`"mode": "chart"`):**
1. `"counter_freeze"` — Bộ đếm tiền/phần trăm đóng băng đúng cụm từ (`"freeze_at": "không đồng"`).
2. `"dot_matrix"` — Lưới 100 chấm sáng đổi màu theo từng nhóm chi phí.
3. `"dual_curve"` — Hai đường cong SVG tách nhánh + ghim nhãn chốt.
4. `"split_verdict"` — Bảng so sánh 2 cột (ngang ở `16:9`, tự xếp trên-dưới ở `9:16`).

**Nhờ Claude Code viết kịch bản mới cho bạn:**
```
Đọc tap-03-video-giai-thich/README.md và explainer_demo.json. Hãy đổi explainer_demo.json sang chủ đề [chủ đề của bạn], dùng gói nhân vật "flat_office", giữ đúng quy luật nhóm trúng (khoảng 16 lần cắt/phút, tỉ lệ cảnh đồ thị ~15%, nền tường ấm editorial_warm). Chạy python build_explainer.py --xem để mình xem ảnh nháp trước khi xuất MP4.
```

---

## Mức 3 · Quy luật số đo thiệt (để không dẫm lại lỗi bản `v1` và `v2`)

| Chỉ số | Trung vị 8 video trúng | Lỗi thường gặp ở bản nhái | Cách giữ chuẩn trong `explainer_demo.json` |
|---|---:|---|---|
| Cắt cảnh / phút | `16,2` (`~3,6s`/cảnh) | Để 1 cảnh nói suông `8–12s` | Mỗi câu thoại tách `2` nhịp hình đối lập trong `"scenes"` |
| Tỉ lệ cảnh đồ thị | `15,5%` | Nhồi đồ thị `> 35%` giống chiếu slide | Cứ `5–6` cảnh nhân vật diễn mới đặt `1` đồ thị đinh |
| Độ sáng & bão hoà | `131,6` · bão hoà `0,258` | Nền đen đặc + chữ xanh neon chói mắt | Giữ `"look": {"pool": true, "palette": "editorial_warm"}` |
| Soi lại bằng mắt | Bắt buộc | Máy báo `0` lỗi nhưng chữ xén mép | Luôn mở `out/anh-canh/contact-sheet-*.jpg` kiểm bằng mắt |
