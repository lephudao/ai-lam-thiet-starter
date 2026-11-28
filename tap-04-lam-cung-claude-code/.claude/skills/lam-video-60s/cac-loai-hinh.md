# Các loại hình cho `beats` trong video.json

Mỗi nhịp là một object có `type`. Nhịp đầu của câu không có `at`; nhịp sau có `at` là cụm từ chép nguyên văn từ `text`.
Trong chữ: `[[chữ]]` tô vàng (ý chính), `{{chữ}}` tô đỏ (cái sai, cái xấu).

## Trường dùng chung (không bắt buộc)
- `tr`: chuyển cảnh `cut` (mặc định), `wipe`, `zoom`, `slide`, `none`.
- `bg`: nền `navy` (mặc định), `ink`, `plum`, `cobalt`, `yellow`, `hazard`.
- `host`: nhân vật `{"pos": "right|left|corner|center|none", "face": "happy|shocked|thinking|wink|skeptical|neutral", "arm": "idle|point|chin", "bubble": "lời trong bong bóng"}`.

## kinetic: chữ to hiện từng từ
```json
{"type": "kinetic", "size": "xl|l|m", "lines": ["Pin bị [[chai]]", "vì sao?"], "host": {"pos": "right", "face": "thinking", "arm": "chin"}}
```
`size` mặc định `l`. Dòng chữ quá rộng thì hook báo, cứ ngắt dòng hoặc giảm `size`.

## big_number: một con số đếm chạy
```json
{"type": "big_number", "icon": "bolt", "tone": "good|bad|neutral", "label": "SAU 500 LẦN SẠC", "steps": ["100%", "80%"], "sub": "nguồn: trang của hãng"}
```
Số cuối chỉ hiện sau `0,25 s + run × độ dài nhịp` (`run` mặc định 0.6). Đặt `at` sớm trong câu để nhịp dài từ 3 giây, hoặc giảm `run` (vd 0.35), không thì số chính lóe lên rồi mất.

## checklist: danh sách tick ✓ / gạch ✗ / đánh số
```json
{"type": "checklist", "title": "Làm pin bền hơn", "items": [{"t": "Tránh để máy nóng", "ok": true}, {"t": "Sạc qua đêm liên tục", "ok": false}, {"t": "Bước không đánh giá"}]}
```

## flow: các nút nối bằng mũi tên
```json
{"type": "flow", "title": "Một lần sạc", "nodes": [{"icon": "bolt", "label": "Sạc", "sub": "ion đi vào"}, {"icon": "phone", "label": "Dùng", "sub": "ion đi ra", "hot": true}]}
```

## kpi: 2–3 thẻ số
```json
{"type": "kpi", "title": "So sánh", "items": [{"label": "Mát", "steps": ["0", "20"], "sub": "độ C"}, {"label": "Nóng", "steps": ["0", "40"], "sub": "độ C"}]}
```

## chapter: thẻ mở đoạn mới
```json
{"type": "chapter", "num": "PHẦN 2", "title": "Làm sao cho pin bền?"}
```

Icon có sẵn: `clock code browser film mic eye coin folder file wave check x bolt music mute cursor spark robot phone`.
Các loại khác (`chat`, `terminal`, `browser`, `code_edit`, `timeline`...) xem ví dụ trong `../tap-01-video-bang-code/episode.json`.
