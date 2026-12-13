#!/bin/bash
# Installs the third-party skill «blocky-3d-story-video» (Cash Kali, shared on Google Drive) and its studio.
# Needs drive.google.com + drive.usercontent.google.com in the environment's allowed hosts.
#   bash tools/install_blocky_skill.sh        (from the repo root; safe to run again — never overwrites the studio)
set -e
R="$(cd "$(dirname "$0")/.." && pwd)"; cd "$R"
T=$(mktemp -d)
if [ ! -f .claude/skills/blocky-3d-story-video/SKILL.md ]; then
  curl -sSfL -o "$T/s.zip" "https://drive.usercontent.google.com/download?id=1Hnexx2YOUvfl31eVEoFf67l9apgZz04P&export=download&confirm=t"
  (cd "$T" && unzip -oq s.zip && unzip -oq blocky-3d-story-video/blocky-3d-story-video.skill -d sk)
  mkdir -p .claude/skills
  cp -r "$T/sk/blocky-3d-story-video" .claude/skills/
  cp -r "$T/blocky-3d-story-video/extra-sounds" "$T/blocky-3d-story-video/README.txt" .claude/skills/blocky-3d-story-video/
fi
if [ ! -d blocky-studio ]; then
  cp -r .claude/skills/blocky-3d-story-video/template blocky-studio
  cp .claude/skills/blocky-3d-story-video/extra-sounds/*.wav blocky-studio/sfx/
fi
python3 tools/blocky_persian.py blocky-studio
cd blocky-studio
[ -d node_modules ] || npm install --no-audit --no-fund
[ -d .venv ] || { python3 -m venv .venv && .venv/bin/python -m pip install -q -r requirements.txt; }
echo "blocky studio ready: $R/blocky-studio"
