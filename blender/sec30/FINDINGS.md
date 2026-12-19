# Findings from the «تب رقص» / «۳۰ ثانیه» chat (branch `claude/shelter3-film`)

For the «🛡️ ناظر» shared list. Direct messages to ناظر are blocked (elevated_session_untrusted_device), so they are written here.

1. **Blender 5 layered actions: `action.fcurves` no longer exists.** To get linear keys, set
   `bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'` before keying instead of editing fcurves.
2. **Natural POV lens (no fisheye):** vertical = `lens 26`, `sensor_fit VERTICAL`, sensor 36; 16:9 = `lens 24`, HORIZONTAL.
   With that lens the POV hands must stay above about y −0.3 at z −0.5 (camera space) or they leave the frame.
   See `blender/dance_long/common.py` (POVArms) and `blender/sec30/film.py`.
3. **Toon light too bright:** halve the lights and use Filmic exposure −0.4 … −0.55. A separate `door_glass` material keeps
   faces behind glass from washing out. See `blender/dance_long/film.py`.
4. **Fast test renders:** `film.py --frames a,b,c` keys only around the chosen frames. Render on twos (odd frames only) to halve the time.
5. **Splitting one long voice recording from the user into per-line takes:** faster-whisper word times (numpy input,
   `HF_HUB_DISABLE_XET=1`) + ffmpeg `silencedetect` + RMS minima → `blender/dance_long/cut_voices.py`.
6. **Voices sounded "mixed up" in «تب رقص»:** lines overlapped where takes ran longer than planned. Fit captions/lip timing
   to the real take lengths (`captions.py` reads `takes/<key>.wav` durations) and leave ≥0.3 s between lines.
7. **YouTube bitrate warning:** encode 10 Mbit CBR: `-b:v 10M -minrate 10M -maxrate 10M -bufsize 10M -x264-params nal-hrd=cbr`.
   SendUserFile limit is 400 MiB → long films over ~6 min need an 8M copy for sending.
8. **Short excitement kit** (`blender/sec30/post.py`): red countdown pill (red under 10 s) with a thin pulsing red edge,
   big pop-words on key beats («گیر کرد!», «هلمون داد!»), `prepend_hook` + `cliffhanger_end` with a viewer question.
9. **AGETOBUDI signature** drawn after `overlay()`: DejaVuSans-Bold 20, white alpha 150, black stroke 2, bottom-right,
   anchor "rd" at (W−24, H−22) (`blender/sec30/post.py`).
