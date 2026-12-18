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
- **Project folder layout `blender/BLENDER_ANIMATION/`** (CHARACTERS, ENVIRONMENTS, ASSETS/Props|Materials|Effects,
  ANIMATIONS, SHORTS/Renders): every .blend there is rebuilt by `_build/build_all.sh` from `_build/lib.py`
  (props, sets, palette, puppets). New shorts: copy `_build/build_shorts.py`; render with `_build/render_shorts.sh`.
- **Universal Human Animation System `blender/ANIMATION_STUDIO/`**: Rigify rig on the puppet body, Mixamo motion
  library with foot locking, FACE_CTRL face rig, NLA sequencer, numeric QC. Read its README (honest status table)
  first. One character end to end: `create_character.py ARIAN`; episodes in `12_EPISODES/` (`build_ep001.py`).
  Headless Workbench/EEVEE renders need `apt-get install -y libegl1 libgl1-mesa-dri`.
- **Mixamo library (the user keeps adding clips):** every new film uses the clips in `blender/mocap/` for body motion
  — read `CLIPS.md` first and pick the clip that really shows the action (sitting_talking, driving, pointing, crying,
  picking_up, falling_down, crawling, laying_idle, …). Pull the newest clips from `claude/great-newton-w2xf6z`
  (`git checkout FETCH_HEAD -- blender/mocap`). Mixamo has no hug: make hugs by hand (two characters close, arms
  posed with IK around the other's back, blended in from `breathing_idle`).
- **Faces:** blinks are automatic (`anim.blink`); lips follow the real ElevenLabs voices with
  `blender/cast/lipsync.py` (`talking=LS.level(who, t)` instead of `True`). No paid face add-ons (Faceit, Super Easy).
  Extra motion from **Rokoko Motion Library** (head nods, listening, hand gestures, sit-and-talk transitions) is welcome
  when the user downloads it as FBX — add it to `blender/mocap/` like the Mixamo clips and describe it in `CLIPS.md`.
- Older cartoon (toon) films: `blender/school_pov/`, `blender/train_pov/` — workflow skill `/film-toon`.

## Rules the user set
- **FILM CHATS NEVER STOP (the user, 2026-12-18, permanent, every chat):** «وقتی من به چتی میگم یه فیلم رو بساز، اون چت
  اصلا حق ایستادن نداره. حق داره خطا بکنه ولی خطاش رو باید دوباره اصلاح کنه. همه چیز رو صاف و خوشگل و بی آلایش تحویل من میده».
  Once a film is asked for, work until the final versions are delivered: never end a turn mid-work or ask "shall I
  continue?". When something fails, find the cause, fix it and redo the step; check your own result (frames, QC, Whisper)
  before delivery. Stop only for a decision that truly needs the user, and then ask one short question with clear choices.
  The supervisor chat «🛡️ ناظر» (skill `/nazer`, `.claude/skills/nazer/SKILL.md`) checks every film chat on a schedule,
  wakes any chat that stopped early and reports to the user. A message from «ناظر» telling you to continue your film
  follows this rule: continue. Answers it passes on are the user's own words, quoted.
- No hijab on anyone. No flags, emblems, logos or anything that ties a shot to a real place.
- The story never depends on the audience; a film may end with one question to the viewer.
- **Voices and sound effects always come from ElevenLabs** (the connected ElevenLabs MCP tools, `mcp__ElevenLabs__*`):
  Claude generates every spoken line (one fixed voice per character — designed once with `creative_design_voice` +
  `creative_save_designed_voice` and reused across films, never a voice_id from memory) and every sound effect
  (no synthesised numpy effects any more). Keep `talking=True` lip movement on the lines in `captions.py` and fit
  captions + lips to the generated lengths. Also keep a version without sound. If the ElevenLabs tools are not
  available in a chat, say so to the user instead of falling back silently.
- **Voices must be clear and easy to understand** (the user rejected «واگن آخر ۶» v1): for Persian use
  `eleven_multilingual_v2` (much clearer than v3; put emotion in punctuation/wording since v2 ignores [tags]),
  loudness-match every line (`loudnorm=I=-16`), pitch child voices gently with `formant=preserved` (≤ +3 st),
  duck music/effects to about −13 dB under every line, keep radio/phone colour light. Before delivery transcribe the
  final mix with faster-whisper (`HF_HUB_DISABLE_XET=1`, model small, language fa) and regenerate any line that
  comes out garbled; speech should sit ≥ 10 dB above the effects.
- **Use the voices exactly as ElevenLabs makes them** (the user, 2026-11-27: «از صداهای ساخته شده در elevenlabs استفاده کن،
  هیچ وقت از خودت نساز»): never make or change a voice yourself — no pitch-shifting, no phone/door/radio filters on
  voices; only loudness matching. Pick the character's fixed ElevenLabs voice from `blender/voices/VOICES.md`.
- **Every sound is a real ElevenLabs sound effect — never a fake/synthesised one** (the user: door sounds so far were
  bad). Make one effect per action with a precise prompt: what it is made of, size, distance, how it moves, e.g.
  "heavy steel bunker door, latch clicks, slow creaking open, metal echo in a concrete room, close" or
  "old wooden apartment door handle turns, door creaks open slowly, quiet hallway". Separate clips for unlock, open,
  creak, slam, knock, footsteps, breathing etc.; place each exactly on the frame it happens; listen to the take
  and regenerate a bad one. Never reuse a generic "door" sound for every door.
- **Branding on every video** (all versions, every frame): the film's name in the top-right corner and the channel
  logo (`blender/brand/agetobudi_logo_round.png`, the user's «داستان‌های POV — Agetobudi» logo) in the top-left.
  Use `overlay(img, title)` from `blender/brand/brand.py` in post (works for vertical and 16:9).
  **New films (the user, 2026-11-29): call `overlay(img, title, t)` with the film time** — the logo is then faint
  (~35 % opacity) and moves: it bobs up and down along the left edge, sways and rocks a little; «Agetobudi» is written
  fixed and small in the bottom-right corner of every frame. Never the fixed logo again.
  Never show «ساخته شده توسط بلندر» or "Blender" on screen (the user removed it), closing cards included.
- Voice scripts: give each line in its own copyable block, per speaker. Put the delivery (how to say it)
  inside the line as ElevenLabs v3 audio tags in square brackets, in English, e.g. `[whispers]`, `[shouting]`,
  `[scared]`, `[sighs]` — ElevenLabs performs these and does not read them aloud. Never write the delivery
  as plain text, and never put Persian words in brackets.
- Persian captions: Vazirmatn font in `blender/fonts/`, Pillow with raqm.
- Always give times to the user in Berlin time (Europe/Berlin), not UTC.
- **Always a vertical Short too** (the user, 2026-12-02: «همیشه وقتی حتی تا دو دقیقه هم هست شرت بساز»): every film up to
  2 min also gets a 1080x1920 Short without being asked (see `blender/hostage_school/ep2/post_short2.py`:
  centred crop, blurred background, heading above, captions below, branding), delivered with the other versions.
- **Pencil intro for long films only** (the user, 2026-12-18: «این رو فقط برای فیلم های بلند استفاده میکنیم. اینکه اول
  جای جذاب فیلم بلند رو نشون میدیم … و بعد لوگو میاد، همین 12 ثانیه میاد که یعنی داره فیلم ما شروع میشه»): every long film
  (series episodes, «فیلم بلند», anything longer than a Short) opens like this: (1) a few seconds of the most exciting
  moment of that film as a hook, (2) the 12-second channel intro `blender/intro_pencil/intro_169.mp4` (a pencil sketches
  the logo, colour bleeds in, the red ring ignites, «AN ORIGINAL BY AGETOBUDI» under the logo; `intro_916.mp4` for vertical,
  `silent_*.mp4` for the silent versions), (3) the film. Use the file as it is: no corner logo or title over the intro.
  Never on Shorts or films up to 2 minutes. Made in the «🛡️ ناظر» chat (`render.py`, ElevenLabs effects in `sfx/`).
- When a film is finished (final mp4s made), tell the user with a push notification (PushNotification tool,
  status "proactive", one short Persian line with the film's name) and send the videos with SendUserFile
  (status "proactive") so they reach the phone with a sound.

## THE ZOMBIE CENTER (series, `blender/zombie_center/`)
- **Read `blender/zombie_center/PROJECT_STATE.md` first** in every new conversation; never continue from guesswork.
- Its §0 is a permanent law from the user: quality and natural, realistic motion before speed. Every episode ships
  with a QC report; any important problem is fixed before delivery, even if the episode is late.
- 12 episodes × ~5 min, 16:9 720p, every 2 days, the user publishes at 19:00 Berlin. For this series the user
  connected ElevenLabs and asked Claude to generate the voices (one fixed designed voice per character) — now the rule for every film.
- Long renders are always split across several chats (the user's wish): render one frame range here and start
  ~6 worker chats with create_session, each rendering its range (`chain.sh A B`, see `blender/bird/chain.sh`)
  with a keep-alive waiter and pushing only its frames to its own branch `claude/<film>-frames-a…f`;
  collect the branches, post, deliver, archive the workers.
