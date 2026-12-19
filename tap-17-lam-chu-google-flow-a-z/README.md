# Tập 17 · Làm chủ Google Flow từ A đến Z

Từ câu lệnh đầu tiên tới một phim ngắn có gắn link món hàng. Phim mẫu là "Đèn Chờ Đóm": ông Dừa già và con Đóm có cái bụng lồng đèn.

## Cần có trước
- Tài khoản Google vào được https://flow.google.com.
- Mình quay bằng gói **Google AI Ultra, có trả phí**, ngày 19/12/2026. Gói khác thì số tín dụng và model có thể khác, nên luôn nhìn **dòng tín dụng** trước khi bấm gửi.
- Một dự án trống trong Flow, khổ 9:16.

## Làm theo thứ tự
Mỗi file trong `cau-lenh/` là một câu dán nguyên văn. Làm phim của bạn thì giữ khúc `Style: …`, đổi khúc `Scene: …`.

| Bước | File | Cài đặt lúc mình quay | Bạn phải thấy |
|---|---|---|---|
| 1 Phong cách | `01-phong-cach.txt` | dán vô đầu mọi câu lệnh hình | các hình ra cùng một nét |
| 2 Nhân vật, góc sân | `02a` tới `02d` | `/image`, Nano Banana 3, 9:16, 2K, x4 | mỗi thứ bốn tấm, chọn một rồi đặt tên |
| 3 Hình đầu từng cảnh | `03-hinh-dau-canh-*.txt` | như trên, gọi thêm nhân vật bằng `@` (coi `bang-canh.md`) | xếp hàng lại là hiểu chuyện |
| 4 Quay từng cảnh | `04-quay-canh-*.txt` | `/animate`, đưa hình đầu vô, Veo 3.1 Lite, 720p | clip giữ đúng người trong hình đầu |

- **Cảnh 5 có thoại** nên mình dùng `/video`, Omni 1.2 Flash, 720p, 6 giây, kèm hình cảnh 5 và `@OngDua` đã gắn giọng.
- **Cảnh 6 và 8 có món đèn thiệt:** lấy hình món hàng trên trang bán, cắt bỏ chữ quảng cáo, đưa vô bằng dấu cộng rồi mới dán câu lệnh. Chữ `@OngDua` phải tự gõ lại để chọn thẻ nhân vật. Bán món khác thì tả lại hình dáng món của bạn trong câu.
- **Cảnh 8 cần hai hình:** vẽ hình đầu, rồi đưa chính hình đó vô `/image` với `03-hinh-cuoi-canh-8.txt` để ra hình cuối. Khi quay, gắn một hình vô ô Bắt đầu, một hình vô ô Kết thúc.
- Câu lệnh gọi nhân vật theo tên `OngDua`, `Dom`. Bạn đặt tên khác thì sửa lại trong câu.

## Số tín dụng của lượt quay
| Việc | Tốn |
|---|---:|
| Hình, Nano Banana 3, 2K, bốn tấm | 0 |
| Một clip Veo 3.1 Lite, 720p, 4 hoặc 6 giây | 5 |
| Một clip Omni 1.2 Flash, 720p, 6 giây | 18 |
| Sửa clip 4 giây bằng Omni (`07-sua-clip-them-mua.txt`) | 12 |
| Đổi clip điện thoại 4 giây bằng Omni (`10-clip-dien-thoai-thanh-phim.txt`) | 12 |

## Câu dùng thêm
- `05-tro-ly-len-ke-hoach.txt`: đề bài bốn phần cho trợ lý trong Flow (mục tiêu, giới hạn, hình mẫu, chỗ dừng). Chỗ dừng giữ cho nó không tự tiêu tín dụng.
- `06-cong-cu-phim-tung-nac.txt`: đề bài để Flow làm công cụ cho clip chạy từng nấc như phim tĩnh vật. Đổi clip khác thì chờ hình clip mới hiện ra rồi mới bấm Tạo, bấm sớm là máy làm lại clip cũ.
- `08-antigravity-ho-so-phim.txt`: đề bài để Antigravity viết `ho-so-phim.md` (tóm tắt chuyện, nhân vật, bảng cảnh, phong cách). Thay ý chuyện và món hàng bằng của bạn. Nó hay tự thêm chi tiết, nên đọc lại rồi mới dùng.
- `09-antigravity-tat-tieng.txt`: nhờ nó soi bảng cảnh coi tắt tiếng thì khó hiểu chỗ nào. Bảng của bạn lưu thành `bang-canh.md` trong cùng thư mục.
- `10-clip-dien-thoai-thanh-phim.txt`: biến clip điện thoại thành cảnh phim. Gõ `/video`, chọn Omni 1.2 Flash, 720p, 4 giây, bấm dấu cộng đưa clip vô, rồi dán câu lệnh. Chữ `@OngDua`, `@Dom` phải tự gõ lại để chọn thẻ nhân vật. Câu cuối là câu mình thêm ở lượt hai: lượt đầu máy tiến chậm hơn clip gốc.

## Bị kẹt
- **Thẻ nhân vật báo lỗi trong `/video`:** model đang là Veo 3.1 Lite. Đổi sang Omni 1.2 Flash là thẻ nhận.
- **Ra người lạ:** nhìn ô nhập, tấm hình nhỏ phải hiện lên rồi mới bấm gửi.
- **Cảnh nào cũng cùng một góc:** thẻ nhân vật kéo theo dáng ngồi cũ. Tả góc máy mới cho rõ, thêm câu `do not repeat the pose or framing of the character sheet or portrait`.
- **Cảnh 3, đèn bụng sáng lên thay vì yếu đi:** lượt của mình cũng vậy. Mình đảo chiều clip ở khâu dựng, khỏi quay lại.
- **Cảnh 4, nắp dừa bật ra:** lượt đầu mình bảo ông ngước đầu. Câu trong file là bản đã sửa: ông ngồi yên, nắp đóng.
- **Cảnh 8, đèn không chịu tắt, côn trùng bay đầy khung:** lượt đầu mình chỉ đưa hình đầu, và ghi `night insects` để tả tiếng. Máy vẽ luôn côn trùng. Lượt sau mình gắn thêm hình cuối, đổi chữ đó thành `quiet night ambience` là đạt.
- **Muốn chỉ đổi ánh sáng bằng khung đầu và khung cuối:** món đồ phải có mặt ở cả hai khung. Không thì máy tự thêm người bưng nó vô.

## Nguồn học
Cách làm học từ Học viện Flow của Google: https://flow.google.com/academy. Nhân vật, truyện và câu lệnh là của kênh AI Làm Thiệt.
