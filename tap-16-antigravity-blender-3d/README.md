# Tập 16 · Antigravity + Blender: làm quảng cáo và phim hoạt hình 3D

Bạn nói bằng tiếng Việt, Antigravity bấm Blender giùm qua add-on MCP chính chủ của Blender. Demo 1 là quảng cáo 10 giây cho cái phin cà phê. Demo 2 cho cái phin sống dậy thành nhân vật Phin Nhỏ, rồi thêm nhân vật người Chú Bảy.

## Cần có trước
- **Blender 5.1 trở lên** (không tốn tiền).
- **App Google Antigravity.** Mình quay trên gói Google AI Ultra, có trả phí. Gói khác thì hạn mức khác, coi ở **tên model → View Usage**. Phần quảng cáo chạy bằng Gemini 4 Neon High.
- Máy Mac. Máy Windows làm được phần Blender, riêng `lenh/cai-mcp.sh` và Pixal3D bản trong gói này là cho Mac.
- Một thư mục trống, thêm vô mục **Projects** của Antigravity. Mọi hình và file cần dùng chép sẵn vô đó.

## Bước 1 · Nối máy
1. Mở https://www.blender.org/lab/mcp-server/, kéo nút **Drag and Drop into Blender** thả vô cửa sổ Blender.
2. Blender hỏi lần lượt: bật **Allow Online Access** → thêm kho **lab.blender.org** → cài add-on. Hộp nào tắt mất thì kéo thả lại (lượt quay phải kéo 3 lần).
3. Vô **Preferences → Add-ons → MCP**, phải thấy dòng **Server is running**.
4. Chạy 3 dòng trong `lenh/cai-mcp.sh` bằng Terminal. Tắt hẳn Antigravity rồi mở lại.
5. Dán `cau-lenh/01-thu-mcp.txt`. Phải thấy quả cầu vàng trên mặt bàn gỗ trong Blender.

## Demo 1 · Quảng cáo 10 giây
Mỗi file trong `cau-lenh/` là một câu lệnh dán nguyên văn. Chỗ nào trong ‹ › thì thay bằng món của bạn.

| Bước | File | Bạn phải thấy |
|---|---|---|
| 2 Ảnh mẫu | `02-anh-mau.txt` (có hình chụp món thiệt thì bỏ qua, chép hình vô thư mục) | một ảnh 16:9 trong thư mục |
| 3 Dựng hình | `03-dung-hinh.txt` | `ban-1.png`, `ban-1.blend`, và nó tự nói món nào chưa giống |
| 4 Sửa từng món | `04a-sua-tung-mon.txt`, đổi màu thì `04b-doi-mau.txt` | `ban-2.png`, danh sách mọi món nó đã đụng tới |
| 5 Chuyển động | `05-chuyen-dong.txt` | 6 khung nháp 640x360 và `phim.blend` |
| 6 Ghép phim | `06-ghep-phim.txt` | file `.mp4` dài 10 giây |

Câu ở bước 4 là lỗi bản một của lượt quay. Bản một của bạn sẽ khác, nên viết theo khuôn: **món nào · sai sao · muốn thành gì.**

**Trước khi xuất phim:** vô **Preferences → System → Cycles Render Devices**, máy Mac chọn Metal và đánh dấu tên card. Xuất thử một khung (**Render → Render Image**) coi đồng hồ, ổn rồi mới **Render → Render Animation**. Lượt quay trên M4 Pro: 4,9 giây một khung, 240 khung hết 14 phút 38 giây.

Xuất ngầm bằng `blender -b` thì phải thêm `lenh/bat-card.py`, không thì Blender vẽ bằng CPU:
```bash
blender -b phim.blend --python lenh/bat-card.py -a
```

## Demo 2 · Cho món của bạn sống dậy
Các câu này viết gọn từ lượt thử ngày 17/12/2026. Chúng gộp những chỗ phải dặn thêm sau khi kẹt, nên lượt chạy của bạn có thể khác lượt thử một chút.

| Bước | File | Bạn phải thấy |
|---|---|---|
| 2A Bảng nhân vật | `2a-bang-nhan-vat.txt` | một ảnh: ba góc, ba nét mặt |
| 2B Dựng nhân vật + khung xương | `2b-dung-nhan-vat.txt` | `nhan-vat.blend`, ba khung 960x540 |
| 2C Kể chuyện theo giây | `2c-ke-chuyen-theo-giay.txt` | nháp EEVEE 640x360 |
| 2E Hai nhân vật chung cảnh | `2e-hai-nhan-vat.txt` | tám khung chính 640x360 |

### 2D · Nhân vật người (máy mạnh mới nên thử)
Máy mình là M4 Pro, bộ nhớ 24 GB. Cần tải khoảng 8 GB, chừa trống ổ đĩa ít nhất 20 GB, và đóng bớt app nặng trước khi chạy. Lượt đầu của mình bị dừng ở chặng tô màu vì ổ đĩa tụt từ 9 GB còn 3 GB.

1. Vẽ một hình đứng thẳng, chính diện, hai tay dang chéo 45 độ, ngón xòe, nền trơn. Tách nền thành PNG.
2. Chạy `lenh/pixal3d.sh` từng phần: tải chương trình, tải bộ não, rồi chạy một dòng lệnh (giải thích từng tham số nằm trong file). Lượt quay: 13 phút 34 giây, ra 949.752 mặt.
3. Gọt bớt: `cau-lenh/2d-got-bot.txt`. Lượt quay: 9 phút 50 giây, còn 260.000 mặt.
4. Gắn xương bằng Rigify có sẵn trong Blender: `cau-lenh/2d-rigify.txt`. Lượt quay: 19 phút 38 giây, đạt ngay lượt đầu. Muốn làm tay thì theo đúng thứ tự nó làm:
   1. Bật Rigify: **Edit → Preferences → Add-ons**.
   2. **Add → Armature → Human (Meta-Rig)**.
   3. Kéo từng khớp vô giữa vai, khuỷu, gối, đốt ngón tay.
   4. **Properties → Armature → Rigify → Generate Rig**.
   5. Bám da trên một bản đã vá kín (Voxel Remesh), rồi chép trọng số về lưới gốc (Data Transfer).
   6. Thử tư thế: dang tay, giơ cao, gập khuỷu, chống nạnh.

## Bị kẹt
- **Antigravity báo công cụ bị tắt:** mở cuộc trò chuyện mới, cho nó thử một lệnh nhỏ trước khi cài lại.
- **Không thấy Server is running:** kéo thả nút trên trang blender.org lại, hộp nào tắt mất thì làm lại từ hộp đó.
- **Xuất phim lâu bất thường:** coi lại Cycles Render Devices đã đánh dấu card chưa.
- **Pixal3D dừng giữa chừng:** máy hết bộ nhớ. Đóng bớt app, dọn ổ đĩa, giữ `--tex-res 512`.

## Giấy phép
- Blender: GPL. Add-on MCP lấy từ kho chính chủ projects.blender.org/lab, đọc giấy phép trong kho đó.
- Pixal3D: MIT. Bộ não có phần DINOv3 của Meta, đọc `DINOV3_LICENSE.md` tải về cùng bộ não trước khi dùng để bán hàng.
- Logo và tên Blender là nhãn hiệu của Blender Foundation.
