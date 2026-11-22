# Bộ khung làm video bằng code: AI Làm Thiệt Starter

Bộ khung đi kèm tập "Làm video bằng code, sửa không cần render nháp" của kênh **AI Làm Thiệt**.
Chạy một lệnh là ra một video 30 giây: có giọng đọc tiếng Việt, phụ đề, nhân vật nhép miệng, chuyển cảnh và hiệu ứng âm thanh. Không cần phần mềm dựng, không cần API key.

## Cần cài trước (một lần)

| Công cụ | Kiểm tra bằng lệnh | Tải ở đâu |
|---|---|---|
| Python 3.10 trở lên | `python3 --version` | python.org |
| Node.js 18 trở lên | `node --version` | nodejs.org |
| FFmpeg | `ffmpeg -version` | ffmpeg.org (máy Mac: `brew install ffmpeg`) |
| Google Chrome | | google.com/chrome |

## Chạy thử (khoảng 3 phút)

```bash
cd ai-lam-thiet-starter
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python build_episode.py
```

Video nằm ở `out/video.mp4`, phụ đề ở `out/video.srt` (tải lên YouTube làm phụ đề CC).
Lần chạy đầu sẽ hơi lâu vì `npx` phải tải HyperFrames về; từ lần sau thì nhanh hơn.

## Sửa video mà không phải render nháp

```bash
python build_episode.py --preview
```

Lệnh này mở video dưới dạng trang web trong trình duyệt. Muốn sửa gì thì sửa `episode.json`, lưu lại, chạy lại lệnh rồi tải lại trang để xem kết quả.
Khi đã ưng ý mới chạy `python build_episode.py` để xuất MP4, và chỉ cần xuất một lần.

## Có những file gì

| File | Dùng để làm gì |
|---|---|
| `episode.json` | Kịch bản: mỗi `shot` là một câu thoại (`text`); mỗi câu tách thành vài `beats` (nhịp hình) |
| `voice.yaml` | Giọng đọc, tốc độ đọc, từ điển phát âm cho từ tiếng Anh |
| `build_episode.py` | Đọc giọng → đo độ dài từng câu → dựng cảnh HTML → render MP4 |
| `engine/` | Bộ cảnh dựng sẵn (không cần sửa) |
| `engine/host_rig.py` | Nhân vật robot; có thể thay bằng nhân vật SVG của bạn, chỉ cần giữ tên các `data-part` |
| `assets/bgm.mp3` | (Không bắt buộc) đặt nhạc nền không bản quyền vào đây, nhạc sẽ tự được trộn nhỏ dưới giọng |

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
- `NoAudioReceived`: dịch vụ giọng đọc miễn phí của Edge thỉnh thoảng từ chối. Cứ chạy lại lệnh; các câu đã đọc xong được lưu ở `.cache/` nên không phải đọc lại.
- `ffmpeg: not found`: cài FFmpeg rồi mở lại cửa sổ terminal.
- `anchor phrase not found`: chữ trong `at` không khớp với `text`. Copy y nguyên cụm từ từ câu thoại.
- Giọng đọc sai từ tiếng Anh: thêm từ đó vào `pronunciation_dictionary` trong `voice.yaml`.

Làm xong video đầu tiên thì khoe ở phần bình luận của tập trên kênh AI Làm Thiệt nha!

Font Be Vietnam Pro dùng giấy phép SIL Open Font License (xem `assets/fonts/OFL.txt`). Thư viện GSAP được tải từ CDN jsDelivr khi chạy.
