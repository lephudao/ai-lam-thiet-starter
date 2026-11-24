#!/usr/bin/env bash
# Tập 2 · Bước 1: tải + đo các phim trong danh-sach-phim.txt bằng rea-video, rồi gom thành bảng luật.
# Cần: đã cài rea-video và yt-dlp (xem README.md của thư mục này). Mỗi phim mất 4–7 phút; 15 phim ~1 giờ.
# Phim tải về CHỈ để đo cấu trúc (nhịp cắt, độ sáng, nhạc…), không đăng lại.
#   bash do_15_phim.sh
set -u
cd "$(dirname "$0")" || exit 1
LIST=${1:-danh-sach-phim.txt}
total=$(grep -c . "$LIST"); i=0
printf '\n\033[1;33m▶ Đo %s phim bằng rea-video\033[0m\n\n' "$total"
while read -r id kind channel name <&3; do   # fd 3: ffmpeg bên trong rea-video đọc stdin, sẽ "ăn" mất các dòng sau
  i=$((i + 1)); [ -z "$id" ] && continue
  mkdir -p "out/$id"
  printf '[%2d/%d] %-9s %-9s %-28s ' "$i" "$total" "$kind" "$channel" "$name"
  if [ -f "out/$id/breakdown.json" ]; then printf '\033[2m(đã đo)\033[0m\n'; continue; fi
  if [ ! -f "out/$id/src.mp4" ]; then
    yt-dlp -q -f "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b" --merge-output-format mp4 \
      -o "out/$id/src.%(ext)s" "https://youtu.be/$id" < /dev/null || { printf '\033[31m✗ không tải được\033[0m\n'; continue; }
  fi
  t0=$(date +%s)
  if rea-video decompose "out/$id/src.mp4" -o "out/$id" --lang en --no-asr --no-speakers --no-moments < /dev/null > "out/$id/decompose.log" 2>&1; then
    printf '\033[32m✓\033[0m %ss\n' "$(( $(date +%s) - t0 ))"
  else
    printf '\033[31m✗ lỗi, xem out/%s/decompose.log\033[0m\n' "$id"
  fi
done 3< "$LIST"
printf '\n\033[1;33m▶ Gom thành luật (trung vị phim trúng vs phim flop)\033[0m\n'
python do_phim.py rules --ids "$LIST" --out out/so-do-cua-ban.json
