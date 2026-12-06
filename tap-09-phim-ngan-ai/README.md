# Tập 9 · Làm phim ngắn AI giọng Nam Kỳ trên Google Flow (5 chặng, từ kịch bản tới CapCut)

Bộ mẫu để bạn tự làm một phim ngắn dọc 9:16, dài khoảng 1 phút, theo đúng cách trong video.
- Nhân vật nói giọng miền Tây và giữ nguyên mặt qua mọi cảnh.
- Bạn biết trước phim tốn bao nhiêu credit.

Phim mẫu trong tập: **"Cái lu đầu hiên"**, 11 cảnh, 74 giây, tốn **119 credit** Flow (đo ngày 06/12/2026).

> Google Flow đổi giao diện và giá khá thường. Tên nút và số credit trong bộ này đúng tới ngày 06/12/2026; lệch chút thì làm theo chữ trên màn hình của bạn.

## Cần có

| Thứ | Để làm gì |
|---|---|
| Tài khoản **Google Flow** có credit | Tạo nhân vật, bối cảnh, quay clip (Veo 3.1 Lite, Omni 1.2 Flash) |
| **Claude** (Claude Code hoặc claude.ai) | Viết kịch bản, hồ sơ nhân vật, shot card |
| **Python 3** | Chạy `namky_phonetic_hint.py` (chỉ dùng thư viện có sẵn, khỏi cài thêm) |
| **CapCut** | Ráp clip, nhạc, phụ đề rồi xuất video |

## Trong thư mục này

| File | Dùng ở chặng | Là gì |
|---|---|---|
| `de-bai/chang-1-kich-ban.txt` | 1 | Đề bài dán cho Claude: viết kịch bản micro drama miền Tây (đổi ý tưởng thành chuyện của bạn) |
| `de-bai/chang-1-sua.txt` | 1 | Ví dụ lượt góp ý sửa kịch bản theo luật quay trên Flow |
| `de-bai/chang-2-nhan-vat.txt` | 2 | Đề bài: chuyển hồ sơ nhân vật thành nội dung dán vô tab Nhân vật của Flow |
| `characters_mau.md` | 2 | Hồ sơ 2 nhân vật thiệt của phim mẫu: mô tả tạo hình + COSTUME LOCK + chỉ dẫn giọng Nam Kỳ + câu thoại mẫu |
| `de-bai/chang-3-shot-card.txt` | 3 | Đề bài: viết shot card cho từng cảnh |
| `shot_card_mau.md` | 3, 4 | Khuôn shot card, bảng chọn máy quay Veo/Omni, 14 luật viết thẻ, thẻ mẫu |
| `namky_phonetic_hint.py` | 3 | In dòng `Delivery:` mồi phát âm Nam Kỳ cho câu thoại |

## 5 chặng

### Chặng 1 · Kịch bản (Claude)
1. Mở `de-bai/chang-1-kich-ban.txt`, sửa dòng **Ý tưởng** thành chuyện của bạn, dán cho Claude.
2. Claude hỏi lại tối đa 3 câu, bạn trả lời gọn (vd `1a, 2a, 3a`).
3. Đọc bảng shot nó trả về. Góp ý kiểu `de-bai/chang-1-sua.txt`: cảnh nào đông người có thoại thì tách ra, cảnh câm thì không có tiếng người.

### Chặng 2 · Nhân vật & bối cảnh (Flow, 0 credit)
1. Dán `de-bai/chang-2-nhan-vat.txt` cho Claude để có file giống `characters_mau.md`.
2. Flow → project mới → tab **Nhân vật** → **Nhân vật mới** → dán mô tả tạo hình (cả dòng COSTUME LOCK) → tạo.
   - **Đừng bấm nút Định dạng.** Nút này viết lại mô tả thành ảnh chân dung nền trắng và bỏ mất dòng chân đất.
3. **Giọng tùy chỉnh:** chọn giọng gốc (nữ lớn tuổi: Gacrux · nam trẻ: Achird) → dán chỉ dẫn giọng → dán câu thoại mẫu → **Xem trước** → lưu → thêm vào nhân vật.
4. Bối cảnh: **Hình ảnh** · khung dọc 9:16 · x1 · Nano Banana Pro (Flow ghi "tốn 0 tín dụng"). Đặt tên ngắn cho từng ảnh.
5. **Soát từng ảnh bằng mắt:** đồ hiện đại lọt vô (đường bê tông, đồ nhựa) thì ghi rõ chất liệu + "no concrete, no pavement" rồi tạo lại.

### Chặng 3 · Shot card (Claude)
1. Đưa Claude kịch bản, hồ sơ nhân vật, danh sách bối cảnh và `shot_card_mau.md`, kèm đề bài `de-bai/chang-3-shot-card.txt`.
2. Mỗi câu thoại chạy:
   ```bash
   python3 namky_phonetic_hint.py "Lu nứt má biết. Má coi bây có than hông."
   ```
   Dán dòng `Delivery:` nó in ra vào thẻ. Dòng đầu cho biết câu có quá dài không (`OK` là được).
3. **Soát thẻ trước khi tốn credit:** tiêu đề thẻ phải bắt đầu bằng `###`, mỗi người thấy mặt phải có COSTUME LOCK, dòng cuối là "No subtitles, no captions…".

### Chặng 4 · Quay trên Flow
- **Đổi x2 → x1** trong bảng cài đặt: Flow mặc định tạo 2 bản mỗi lần bấm, tốn gấp đôi.
- **Cảnh câm (Veo 3.1 Lite):** Veo Lite **không nhận chip nhân vật**, nên quay 2 bước:
  1. **Hình ảnh** · Nano Banana Pro · 9:16, kéo chip nhân vật + bối cảnh, dán khối `khung` → ảnh khung đầu (0 credit). Ảnh này quyết định cỡ cảnh, tư thế, ánh sáng.
  2. **Video** · **Khung hình** · Veo 3.1 - Lite → ô **Bắt đầu** chọn ảnh vừa tạo → dán khối `text` → tạo (5 credit, 4–8 s).
- **Cảnh có thoại hoặc 2 người (Omni 1.2 Flash):** **Video** · **Thành phần** → kéo chip nhân vật + bối cảnh → kéo thanh **Độ dài** đúng thẻ → dán khối `text` → tạo (3 credit/giây).
- Tải từng clip về, soát: tay dư ngón, mặt đổi, đồ lạc thời, phụ đề rác. **Tiếng nền cảnh câm nghe bằng tai.**
- Clip dư vài giây thì cắt bớt lúc ghép, khỏi quay lại.

### Chặng 5 · Ghép & CapCut
1. CapCut → tạo project dọc 9:16 → kéo clip theo đúng thứ tự thẻ, cắt theo cột **Giữ** của thẻ.
2. Chừa ~2 giây lặng trước câu chốt: cú lật sẽ nặng hơn.
3. Thêm phụ đề cho các câu thoại, nhạc nền nhỏ dưới thoại (phim mẫu dùng 1 bài Flow Music không lời, đàn kìm + đàn tranh).
4. Xuất 9:16. Đăng YouTube nhớ tick **"nội dung bị thay đổi/tổng hợp"** vì clip AI trông như thật.

## Số đo thiệt của phim mẫu (06/12/2026)

| | Veo 3.1 Lite | Omni 1.2 Flash |
|---|---|---|
| Số cảnh | 7 | 4 |
| Credit | 7 × 5 = **35** | 28 giây × 3 = **84** |
| Thời gian ra clip | ~4–5 phút/clip | (cả lượt 10 clip chạy song song ~12 phút) |

- Nhân vật, giọng, bối cảnh, ảnh khung đầu: **0 credit**.
- Lượt quay đầu: 0 cảnh phải quay lại. Lệch thẻ còn giữ: 1 chữ "hổng" bị đọc thành "không", 1 tay nải biến thành khăn quàng, mặt bà Sáu hơi lệch giữa 1 clip.

## Gặp lỗi

| Lỗi | Cách sửa |
|---|---|
| Chip nhân vật bị mờ khi chọn Veo 3.1 Lite | Bình thường: Lite không nhận nhân vật → làm ảnh khung đầu (chặng 4) |
| Clip ra cỡ cảnh khác thẻ | Cỡ cảnh theo ảnh khung đầu: tạo lại ảnh, đừng sửa prompt video |
| Không thấy ảnh bối cảnh trong ô chọn thành phần | Ô chỉ hiện các mục gần nhất: gõ tên ảnh vào ô **Tìm kiếm thành phần** |
| Nhân vật nói giọng Bắc / mất chữ miền Tây | Kiểm thẻ có dòng `Delivery:` chưa; câu ngắn lại (công cụ báo `OK`) rồi quay lại riêng cảnh đó |
| Clip có chữ hoặc phụ đề rác | Thêm dòng cuối "No subtitles, no captions, no on-screen text, no watermarks." |
