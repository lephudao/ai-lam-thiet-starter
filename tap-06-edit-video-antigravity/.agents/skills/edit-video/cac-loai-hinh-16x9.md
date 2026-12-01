# Các loại nhịp hình (`beats`) cho bản Edit Video ngang 16:9 (`1920×1080`)

Mỗi đoạn sạch (`shot`) trong `ban_dung.json` có dạng:
```json
{
  "id": "s02_do_net",
  "clip": [20.1, 29.4],
  "progress": 1,
  "text": "Đầu tiên, bạn khóa độ phân giải ở mức Full HD ba mươi khung hình một giây, và bật chế độ không làm phiền để tin nhắn riêng không nhảy lên giữa chừng.",
  "beats": [
    {
      "type": "screenrec",
      "title": "Cài đặt quay màn hình · Khóa chuẩn gốc",
      "zooms": [{"at": 0.25, "x": 0.35, "y": 0.42, "scale": 1.45, "hold": 2.2}],
      "marks": [{"at": 0.3, "until": 0.85, "x": 0.14, "y": 0.34, "w": 0.44, "h": 0.16, "text": "1920×1080 · 30 FPS"}]
    },
    {
      "at": "chế độ không làm phiền",
      "type": "checklist",
      "tr": "slide",
      "title": "2 nút gạt trước khi bấm quay",
      "items": [
        {"ok": true, "t": "Khóa [[Full HD 1080p · 30fps]] nhẹ máy"},
        {"ok": true, "t": "Bật [[Không làm phiền]] chặn tin nhắn nhảy"}
      ]
    }
  ]
}
```
Đánh dấu màu trên thẻ đồ họa: `[[chữ]]` tô vàng `#FFC83D`, `{{chữ}}` tô đỏ `#FF5C77`.

## 1. `screenrec` — Cảnh video quay màn hình gốc (tự khóa tiếng `1:1` khi không ghi `from`/`to`)
- `"title"`: tiêu đề thanh cửa sổ phía trên.
- `"crop"`: `[x, y, w, h]` theo tỉ lệ `0..1` (tùy chọn, mặc định lấy trọn khung `16:9`).
- `"zooms"`: `[{"at": 0.25, "x": 0.5, "y": 0.45, "scale": 1.45, "hold": 2.0}]` (`at` là tỉ lệ `0..1` trong nhịp; `scale` nên từ `1.25` đến `1.65`).
- `"marks"`: `[{"at": 0.3, "until": 0.85, "x": 0.15, "y": 0.35, "w": 0.45, "h": 0.16, "text": "nhãn ngắn <= 4 chữ"}]`. Nếu có 2 nhãn trong cùng 1 nhịp, bắt buộc đặt `"until"` ở nhãn trước nhỏ hơn `"at"` của nhãn sau để không đè nhau!

## 2. `kpi` — Bảng 2–3 con số so sánh (B-roll số liệu)
```json
{
  "at": "trừ mười sáu LUFS",
  "type": "kpi",
  "tr": "zoom",
  "title": "Chuẩn âm lượng giọng nói YouTube",
  "items": [
    {"label": "THU THÔ MẶC ĐỊNH", "steps": ["-24 LUFS"], "sub": "Nhỏ, người xem phải vặn loa"},
    {"label": "CHUẨN YOUTUBE", "steps": ["-24", "-16 LUFS"], "sub": "Rõ, dày và đều tiếng"}
  ]
}
```
*(Mẹo tránh số `0` lúc chụp nháp: đặt giá trị khởi đầu có ý nghĩa hoặc đặt thẳng `["-16 LUFS"]`).*

## 3. `big_number` — Thẻ 1 con số đếm lớn
```json
{
  "at": "một trăm năm mươi phần trăm",
  "type": "big_number",
  "icon": "eye",
  "tone": "good",
  "run": 0.35,
  "label": "PHÓNG CỠ CHỮ TRÌNH DUYỆT",
  "steps": ["100%", "150%"],
  "sub": "Đọc sắc nét ngay trên màn hình điện thoại"
}
```

## 4. `checklist` — Danh sách tích xanh `✓` / gạch đỏ `✗`
```json
{
  "type": "checklist",
  "title": "Kiểm nhanh trước giờ bấm máy",
  "items": [
    {"ok": true, "t": "Full HD [[1920×1080 @ 30fps]]"},
    {"ok": true, "t": "Phóng chữ trình duyệt [[150%]]"},
    {"ok": true, "t": "Chuẩn hóa âm thanh [[-16 LUFS]]"}
  ]
}
```

## 5. `kinetic` — Chữ chuyển động lớn cho câu mở / câu chốt
```json
{
  "type": "kinetic",
  "align": "center",
  "size": "l",
  "kicker": "MẸO QUAY MÀN HÌNH",
  "lines": ["Chỉnh [[3 nút]] trong 40 giây", "Đỡ hậu kỳ {{cả buổi chiều}}"]
}
```

## 6. `flow` — Sơ đồ luồng 3 bước có mũi tên chạy
```json
{
  "type": "flow",
  "title": "Quy trình 40 giây trước khi quay",
  "nodes": [
    {"icon": "film", "label": "1080p · 30fps", "sub": "Tắt thông báo"},
    {"icon": "eye", "label": "Zoom 150%", "sub": "Rõ trên điện thoại", "hot": true},
    {"icon": "mic", "label": "-16 LUFS", "sub": "Âm lượng chuẩn"}
  ]
}
```
