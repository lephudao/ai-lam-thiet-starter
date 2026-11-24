# Tập 2 · Làm hoạt hình bằng Claude: đo 15 phim triệu view rồi dựng

Đi kèm video **"Làm Hoạt Hình Bằng Claude: Đo 15 Phim Triệu View Rồi Dựng"** của kênh AI Làm Thiệt.
Trong thư mục này có **phim mẫu 88 giây "30 Ngày Không Lướt"** dựng hoàn toàn bằng code (không AI tạo video, không After Effects), và **bộ đo phim** đã dùng trong video.

> Nhân vật trong bộ code là một bạn đầu tròn áo cam (không phải Thiệt của kênh). Bạn đổi màu, đổi mặt thoải mái ở `engine/film_head.py`.

| Trong thư mục này | Dùng để làm gì |
|---|---|
| `film.json` | **Kịch bản phim**: danh sách cảnh, mỗi cảnh bao nhiêu giây, nhân vật làm gì, chữ gì |
| `build_film.py` | Máy dựng phim: kiểm tra → chụp ảnh từng cảnh → xuất MP4 (ngang hoặc dọc) |
| `nhac/` | Đặt nhạc phim vào đây, tên `nhac-phim.mp3` |
| `so-do-15-phim.json` | **Số đo thiệt** của 15 phim tham khảo (10 trúng, 4 flop, 1 dọc) |
| `danh-sach-phim.txt` | Danh sách 15 phim đó (id YouTube, trúng hay flop) |
| `do_15_phim.sh` | Tự tải + đo lại 15 phim bằng rea-video (mức 3) |
| `do_phim.py` | Gom số đo thành luật, hoặc so phim của bạn với phim trúng |
| `out/` | Ảnh từng cảnh, phim xuất ra (tự tạo khi chạy) |

Chọn mức phù hợp với bạn:

| Mức | Bạn làm được gì | Thời gian | Cần cài |
|---|---|---|---|
| **1. Dựng phim mẫu** | Ra file `phim.mp4` y như phim trong video (nhân vật áo cam) | 10 phút | Python, Node.js, FFmpeg, Chrome |
| **2. Đổi thành phim của bạn** | Đổi câu chuyện, chữ, màu, độ dài, rồi dựng lại | 30–60 phút | như mức 1 |
| **3. Tự đo phim** | Đo bất kỳ kiểu phim nào bằng số, rồi so phim của bạn với phim trúng | 1–2 giờ (máy tự chạy) | thêm rea-video, yt-dlp |

---

## Mức 1 · Dựng phim mẫu

> Chưa cài công cụ? Làm [HUONG-DAN-CAI-DAT.md](../HUONG-DAN-CAI-DAT.md) mục 1–4 trước.

**Bước 1.** Mở terminal ở **thư mục gốc** của bộ code, bật môi trường (lần đầu thì tạo):
```
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**Bước 2.** (Không bắt buộc) đặt nhạc vào `tap-02-lam-hoat-hinh/nhac/nhac-phim.mp3`. Không có nhạc thì phim chỉ có tiếng động.

**Bước 3.** Xem trước bằng ảnh, chưa xuất video (khoảng 1 phút):
```
cd tap-02-lam-hoat-hinh
python build_film.py --xem
```
Mở `out/anh-canh/contact-sheet-1.jpg` để xem toàn bộ 35 cảnh trong vài tấm ảnh.

**Bước 4.** Xuất phim (khoảng 1–2 phút):
```
python build_film.py
```
Phim nằm ở `out/phim.mp4`. Muốn bản dọc đăng Shorts: `python build_film.py --doc` → `out/phim-doc.mp4`.

**Không biết code?** Mở terminal ở thư mục gốc, gõ `claude`, dán:
```
Đọc tap-02-lam-hoat-hinh/README.md, làm mức 1 cho mình: kiểm tra công cụ, chạy bước xem ảnh từng cảnh, mở contact sheet cho mình xem, rồi xuất phim MP4.
```

---

## Mức 2 · Đổi thành phim của bạn

Cách dễ nhất là **nhờ Claude Code viết lại `film.json`**. Dán câu này (sửa phần trong ngoặc vuông):
```
Đọc tap-02-lam-hoat-hinh/README.md và film.json. Viết lại film.json thành phim 80–90 giây về [chuyện của bạn, ví dụ: 30 ngày bỏ trà sữa], giữ đúng luật trong mục "Luật phim trúng" của README (mỗi cảnh 2–3 giây, nền tối, ít đồ vật, có bóng đen nói chữ đỏ, thẻ NGÀY N, kết trên đỉnh đồi). Chạy --xem để mình duyệt ảnh trước, mình ưng thì mới xuất MP4.
```

Muốn tự sửa tay thì đây là cấu trúc. Mỗi phần tử trong `"scenes"` là một cảnh:
```json
{"id": "s09", "dur": 2.6,
 "camera": {"cx": 0.5, "cy": 0.6, "from": 1.0, "to": 1.08},
 "props":  [{"type": "floor", "y": 0.78}, {"type": "box", "id": "box", "x": 0.58, "y": 0.78}],
 "actors": [{"id": "t", "pose": "stand", "x": 0.44, "y": 0.661, "expr": "thinking", "prop": "phone"}],
 "text":   [{"t": 0.2, "text": "NGÀY 1", "style": "day"}],
 "actions":[{"t": 0.3, "actor": "t", "do": "pose", "pose": "box", "dur": 0.6}],
 "sfx":    [{"t": 0.2, "name": "pop"}]}
```

- **Toạ độ** `x`, `y` tính theo tỉ lệ khung: `0` là mép trái/trên, `1` là mép phải/dưới. Nhân vật đứng trên sàn thì `y` khoảng `0.661`.
- **`camera`**: `from` → `to` là độ phóng to (1 = toàn cảnh, 2,5 = cận mặt). Đổi cỡ khung giữa các cảnh để người xem thấy rõ cú cắt.
- **`text` style**: `day` (góc trên trái), `whisper` (chữ đỏ của bóng đen), `line` (câu trắng giữa màn), `title` (tên phim), `sub` (dòng phụ). Viết `[[chữ]]` để tô đỏ, `|` để xuống dòng.
- **`do`** trong `actions`: `pose` (đổi tư thế), `walk`/`run` (đi/chạy tới `x`, mặt tự quay theo hướng đi), `move` (dời chỗ, phóng to), `expr` (đổi biểu cảm), `prop` (hiện/ẩn điện thoại, sách), `tween` (hiệu ứng tự do, ví dụ mở nắp hộp).
- **`in`: `"fade"`**: chuyển cảnh mờ dần (mặc định là cắt thẳng).

| Có sẵn | Giá trị |
|---|---|
| Tư thế (`pose`) | `stand`, `slump`, `phone`, `reach`, `box`, `shake`, `read`, `walkA`, `walkB`, `runA`, `runB`, `lie` (đi với `"rot": -90`), `victory` |
| Biểu cảm (`expr`) | `neutral`, `happy`, `shocked`, `skeptical`, `thinking`, `wink`, `blink` |
| Đồ vật (`props`) | `floor`, `bed`, `glow` (vầng sáng điện thoại), `clock` (`"text": "1:47"`), `box`, `window` (`"night": true/false`), `hill` (đồi + bình minh), `screentime`, `notifs` |
| Đồ cầm tay (`prop`) | `phone`, `book` |
| Tiếng động (`sfx`) | `pop`, `tick`, `click`, `whoosh`, `alert`, `buzz` (điện thoại rung), `thud` |
| Bóng đen | thêm `"shadow": true` vào nhân vật |

Sửa xong: `python build_film.py --xem` để xem ảnh, ưng rồi mới `python build_film.py`.

**Đổi nhân vật:** mở `engine/film_head.py`, đổi các màu ở đầu file (`HOODIE` là màu áo, `SKIN` là màu da, `HAIR` là màu tóc). Muốn vẽ lại mặt thì nhờ Claude: *"Vẽ lại head_svg trong engine/film_head.py thành nhân vật [mô tả], giữ nguyên các id face-..."*.

### Luật phim trúng (đo từ 10 phim triệu view, xem `so-do-15-phim.json`)

| Chỉ số | Phim trúng (trung vị) | Phim flop | Áp vào phim 80–90 giây |
|---|---|---|---|
| Cắt cảnh / phút | 17,7 | 13,2 | khoảng 25–30 cảnh |
| Giây mỗi cảnh | 2,35 | 3,8 | 2–3 giây, cảnh dài nhất ≤ 6,5 giây |
| Độ sáng (0–255) | 31 | 88 | nền gần đen nhưng có vầng sáng, không đen kịt |
| Nhạc / lời | nhạc 92%, lời 4% | | gần như không lời, nhạc suốt phim, ~90 BPM |
| Tiếng động / phút | 13 | 20 | khoảng 20 tiếng động cả phim |

Những thứ **số không đo được** nhưng phim trúng đều có (xem bằng mắt): sân khấu trống (1 vạch sàn, 1–2 đồ vật), bóng đen nói ra tiếng nói trong đầu bằng chữ đỏ, thẻ "NGÀY N", một chi tiết lặp lại để thấy nhân vật tiến bộ, kết trên đỉnh đồi lúc bình minh và thẻ tên phim. Phim flop thì chật đồ đạc, đồng hồ đếm giờ dính góc màn hình suốt phim, kết bằng quảng cáo.

**Hai lỗi mình đã mắc (để bạn tránh):**
1. **Cắt mà mắt không thấy thì không phải cắt**: 25 cảnh cùng một khung rộng, máy đo chỉ đếm được 15. Đổi cỡ khung (toàn → trung → cận) giữa các cảnh.
2. **Tối quá đà**: 95% khung hình đen (phim trúng chỉ 62%). Thêm vầng sáng sau nhân vật (`"look": {"pool": ...}` trong `film.json`).

### Nhạc

Phim không lời sống nhờ nhạc. Trong video, nhạc được tạo bằng **Flow Music** (https://www.flowmusic.app) với yêu cầu: *nhạc phim không lời, 90 BPM, Đô trưởng, piano thưa lúc đầu, cao trào ở giây 60, kết bằng piano*. Bạn dùng công cụ nào cũng được, miễn có quyền dùng cho video của bạn (kiểm tra điều khoản của công cụ đó trước khi bật kiếm tiền). Cắt nhạc cho vừa độ dài phim rồi đặt vào `nhac/nhac-phim.mp3`.

---

## Mức 3 · Tự đo phim bằng số

> Cần cài thêm rea-video và yt-dlp: [HUONG-DAN-CAI-DAT.md](../HUONG-DAN-CAI-DAT.md) mục 6.

**Đo lại 15 phim trong video** (máy tự chạy khoảng 1 giờ; để nguyên terminal):
```
cd tap-02-lam-hoat-hinh
bash do_15_phim.sh
```
Kết quả: bảng luật in ra màn hình và lưu ở `out/so-do-cua-ban.json`.

**Đo kiểu phim khác:** sửa `danh-sach-phim.txt`, mỗi dòng một phim: `<id YouTube> <hit|flop> <tên kênh> <tên phim>` (id là đoạn chữ sau `youtu.be/`). Nên có cả phim trúng **và** phim flop của cùng kênh: số chỉ có nghĩa khi so sánh.

**So phim của bạn với phim trúng:**
```
mkdir -p out/phim-cua-ban && cp out/phim.mp4 out/phim-cua-ban/src.mp4
rea-video decompose out/phim-cua-ban/src.mp4 -o out/phim-cua-ban --lang en --no-asr
python do_phim.py gap --film out/phim-cua-ban
```
Bảng in ra xếp chỉ số lệch nhiều nhất lên đầu, có cột "Trong khoảng hit?". Sửa `film.json` theo các dòng lệch nhiều nhất, dựng lại, đo lại.

> Số khớp chưa chắc phim đúng: lỗi "đi ngang mà mặt vẫn nhìn khán giả" trong video là do mắt người bắt được, máy đo không thấy. **Luôn xem lại bằng mắt.**

**Không biết code?** Dán vào Claude Code:
```
Đọc tap-02-lam-hoat-hinh/README.md, làm mức 3: kiểm tra đã cài rea-video và yt-dlp chưa (chưa thì cài vào .venv), chạy do_15_phim.sh, rồi giải thích bảng luật cho mình bằng lời dễ hiểu.
```

---

**Về bản quyền:** phim tải về ở mức 3 chỉ dùng để **đo cấu trúc** (nhịp cắt, độ sáng, nhạc), nằm trong máy bạn, không đăng lại. Bản quyền phim thuộc tác giả (Day One Films, Monk Mode Films, Last Soul).
