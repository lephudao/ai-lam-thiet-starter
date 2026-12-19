# AI Làm Thiệt · Bộ code đi kèm các tập video

Code thiệt mà kênh **AI Làm Thiệt** dùng trong video, chia theo từng tập. Tải về, chạy một lệnh là ra video.
**Không biết code vẫn làm được**: bạn nhờ Claude Code chạy giùm (hướng dẫn ở dưới).

## Bạn xem tập nào? Vào đúng thư mục đó

| Tập | Video | Thư mục | Làm ra cái gì | Độ khó |
|---|---|---|---|---|
| **Tập 1** | Làm video bằng code, sửa không cần render nháp | [`tap-01-video-bang-code/`](tap-01-video-bang-code/) | Video 30 giây: giọng đọc tiếng Việt, phụ đề, nhân vật robot nhép miệng | ★☆☆ dễ |
| **Tập 2** | Làm hoạt hình bằng Claude: đo 15 phim triệu view rồi dựng | [`tap-02-lam-hoat-hinh/`](tap-02-lam-hoat-hinh/) | Phim hoạt hình không lời 88 giây ("30 Ngày Không Lướt") + bộ đo phim | ★★☆ vừa |
| **Tập 3** | Làm video giải thích có lời + đồ thị sống bằng Claude Code | [`tap-03-video-giai-thich/`](tap-03-video-giai-thich/) | Video giải thích 2 phút ("Bẫy Lương 30 Triệu") + 4 loại đồ thị + 3 bộ vỏ nhân vật + bản dọc 9:16 | ★★☆ vừa |
| **Tập 4** | Làm cùng Thiệt #1: Claude Code làm video từ A–Z | [`tap-04-lam-cung-claude-code/`](tap-04-lam-cung-claude-code/) | Video 60 giây "Vì sao pin điện thoại bị chai?" do Claude Code viết và dựng, kèm CLAUDE.md, hook, skill mẫu | ★☆☆ dễ, làm theo từng chặng |
| **Tập 5** | Làm cùng Thiệt #2: Google Antigravity + Gemini 4 làm Shorts 9:16 không cần Terminal | [`tap-05-lam-cung-antigravity/`](tap-05-lam-cung-antigravity/) | Video Shorts dọc 9:16 (60 giây) chuẩn YouTube Shorts & Reels kèm AGENTS.md, `.agents/hooks.json`, skill `/lam-shorts-60s` | ★☆☆ dễ, chạy được trên gói Free (có hạn mức tuần) |
| **Tập 6** | Làm cùng Thiệt #3: Dùng Google Antigravity tự Edit Video quay thô (khỏi tốn $20 Claude) | [`tap-06-edit-video-antigravity/`](tap-06-edit-video-antigravity/) | Tự cắt khoảng lặng & câu nói vấp, đo nhịp video mẫu bằng số thiệt, chèn zoom + thẻ B-roll đồ họa chuẩn YouTube 16:9 (-16 LUFS) | ★☆☆ dễ, chạy được trên gói Free (có hạn mức tuần) |
| **Tập 7** | Làm cùng Thiệt #4: Cắm bộ Skill vào Google Antigravity (gói Free có hạn mức tuần) — Làm Phim Hoạt Hình 3D Kiểu Rick's Clips | [`tap-07-hoat-hinh-3d-antigravity/`](tap-07-hoat-hinh-3d-antigravity/) | Bộ Skill `/mo-style` (đo DNA nhịp + độ sáng) & `/dung-3d` ("Nhân vật 2D nét mực trong Thế giới 3D sơn cọ" bằng Three.js offline, -15 LUFS) | ★☆☆ dễ, chạy được trên gói Free (có hạn mức tuần) |
| **Tập 9** | Làm phim ngắn AI giọng Nam Kỳ trên Google Flow: 5 chặng, từ kịch bản tới CapCut | [`tap-09-phim-ngan-ai/`](tap-09-phim-ngan-ai/) | Đề bài Claude cho từng chặng, hồ sơ nhân vật mẫu (giọng Nam Kỳ), khuôn shot card + bảng chọn Veo/Omni có credit đo thiệt, công cụ mồi phát âm `namky_phonetic_hint.py` | ★★☆ vừa, cần credit Google Flow (phim mẫu 119 credit) |
| **Tập 15** | Làm chủ Google Antigravity từ A–Z: dự án thiệt 8 bước | [`tap-15-lam-chu-antigravity-a-z/`](tap-15-lam-chu-antigravity-a-z/) | Hệ thống tới giờ tự soạn 3 bài nháp Facebook và trang duyệt: mọi câu lệnh trong tập + SPEC.md, AGENTS.md, SKILL.md, y-tuong.md mẫu | ★☆☆ dễ, mình quay trên gói Google AI Ultra (có phí) |
| **Tập 16** | Antigravity + Blender: làm quảng cáo và phim hoạt hình 3D | [`tap-16-antigravity-blender-3d/`](tap-16-antigravity-blender-3d/) | Nối Antigravity với add-on MCP chính chủ của Blender, mọi câu lệnh của quảng cáo 10 giây và phim Phin Nhỏ, cài Pixal3D trên Mac, gắn xương Rigify 6 bước | ★★☆ vừa, mình quay trên gói Google AI Ultra (có phí); nhân vật người cần máy mạnh |
| **Tập 17** | Làm chủ Google Flow từ A đến Z: làm phim ngắn bằng AI | [`tap-17-lam-chu-google-flow-a-z/`](tap-17-lam-chu-google-flow-a-z/) | Trọn bộ câu lệnh của phim mẫu Đèn Chờ Đóm: phong cách, nhân vật, hình đầu và lệnh quay từng cảnh, bảng cảnh kèm bảng trống, câu giao việc cho trợ lý Flow và Antigravity, số tín dụng từng việc | ★☆☆ dễ, mình quay trên gói Google AI Ultra (có phí) |

Mỗi thư mục có file **README.md** riêng, hướng dẫn từng bước cho đúng tập đó.
Thư mục `engine/` là phần máy dùng chung cho mọi tập: **không cần đụng tới**.

## Lần đầu? Làm theo đúng thứ tự này

1. **Cài công cụ (một lần, khoảng 15 phút):** xem [HUONG-DAN-CAI-DAT.md](HUONG-DAN-CAI-DAT.md). Mỗi bước có lệnh kiểm tra đã cài đúng chưa, có cả cách nhờ Claude Code cài giùm.
2. **Tải bộ code về máy:** bấm nút xanh **Code → Download ZIP** ở đầu trang này, giải nén ra một thư mục (ví dụ `Documents/ai-lam-thiet-starter`).
   Ai quen git thì: `git clone https://github.com/lephudao/ai-lam-thiet-starter.git`
3. **Mở thư mục tập bạn muốn làm** và đọc README trong đó.

## Không biết code? Nhờ Claude Code làm giùm

Claude Code là trợ lý AI chạy trong cửa sổ dòng lệnh (terminal) hoặc trong VS Code. Nó đọc được code trong thư mục, tự chạy lệnh, tự sửa lỗi; bạn chỉ cần nói bằng tiếng Việt.

1. Cài Claude Code: xem mục 5 trong [HUONG-DAN-CAI-DAT.md](HUONG-DAN-CAI-DAT.md).
2. Mở terminal **ngay trong thư mục bộ code** (thư mục có file README.md này), gõ `claude` rồi Enter.
3. Dán **một** câu dưới đây (chọn đúng tập), Enter, rồi trả lời Claude khi nó hỏi:

**Tập 1:**
```
Đọc README.md và tap-01-video-bang-code/README.md. Kiểm tra máy mình đã cài đủ Python, Node.js, FFmpeg, Chrome chưa; thiếu cái nào thì hướng dẫn mình cài. Rồi tạo môi trường .venv, cài thư viện và chạy tập 1 cho ra video. Gặp lỗi thì tự sửa và giải thích ngắn cho mình hiểu.
```

**Tập 2:**
```
Đọc README.md và tap-02-lam-hoat-hinh/README.md. Kiểm tra máy đã cài đủ công cụ chưa, thiếu thì hướng dẫn mình cài. Rồi chạy bước "xem ảnh từng cảnh" của phim mẫu, sau đó xuất phim ra MP4. Gặp lỗi thì tự sửa và giải thích ngắn cho mình hiểu.
```

**Tập 3:**
```
Đọc README.md và tap-03-video-giai-thich/README.md. Kiểm tra máy đã cài đủ công cụ chưa, thiếu thì hướng dẫn mình cài. Rồi chạy bước --xem chụp ảnh nháp của video giải thích mẫu, mở ảnh cho mình duyệt rồi xuất ra MP4.
```

**Tập 4:** khác các tập trên, tập này mở `claude` **ngay trong** thư mục `tap-04-lam-cung-claude-code/` rồi làm theo từng chặng trong [README của tập](tap-04-lam-cung-claude-code/README.md).

Muốn đổi nội dung thì cứ nói, ví dụ: *"Đổi phim tập 2 thành chuyện bỏ uống trà sữa 30 ngày, giữ nguyên nhịp cắt"* hoặc *"Đổi áo nhân vật sang màu xanh lá"*. Claude sẽ sửa file và dựng lại cho bạn xem.

## Cấu trúc thư mục

```
ai-lam-thiet-starter/
├── README.md                 ← bạn đang đọc
├── HUONG-DAN-CAI-DAT.md      ← cài công cụ từ số 0
├── requirements.txt          ← thư viện Python cho mọi tập
├── tap-01-video-bang-code/   ← TẬP 1: video có giọng đọc + nhân vật robot
├── tap-02-lam-hoat-hinh/     ← TẬP 2: phim hoạt hình không lời + bộ đo phim
├── tap-03-video-giai-thich/  ← TẬP 3: video giải thích có lời + 4 đồ thị sống + 3 gói nhân vật
├── tap-04-lam-cung-claude-code/ ← TẬP 4: làm cùng Claude Code từng chặng, ra video 60 giây
├── tap-05-lam-cung-antigravity/ ← TẬP 5: làm Shorts 9:16 bằng Google Antigravity (không mở Terminal)
├── tap-06-edit-video-antigravity/ ← TẬP 6: tự edit video quay thô 16:9 bằng Google Antigravity ($0)
├── tap-07-hoat-hinh-3d-antigravity/ ← TẬP 7: Skill mổ DNA + làm phim Hoạt hình 3D kiểu Rick's Clips bằng Antigravity (gói Free, có hạn mức tuần)
├── tap-09-phim-ngan-ai/       ← TẬP 9: làm phim ngắn AI giọng Nam Kỳ trên Google Flow (mẫu đề bài, nhân vật, shot card)
├── tap-16-antigravity-blender-3d/ ← TẬP 16: Antigravity + Blender làm quảng cáo và phim hoạt hình 3D (câu lệnh, Pixal3D, Rigify)
├── tap-17-lam-chu-google-flow-a-z/ ← TẬP 17: làm phim ngắn bằng Google Flow (câu lệnh từng cảnh, bảng cảnh)
├── engine/                   ← máy dùng chung (không cần sửa)
└── assets/fonts/             ← font Be Vietnam Pro (giấy phép OFL)
```

## Gặp lỗi chung

| Lỗi | Cách sửa |
|---|---|
| `command not found: python3` / `npx` / `ffmpeg` | Thiếu công cụ: làm lại bước tương ứng trong HUONG-DAN-CAI-DAT.md, rồi **đóng và mở lại** terminal |
| `No module named ...` | Chưa bật môi trường: chạy `source .venv/bin/activate` (Windows: `.venv\Scripts\activate`) rồi chạy lại |
| Lần đầu chạy rất lâu | Bình thường: `npx` đang tải HyperFrames (~1 lần duy nhất) |
| Lỗi khác | Copy nguyên dòng lỗi dán cho Claude Code, hoặc mở mục *Issues* của repo này |

Font Be Vietnam Pro dùng giấy phép SIL OFL (xem `assets/fonts/OFL.txt`).
