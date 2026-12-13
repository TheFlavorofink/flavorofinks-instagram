#!/bin/bash
# usage: reel.sh out.mp4 audio.wav img:dur ...
out=$1; aud=$2; shift 2
inputs=(); filters=""; i=0; durs=()
for a in "$@"; do img=${a%%:*}; d=${a##*:}; durs+=($d)
  inputs+=(-loop 1 -t $d -i $img)
  frames=$(python3 -c "print(int($d*30))")
  filters+="[$i:v]scale=1188:2112,zoompan=z='min(1+0.0009*on,1.1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=$frames:s=1080x1920:fps=30,format=yuv420p,setsar=1[v$i];"
  i=$((i+1)); done
prev="v0"; off=0; X=0.35
for ((k=1;k<i;k++)); do off=$(python3 -c "print(round($off+${durs[$((k-1))]}-$X,3))"); filters+="[$prev][v$k]xfade=transition=fade:duration=$X:offset=$off[x$k];"; prev="x$k"; done
dl=$(IFS=,; echo "${durs[*]}"); total=$(python3 -c "print(round(sum([$dl])-$X*($i-1),2))")
ffmpeg -y -loglevel error "${inputs[@]}" -i $aud -filter_complex "${filters%;}" -map "[$prev]" -map $i:a -t $total -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart $out
echo $out $total
