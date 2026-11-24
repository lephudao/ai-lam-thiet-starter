# Tập 1 · Làm video bằng code, sửa không cần render nháp

Đi kèm video **"Làm video bằng code, sửa không cần render nháp"** của kênh AI Làm Thiệt.
Chạy một lệnh là ra video 30 giây: giọng đọc tiếng Việt, phụ đề, nhân vật robot nhép miệng, chuyển cảnh, tiếng động.
**Không cần API key, không tốn tiền** (giọng đọc dùng Edge TTS miễn phí).

| Trong thư mục này | Dùng để làm gì |
|---|---|
| `episode.json` | **Kịch bản**: mỗi `shot` là một câu thoại; muốn đổi nội dung thì sửa file này |
| `voice.yaml` | Giọng đọc, tốc độ, từ điển phát âm từ tiếng Anh |
| `build_episode.py` | Máy dựng: đọc giọng → đo từng câu → dựng cảnh → xuất MP4 |
| `out/` | Video xuất ra nằm ở đây (tự tạo khi chạy) |

## Làm từng bước (khoảng 5 phút, sau khi đã cài công cụ)

> Chưa cài Python / Node.js / FFmpeg / Chrome? Làm [HUONG-DAN-CAI-DAT.md](../HUONG-DAN-CAI-DAT.md) trước.

**Bước 1.** Mở terminal ở **thư mục gốc** của bộ code (thư mục chứa README.md chính), bật môi trường:
```
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**Bước 2.** Vào thư mục tập 1 và chạy:
```
cd tap-01-video-bang-code
python build_episode.py
```
Lần đầu mất vài phút (tải HyperFrames). Xong sẽ có:
- `out/video.mp4`: video
- `out/video.srt`: phụ đề, tải lên YouTube làm phụ đề CC

**Bước 3.** Sửa video **không cần xuất lại nhiều lần**:
```
python build_episode.py --preview
```
Video mở dưới dạng trang web. Sửa `episode.json` → lưu → chạy lại lệnh → tải lại trang. Ưng rồi mới chạy `python build_episode.py` để xuất MP4 (chỉ một lần).

## Không biết code? Dán câu này vào Claude Code

Mở terminal ở thư mục gốc, gõ `claude`, rồi dán:
```
Đọc tap-01-video-bang-code/README.md rồi chạy tập 1 cho mình. Sau đó đổi kịch bản trong episode.json thành video 30 giây giới thiệu [chủ đề của bạn], giữ nguyên các loại cảnh, dựng lại và cho mình xem bản preview.
```

## Tự viết kịch bản

## Cách viết một nhịp hình

```json
{"at": "cụm từ có trong câu thoại", "type": "kinetic", "lines": ["Chữ [[tô vàng]]", "chữ {{tô đỏ}}"]}
```

- `at`: nhịp này bắt đầu khi giọng đọc tới cụm từ này (cụm từ phải có trong `text`). Nhịp đầu tiên của mỗi câu thì bỏ trống.
- `tr`: kiểu chuyển cảnh: `cut` (mặc định), `wipe`, `zoom`, `slide`, `none`.
- `bg`: màu nền: `navy`, `ink`, `plum`, `cobalt`, `yellow`, `hazard`.
- `host`: vị trí và biểu cảm nhân vật: `{"pos": "right|left|corner|center|none", "face": "happy|shocked|thinking|wink|skeptical|neutral", "arm": "idle|point|chin", "bubble": "lời thoại"}`.

Các loại cảnh (`type`) có sẵn. File `episode.json` mẫu đã có ví dụ cho từng loại được đánh dấu ✱:

| type | Hình ảnh |
|---|---|
| `kinetic` ✱ | Chữ to hiện từng từ |
| `chat` ✱ | Gõ prompt cho Claude, rồi Claude trả lời |
| `terminal` ✱ | Gõ lệnh, in kết quả (`cmd`, `out`, `ok`, `err`, `prog`) |
| `timeline` ✱ | Timeline dựng phim, có các track và nhãn đánh dấu |
| `code_edit` ✱ | Sửa một dòng code, khung preview bên cạnh đổi theo |
| `browser` ✱ | Trình duyệt đang chạy chính video của bạn |
| `checklist` ✱ | Danh sách tick ✓ hoặc gạch ✗ |
| `chapter` | Thẻ chương: `{"num": "BƯỚC 1", "title": "…"}` |
| `big_number` | Số khổng lồ đếm chạy: `{"steps": ["0", "50", "100"], "label": "…"}` |
| `flow` | Sơ đồ các nút nối nhau: `{"nodes": [{"icon": "code", "label": "HTML"}]}` |
| `kpi` | Bảng 2–3 con số: `{"items": [{"label": "…", "steps": ["0", "28"]}]}` |
| `export`, `player`, `phone`, `files`, `snapshots`, `retention`, `demo3` | Xem `engine/motion_scenes_*.py` |
## Gặp lỗi?

- `npx: command not found`: cài Node.js.
- `NoAudioReceived`: dịch vụ giọng đọc miễn phí của Edge thỉnh thoảng từ chối. Cứ chạy lại; các câu đã đọc xong được lưu ở `.cache/`.
- `ffmpeg: not found`: cài FFmpeg rồi mở lại terminal.
- Muốn có nhạc nền: đặt file nhạc không bản quyền vào `assets/bgm.mp3` ở thư mục gốc.
