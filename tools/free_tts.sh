#!/bin/bash
# Free Persian text-to-speech (no credits).
#   tools/free_tts.sh <voice> "<text>" <out.mp3>
# voices: farid | dilara  (Microsoft Edge, online, clearest)
#         amir | gyro | ganji  (Piper, offline, unlimited)
# Piper models live in /opt/piper (installed by the environment setup script).
set -e
v="$1"; text="$2"; out="$3"
[ -n "$v" ] && [ -n "$text" ] && [ -n "$out" ] || { sed -n '2,7p' "$0"; exit 1; }
case "$v" in
  farid|dilara)
    V="fa-IR-${v^}Neural"
    SSL_CERT_FILE="${SSL_CERT_FILE:-/root/.ccr/ca-bundle.crt}" \
      edge-tts ${HTTPS_PROXY:+--proxy "$HTTPS_PROXY"} --voice "$V" --text "$text" --write-media "$out" ;;
  amir|gyro|ganji)
    tmp="$(mktemp --suffix=.wav)"
    echo "$text" | python3 -m piper -m "/opt/piper/fa_IR-$v-medium.onnx" -f "$tmp"
    ffmpeg -y -v error -i "$tmp" -af loudnorm=I=-16 -b:a 160k "$out"; rm -f "$tmp" ;;
  *) echo "unknown voice: $v"; exit 1 ;;
esac
echo "saved $out"
