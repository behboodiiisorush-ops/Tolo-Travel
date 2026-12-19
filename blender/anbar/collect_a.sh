#!/bin/bash
# fetch finished render parts (branches claude/anbar-frames-J) and unpack them into frames/K|A
cd "$(dirname "$0")"
declare -A JOB=([1]="K 1" [2]="K 356" [3]="K 711" [4]="K 1066" [5]="K 1421" [6]="A 1" [7]="A 593" [8]="A 1185")
mkdir -p out
for j in "$@"; do
  set -- ${JOB[$j]}; C=$1; S=$2
  git fetch -q origin claude/anbar-frames-$j && git show FETCH_HEAD:blender/anbar/out/anbar_$j.mp4 > out/anbar_$j.mp4
  mkdir -p frames/$C
  ffmpeg -v error -y -i out/anbar_$j.mp4 -start_number $S frames/$C/f_%04d.png
  echo "job $j: $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 out/anbar_$j.mp4) frames -> frames/$C from $S"
done
