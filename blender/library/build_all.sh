#!/bin/bash
# Rebuild the whole character library (characters/<system>/<key>.blend + .png), 3 at a time.
#   blender/library/build_all.sh            # everything on this branch
#   GN=<worktree of claude/great-newton-w2xf6z> blender/library/build_all.sh   # + ZOMBIE CENTER and puppets
H="$(cd "$(dirname "$0")" && pwd)"
L="$H/build_list.txt"
: > "$L"
for k in me arian mahsa kian mom anchor kazemi rezaei soldier nina masked me_bus arian_bus nina_bus teacher driver cop firekeeper hunter elder child; do echo "realistic $k" >> "$L"; done
echo "realistic rezaei 1" >> "$L"
for k in me arian mahsa kian mom anchor kazemi rezaei soldier; do echo "cartoon $k" >> "$L"; done
for k in nina arian mom kian kazemi; do echo "studio $k" >> "$L"; done
for k in hero glasses red teacher mahsa driver officer; do echo "sheet $k" >> "$L"; done
echo "sheet hero 1" >> "$L"
for k in me arian mahsa kian mom kazemi rezaei soldier; do echo "toon $k" >> "$L"; done
echo "charsys hero" >> "$L"
echo "soroush soroush" >> "$L"
for k in hero; do echo "blocky $k" >> "$L"; done
for k in me mom hz; do echo "hamzad $k" >> "$L"; done
if [ -n "$GN" ]; then
  for k in zc_arin zc_nika zc_elena zc_sara zc_mark zc_sam; do echo "zombie_center $k" >> "$L"; done
  for k in me mom kazemi arian mahsa kian rezaei anchor; do echo "puppets $k" >> "$L"; done
fi
mkdir -p "$H/logs"
cat "$L" | xargs -P "${JOBS:-2}" -L 1 sh -c '
  case "$0" in zombie_center|puppets) R="$GN"; BP="$GN/blender/cast/bpy.sh";; *) R=""; BP="'"$H"'/../cast/bpy.sh";; esac
  log="'"$H"'/logs/$0_$1${2:+_z}.log"
  f="'"$H"'/characters/$0/$1${2:+_zombie}.blend"
  [ -z "$FORCE" ] && [ -s "$f" ] && { echo "have $0 $1 $2"; exit 0; }
  CODE_ROOT="$R" "$BP" "'"$H"'/build_one.py" "$0" "$1" ${2:-} > "$log" 2>&1
  grep -q "^SAVED" "$log" && echo "ok   $0 $1 $2" || echo "FAIL $0 $1 $2"'
