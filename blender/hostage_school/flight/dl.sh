#!/bin/bash
# download ElevenLabs takes: lines "file session/generation signature" on stdin -> voices/<file>.mp3
B=https://elevenlabsusercontent.com/database/workspace/0fbd9a841fb148ce99647c4fbf0fa74a/content_generation
D=${1:-voices}
while read fn sg sig; do [ -n "$fn" ] && curl -s -o "$D/$fn.mp3" "$B/$sg/content.mp3?Expires=1796565600&KeyName=assets-cdn-key-1&Signature=$sig"; done
