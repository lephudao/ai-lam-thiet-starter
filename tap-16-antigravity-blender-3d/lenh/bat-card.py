# Bật card đồ họa khi xuất ngầm bằng `blender -b phim.blend --python bat-card.py -a`.
# Không có đoạn này, Blender chạy ngầm sẽ vẽ bằng CPU (lượt quay: 16,3 giây một khung, có đoạn này còn 4,4 giây).
import bpy

p = bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type = "METAL"   # Windows: "OPTIX" hoặc "CUDA" (NVIDIA), "HIP" (AMD)
p.get_devices()
for d in p.devices:
    d.use = d.type == p.compute_device_type
