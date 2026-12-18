# Pixal3D bản cho Mac Apple Silicon: biến một hình nhân vật thành mô hình 3D, chạy ngay trong máy.
# Cần tải khoảng 8 GB, chừa trống ổ đĩa ít nhất 20 GB, đóng bớt app nặng trước khi chạy.
# Giấy phép: đọc LICENSE.md và DINOV3_LICENSE.md tải về cùng bộ não trước khi dùng để bán hàng.

# 1. Tải chương trình (2,3 MB) từ https://github.com/raven38/pixal3d.cpp → Releases
curl -LO https://github.com/raven38/pixal3d.cpp/releases/download/v0.10.1-desktop-alpha/trellis-metal-macos-arm64.tar.gz
mkdir -p pixal3d && tar -xzf trellis-metal-macos-arm64.tar.gz -C pixal3d

# 2. Tải bộ não: 9 file, khoảng 7,5 GB, từ https://huggingface.co/raven38/pixal3d-sv-q8_0-v1
M=~/pixal3d.cpp/pixal3d-sv; mkdir -p $M
U=https://huggingface.co/raven38/pixal3d-sv-q8_0-v1/resolve/46d399ac986f45a0d7f5b1ca5058614d8729a131
for f in dinov3 pixal3d_naf pixal3d_ss_flow_sv ss_dec shape_dec tex_dec pixal3d_shape_flow_512_sv pixal3d_shape_flow_1024_sv pixal3d_tex_flow_1024_sv; do
  curl -fSL -C - --retry 5 -o $M/$f.gguf "$U/$f.gguf"
done
for f in pixal3d-models.json LICENSE.md DINOV3_LICENSE.md; do curl -fsSL -o $M/$f "$U/$f"; done

# 3. Chạy (thay nhan-vat.png bằng hình đã tách nền của bạn)
#   --res 1024      độ nét hình khối (cao nhất)
#   --tex-res 512   độ nét phần màu, thấp một bậc cho đỡ hết bộ nhớ
#   --atlas 2048    tấm ảnh màu dán lên người
#   --require-gpu   bắt chạy bằng card đồ họa
# Lượt quay 18/12/2026 (M4 Pro, 24 GB): 13 phút 34 giây, bộ nhớ cao nhất 7 GB, ra 949.752 mặt.
./pixal3d/trellis-cli --sv-image nhan-vat.png --models ~/pixal3d.cpp/pixal3d-sv --res 1024 --tex-res 512 --atlas 2048 --webp off --require-gpu nhan-vat.glb
