# Tập 15 · Làm chủ Google Antigravity từ A đến Z

Hệ thống soạn sẵn 3 bài nháp Facebook mỗi sáng: bài đăng, ảnh, kịch bản Short, một trang để bạn duyệt. **Nó chỉ soạn nháp, không tự đăng.**

## Cần có trước
- App Google Antigravity (bản có mục **Automations**). Mình quay trên gói Google AI Ultra, có trả phí; gói khác thì hạn mức khác, coi ở **tên model → View Usage**.
- Một thư mục trống trên máy, thêm vô mục **Projects** của Antigravity.
- Máy mở và không ngủ lúc tới giờ hẹn.

## Làm theo thứ tự
Mỗi file trong `cau-lenh/` là một câu lệnh dán nguyên văn. Chỗ nào ghi "AI Làm Thiệt" thì thay bằng tên trang của bạn.

| Bước | File | Model | Bạn phải thấy |
|---|---|---|---|
| 1 Ý tưởng | `01-y-tuong.txt` | Gemini 4 Carbon | file `y-tuong.md`, mỗi dòng một ý |
| 2 Kế hoạch | `02-ke-hoach.txt` (gõ `/plan` trước) | Claude Sonnet 5.5 | phần nó tự đoán, rồi `SPEC.md` sau khi bấm Proceed |
| 3 Sửa kế hoạch | `03-sua-ke-hoach.txt` | Claude Sonnet 5.5 | phần "Mình sửa thêm" ở cuối `SPEC.md` |
| 4 Nội quy + giọng viết | `04a-noi-quy.txt`, `04b-skill-giong-viet.txt` | Claude Sonnet 5.5 | `AGENTS.md` và một `SKILL.md` |
| 5 Soạn thử | `05-soan-bai.txt` | Gemini 4 Carbon | thư mục `nhap/<ngày>/` có 3 bài và `duyet.html` |
| 6 Duyệt | mở `duyet.html` bằng trình duyệt | — | nút Duyệt / Sửa / Bỏ; khung "cần kiểm" phải đọc |
| 7 Skill ngoài + clip | `07a`, `07b`, `07c` | Claude Sonnet 5.5 | `short-nhap.mp4` trong bài 1 |
| 8 Hẹn giờ | `08-hen-gio.txt` (thay đường dẫn) | Gemini 4 Carbon | lịch trong Automations, dòng giờ chạy kế tiếp |

Thư mục `mau/` là bốn file đã xong của mình (`y-tuong.md`, `SPEC.md`, `AGENTS.md`, `SKILL.md`) để bạn so.

## Bị kẹt
- **Lịch chạy rồi dừng giữa chừng:** gần như luôn vì thiếu quyền. Mở lượt chạy, coi nó đang xin lệnh gì, thêm đúng lệnh đó vô quyền của lịch.
- **Lịch không chạy:** lịch mới tạo để tạm dừng, phải tự bật công tắc. Máy ngủ thì lịch không chạy.
- **Model của lịch:** hay bị để mặc định, vô lịch đổi lại.
- **Bài sai giọng:** sửa trong `SKILL.md`, đừng sửa từng bài.
- **Số liệu trong khung "cần kiểm":** mở link đọc tận mắt rồi mới đăng.
