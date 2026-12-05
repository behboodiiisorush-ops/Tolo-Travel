#!/bin/bash
# usage: get.sh KEY GEN_ID SIGNATURE [EXPIRES]  -> voices/el/KEY.mp3 (session looked up in sessions.txt)
cd "$(dirname "$0")"
s=$(awk -v k=$1 '$1==k{print $2}' sessions.txt)
curl -sf -o el/$1.mp3 "https://elevenlabsusercontent.com/database/workspace/0fbd9a841fb148ce99647c4fbf0fa74a/content_generation/$s/$2/content.mp3?Expires=${4:-1796500800}&KeyName=assets-cdn-key-1&Signature=$3" && echo -n "$1 "
