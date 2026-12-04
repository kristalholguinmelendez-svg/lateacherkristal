#!/usr/bin/env bash
# Prepara la cama de música de La Teacher Kristal: EQ para dejar espacio a la voz, nivel -21 LUFS,
# fundidos y ducking con la voz ya montada en la línea de tiempo final.
# Uso: mix_music.sh <musica.wav> <voz_montada.wav> <duracion_s> <salida.m4a> [inicio_en_la_musica_s]
# Luego, en index.html: <audio id="music" ... data-volume="0.6"> (≈20 dB bajo la voz).
set -euo pipefail
MUSIC="$1"; VOICE="$2"; DUR="$3"; OUT="$4"; SS="${5:-0}"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
FADE_ST=$(python3 -c "print(max(0, $DUR - 1.6))")
ffmpeg -v error -y -ss "$SS" -t "$DUR" -i "$MUSIC" \
  -af "equalizer=f=2500:t=q:w=1.0:g=-5,equalizer=f=1000:t=q:w=1.0:g=-2,loudnorm=I=-21:TP=-4:LRA=7,afade=t=in:d=0.2,afade=t=out:st=${FADE_ST}:d=1.6" \
  -ar 44100 "$TMP/music.wav"
ffmpeg -v error -y -i "$TMP/music.wav" -i "$VOICE" \
  -filter_complex "[1:a]highpass=f=150,volume=6dB[sc];[0:a][sc]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=350:makeup=1[out]" \
  -map "[out]" -t "$DUR" -c:a aac -b:a 192k "$OUT"
echo "OK: $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s)"
# Voz montada: concatena los mismos segmentos que el video, p. ej.
# ffmpeg -i assets/cam1.mp4 -filter_complex "[0:a]atrim=0:0.64,asetpts=PTS-STARTPTS[a];...;[a][b]concat=n=2:v=0:a=1[v]" -map "[v]" voice.wav
# Ojo: para usar dos tramos del MISMO archivo de música, recórtalos por separado (o usa asplit) antes de acrossfade.
