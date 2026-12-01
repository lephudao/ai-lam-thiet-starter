# Các loại nhịp hình an toàn cho khung dọc Shorts 9:16 (`1080×1920`)

Mỗi câu thoại (`shot`) có 1–2 nhịp hình (`beats`). Nhịp đầu tiên không ghi `"at"`; nhịp thứ hai ghi `"at"` là cụm từ chép nguyên văn từ `"text"`.
Đánh dấu màu chữ: `[[chữ]]` tô vàng nổi bật, `{{chữ}}` tô đỏ cảnh báo.

## Trường dùng chung
- `"tr"`: `"cut"` (mặc định), `"wipe"`, `"zoom"`, `"slide"`.
- `"bg"`: `"navy"` (mặc định), `"ink"`, `"plum"`, `"cobalt"`, `"yellow"`, `"hazard"`.
- `"host"`: `{"pos": "right|left|corner|center|none", "face": "happy|shocked|thinking|wink|skeptical|neutral", "arm": "idle|point|chin"}`.

## 1. `kinetic` — Chữ lớn bật từng từ (luôn đặt `"align": "center"` trên 9:16)
```json
{
  "type": "kinetic",
  "align": "center",
  "size": "l",
  "kicker": "NGHỊCH LÝ AI",
  "lines": ["Lộn nhào [[cực siêu]]", "Cầm trứng {{lại vỡ}}?"],
  "host": {"pos": "right", "face": "shocked", "arm": "point"}
}
```
- `"size"`: `"xl"` (1–2 từ thật ngắn), `"l"` (mặc định, 2–4 từ/dòng), `"m"` (3–5 từ/dòng). Tối đa **3 dòng**.

## 2. `big_number` — Con số đếm nhảy cỡ lớn
```json
{
  "type": "big_number",
  "icon": "spark",
  "tone": "good",
  "run": 0.35,
  "label": "CẢM BIẾN XÚC GIÁC",
  "steps": ["0", "17.000"],
  "sub": "điểm nhạy trên 1 bàn tay",
  "host": {"pos": "left", "face": "shocked"}
}
```
- Đặt `"run": 0.35` để con số đích dừng lại đủ lâu cho mắt người xem đọc kịp.

## 3. `kpi` — Bảng 2 thẻ đối chiếu dọc (TỐI ĐA 2 Ô trên 9:16)
```json
{
  "type": "kpi",
  "items": [
    {"label": "XƯƠNG BÀN TAY", "steps": ["0", "27"], "sub": "khúc xương nhỏ"},
    {"label": "BẬC TỰ DO", "steps": ["0", "27"], "sub": "hướng xoay khéo léo"}
  ],
  "host": {"pos": "right", "face": "thinking", "arm": "chin"}
}
```
- Lưu ý: Trên khung 9:16 các ô `kpi` xếp chồng dọc, nên chỉ để **tối đa 2 ô** và không thêm `"title"` dài để tránh chạm dải phụ đề.

## 4. `chapter` — Thẻ chuyển ý mạnh
```json
{
  "type": "chapter",
  "num": "BÍ MẬT #1",
  "title": "Làn da biết báo trước",
  "sub": "Phản xạ trước khi tuột tay"
}
```

Icon hỗ trợ sẵn: `clock code browser film mic eye coin folder file wave check x bolt music mute cursor spark robot phone`.
