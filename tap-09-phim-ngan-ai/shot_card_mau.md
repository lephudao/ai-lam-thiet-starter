# KHUÔN SHOT CARD — Google Flow (Veo 3.1 Lite · Omni 1.2 Flash)

> Mỗi shot = 1 thẻ. Dán **nguyên khối `text`** vào ô prompt của Flow, kéo đúng nhân vật + ảnh bối cảnh ghi ở dòng 📌.

## 1. Chọn máy quay

| | Veo 3.1 Lite | Omni 1.2 Flash |
|---|---|---|
| Dùng khi | Cảnh **câm**: 1 người, bàn tay, đồ vật | Có **thoại khớp môi**, hoặc **≥ 2 người** thấy mặt |
| Giữ mặt nhân vật | **Không** nhận chip nhân vật → dùng **ảnh khung đầu** (xem luật 13) | Kéo chip nhân vật thẳng vào ô lệnh |
| Độ dài | 4 / 6 / 8 s | 4–10 s (kéo thanh trượt) |
| Credit (x1, đo 06/12/2026) | 5 / clip 4–8 s | 3 / giây (8 s = 24) |

Mẹo tiền: Flow mặc định **x2** (2 bản/lần bấm) → đổi về **x1**, chỉ quay lại shot hỏng.

## 2. Luật viết thẻ

0. Tiêu đề mỗi thẻ bắt đầu bằng **`### `** + mã shot (công cụ đọc thẻ chỉ nhận `###`).
1. Prompt viết **tiếng Anh**. Tiếng Việt chỉ nằm trong dòng `DIALOGUE`.
2. Nhân vật thấy mặt phải có **cả hai**: tag `[Character: ten]` **và** dòng `COSTUME LOCK` chép từ hồ sơ nhân vật (kể cả `BAREFOOT`).
3. Bối cảnh: tag `[Scene: ten_anh]`. Không dùng ảnh đã chứa **trạng thái cuối** của shot (vd nước đã chảy khi shot là "nước bắt đầu chảy").
4. `TIME OF DAY:` tả nguồn sáng **khẳng định** ("one kerosene lamp is the only light"), không viết chuỗi phủ định.
5. Cỡ cảnh + máy (đứng yên / lia / tilt). Cận người: nêu **2 mốc cắt trên cơ thể** + hậu cảnh nhòe.
6. Hành động chia theo giây: `0-3s: …` `3-8s: …`. Một shot = một hành động chính.
7. `EXACTLY N persons in frame.` Cảnh 2 người thêm `All left/right means SCREEN left/right.`
8. `PROP LOCK:` liệt kê đúng đồ vật cần có. `PERIOD LOCK:` thời đại, "nothing modern, no plastic, no concrete".
9. **Veo câm:** `AUDIO: … NO dialogue, NO speech, NO voices; lips closed; no human voice, no breathing sounds, ambient sound only.`
10. **Omni có thoại:** `DIALOGUE (Vietnamese, SOUTHERN MEKONG / Nam Kỳ accent, …): "câu thoại"` + dòng `Delivery:` lấy từ `namky_phonetic_hint.py` + `AUDIO:`.
11. Câu thoại **≤ 20 âm tiết** và **≤ 2,2 âm tiết/giây** (công cụ báo `OK`).
12. Dòng cuối luôn là: `N seconds. No subtitles, no captions, no on-screen text, no watermarks.`
13. **Veo Lite có người:** làm thêm khối `khung` (ảnh khung đầu, 0 credit) — Hình ảnh · Nano Banana Pro · 9:16, kéo chip nhân vật + bối cảnh. Ảnh này quyết **cỡ cảnh, tư thế, ánh sáng** mở đầu (prompt video không đổi được cỡ cảnh). Video: chế độ **Khung hình**, ô **Bắt đầu** = ảnh đó; khối `text` bỏ tag, thêm dòng `Start from the attached first frame…`.
14. Khối `text` luôn nằm **trước** khối `khung` trong thẻ (công cụ đọc thẻ lấy khối đầu tiên).

## 3. Thẻ mẫu A — Veo câm (2 bước: ảnh khung đầu → video)

### S01_co_gai_ra_ben — Cô gái chân đất bước ra bến lúc sáng sớm
🎯 VEO LITE · 8s · Giữ 0.0–7.0s · `S01_co_gai_ra_ben.mp4`
📌 **Bước 1 · khung đầu** `K01` (Hình ảnh · Nano Banana Pro · 9:16 · 0 credit): kéo Character `co_gai` · Scene `ben_go_sang`, dán khối `khung`.
📌 **Bước 2 · video**: Video · **Khung hình** · Veo 3.1 - Lite · ô **Bắt đầu** = ảnh `K01` · dán khối `text`.

```text
S01_co_gai_ra_ben
DURATION: generate this as ONE single video clip, exactly 8 seconds long.
Start from the attached first frame; keep the person's face, hair, clothes and the setting exactly as in it.
TIME OF DAY: early morning; soft low sunlight through river mist is the only light.

Medium-wide shot, camera locked off at the end of a small wooden river landing.
0-4s: the young woman walks barefoot along the wooden planks toward the water, a woven basket on her hip.
4-8s: she stops at the edge, sets the basket down and looks out across the brown river.

EXACTLY 1 person in frame; no one else.
COSTUME LOCK — co_gai: (chép nguyên dòng COSTUME LOCK trong hồ sơ nhân vật).
PROP LOCK: only ONE woven bamboo basket.
PERIOD LOCK: old Mekong Delta countryside, weathered wooden planks, nipa palms, nothing modern, no plastic, no concrete.

AUDIO: diegetic ambient sounds only — NO dialogue, NO speech, NO voices; she stays silent, lips closed. No human voice, no breathing sounds. Bare footsteps on wood, water lapping, distant birds. No music.
8 seconds. No subtitles, no captions, no on-screen text, no watermarks.
```

🖼 Khối `khung` (bước 1):
```khung
K01
[Character: co_gai]
[Scene: ben_go_sang]
First frame of a film shot. The young woman (the character) walks barefoot along the wooden planks of a small river landing toward the water, a woven basket on her hip. Medium-wide shot from the end of the landing, her full body visible, face readable. Early morning; soft low sunlight through river mist is the only light. EXACTLY 1 person in frame.
COSTUME LOCK — co_gai: (chép nguyên dòng COSTUME LOCK trong hồ sơ nhân vật).
Photorealistic film still, natural colors, vertical 9:16 frame. No text, no watermark, nothing modern, no plastic, no concrete.
```

## 4. Thẻ mẫu B — Omni có thoại

### S02_ma_goi_con — Bà má đứng ở hiên gọi con vô ăn cơm
🎯 OMNI FLASH · 6s · Giữ 0.0–6.0s · `S02_ma_goi_con.mp4`
📌 Kéo: Character `ba_ma` · Scene `hien_nha_sang`

```text
S02_ma_goi_con
DURATION: generate this as ONE single video clip, exactly 6 seconds long.
[Character: ba_ma]
[Scene: hien_nha_sang]
TIME OF DAY: late morning; bright soft daylight from the open yard is the only light.

Camera close at her eye level, locked off, framing her from just above the hair bun down to mid-chest; waist and legs out of frame; background is a soft blurred thatched porch.
0-1s: she looks toward SCREEN RIGHT, toward the yard.
1-5s: she calls out in a calm Southern Vietnamese voice.
5-6s: she holds her gaze, lips closed.

EXACTLY 1 person in frame; no one else.
COSTUME LOCK — ba_ma: (chép nguyên dòng COSTUME LOCK trong hồ sơ nhân vật).
PROP LOCK: nothing in her hands.
PERIOD LOCK: old Mekong Delta countryside, thatched nipa-palm porch, nothing modern.

DIALOGUE (Vietnamese, SOUTHERN MEKONG / Nam Kỳ accent, woman about sixty, calm warm tone): "Vô ăn cơm đi con, nguội hết rồi."
Delivery: (dán dòng Delivery do namky_phonetic_hint.py in ra cho câu này)
AUDIO: her voice only, chickens in the yard, light breeze. No music.
6 seconds. No subtitles, no captions, no on-screen text, no watermarks.
```
