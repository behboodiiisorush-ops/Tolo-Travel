# Tolo Travel — notes for Claude

## Films (Blender, Python `bpy`)
- **Realistic films use the permanent cast in `blender/cast/`** — read `blender/cast/CAST.md` first.
  Reuse those characters (من، آرین، مهسا، کیان، مامان، آقای کاظمی، آقای رضایی، گوینده اخبار، سرباز) for every
  new film idea instead of designing new faces. New recurring people get added to `cast.py` + a sheet.
- Setup on a fresh machine: `blender/cast/setup.sh`, then run scripts with `blender/cast/bpy.sh script.py`.
- Example of a full film built on the cast: `blender/last_bell_real/` (render in parts, `run_all.sh`).
- The whole workflow is the project skill `/film-3d` (`.claude/skills/film-3d/SKILL.md`).
- **Comic look + Mixamo motion (newest style, the user's favourite):** `blender/wall/` («دیوار») is the full example.
  Cast with `cast.STYLE = cast.CARTOON`, cel shading + ink outlines from `blender/studio/toon_look.py`,
  body motion from the Mixamo FBX clips in `blender/mocap/` via `blender/cast/mocap.py`
  (read `blender/mocap/CLIPS.md` — clips are described by what they really show, not their file names).
  EEVEE render with auto-restart (`chain.sh` + `render.py`), then `sound.py` and `post.py`.
  Use this style for new episodes and series (e.g. «زنگ آخر») unless the user asks otherwise.
- **The user himself as a 3D character: «سروش»** — `blender/capture/me3d.py` (look-alike from his video), his saved
  moves in `blender/capture/moves.py` / `moves.blend`, phone-video motion capture in `blender/capture/` (README).
- **Blocky story shorts (Persian channel, user 13 Dec 2026):** the third-party skill `/blocky-3d-story-video`
  (narrated "world with one strange rule" shorts, blocky avatars, Three.js + Remotion). Not stored in git:
  `bash tools/install_blocky_skill.sh` installs it into `.claude/skills/` and sets up `blocky-studio/` with the Persian
  patch (`tools/blocky_persian.py`: Vazirmatn RTL captions, Persian alignment). Read `blocky-studio/lab/lessons.md`.
  Our own stories live in `blocky_stories/<name>/` (script, voice, final video) — commit those.
- Older cartoon (toon) films: `blender/school_pov/`, `blender/train_pov/` — workflow skill `/film-toon`.

## Rules the user set
- **Blender is always installed (the user, 2026-12-04: a standing order).** The environment's setup script
  installs the full Blender 5.3 program (`blender` → `/opt/blender/blender-5.3.0-linux-x64/blender`) and the bpy
  module + MPFB + assets (`blender/cast/setup.sh`) in every new chat. If `blender` is missing in a session, run the
  install lines from the setup script (download.blender.org is allowed) before anything else — never work without it.
- **Every character ever made is saved and reusable (same order).** The library is `blender/library/`
  (read `blender/library/INDEX.md`): one self-contained .blend per character in `characters/<system>/<key>.blend`
  with a preview .png, loaded with `blender/library/load.py` (`load("sheet/hero")`). When a new character is made or
  an existing one changes, rebuild/save it there in the same chat (`build_one.py <system> <key>`) and add it to
  `INDEX.md` + `build_all.sh`. The ready-made rigs of `blender/ANIMATION_STUDIO/01_CHARACTER_LIBRARY/` and
  `blender/BLENDER_ANIMATION/CHARACTERS/` are part of the library too.
- **Every film is first-person POV of «من»** (the camera is my eyes, my own hands/phone in frame) — no
  outside "third-person" camera. The look must be cinematic or a deliberate style the user picked
  (offer a few styles as sample stills when starting something new).
- No hijab on anyone. No flags, emblems, logos or anything that ties a shot to a real place.
- The story never depends on the audience; a film may end with one question to the viewer.
- **Voices and sound effects always come from ElevenLabs** (the connected ElevenLabs MCP tools, `mcp__ElevenLabs__*`):
  Claude generates every spoken line **ONLY with the 27 voices in `blender/voice_previews/VOICES.md`** (user, 7 Dec 2026 —
  the final, permanent list for every chat and every film): young men Arash, Amin.GS, Aramofen, Danesh, Farshad, Irani,
  Meisam, amir, Aiden Azad; women Sara, Rashnow, Amitis, Aylin, Bellina, Aida, Hengameh, Leili, NadiaFarsi; older men Mard,
  Javid, Kasra, MohammadHossein, Peyman, mohsen, Aidin Podcast, Omid, Amir Kiani. **No other voice and no other accent** —
  not Wagon - Mom/Rahim, Hamid, Behdad, Sorena, Najib, Aran, Pahlevan…, «خشن», «معلم», Mitra, no designed/saved voice.
  Take each voice_id from VOICES.md. The user picks the voice per character from the free previews there.
  When redoing voices, only replace the audio on the existing film (fit each line to the old line's length). Films voiced otherwise get their lines regenerated with these voices (one fixed voice per
  character, never a voice_id from memory) and every sound effect
  (no synthesised numpy effects any more). Keep `talking=True` lip movement on the lines in `captions.py` and fit
  captions + lips to the generated lengths. Also keep a version without sound. If the ElevenLabs tools are not
  available in a chat, say so to the user instead of falling back silently.
- **Save the user's ElevenLabs credits (user, 7 Dec):** never generate test/sample lines to audition voices. To let the user
  choose a voice, send the free ElevenLabs preview clips (`preview_url` from `creative_list_voices`, kept in
  `blender/voice_previews/`) or lines already generated for earlier films. Generate speech only for the final lines, once,
  with the voice the user picked from the Persian voices in their account.
- The user records the voices (ElevenLabs); deliver a version without sound, and keep `talking=True`
  lip movement on the lines in `captions.py` so their voices fit.
- **Never make people's voices on your own** (no ElevenLabs / TTS generation of character voices unasked).
  Only exception: if earlier episodes of the same film/series already have the user's recorded voices
  (e.g. `blender/<film>/voices/`, `out/*voice*.wav`), reuse those recordings for the same characters.
  Otherwise deliver without voices and give the voice script.
- Voice scripts: give each line in its own copyable block, per speaker. Put the delivery (how to say it)
  inside the line as ElevenLabs v3 audio tags in square brackets, in English, e.g. `[whispers]`, `[shouting]`,
  `[scared]`, `[sighs]` — ElevenLabs performs these and does not read them aloud. Never write the delivery
  as plain text, and never put Persian words in brackets.
- Persian captions: Vazirmatn font in `blender/fonts/`, Pillow with raqm.

## Channel: human history (Persian, one narrator) — `blender/history/`
- 3D animated episodes about the history of humankind, **one narrator only** (no character dialogue).
  **All text is Persian** (narration, subtitles, title, question card — the user changed this from English);
  Vazirmatn + raqm, RTL.
- Exceptions the user approved for this channel only: **documentary camera** (free cinematic camera, not «من» POV),
  and **ancient real places may be shown** (pyramids, ancient cities, maps of that time). Still no modern flags,
  emblems or logos, no hijab.
- The user records the narrator (ElevenLabs). Deliver silent + the Persian script, one copyable block per line with
  English v3 tags in [ ]. Keep facts careful ("about a million years ago", "many scientists think").
- Episode 1: `ep01_fire` («آتش: اولین جرقه»).
