# Tập 6 · Làm cùng Thiệt: Dùng Google Antigravity Tự Edit Video Quay Thô (Khỏi Tốn $20 Claude)

Đi kèm video **Tập 06** của kênh **AI Làm Thiệt**. Chỉ cần bỏ file video bạn vừa quay màn hình/máy ảnh vào `nguyen-lieu/quay_tho.mp4`, mở thư mục này trong **Google Antigravity App** (giao diện **Knowledge Work** không cần mở cửa sổ dòng lệnh, chạy miễn phí trên `Gemini 4 Hydrogen` hoặc gói Pro `Orchestrator`), trợ lý sẽ tự:
1. **Đọc từng chữ theo mili-giây** (`loc_video_tho.py`), cắt phăng mọi khoảng lặng chết và các câu bạn nói vấp/đọc lại,
2. **Đo nhịp cắt & rút lưới 12 khung hình** từ bất kỳ video mẫu nào bạn thích (`do_video_mau.py`) để học nhịp bằng mắt thật chứ không đoán mò,
3. **Tự dựng bản edit `16:9` hoàn chỉnh** (`dung_video.py`): phóng cận (`zoom`) + khoanh vàng (`marks`) đúng vùng đang thao tác, bật thẻ B-roll đồ họa khớp từ khóa nói và nâng âm lượng từ thu thô nhỏ xíu lên chuẩn **`-16.0 LUFS`** của YouTube!

| File / Thư mục | Chức năng |
|---|---|
| `AGENTS.md` / `CLAUDE.md` | Luật dựng video + mục *Nhật ký luật riêng* để AI nhớ ghi chú sửa lỗi của bạn |
| `.agents/hooks.json` | Máy kiểm tự động của Antigravity (`PreToolUse` gác cửa `edit_file\|write_file`) |
| `.agents/skills/edit-video/` | Quy trình 6 bước `/edit-video` kèm tài liệu nhịp hình `16:9` |
| `nguyen-lieu/quay_tho.mp4` | Video quay màn hình + thu âm thô mẫu (có sẵn khoảng lặng chết & 2 câu nói nhầm để thử ngay!) |
| `nguyen-lieu/video_mau_nhip.mp4` | Video mẫu chuẩn nhịp nhanh để thử tính năng học style bằng số thật |
| `loc_video_tho.py` | Bóc lời từng từ (`whisper-cli`) + dò khoảng lặng & câu nói nháp ra `nhap/ban_boc_tho.json` |
| `do_video_mau.py` | Đo nhịp cắt/phút, âm lượng LUFS & xuất lưới khung `4×3` `nhap/luoi_khung_mau.jpg` |
| `dung_video.py` | Máy cắt ghép & xuất `out/video_da_edit.mp4` (`1920×1080 @ 30fps`, `-16 LUFS`) + `.srt` |
| `kiem_ban_dung.py` | Bộ chặn lỗi sót câu nháp, sót khoảng lặng chết, đè nhãn vàng |

---

## 5 câu nhắc dán thẳng vào Google Antigravity App (`Knowledge Work`)

### 1. Hỏi ngược `/grill-me` để chốt gu dựng video của riêng bạn
```text
/grill-me Đọc AGENTS.md rồi hỏi ngược mình 4 câu trắc nghiệm ngắn để chốt phong cách dựng cho video trong nguyen-lieu/quay_tho.mp4 (mức độ chèn thẻ B-roll đồ họa, cách phóng to màn hình, nhãn tiến độ góc trên và tên thương hiệu góc khung).
```

### 2. Đo nhịp video mẫu bằng số thật & bóc sạch lỗi bản quay thô
```text
Hãy chạy công cụ đo video mẫu nguyen-lieu/video_mau_nhip.mp4 và bóc lời bản quay thô nguyen-lieu/quay_tho.mp4, mở xem tấm lưới khung hình nhap/luoi_khung_mau.jpg rồi tóm tắt cho mình: video thô đang bị bao nhiêu giây khoảng lặng chết, mấy câu nói vấp cần cắt bỏ, và mình nên dựng theo nhịp mấy giây đổi hình một lần?
```

### 3. Tự động cắt ghép & dựng bản nháp đầu tiên (`v1`)
```text
/edit-video Hãy dựng bản sạch cho nguyen-lieu/quay_tho.mp4 theo đúng nhịp vừa đo từ video mẫu: cắt sạch mọi khoảng lặng chết và câu nói vấp, phóng cận vào đúng nút đang nói trên màn hình, chèn thẻ số/checklist ở các ý đắt giá rồi chụp ảnh nháp out/anh-nhap/ và mở từng tấm kiểm tra.
```

### 4. Ghi chú sửa lỗi theo giây & dạy AI nhớ luật lâu dài (`v1 → v2`)
```text
Mình xem ảnh nháp thấy cần chỉnh 2 chỗ: [ghi mốc giây hoặc tên cảnh bạn muốn đổi khung zoom / đổi thẻ số]. Hãy sửa đúng chỗ đó, kiểm tra lại ảnh nháp, đồng thời ghi bài học kèm ngày hôm nay vào mục Nhật ký luật riêng cuối file AGENTS.md để lần sau không lặp lại lỗi này nữa.
```

### 5. Xuất MP4 `16:9` chuẩn YouTube + phụ đề `.srt`
```text
Ảnh nháp đẹp và sạch hết rồi, xuất file MP4 thành phẩm cho mình.
```
→ Mở xem ngay thành phẩm tại `out/video_da_edit.mp4` kèm phụ đề rời `out/video_da_edit.srt`!
