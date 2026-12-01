#!/bin/bash
# Tolo Live - one-time setup on a Mac
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
if ! command -v ffmpeg >/dev/null; then
  command -v brew >/dev/null || /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
  brew install ffmpeg
fi
chmod +x live_mac.sh
read -r -p "Paste your YouTube Stream key, then press Enter: " KEY; echo "$KEY" > key.txt
read -r -p "Start time every night, 24-hour clock (example 21:00): " T
H=$((10#${T%%:*})); M=$((10#${T##*:}))
( crontab -l 2>/dev/null | grep -v live_mac.sh; echo "$M $H * * * \"$PWD/live_mac.sh\"" ) | crontab -
echo "DONE. Every night at $T the live starts by itself and stops after one hour."
echo "To try it now for 2 minutes:  ./live_mac.sh 120"
