#!/bin/sh
# v9 trial mux: hookless base + hook1.png (0-3 s) + master mix. The oversampled limiter stops the AAC encode
# overshooting on the drum-solo transients (unlimited it decoded at -0.1 dBTP; with it -2.7 dBTP, -14.1 LUFS).
ffmpeg -v error -y -i out/videoH.mp4 -loop 1 -t 3.0 -i out/hook1.png -i out/mixH.wav -filter_complex \
 "[1:v]format=rgba,fade=t=out:st=2.733:d=0.267:alpha=1[h];[0:v][h]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[v];[2:a]aresample=192000,alimiter=limit=0.55:attack=0.5:release=40:level=disabled:asc=1,aresample=48000[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -crf 13 -preset slow -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
 -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart out/LUCID_ROOMS_v9_trial.mp4
