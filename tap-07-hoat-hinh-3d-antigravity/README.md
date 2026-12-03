# Tập 7 · Bộ Skill Antigravity (chạy được trên gói Free): Tự Dựng Bối Cảnh 3D & Làm Phim Shorts Kiểu Rick's Clips Cho Mọi Chủ Đề

Đi kèm video **Tập 07** của kênh **AI Làm Thiệt**. Mở thư mục này trong **Google Antigravity App** (giao diện **Knowledge Work** không cần mở cửa sổ dòng lệnh, dùng được trên gói Free với `Gemini 4 Hydrogen`; chế độ `Orchestrator` cần gói trả phí), bạn áp dụng được ngay phương pháp **"1-of-1 Flat Ink Stickmen in a Painted 3D World"** cho **bất kỳ ý tưởng câu chuyện nào của riêng bạn**:

> **Nói thiệt về chi phí (kiểm ngày 03/12/2026, nguồn `antigravity.google/docs/plans`):**
> - Google Antigravity có gói **Free $0/tháng** dùng `Gemini 4 Hydrogen`, nhưng có **hạn mức theo tuần** (mức tiêu hao tính theo khối lượng việc của trợ lý, Google không công bố số lượt cụ thể). Dựng phim 3D tốn khá nhiều lượt: bạn có thể chạm trần giữa tuần và phải chờ làm mới, hoặc nâng gói **Google AI Pro**.
> - `Gemini 4 Neon/Carbon` và chế độ `Orchestrator` cần gói trả phí.
> - Tác giả **chưa đo** một phim 45 giây tốn bao nhiêu phần trăm hạn mức tuần của gói Free.
> - Giọng đọc `Gemini` cần một key Google miễn phí (có giới hạn số lần gọi); giọng `Edge` mặc định không cần key.
> - `Three.js` (kèm sẵn), `FFmpeg`, `Python`, `Node.js`, `HyperFrames` là công cụ miễn phí.

- **Không bị khóa vào vài căn phòng mẫu cố định:** Phần lõi khó nhất (`Three.js` offline `655 KB`, ánh sáng điện ảnh `ACESFilmic`, nhân vật nét mực đi bộ & cầm đạo cụ, phụ đề bật nảy `2–4` chữ viền mực dày, màn tròn `Ink-Circle Iris`, chuẩn hóa âm thanh `-15 LUFS`) đã được khóa an toàn trong máy dựng; còn tệp **`boi_canh_rieng.js`** mở hoàn toàn để trợ lý AI **tự lắp ráp bối cảnh 3D mới tinh** khớp 100% câu chuyện của bạn (quán cà phê, phòng ngủ, ngân hàng, lớp học, bệnh viện, hầm ngầm...).
- **Tự kiểm bằng bảng QA 16 khung trước khi xuất:** Lệnh `--xem` tự chụp 16 mốc đầu–cuối của mọi cú lia máy ghép thành bảng `out/anh-nhap-3d/qa_sheet_16_khung.jpg` để AI tự bắt lỗi che mặt hay lệch đạo cụ trước khi kết xuất MP4.

| File / Thư mục | Chức năng |
|---|---|
| `AGENTS.md` / `CLAUDE.md` | Quy tắc kiến trúc 1-of-1, ngôn ngữ camera & *Nhật ký luật riêng* |
| `.agents/hooks.json` | Chốt chặn tự động `PreToolUse` & `Stop` qua `kiem_du_an.py` |
| `.agents/skills/{mo-style,dung-3d}/` | 2 Skill thực chiến gọi bằng dấu `/` trong ô chat Antigravity |
| `boi_canh_rieng.js` | **Tệp bối cảnh 3D mở** — AI tự viết căn phòng & đạo cụ 3D mới theo chủ đề của bạn |
| `kich_ban_3d.json` | Kịch bản thoại, diễn viên (`actors`), đạo cụ cầm tay & quỹ đạo máy quay 3D |
| `ve_vat_lieu_3d.py` | Thư viện cọ sơn (`kit.*`), khung phòng 3D 3 vách, bàn quầy, ly cốc & nhân vật nét mực |
| `san_khau_ricks_3d.py` | Lõi WebGL `Three.js` điện ảnh + phụ đề bật nảy từng cụm ngắn + `Ink-Circle Iris` |
| `kiem_du_an.py` | Kiểm đồng bộ `boi_canh_rieng.js` & `kich_ban_3d.json`, chặn URL mạng & góc máy đứng đơ |
| `dung_phim.py` | Máy dựng một lệnh (`--kiem`, `--xem` xuất bảng QA 16 khung, xuất MP4 + `.srt`) |

---

## 5 câu nhắc dán thẳng vào Google Antigravity App (`Knowledge Work`)

### 1. Hỏi ngược `/grill-me` chốt chủ đề riêng của bạn
```text
/grill-me Đọc AGENTS.md rồi hỏi ngược mình 4 câu trắc nghiệm ngắn để chốt: câu chuyện hoặc hiệu ứng tâm lý mình muốn làm phim 3D dài 40-45 giây là gì, cần những bối cảnh phòng/phố 3D nào, dẫn chứng thực tế nào và giọng đọc nào.
```

### 2. Mổ DNA nhịp cắt & ánh sáng từ video mẫu (`/mo-style`)
```text
/mo-style Hãy chạy công cụ do_style_mau.py đo thông số DNA của video mẫu trong nguyen-lieu/, mở xem tấm lưới 12 khung hình trong nhap/ rồi tóm tắt nhịp cắt và độ sáng chuẩn trước khi thiết kế bối cảnh mới.
```

### 3. Tự dựng bối cảnh 3D mới & viết kịch bản cho chủ đề của bạn (`/dung-3d`)
```text
/dung-3d Dựa trên chủ đề mình vừa chọn, hãy thiết kế mới hoàn toàn các bối cảnh 3D riêng trong boi_canh_rieng.js (dùng các hàm kit.* và hình học Three.js offline, không dùng lại bối cảnh đồng hồ cũ), rồi viết kich_ban_3d.json (6-7 cảnh) có diễn viên cầm đạo cụ và quỹ đạo camera dolly/crane vượt qua bài kiểm kiem_du_an.py.
```

### 4. Chụp & soi bảng QA 16 khung hình đầu–cuối mỗi cú máy
```text
Hãy chạy dung_phim.py --xem để xuất bảng out/anh-nhap-3d/qa_sheet_16_khung.jpg, mở xem trực tiếp tấm bảng 16 khung đó để kiểm tra kỹ không có đạo cụ 3D nào che mặt nhân vật và chân chạm đúng mặt sàn, nếu lệch chỗ nào thì tự chỉnh lại cho chuẩn.
```

### 5. Xuất thành phẩm MP4 chuẩn YouTube Shorts + phụ đề `.srt`
```text
Bảng QA 16 khung đã đẹp và sạch lỗi 100% rồi, hãy chạy dung_phim.py xuất file MP4 thành phẩm chuẩn YouTube Shorts (-15 LUFS) kèm phụ đề .srt cho mình.
```
