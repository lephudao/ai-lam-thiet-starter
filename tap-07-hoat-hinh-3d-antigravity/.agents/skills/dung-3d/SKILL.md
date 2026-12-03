---
name: dung-3d
description: Dựng phim Shorts 3D kiểu Rick's Clips ("1-of-1: Nhân vật 2D nét mực trong Thế giới 3D sơn cọ tự thiết kế") bằng WebGL Three.js offline cho mọi chủ đề câu chuyện riêng của người làm.
---

# Quy trình dựng Phim Hoạt hình 3D theo chủ đề riêng (`/dung-3d`)

Áp dụng đúng kiến trúc **1-of-1 Procedural Three.js + Canvas2D** từ video gốc (`JmR5zS42Bt8`): mỗi câu chuyện mới phải có **bối cảnh 3D riêng** dựng trong `boi_canh_rieng.js`, tuyệt đối không xài lại bối cảnh cũ lệch chủ đề và không tải model/ảnh ngoài mạng.

## Bước 1 · Chuẩn bị câu chuyện & số liệu thật
1. Đọc `AGENTS.md` và thông số DNA trong `nhap/dna_tong_hop.json` (nếu đã chạy `/mo-style`).
2. Xác thực thông tin / nghiên cứu thực tế cho chủ đề người dùng chọn; chia thành `6–8` cảnh ngắn (`<= 34` chữ/cảnh, xưng `"bạn"` `>= 3` lần/100 từ, dùng chữ `"thiệt"` thay `"thật"`).

## Bước 2 · Tự thiết kế bối cảnh 3D riêng trong `boi_canh_rieng.js`
Sửa tệp `boi_canh_rieng.js` xuất hàm `export function buildCustomWorlds(THREE, kit)` trả về `{ [ten_boi_canh]: { group, bg, fog, amb, point, dust, animate?(t, p) } }`:
- **Các hàm dựng nhanh có sẵn trong `kit` (`ve_vat_lieu_3d.py`):**
  - Chất liệu sơn cọ (`dùng với kit.texFrom(canvas)`):
    - `kit.makeWoodTex(baseHex, darkHex)` — ván gỗ sàn / bàn quầy.
    - `kit.makePlasterTex(topHex, botHex)` — tường vữa cọ sơn chuyển sắc.
    - `kit.makeTileTex(c1, c2)` — sàn gạch caro (quán cà phê, bệnh viện, nhà bếp, cửa hàng).
    - `kit.makeBrickTex(baseHex, winHex)` — tường gạch phố kèm ô cửa sổ sáng đèn.
    - `kit.makeSignTex(title, sub, bgHex, fgHex, accentHex)` — bảng hiệu / bảng giá / màn hình 3D có chữ nét căng.
    - `kit.makeCrateTex(colorHex)`, `kit.makeBookshelfTex()`, `kit.makeStrataTex()`, `kit.makeClockTex(mode)`.
  - Khối kiến trúc & nội thất 3D đặt sẵn mặt sàn `y = 0`:
    - `kit.buildRoom3D(THREE, kit.texFrom, { width, height, depth, floorMat, wallMat })` — căn phòng 3D kín 3 mặt tường + sàn + len chân tường + xà gỗ trần.
    - `kit.makeTable3D(THREE, topMat, legMat, w, h, d)` — bàn / quầy pha chế 3D có đủ 4 chân & yếm che.
    - `kit.makeCup3D(THREE, radius, height, cupHex, sleeveHex)` — ly cà phê / cốc 3D có nắp và đai giấy.
  - Kết hợp thêm các hình khối `THREE.BoxGeometry`, `THREE.CylinderGeometry`, `THREE.ConeGeometry` (tia sáng thể tích `transparent: true, opacity: 0.16, depthWrite: false`) để tạo đạo cụ đặc trưng riêng cho câu chuyện!
- **Quy tắc đặt tọa độ phòng:** Mặt sàn chính đặt ở `y = 0` để bàn chân diễn viên và bóng tròn tiếp đất khớp 100%; các bàn/quầy chắn phía trước diễn viên nên cao `h <= 1.05` để không che khuất khuôn mặt.

## Bước 3 · Viết kịch bản & đạo diễn máy quay trong `kich_ban_3d.json`
Cập nhật `kich_ban_3d.json` (`"mode": "ricks_3d_9x16"`):
- Mỗi cảnh chọn `"world"` khớp tên bối cảnh vừa tạo trong `boi_canh_rieng.js` và `"highlight"` là cụm từ đắt giá có nguyên văn trong `"text"` (sẽ tự bật nảy màu vàng `#FFC83D`).
- `"actors"` (`1–4` nhân vật mỗi cảnh):
  ```json
  { "shirt": "#E59838", "hair": "#7A4B2A", "mood": "shocked", "pose": "hold_prop", "prop": "cup", "from": [-0.6, 0.0, 0.2], "to": [0.0, 0.0, 0.2], "scale": 1.0 }
  ```
  - `mood`: `"shocked"` | `"worried"` | `"tired"` | `"focused"` | `"happy"` | `"smug"`
  - `pose`: `"stand"` | `"walk"` | `"point_right"` | `"hold_prop"` | `"head_clutch"` | `"write_desk"` | `"stretch_win"`
  - `prop`: `"none"` | `"phone"` | `"cup"` | `"paper"` | `"coin"`
  - `from` / `to`: `[x, groundY, z]` (`groundY = 0.0` trên sàn phòng chuẩn; nếu `from != to` và `pose == "stand"` nhân vật sẽ tự bước đi!).
- `"camera"`: `{ "from": [x0, y0, z0], "to": [x1, y1, z1], "look": [lx, ly, lz] }`:
  - Quãng đường di chuyển mỗi cảnh `>= 0.75` (`dolly in`, `pull-back`, `crane`, `pan`).
  - Nếu 2 cảnh liên tiếp giữ cùng `"world"`, vị trí mở đầu cảnh sau phải nhảy `>= 0.85` để rõ vết cắt.

## Bước 4 · Kiểm tự động, soi bảng QA 16 khung & Xuất MP4
1. Chạy `python3 dung_phim.py --xem` để kiểm tra qua `kiem_du_an.py` + `hyperframes check` và xuất bảng **`out/anh-nhap-3d/qa_sheet_16_khung.jpg`** (chụp cả đầu và cuối quỹ đạo camera của từng cảnh).
2. **Bắt buộc mở xem trực tiếp `out/anh-nhap-3d/qa_sheet_16_khung.jpg`** bằng công cụ đọc ảnh: kiểm tra không có đạo cụ 3D nào che mặt nhân vật, nhân vật không bay lơ lửng khỏi sàn, biển hiệu/nhãn chữ 3D nằm gọn bên trong **khung viền xanh da trời vùng an toàn Shorts (`x: 65..950, y: 154..1574`)** và phụ đề nằm thoáng bên dưới. Có lỗi thì chỉnh tọa độ trong `boi_canh_rieng.js` / `kich_ban_3d.json` rồi chạy lại `--xem`.
3. Khi bảng QA 16 khung đã đạt 100%, chạy `python3 dung_phim.py` (hoặc `--ten <ten_file>`) để xuất MP4 chuẩn YouTube Shorts (`1080×1920 @ 30fps`, `-15.0 LUFS`) kèm `.srt`.
