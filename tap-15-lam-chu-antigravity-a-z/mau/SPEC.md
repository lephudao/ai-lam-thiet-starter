# SPEC — Hệ thống soạn nháp cho trang "AI Làm Thiệt"

## Mục đích
Mỗi sáng tự soạn sẵn 3 bài nháp cho trang Facebook "AI Làm Thiệt" (dạy dùng AI vào việc thiệt). Chủ trang duyệt từng bài rồi tự đăng tay. **Hệ thống không bao giờ tự đăng** và không có mã kết nối Facebook.

## Đầu vào
`y-tuong.md`: mỗi dòng `- [ ] ý tưởng` hoặc `- [ ] link — một câu ghi chú`. Dòng bắt đầu bằng `#` và dòng trống bị bỏ qua. Dòng `- [x]` là đã dùng, bỏ qua.

## Đầu ra
Mỗi sáng 3 file trong `nhap/YYYY-MM-DD/bai-1.md … bai-3.md`. Mỗi file có:
1. **Bài đăng**: nội dung Facebook, sẵn để dán.
2. **Mô tả ảnh**: đúng một câu để đưa cho công cụ vẽ ảnh.
3. **Kịch bản Short 30 giây**: chia theo mốc giây (hook 0–3s, thân bài, lời kêu gọi cuối), có lời đọc và hình/cảnh.

Đầu file có `trang-thai: cho-duyet`, `nguon:` (dòng ý tưởng gốc), `ngay:`.

## Các bước chạy
1. Đọc `y-tuong.md`, lấy 3 dòng `- [ ]` đầu tiên theo thứ tự.
2. Với dòng có link: lấy nội dung link; không lấy được thì bỏ qua, ghi log, lấy dòng kế.
3. Soạn 3 phần theo luật văn phong; tự kiểm lại với danh sách luật; vi phạm thì viết lại một lần.
4. Ghi file nháp, đổi dòng ý tưởng thành `- [x]`, ghi `nhat-ky/YYYY-MM-DD.log`.
5. Dưới 3 ý tưởng khả dụng: soạn số bài có thể và ghi cảnh báo "sắp hết ý tưởng".

## Cấu trúc thư mục
```
du-an-quay/
├─ SPEC.md
├─ y-tuong.md      # đầu vào
├─ van-phong.md    # luật văn phong (nguồn duy nhất)
├─ nhap/YYYY-MM-DD/bai-N.md
├─ da-duyet/       # bài đã duyệt, chờ mình đăng tay
├─ da-bo/
└─ nhat-ky/
```

## Luật văn phong
- Tiếng Việt đời thường, xưng "mình – bạn", câu ngắn, không biệt ngữ; thuật ngữ nào buộc dùng thì giải thích ngay.
- Mỗi bài dạy **một việc làm được ngay**, có ví dụ cụ thể (tiệm nhỏ, văn phòng).
- Không hứa quá: nói rõ AI làm được gì và chỗ nào phải kiểm lại. Số liệu phải có nguồn; không có thì không đưa số.
- Không bịa tính năng, giá, license; thông tin từ link phải đúng với link.
- Mở đầu bằng một câu hút người đọc; không quá 150 chữ; tối đa 3 hashtag; không emoji dày đặc.

## Cách duyệt
Chủ trang mở `nhap/ngày/`, đọc từng bài, sửa `trang-thai:` thành `duyet` (chuyển sang `da-duyet/`), `sua` (kèm `ghi-chu:`, hôm sau hệ thống viết lại bài đó) hoặc `bo` (chuyển `da-bo/`). Đăng bài là việc làm tay.

## Lịch chạy
06:00 mỗi ngày (giờ Việt Nam) bằng launchd. Chạy lại cùng ngày không ghi đè bài đã có.

## Thế nào là "xong"
- [ ] Chạy một lần ra đủ 3 file đúng định dạng, đủ 3 phần mỗi bài.
- [ ] Ý tưởng đã dùng được đánh `[x]`, chạy lại không lặp.
- [ ] Mọi bài qua danh sách luật văn phong.
- [ ] Link lỗi không làm hỏng cả lượt chạy.
- [ ] Không có mã nào gọi API đăng bài.
- [ ] Tự chạy đúng giờ 3 sáng liên tiếp.

## Mình sửa thêm (sau khi đọc spec)
Chỗ nào ở trên khác mục này thì làm theo mục này.
- Thư mục mỗi ngày: `nhap/YYYY-MM-DD/`, trong đó có `bai-1/`, `bai-2/`, `bai-3/`. Mỗi bài có `bai-dang.md`, `kich-ban-short.md`, `mo-ta-anh.txt`, `anh.png`.
- Lấy 3 dòng `[ ]` đầu tiên trong `y-tuong.md`, làm xong thì đổi thành `[x]`. Ngày nào đã có thư mục thì không ghi đè.
- Bài đăng 80–180 chữ. Kịch bản Short 30 giây, 70–80 chữ lời đọc.
- Ảnh: dùng công cụ tạo ảnh có sẵn của Antigravity (Nano Banana), khổ vuông 1080×1080, không có chữ trong ảnh.
- Duyệt bằng một trang `nhap/YYYY-MM-DD/duyet.html`: hiện 3 bài kèm ảnh, mỗi bài có nút "Chép bài" và chọn Duyệt / Sửa / Bỏ.
- Chỗ chưa làm được hoặc cần kiểm thì ghi vào `nhap/YYYY-MM-DD/bao-cao.md`.
- Luật chữ và giọng của trang nằm trong skill `giong-ai-lam-thiet`, luôn dùng skill này khi viết bài.
- Lịch chạy 06:30 mỗi sáng dùng Automations của Antigravity, không dùng cron hay launchd.
