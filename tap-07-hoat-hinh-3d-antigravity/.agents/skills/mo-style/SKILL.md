---
name: mo-style
description: Đo DNA phong cách của video mẫu bằng con số thiệt (nhịp cắt/phút, thời lượng trung vị mỗi cảnh, độ sáng nền 0-255, độ bão hòa, LUFS) và xuất lưới 12 khung hình để AI nhìn tận mắt trước khi dựng phim 3D.
---

# Quy trình mổ DNA phong cách video mẫu (`/mo-style`)

Không bao giờ đoán mò phong cách chỉ qua một câu nhắc chữ suông. Thực hiện tuần tự:
1. Chạy `python3 do_style_mau.py` (hoặc truyền đường dẫn một video mẫu cụ thể trong `nguyen-lieu/`).
2. Mở đọc `nhap/dna_tong_hop.json` và **mở xem trực tiếp tấm lưới 12 khung hình `nhap/luoi_12_*.jpg`**.
3. Báo cáo gọn cho chủ kênh 4 thông số DNA quyết định trước khi lên kịch bản:
   - **Nhịp cắt (`beats_per_min` & `median_shot_s`):** bao nhiêu giây đổi góc máy một lần để người xem không lướt qua?
   - **Độ sáng & tương phản ánh sáng (`mean_luma_0_255` & `mean_saturation`):** nền gác mái tối sâu bật đèn lồng ấm (`luma ~45–85`) hay cảnh phố ban ngày tương phản cao?
   - **Bố cục nhân vật & bối cảnh trên lưới 12 khung:** nhân vật nét mực đứng ở vị trí nào trong phòng 3D, phụ đề nằm ở dải cao độ nào để không đè lên đầu nhân vật?
   - **Âm lượng chuẩn (`loudness_lufs`):** canh mục tiêu `-15.0 LUFS` cho YouTube Shorts & Reels `9:16`.
