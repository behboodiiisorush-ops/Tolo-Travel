#!/bin/bash
# cut karate segments (30fps frame ranges) and interpolate to 120 fps
set -e
seg(){ name=$1; a=$2; b=$3
 ffmpeg -y -v error -i src/karate.mov -vf "trim=start_frame=$a:end_frame=$b,setpts=PTS-STARTPTS,minterpolate=fps=120:mi_mode=mci:mc_mode=aobmc:vsbmc=1" -an -c:v libx264 -crf 12 -preset fast src/$name.mp4
 echo "$name $(ffprobe -v error -count_frames -show_entries stream=nb_read_frames -of csv=p=0 src/$name.mp4)"; }
seg kA 392 462 & seg kB 638 674 & seg kC 1066 1094 & seg kD 1248 1274 & wait
