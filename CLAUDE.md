# Tolo Travel — notes for Claude

## Films (Blender, Python `bpy`)
- **Realistic films use the permanent cast in `blender/cast/`** — read `blender/cast/CAST.md` first.
  Reuse those characters (من، آرین، مهسا، کیان، مامان، آقای کاظمی، آقای رضایی، گوینده اخبار، سرباز) for every
  new film idea instead of designing new faces. New recurring people get added to `cast.py` + a sheet.
- Setup on a fresh machine: `blender/cast/setup.sh`, then run scripts with `blender/cast/bpy.sh script.py`.
- Example of a full film built on the cast: `blender/last_bell_real/` (render in parts, `run_all.sh`).
- The whole workflow is the project skill `/film-3d` (`.claude/skills/film-3d/SKILL.md`).
- **BANNED (the user, 8 Dec 2026: «این سبک ساختن رو حذف کنند»): never make a new video in the comic look + Mixamo style below** (cast.CARTOON, cel shading + ink outlines from toon_look.py, as in «دیوار» / «پشت بام»). If a film would use it, ask the user which style to use instead. Kept only as history: ~~Comic look + Mixamo motion:~~ `blender/wall/` («دیوار») is the full example.
  Cast with `cast.STYLE = cast.CARTOON`, cel shading + ink outlines from `blender/studio/toon_look.py`,
  body motion from the Mixamo FBX clips in `blender/mocap/` via `blender/cast/mocap.py`
  (read `blender/mocap/CLIPS.md` — clips are described by what they really show, not their file names).
  EEVEE render with auto-restart (`chain.sh` + `render.py`), then `sound.py` and `post.py`.
  (Banned — do not use this style for new episodes or series.)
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

## Planned (the user said «بعداً انجام میدیم», 2026-12-06)
- **Roblox story shorts** ("In this town, ..."): the skill `/roblox-in-this-town` is installed in `.claude/skills/`.
  It needs Roblox Studio + its MCP server on the user's own Windows computer (not in a cloud container): either Claude Code
  on that computer, or the computer attached to the chat with Remote Control. Ask for his first story when he comes back to it.

## Rules the user set
- **TRIAL (the user, 2026-12-09 — every chat, every new film, for a few test days): long film first, then 3 Shorts on
  3 days that lead to it.** «ویدیو ها رو به صورت لانگ میسازیم تا مخاطب شرت رو بگیریم ... چند روز امتحانی این کارو انجام میدیم».
  Make the film as the long 16:9 video (the main product). Then cut three vertical Shorts from it, each ending with
  `cliffhanger_end()` (see the Short + long version rule), published one per day:
  · **Day 1** — a mysterious scene from the start of the story; the viewer can't tell what has happened.
  · **Day 2** — an exciting scene from the middle; something happens that raises a new question.
  · **Day 3** — the scariest scene of the story, without giving away the ending.
  Each Short gets its own hook, thumbnail and branding; deliver all three with the long video, labelled «روز ۱/۲/۳», and
  remind the user to set each Short's «Related video» to the long one. It's a trial: the user will judge the results
  after a few days — don't drop the other rules.
  **Three different hooks** (the user, 2026-12-09: «سه شورت را با سه قلاب متفاوت بساز؛ مثلاً یکی معمایی، یکی ترسناک و یکی احساسی»):
  one mystery (a riddle, something unexplained), one scary (scream / creature / jump), one emotional (crying, a goodbye,
  a sacrifice). Pick each Short's scene, hook sub-line and thumbnail text to fit its kind, and name the kind at delivery
  (e.g. «روز ۱ — معمایی»).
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
- No hijab on anyone. No flags, emblems, logos or anything that ties a shot to a real place.
- The story never depends on the audience; a film may end with one question to the viewer.
- **Human voices: the user records them himself (rule since 2026-11-30, to save ElevenLabs credits).**
  Claude NEVER generates spoken lines / character voices with ElevenLabs any more (no `creative_generate_speech`,
  no `creative_design_voice`). Give the user the line list (one copyable block per line, per speaker, with
  [English tags]) and wait for his recording; cut it with the film's `cut_voice.py`, fit captions + lips to it.
  Until it arrives, build/test with silent timing estimates only.
  **Exception (user's approval 2026-12-05): the series «بدل» (`blender/badal*/`) uses ElevenLabs v3 voices** —
  Me amir `4COD2AbGomb4Znu8FPyr`, Mom Leili `erDXAXYfyESLe4hXMyU3`, Lena Aida `qGncbnqZ2F51o1JHj2RD`,
  Rahim mohsen `rexsZJO2OhnY5Ihuqj89` (see `blender/badal/voice_test/cast.txt`). **Sound effects and ambiences still come from
  ElevenLabs** (`mcp__ElevenLabs__*`, never synthesised numpy effects). Also keep a version without sound.
  If the ElevenLabs tools are not available in a chat, say so to the user instead of falling back silently.
- **Voices must be clear and easy to understand** (the user rejected «واگن آخر ۶» v1): for Persian use
  `eleven_multilingual_v2` (much clearer than v3; put emotion in punctuation/wording since v2 ignores [tags]),
  loudness-match every line (`loudnorm=I=-16`), pitch child voices gently with `formant=preserved` (≤ +3 st),
  duck music/effects to about −13 dB under every line, keep radio/phone colour light. Before delivery transcribe the
  final mix with faster-whisper (`HF_HUB_DISABLE_XET=1`, model small, language fa) and regenerate any line that
  comes out garbled; speech should sit ≥ 10 dB above the effects.
- **Only these 27 ElevenLabs voices, in every film (the user, 7 Dec, relayed from the chat «قانون‌ها — اتوبوس شب ۲»:
  «همه از این به بعد باید از این صداها فقط استفاده کنند فقط از این ۲۷ صدا»).** No other voice, no designed/saved voice.
  Young men: Arash Mn0jJ3FC9Ijz7lQe8ELI · Amin.GS fvCP6Z9Dzulf2E6NsM8a · Aramofen QMSZ0tTD0GwA4wrqCGak · Danesh yPRQMUW8csecd8blHFfA ·
  Farshad 4Uw730VKF274NsJJmpdv · Irani zfBanOXcD2coG8ktbXsn · Meisam btWlswzMAoBbSI0PWhbz · amir 4COD2AbGomb4Znu8FPyr · Aiden Azad o6QzhlF9KpsEhddrGT5H.
  Women: Sara RBEKbcQ62sKk2tsmPsAU · Rashnow g36FEKq8A536osj4GuaD · Amitis C2wYIMnQQbFDm3qaosBN · Aylin zagI4JNTfBvHyoNxaZWj ·
  Bellina KPTDcBBdae2ZX9Geppxb · Aida qGncbnqZ2F51o1JHj2RD · Hengameh 9HVxKdwDzPJv4huwQfAt · Leili erDXAXYfyESLe4hXMyU3 · NadiaFarsi G4jzGw3aUhKlAVnnIP7J.
  Older men: Mard vJZ82xJdoy9JqX5RmoBD · Javid TXoBVQ9S1J8PyUCOfL3s · Kasra A61IUh0giTaWzZ84XQwV · MohammadHossein qIzr1Kq6CyeYNQkLnWy4 ·
  Peyman r1cYfgOxuf5xxbibU2hI · mohsen rexsZJO2OhnY5Ihuqj89 · Aidin Podcast UTG6yGbLJfJMpcozj8a5 · Omid HNH5V0ZmA13Vh84banZM · Amir Kiani BvhgbL75FdSNK8c7UVcs.
  "Omid" is described by ElevenLabs as an Afghan Dari narrator; the user was told and said to keep it in the list
  («بزار بمونه», 7 Dec), so Omid is allowed despite the accent rule below.
  Never spend credits on test lines to audition voices: send the free previews in `blender/voice_previews/{boy,girl,man}/`
  (list: `blender/voice_previews/VOICES.md`) and generate each final line once, with the voice the user picked.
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
  together: each must come out `fa` (≥ 0.9; a speaker whose only line is a name can't be judged — check its fa transcript); any line that is not Persian is regenerated (with `fa`) before the user hears it. Trim v3's trailing silence.
- **Persian Voice Enforcement (permanent, the user's rule since 2026-12-05):** every voice in every project
  (narration, dubbing, voice cloning, voice changer, any speech) is **Iranian Persian only, standard Tehrani accent**,
  natural and native, with no foreign trace. Never Afghan / Dari / Tajik / Pashto or any other country's Persian or
  accent. Pick only voices described as native Iranian/Tehrani Persian; reject any voice with a wrong accent
  (e.g. "Yamaa" (Pashto/Dari) — but "Omid" is allowed, the user kept it on 7 Dec; "Najib - Cinematic Global" is not clearly Iranian,
  so don't use it). Keep Iranian pronunciation in clones and changed voices; every word must be clear and complete,
  with no dropped syllables and no Arabic/Afghan/foreign pronunciation. This overrides every tool default. Never change
  the language or accent without the user's permission.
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
- Voice scripts: give each line in its own copyable block, per speaker. Put the delivery (how to say it)
  inside the line as ElevenLabs v3 audio tags in square brackets, in English, e.g. `[whispers]`, `[shouting]`,
  `[scared]`, `[sighs]` — ElevenLabs performs these and does not read them aloud. Never write the delivery
  as plain text, and never put Persian words in brackets.
- Persian captions: Vazirmatn font in `blender/fonts/`, Pillow with raqm.
- Always give times to the user in Berlin time (Europe/Berlin), not UTC.
- When a film is finished (final mp4s made), tell the user with a push notification (PushNotification tool,
  status "proactive", one short Persian line with the film's name) and send the videos with SendUserFile
  (status "proactive") so they reach the phone with a sound.

## THE ZOMBIE CENTER (series, `blender/zombie_center/`)
- **Read `blender/zombie_center/PROJECT_STATE.md` first** in every new conversation; never continue from guesswork.
- Its §0 is a permanent law from the user: quality and natural, realistic motion before speed. Every episode ships
  with a QC report; any important problem is fixed before delivery, even if the episode is late.
- 12 episodes × ~5 min, 16:9 720p, every 2 days, the user publishes at 19:00 Berlin. For this series the user
  connected ElevenLabs; since 2026-11-30 the user records all human voices himself and Claude makes only the sound effects.
- Long renders are always split across several chats (the user's wish): render one frame range here and start
  ~6 worker chats with create_session, each rendering its range (`chain.sh A B`, see `blender/bird/chain.sh`)
  with a keep-alive waiter and pushing only its frames to its own branch `claude/<film>-frames-a…f`;
  collect the branches, post, deliver, archive the workers.
