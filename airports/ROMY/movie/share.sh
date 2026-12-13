#!/bin/bash
set -eu
cd "$(dirname "$0")"/..
sourcefilm=movie/ROMY-Walkthrough.mp4
target=movie/ROMY-Share.mp4
args=(-v error -xerror -i "$sourcefilm" -vf scale=1280:720:flags=lanczos -c:v libx264 -threads 8 -preset fast -b:v 2780k -passlogfile work/film/720 -pix_fmt yuv420p)
ffmpeg "${args[@]}" -pass 1 -an -f null /dev/null
ffmpeg -n "${args[@]}" -pass 2 -c:a copy -movflags +faststart "$target"
for film in "$sourcefilm" "$target"; do
  ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,duration,nb_frames,sample_rate,channels:format=duration,size -of compact "$film"
  ffmpeg -hide_banner -nostats -xerror -i "$film" -vf blackdetect=d=0.28:pix_th=.08 -af "ebur128=peak=true:framelog=verbose" -f null - 2>work/film/"$(basename "$film")".log
  tail -13 work/film/"$(basename "$film")".log
  grep 'black_start' work/film/"$(basename "$film")".log || true
done
