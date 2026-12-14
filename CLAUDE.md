# Tolo Travel — notes for Claude

## Films (Blender, Python `bpy`)
- **Realistic films use the permanent cast in `blender/cast/`** — read `blender/cast/CAST.md` first.
  Reuse those characters (من، آرین، مهسا، کیان، مامان، آقای کاظمی، آقای رضایی، گوینده اخبار، سرباز) for every
  new film idea instead of designing new faces. New recurring people get added to `cast.py` + a sheet.
- Setup on a fresh machine: `blender/cast/setup.sh`, then run scripts with `blender/cast/bpy.sh script.py`.
- Example of a full film built on the cast: `blender/last_bell_real/` (render in parts, `run_all.sh`).
- The whole workflow is the project skill `/film-3d` (`.claude/skills/film-3d/SKILL.md`).
- **BANNED (the user, 8 Dec — «این سبک ساختن رو حذف کنند»): no new video in the comic look** (`cast.STYLE = cast.CARTOON`
  + cel shading / ink outlines from `studio/toon_look.py`, as in «دیوار» and «پشت بام»). If a film would use it, ask the
  user which style to use instead. Old notes, kept only for reference:
  ~~Comic look + Mixamo motion:~~ `blender/wall/` («دیوار») was the full example.
  Cast with `cast.STYLE = cast.CARTOON`, cel shading + ink outlines from `blender/studio/toon_look.py`,
  body motion from the Mixamo FBX clips in `blender/mocap/` via `blender/cast/mocap.py`
  (read `blender/mocap/CLIPS.md` — clips are described by what they really show, not their file names).
  EEVEE render with auto-restart (`chain.sh` + `render.py`), then `sound.py` and `post.py`.
  (No longer used for new episodes — see the ban above.)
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
- **ALWAYS REPLY IN PERSIAN (the user, 14 Dec 2026 — «فارسی بده همش همش یادت میره»):** every message to the user, every
  summary, every idea list, every status line is written in Persian. Never answer him in English.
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
- **VOICES = THE USER RECORDS THEM (the user, 9 Dec 2026, permanent, every chat, every film — «صداها رو بده خودم با احساس و
  بهتر ظبط کنم هر نفر یک سطر هیچ وقت یادت نره به همه بگو»).** Claude does NOT generate character speech with ElevenLabs
  any more (this overrides the 27-voice / PERSIAN LOCK / «بدل» generated-voice rules below, which now apply only if the user
  explicitly asks for a generated voice again). For every film give the user the dialogue: **one copyable block per
  speaker, all of that speaker's lines on ONE line, in story order**, each line with English delivery tags in brackets
  (e.g. `[whispers] [scared]`) and separated by ` | `. Build the film without voices (or with placeholder timings) and
  use his recordings as they are when they arrive (cut, loudnorm, fit captions + lips). Sound effects still come from ElevenLabs.
- **AGETOBUDI STUDIO standard (the user, 14 Dec 2026 — permanent, every chat, every new video):**
  1. Every new video's final output carries the fixed signature `AN ORIGINAL PRODUCTION BY AGETOBUDI STUDIO`:
     small and subtle in a corner, colour/opacity matched to the scene, identical in every episode, never covering
     faces, captions or the story.
  2. When a video is finished, write its dossier (e.g. `blender/<film>/DOSSIER.md`): title, date and episode, series,
     story, script and dialogue, characters, reference images, settings/locations, software, important prompts,
     camera/light/animation, voices/sound/music, editing and versions, project files and final outputs, completion and
     publishing status. Anything missing is written as «نامشخص/ناقص» — never guessed or invented.
  3. Every character, house, prop, setting and animation has one file and a unique ID; reusing it means referencing
     that same asset (and logging what changed), not rebuilding a copy.
  4. Every video has its own independent story, and its sources and outputs are archived. This is a record of the
     creative process, not a guarantee of monetization.
- **NO REPEATED TEMPLATE — EVER (the user, 14 Dec 2026, permanent, every chat, every film and every idea list —
  «دیگه پیشنهاد قالب تکراری نده اصلا ... قالب تکراری ممنوع باشه برای هر ویدیو مکان جدید»).** YouTube refuses to
  monetize channels whose videos look mass-produced from one template ("inauthentic / repetitious content").
  So every new film and every idea Claude suggests must have: a **new location** never used before in the channel
  (check `blender/*/` and the films list first; not again «the family around the dinner table in a flat»), a new
  story structure, new shots/camera plan, new lighting/weather/time of day and a new kind of sound design.
  Never propose «like the previous one but with X instead of Y» (e.g. necklace → money). The permanent cast may
  recur (that is a series, not a template), but never in the same set doing the same beats. Also vary the voices:
  not the same voice-template (intro line, tags, pacing) in every video; prefer the user's own recordings.
- **Mystery films («معما» / whodunit) — the answer is never told (the user, 14 Dec 2026):** the culprit is shown only
  by a hidden clue inside the film (e.g. 2 frames of light in the dark), with red herrings on the other suspects. The end
  card shows the suspects + «جوابت رو کامنت کن» and always says the answer is in the film:
  «جوابش توی فیلمه! با دقت نگاه کن». Example: `blender/necklace/` («کی گردنبند رو برداشت؟»).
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
- **Save the user's ElevenLabs credits (user, 7 Dec):** never generate test/sample lines to audition voices. To let the user
  choose a voice, send the free ElevenLabs preview clips (`preview_url` from `creative_list_voices`, kept in
  `blender/voice_previews/`) or lines already generated for earlier films. Generate speech only for the final lines, once,
  with the voice the user picked from the Persian voices in their account.
- **Voices must be clear and easy to understand** (the user rejected «واگن آخر ۶» v1): for Persian use
  `eleven_v3` with `language_code: "fa"` (see PERSIAN LOCK; emotion via punctuation/wording and v3 [tags]),
  trim v3's trailing silence/clicks,
  loudness-match every line (`loudnorm=I=-16`), pitch child voices gently with `formant=preserved` (≤ +3 st),
  duck music/effects to about −13 dB under every line, keep radio/phone colour light. Before delivery transcribe the
  final mix with faster-whisper (`HF_HUB_DISABLE_XET=1`, model small, language fa) and regenerate any line that
  comes out garbled; speech should sit ≥ 10 dB above the effects.
- **Every sound is a real ElevenLabs sound effect — never a fake/synthesised one** (the user: door sounds so far were
  bad). Make one effect per action with a precise prompt: what it is made of, size, distance, how it moves, e.g.
  "heavy steel bunker door, latch clicks, slow creaking open, metal echo in a concrete room, close" or
  "old wooden apartment door handle turns, door creaks open slowly, quiet hallway". Separate clips for unlock, open,
  creak, slam, knock, footsteps, breathing etc.; place each exactly on the frame it happens; listen to the take
  and regenerate a bad one. Never reuse a generic "door" sound for every door.
- **Branding on every video** (all versions, every frame): the film's name in the top-right corner and the channel
  logo (`blender/brand/agetobudi_logo_round.png`, the user's «داستان‌های POV — Agetobudi» logo) in the top-left.
  Use `overlay(img, title)` from `blender/brand/brand.py` in post (works for vertical and 16:9).
  **Never write «ساخته شده توسط بلندر» (or "Blender") on screen** — the user removed it from every film.
- **Hook cover at the start of every short (the user, 29 Nov — all chats, all films):** pick the film's hook frame
  (its most gripping/scary moment), write the film's name big on it (optionally one short teaser line) and put it
  as the first ~1 s of every delivered version, so it is the first frame / thumbnail. Use
  `hook_cover(img, title, sub)` + `prepend_cover(mp4_in, cover_png, mp4_out, 1.0, sfx=<real ElevenLabs hit/whoosh>)`
  from `blender/brand/brand.py` (no re-render needed). Keep the title clear of the face/subject. Example:
  `blender/ghost_house/post.py` (cover = the ghost's face, frame 1622).
- **4-second hook first (the user, 7 Dec — every video, all chats):** every delivered version starts with the film's
  most exciting ~4 s (picture AND its sound, e.g. the scream / the reveal), with the film's name written big on it,
  and only then the whole video from the beginning. This replaces the 1 s still cover (the hook clip's first frame is
  the thumbnail). Use `prepend_hook(mp4_in, t0, mp4_out, title, sub, secs=4.0)` from `blender/brand/brand.py`
  (cut from the finished, branded video; no re-render). Example: `blender/kian_msg/` (hook = Kian begging + «باز نکن»).
- Voice scripts (the user, 30 Nov — always): give ALL of one speaker's lines together in ONE copyable block, on a single
  line, in story order (one block per speaker, e.g. Arin / Nika / Mark); list the timings separately if needed. Put the delivery (how to say it)
  inside the line as ElevenLabs v3 audio tags in square brackets, in English, e.g. `[whispers]`, `[shouting]`,
  `[scared]`, `[sighs]` — ElevenLabs performs these and does not read them aloud. Never write the delivery
  as plain text, and never put Persian words in brackets.
- **Every line is written and performed with excitement** (the user, 8 Dec — all films): strong v3 tags
  ([panicked], [terrified], [crying], [shouting], [gasps], [breathless], [desperate]…), exclamations and broken
  phrasing; where a scene must stay quiet, still keep the fear in it ([whispers] + an emotion tag) and say so.
- **POV without fisheye (the user, 2026-12-09 — every chat, every film):** «وقتی از چشم pov نشون میدی لازم نیست به صورت
  فیش نشون بدی ... تصویر رو مثه یک دوربین نشون بده فقط اینکه از چشم من باشه». The POV camera sits at my eyes but looks
  like a normal camera: no fisheye / barrel distortion in post (no `fisheye()` in post scripts) and no very wide lens that
  makes near things huge and far things tiny — use a natural lens (about 24–35 mm on a 36 mm sensor), never 14–18 mm.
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
- Persian captions: Vazirmatn font in `blender/fonts/`, Pillow with raqm.
- Always give times to the user in Berlin time (Europe/Berlin), not UTC.
- When a film is finished (final mp4s made), tell the user with a push notification (PushNotification tool,
  status "proactive", one short Persian line with the film's name) and send the videos with SendUserFile
  (status "proactive") so they reach the phone with a sound.

## THE ZOMBIE CENTER (series, `blender/zombie_center/`)
- **Read `blender/zombie_center/PROJECT_STATE.md` first** in every new conversation; never continue from guesswork.
- Its §0 is a permanent law from the user: quality and natural, realistic motion before speed. Every episode ships
  with a QC report; any important problem is fixed before delivery, even if the episode is late.
- **Style law (the user, 30 Nov): POV only — the camera is always Arin's eyes.** The user records all the voices
  himself: put only ambience and real ElevenLabs effects, no character voices, and give him a line sheet with exact
  timings. EP01 is remade this way; fix every unnatural motion.
- 12 episodes × ~5 min, 16:9 720p, every 2 days, the user publishes at 19:00 Berlin. For this series the user
  connected ElevenLabs and asked Claude to generate the voices (one fixed designed voice per character) — now the rule for every film.
- Long renders are always split across several chats (the user's wish): render one frame range here and start
  ~6 worker chats with create_session, each rendering its range (`chain.sh A B`, see `blender/bird/chain.sh`)
  with a keep-alive waiter and pushing only its frames to its own branch `claude/<film>-frames-a…f`;
  collect the branches, post, deliver, archive the workers.
