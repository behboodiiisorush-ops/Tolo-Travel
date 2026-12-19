# Tolo Travel — notes for Claude

## Films (Blender, Python `bpy`)
- **Realistic films use the permanent cast in `blender/cast/`** — read `blender/cast/CAST.md` first.
  Reuse those characters (من، آرین، مهسا، کیان، مامان، آقای کاظمی، آقای رضایی، گوینده اخبار، سرباز) for every
  new film idea instead of designing new faces. New recurring people get added to `cast.py` + a sheet.
- Setup on a fresh machine: `blender/cast/setup.sh`, then run scripts with `blender/cast/bpy.sh script.py`.
- Example of a full film built on the cast: `blender/last_bell_real/` (render in parts, `run_all.sh`).
- The whole workflow is the project skill `/film-3d` (`.claude/skills/film-3d/SKILL.md`).
- **BANNED (the user, 8 Dec 2026: «به این سبک ... دیگه ویدیو نسازن، این سبک ساختن رو حذف کنند»): the comic look**
  (`cast.STYLE = cast.CARTOON`, cel shading + ink outlines from `blender/studio/toon_look.py`, as in `blender/wall` «دیوار»
  and `blender/rooftop` «پشت بام»). Make no new video in that style; if a film was in it, ask the user which style to use.
  Mixamo motion itself is still fine in the other styles (e.g. the «اتوبوس شب» style: `blender/night_bus`, `blender/twelve`).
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
- No hijab on anyone. No flags, emblems, logos or anything that ties a shot to a real place.
- The story never depends on the audience; a film may end with one question to the viewer.
- **ASK THE COUNTRY FIRST + REAL-WORLD DETAIL (the user, 9 Dec 2026 — permanent, every chat, every film made from now on,
  including films still rendering; not the finished old ones).** When the user asks for a film, first ask him which
  country it takes place in, then build everything the way that country really looks:
  - **Writing and streets:** signs, shop names and street text in that country's language and script (Iran → Persian,
    Iranian alleys and houses; Afghanistan → Dari/Pashto, Afghan streets; China → Chinese; Germany → German, German
    streets and houses; USA → English, American houses and skyscrapers; and so on for any country). No flags, emblems
    or anything that ties the film to a political or religious group. The no-hijab rule still applies.
  - **No placeholder shapes:** never plain boxes or triangles for anything. Buildings need real facades, windows,
    doors, balconies and street clutter; sky and weather are believable.
  - **Cars:** real car shapes (bodies, wheels, lights, mirrors) like the cars of that country, but with made-up names
    and badges (no real brand logos).
  - **People:** different faces, bodies, hair and clothes that fit the place. No two people look the same.
  - **POV («از چشم من»):** everything in order and natural. Hands hold the phone correctly and objects are
    held, opened and used the right way.
  - **"3D" film («سه‌بعدی بساز»):** the camera moves freely. It orbits, looks from above and below, flies over and
    zooms into the important places of the city, and cuts to the face of whoever is speaking. Use many varied shots,
    not one static view.
- **THE USER RECORDS EVERY VOICE HIMSELF (the user, 9 Dec 2026 — all chats, all films; overrides the generated-voice,
  27-voice and PERSIAN LOCK rules below):** «صداها رو بده خودم با احساس و بهتر ظبط کنم هر نفر یک سطر هیچ وقت یادت نره به همه بگو».
  Never generate character voices with ElevenLabs. Give him the dialogue: one copyable block per speaker, all of that
  speaker's lines on ONE line in story order, English delivery tags in [ ] (e.g. [whispers] [scared]), lines separated
  by " | ". Build the film without voices until his recording arrives, then cut it (Whisper word times) and use it as it
  is (loudness matching only), e.g. `blender/twelve/ep1/fit_user.py`. Sound effects still come from ElevenLabs.
- **Voices always come from ElevenLabs** (the connected ElevenLabs MCP tools, `mcp__ElevenLabs__*`; effects: Soundsnap, see below):
  Claude generates every spoken line (one fixed voice per character — designed once with `creative_design_voice` +
  `creative_save_designed_voice` and reused across films, never a voice_id from memory) (no synthesised numpy effects). Keep `talking=True` lip movement on the lines in `captions.py` and fit
  captions + lips to the generated lengths. Also keep a version without sound. If the ElevenLabs tools are not
  available in a chat, say so to the user instead of falling back silently.
- **Voices must be clear and easy to understand** (the user rejected «واگن آخر ۶» v1): for Persian use
  `eleven_v3` with `language_code: "fa"` (see PERSIAN LOCK; emotion via punctuation/wording and v3 [tags]),
  trim v3's trailing silence/clicks,
  loudness-match every line (`loudnorm=I=-16`), pitch child voices gently with `formant=preserved` (≤ +3 st),
  duck music/effects to about −13 dB under every line, keep radio/phone colour light. Before delivery transcribe the
  final mix with faster-whisper (`HF_HUB_DISABLE_XET=1`, model small, language fa) and regenerate any line that
  comes out garbled; speech should sit ≥ 10 dB above the effects.
- **PERSIAN LOCK (the user, 7 Dec 2026 — every chat, every film, every spoken line):** every ElevenLabs speech line is
  generated with **`model_id="eleven_v3"` + `language_code: "fa"`**. eleven_multilingual_v2 does NOT support Persian
  (its language_code list has no `fa`, the call fails) and read our lines with a Hindi / Spanish / Pashto / Arabic
  accent even with the allowed Persian voices («پیامِ کیان ۲», Whisper detected hi/es/ps/ar); the user rejected it.
  Never use eleven_multilingual_v2 for Persian lines. `creative_generate_speech` has no language field, so never use it for lines. Do this instead:
  `creative_update_node(flow_id, node_id=<a tts node>, prompt=<line>, voice_id=<from VOICES.md>,
  model_id="eleven_v3", model_parameters={"voice_id": <id>, "language_code": "fa"})`, then
  `creative_run_flow_nodes(flow_id, [node_id], generations_count=1)` (create the tts node once with
  `creative_add_flow_node`, or reuse an existing tts node of the film's flow). No pitch shift on these voices
  (it also bends the accent). Before delivery run faster-whisper language detection on every speaker's lines joined
  together: each must come out `fa` (≥ 0.9; a speaker whose only line is a name can't be judged — check its fa transcript); any line that is not Persian is regenerated (with `fa`) before the user hears it.
- **Only these 27 ElevenLabs voices, ever (the user, 2026-12-07 — all chats, all films):** «همه از این به بعد باید از این
  صداها فقط استفاده کنند فقط از این ۲۷ صدا». No other voice, accent or designed/saved voice.
  Young men: Arash `Mn0jJ3FC9Ijz7lQe8ELI` · Amin.GS `fvCP6Z9Dzulf2E6NsM8a` · Aramofen `QMSZ0tTD0GwA4wrqCGak` ·
  Danesh `yPRQMUW8csecd8blHFfA` · Farshad `4Uw730VKF274NsJJmpdv` · Irani `zfBanOXcD2coG8ktbXsn` · Meisam `btWlswzMAoBbSI0PWhbz` ·
  amir `4COD2AbGomb4Znu8FPyr` · Aiden Azad `o6QzhlF9KpsEhddrGT5H`.
  Women: Sara `RBEKbcQ62sKk2tsmPsAU` · Rashnow `g36FEKq8A536osj4GuaD` · Amitis `C2wYIMnQQbFDm3qaosBN` · Aylin `zagI4JNTfBvHyoNxaZWj` ·
  Bellina `KPTDcBBdae2ZX9Geppxb` · Aida `qGncbnqZ2F51o1JHj2RD` · Hengameh `9HVxKdwDzPJv4huwQfAt` · Leili `erDXAXYfyESLe4hXMyU3` ·
  NadiaFarsi `G4jzGw3aUhKlAVnnIP7J`.
  Older men: Mard `vJZ82xJdoy9JqX5RmoBD` · Javid `TXoBVQ9S1J8PyUCOfL3s` · Kasra `A61IUh0giTaWzZ84XQwV` · MohammadHossein
  `qIzr1Kq6CyeYNQkLnWy4` · Peyman `r1cYfgOxuf5xxbibU2hI` · mohsen `rexsZJO2OhnY5Ihuqj89` · Aidin Podcast `UTG6yGbLJfJMpcozj8a5` ·
  Omid `HNH5V0ZmA13Vh84banZM` · Amir Kiani `BvhgbL75FdSNK8c7UVcs`.
  Never spend credits on test lines to audition voices: send the free previews in `blender/voice_previews/{boy,girl,man}/`
  (list in `blender/voice_previews/VOICES.md`); generate each final line once, with the voice the user picked.
- **Use the voices exactly as ElevenLabs makes them** (the user, 2026-11-27: «از صداهای ساخته شده در elevenlabs استفاده کن،
  هیچ وقت از خودت نساز»): never make or change a voice yourself — no pitch-shifting, no phone/door/radio filters on
  voices; only loudness matching. Pick the character's fixed ElevenLabs voice from `blender/voices/VOICES.md`.
- **SOUND EFFECTS COME FROM SOUNDSNAP, VOICES FROM ELEVENLABS (the user, 2026-12-19, every chat, every film):**
  «وقتی من ساوند اسنپ رو خریداری کردم تمام صداها رو از اونجا داری ... نیازی نیست مثل 11 Labs جدا بخریم. فقط صدای بازیگرا
  رو از 11 Labs تهیه میکنیم». Every sound effect, ambience and music sting comes from the user's Soundsnap subscription
  (2M+ real recorded sounds); ElevenLabs is used ONLY for the actors' spoken lines (rules above). Do not generate effects
  with ElevenLabs any more. Download only the sounds a film needs, one by one (Soundsnap's licence forbids bulk/automated
  mass downloading — never try to download the whole catalogue). Pick one real sound per action, matching material, size,
  distance and movement (e.g. "heavy steel door slam, concrete room" — never one generic "door" for every door); place each
  exactly on its frame; listen and replace a bad one. If this chat cannot reach Soundsnap, tell the user and ask him to put
  the needed files in a shared Google Drive folder (drive.google.com is reachable) instead of falling back silently.
- **SOUND-EFFECT LIBRARY — save and reuse (the user, 2026-12-19, every chat, every film):** «این صدا رو که میسازی سیو بزن
  تا دفعه دیگه صدا نسازیم، همونا رو استفاده کنیم. صدای آژیر، آتش، سرفه و کوبیدن به در و اینجور چیزا».
  All effects live in `blender/sfx_library/` (`<category>/<film>__<name>.mp3`, list in `SFX.md`, data in `index.json`;
  the 215 older ElevenLabs effects are there too and may still be reused). Before getting a sound, look there and reuse one
  that really fits the action (length, distance, material). Fetch from Soundsnap only what is missing, then copy every new
  sound into the library and add it to `index.json` (with `source: "soundsnap"`, its Soundsnap title/ID) and `SFX.md`.
  Commit the library with the film, and also to the default branch `claude/stick-figure-jo3vsw` so every chat has it.
- **Branding on every video** (all versions, every frame): the film's name in the top-right corner and the channel
  logo (`blender/brand/agetobudi_logo_round.png`, the user's «داستان‌های POV — Agetobudi» logo) in the top-left.
  Use `overlay(img, title)` from `blender/brand/brand.py` in post (works for vertical and 16:9).
  **New films (the user, 2026-11-29): call `overlay(img, title, t)` with the film time** — the logo is then faint
  (~35 % opacity) and moves: it bobs up and down along the left edge, sways and rocks a little; «Agetobudi» is written
  fixed and small in the bottom-right corner of every frame. Never the fixed logo again.
  Never show «ساخته شده توسط بلندر» or "Blender" on screen (the user removed it), closing cards included.
- **4-second hook first (the user, 2026-12-07 — every video, all chats):** every delivered version starts with the film's
  most exciting ~4 s (picture + its own sound) with the film's name big on it, and only then the whole video from the
  beginning. Use `prepend_hook(mp4_in, t0, mp4_out, title, sub, secs=4.0)` from `blender/brand/brand.py` (cut from the
  finished, branded video; no re-render).
- **The video's name as the chat title (the user, 2026-12-07):** while making a video, set this chat's title to
  "🎬 <name of the video>" with `set_session_title`.
- Voice scripts: give each line in its own copyable block, per speaker. Put the delivery (how to say it)
  inside the line as ElevenLabs v3 audio tags in square brackets, in English, e.g. `[whispers]`, `[shouting]`,
  `[scared]`, `[sighs]` — ElevenLabs performs these and does not read them aloud. Never write the delivery
  as plain text, and never put Persian words in brackets.
- **POV without fisheye (the user, 2026-12-09 — every chat, every film):** «وقتی از چشم pov نشون میدی لازم نیست به صورت
  فیش نشون بدی ... تصویر رو مثه یک دوربین نشون بده فقط اینکه از چشم من باشه». The POV camera sits at my eyes but looks
  like a normal camera: no fisheye / barrel distortion in post (no `fisheye()` in post scripts) and no very wide lens that
  makes near things huge and far things tiny — use a natural lens (about 24–35 mm on a 36 mm sensor), never 14–18 mm.
- Persian captions: Vazirmatn font in `blender/fonts/`, Pillow with raqm.
- Always give times to the user in Berlin time (Europe/Berlin), not UTC.
- **Always a vertical Short too** (the user, 2026-12-02: «همیشه وقتی حتی تا دو دقیقه هم هست شرت بساز»): every film up to
  2 min also gets a 1080x1920 Short without being asked (see `blender/hostage_school/ep2/post_short2.py`:
  centred crop, blurred background, heading above, captions below, branding), delivered with the other versions.
- **Short + long version = the Short is the trailer (the user, 2026-12-09 — every chat, every film that gets both):**
  «توی هر ویدیو جای جذابش رو قطع کنی تا بیننده بره سراغ ویدیو لانگ و بگی که ادامش رو اینجا کلیک تا بتونی ببینی».
  Cut the Short right at its most exciting moment (the question stays open, the answer is only in the long video) and
  end it with `cliffhanger_end(short_mp4, t_cut, out_mp4)` from `blender/brand/brand.py`: the frame freezes ~3.5 s with
  «ادامه‌اش رو اینجا ببین» and a yellow arrow bobbing towards YouTube's related-video link bottom-left (under the channel
  name). Tell the user, with the delivery, to set that Short's «Related video» to the long video when uploading.
- **TRIAL (the user, 2026-12-09 — every chat, every new film, for a few test days): long film first, then 3 Shorts on
  3 days that lead to it.** «ویدیو ها رو به صورت لانگ میسازیم تا مخاطب شرت رو بگیریم ... چند روز امتحانی این کارو انجام میدیم».
  Make the film as the long 16:9 video (the main product). Then cut three vertical Shorts from it, each ending with
  `cliffhanger_end()` (rule above), published one per day:
  · **Day 1** — a mysterious scene from the start of the story; the viewer can't tell what has happened.
  · **Day 2** — an exciting scene from the middle; something happens that raises a new question.
  · **Day 3** — the scariest scene of the story, without giving away the ending.
  Each Short gets its own hook, thumbnail and branding; deliver all three with the long video, labelled «روز ۱/۲/۳», and
  remind the user to set each Short's «Related video» to the long one. It's a trial: the user will judge the results
  after a few days — don't drop the other rules.
  **Three different hooks (the user, 9 Dec — strategy):** «سه شورت را با سه قلاب متفاوت بساز؛ مثلاً یکی معمایی، یکی
  ترسناک و یکی احساسی». The three Shorts must not feel alike: one **mystery** hook (a riddle, something unexplained),
  one **scary** hook (the scream / the creature / the jump), one **emotional** hook (a sister crying, a goodbye, a
  sacrifice). Pick the scene, the hook sub-line and the thumbnail text of each Short to fit its kind, and name the kind
  when delivering (e.g. «روز ۱ — معمایی»).
- **Always a Short thumbnail too** (the user, 2026-12-05: «از این به بعد هر ویدیویی ساختی یک تامبنیل هم براش بساز برای شرت»):
  every film gets a 1080x1920 thumbnail made with `blender/brand/thumb.py` (a dramatic frame, series pill, red episode
  badge, big title, yellow hook line, logo), e.g. `blender/hostage_school/ep3/thumb3.py`; check it by eye, deliver it with the videos.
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
