#!/usr/bin/env bash
# Versión para redes de menos de 30 MB a partir del render final (x264 en dos pasadas, AAC 160k).
# Uso: compress_under_30mb.sh <final.mp4> <salida.mp4> [MB_objetivo=28]
set -euo pipefail
IN="$(realpath "$1")"; OUT="$(realpath -m "$2")"; MB="${3:-28}"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
VK=$(python3 -c "print(int(($MB*8*1024)/$DUR - 160))")
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
cd "$TMP"
ffmpeg -v error -y -i "$IN" -c:v libx264 -preset slow -b:v ${VK}k -pass 1 -an -f mp4 /dev/null
ffmpeg -v error -y -i "$IN" -c:v libx264 -preset slow -b:v ${VK}k -pass 2 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "$OUT"
echo "OK: $OUT $(du -m "$OUT" | cut -f1) MB (video ${VK} kbps)"
