#!/usr/bin/env bash
# Film boshidan 9:16 tizer: yuqorida ilmoq matni, o'rtada film, pastda chaqiruv.
# reel.sh film.mp4 boshlanish_soniya davomiylik chiqish.mp4
set -e
IN=$1; SS=$2; D=$3; OUT=$4
FB=/usr/share/fonts/opentype/inter/Inter-Black.otf
FS=/usr/share/fonts/opentype/inter/Inter-SemiBold.otf
ffmpeg -v error -y -ss "$SS" -t "$D" -i "$IN" -filter_complex "
[0:v]split[a][b];
[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.25[bg];
[b]scale=1080:-2[fg];
[bg][fg]overlay=0:720,
drawtext=fontfile=$FB:text='1 KECHADA':fontsize=92:fontcolor=0xFF4040:x=(w-tw)/2:y=250,
drawtext=fontfile=$FB:text='6 000 KOMPYUTER':fontsize=92:fontcolor=white:x=(w-tw)/2:y=360,
drawtext=fontfile=$FB:text='ISHDAN CHIQDI':fontsize=92:fontcolor=white:x=(w-tw)/2:y=470,
drawtext=fontfile=$FS:text='Kim? Qanday? Nega?':fontsize=56:fontcolor=0x29D3C2:x=(w-tw)/2:y=600,
drawtext=fontfile=$FB:text='TO’LIQ FILM YOUTUBE’DA':fontsize=64:fontcolor=white:box=1:boxcolor=0xFF4040@0.95:boxborderw=24:x=(w-tw)/2:y=1500,
drawtext=fontfile=$FS:text='Oka-uka AI · Kiber-tarix':fontsize=44:fontcolor=0xB0B8C4:x=(w-tw)/2:y=1640,
fade=t=out:st=$(python3 -c "print($D-0.6)"):d=0.6[v];
[0:a]afade=t=out:st=$(python3 -c "print($D-0.8)"):d=0.8[a2]" \
 -map "[v]" -map "[a2]" -c:v libx264 -preset medium -crf 22 -pix_fmt yuv420p -r 30 -c:a aac -b:a 160k -movflags +faststart "$OUT"
echo "reel: $OUT"
