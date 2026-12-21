# usage: coverfirst.sh in.mp4 cover.jpg out.mp4  — prepends 0.4 s of the cover so Facebook's thumbnail = cover
IN=$1; CV=$2; OUT=$3
ffmpeg -v error -y -loop 1 -framerate 30 -t 0.4 -i "$CV" -i "$IN" -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,format=yuv420p,fps=30[c];[1:v]fps=30,format=yuv420p,setsar=1[v];[c][v]concat=n=2:v=1:a=0[vv];[1:a]adelay=400|400[a]" -map "[vv]" -map "[a]" -c:v libx264 -preset veryfast -crf 25 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart "$OUT.tmp.mp4" && mv "$OUT.tmp.mp4" "$OUT"
