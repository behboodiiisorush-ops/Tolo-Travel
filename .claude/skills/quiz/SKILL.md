---
name: quiz
description: Make a new 60-second YouTube Shorts driving quiz («کوییز رانندگی») — 5 new questions that never repeat earlier episodes, motion graphics (vertical 1080x1920), ElevenLabs narrator + sound effects + music. Use whenever the user says "Quiz", "کوییز", "کوییز رانندگی", "quiz بعدی" or asks for a driving/traffic quiz video.
---

# Driving quiz (Shorts, 60 s)

When the user just says **Quiz** they mean: make the next episode of the driving quiz, finished, with sound.
Reply in Persian. Work through to the delivered mp4 without stopping to ask.

Everything lives in `quiz/driving/`:
- `engine/template.html` — the motion-graphics page (intro → 5 questions → outro), drawn per frame by `renderAt(t)`.
- `engine/build.py` — cleans the voice, works out the timeline that fills exactly 60 s, mixes voice + SFX + music.
- `engine/render.js` — headless Chromium → ffmpeg, then muxes `audio/mix.wav`.
- `USED_QUESTIONS.md` — **every question ever used. Read it first; never repeat a topic.**
- `IDEAS.md` — pool of fresh topics.
- `episodes/epNN/` — one folder per episode (`episode.json`, `timeline.json`, `audio/`, `out/`).

## THE FORMAT (user rules, from ep03 on — always)
- **Questions = the German driving theory exam (Theorieprüfung / amtlicher Fragenkatalog).** Real exam topics and wording
  (Vorfahrt, Geschwindigkeit, Promille, Rettungsgasse, Anhalteweg/Faustformeln, Probezeit, Verkehrszeichen …). Check every
  answer against the official catalogue rules; give the German exam wording in `subs.q`.
- **The intro says it out loud:** real questions from the German theory exam + this helps you learn German
  (e.g. «سوال‌های واقعی امتحان تئوری رانندگی آلمان! هم رانندگی یاد بگیر، هم آلمانیت رو تقویت کن!»).
- **Narrator: always Meisam** `btWlswzMAoBbSI0PWhbz` (eleven_v4), excited delivery. Each answer line ends with the German key term
  spoken in German (Latin letters in the prompt, e.g. «به آلمانی: Rechts vor links!»).
- **German translation on screen, like ep01's subtitle version:** put a `subs` block in `episode.json` (intro, q[5], a[5], outro,
  options[5][4]) — German under every option + a German subtitle box for every spoken line. Example: `episodes/ep03/episode.json`.
- **User rule (ep06): the question itself is also written in German on screen**, in yellow right under the Persian question
  (spoken only in Persian). Put a short German question (≤ ~45 characters, one line) per question in `subs.qshort[5]`. Example: `episodes/ep06/episode.json`.
- Length: 60–75 s is fine (Shorts allow up to 3 min); pass `--duration` to build.py so the countdown stays ≥ 2 s.
  Visual text inside SVGs (km/h, ‰, m) is forced LTR in the template.

## 1. Write the episode
1. Next number = highest `episodes/epNN` + 1. Copy `episodes/ep01/episode.json` as the shape.
2. Pick 5 questions not in `USED_QUESTIONS.md` (same sign/rule/situation counts as a repeat, whatever the wording).
   Easy → hard; the 5th is announced as «سوال آخر، سخت‌ترینش!». General rules valid in most countries.
3. 4 short options each (≤ 4 words); vary the correct position (not the same letter twice in a row).
4. Every question needs a `visual` kind drawn in `template.html` → `visual(kind, lt)`. Existing kinds:
   `sign_octagon`, `light_flashing_yellow`, `sign_no_entry`, `ambulance`, `rain_distance`.
   Add new kinds as inline SVG (520×520 viewBox), animated by `lt` (seconds since the question began).
5. Narration lines (Persian, short): `intro.say`, per question `say_q` («سوال اول/دوم/سوم/چهارم» + question)
   and `say_a` (answer + one reason), `outro.say` (ends with one question to the viewer: how many did you get, write it in the comments).
   Delivery as English ElevenLabs v3 tags in brackets: `[excited]`, `[curious]`, `[confident]`, `[serious]`, `[dramatically]`.
   Total voice ≈ 50 s before speed-up; keep `say_q` ≤ ~4.5 s.

## 2. Sound from ElevenLabs (MCP)
- One flow per episode: `creative_create_flow` ("Driving Quiz epNN"), store its id in `episode.json` → `elevenlabs_flow`.
- Narrator: `creative_generate_speech`, model `eleven_v4`. The user picked (ep02, from 5 samples, "هیجانی"):
  **Meisam – Multilingual Persian** `btWlswzMAoBbSI0PWhbz` — use it every episode from ep02 on (ep01 used Arash
  `Mn0jJ3FC9Ijz7lQe8ELI`). Write the lines excited: `[excited]`, `[dramatically]`, `[shouting]`. 12 lines: intro, q1..q5, a1..a5, outro — launch them in parallel.
- SFX (`creative_generate_in_flow`, node_type `sfx`, model `eleven_text_to_sound_v3`) — user rule: one real ElevenLabs effect
  per on-screen action. `build.py` places each file it finds: `hit` (intro slam), `whoosh` (scene change), `card` (sign card bounces in),
  `option` (each option slides in), `tick` (one clock tick, used 3×), `ding` (correct answer), `wrong` (wrong ones dim),
  `confetti`, `progress` (bar fills), `nums` (outro number tiles), `comment` (comment icon). ep02's set is in `episodes/ep02/audio/raw/`. Music: node_type `music`, `eleven_music_v2_5`,
  instrumental 60 s game-show bed. ep01's SFX/music in `episodes/ep01/audio/raw/` may be reused (copy them) to save credits.
- Poll `creative_get_flow_run_status`, then `curl` each `content_url` into `episodes/epNN/audio/raw/`
  as `intro.mp3, q1.mp3 … a5.mp3, outro.mp3` and `whoosh_a.mp3, tick_a.mp3, ding_a.mp3, pop_a.mp3, hit_a.mp3, music_a.mp3`
  (`_b` for the second take; choose with `"takes": {"music": "b"}` in episode.json).

## 3. Build and check
```bash
cd quiz/driving
python3 engine/build.py episodes/epNN --tempo 1.17     # prints the countdown length; must be ≥ 1.8 s
node engine/render.js episodes/epNN --still 0.7,2.2,<q1 reveal+0.3>,...   # stills → episodes/epNN/stills/
```
If the countdown is too short raise `--tempo` (max ~1.22) or shorten lines. LOOK at the stills
(hstack them) before the full render: text wraps, the new visuals, nothing off-screen.

## 4. Render and deliver
```bash
node engine/render.js episodes/epNN --workers 4     # ~5–10 min → out/epNN_quiz.mp4 (+ out/epNN_silent.mp4)
```
- Check the mp4 (duration 60.0 s, a few frames, loudness). Send it with SendUserFile.
- Append the 5 questions to `USED_QUESTIONS.md`, remove them from `IDEAS.md`.
- Commit (`episode.json`, raw audio, mix, timeline, the mp4) and push to the working branch.
- Tell the user: the 5 questions, the voice used, and a suggested title + description + hashtags for Shorts.

## German versions (when asked)
- **German voice** (`episodes/epNN_de/`): `episode.json` with `"lang": "de"` and a `"ui"` block (brand, badge, title1/title2 + sizes,
  qnum "Frage {n} von {m}"), German texts/options; the screen switches to LTR, Montserrat (`blender/fonts/Montserrat-ExtraBold.woff2`),
  A–D letters, Latin digits. Narrator: ElevenLabs **Henry the high-energy hire** `LMwgkTZL66bLQfT9Y7py`, model `eleven_v4`.
  Copy SFX/music from the Persian episode; `build.py episodes/epNN_de --tempo 1.17`; render with `--name epNN_de_quiz`.
  Example: `episodes/ep01_de/`.
- **Persian voice + German subtitles**: `episodes/epNN/episode.de-subs.json` = the Persian episode plus a `"subs"` block
  (intro, q[5], a[5], outro, options[5][4] in German). Compact layout, German under each option, subtitle box at the bottom.
  Uses the Persian timeline/mix: `node engine/render.js episodes/epNN --ep episode.de-subs.json --name epNN_fa_de-subs_quiz`.

## German-only quiz (user rule: when the user says «آلمانی» / German)
**Every text on screen is German, and the channel name is NOT in it** (no Persian anywhere): `"lang": "de"`, German `ui`
with `videoTitle: "Führerschein-Quiz"`, `videoSub: "Teil N · Theorieprüfung"`, **no `footer`**. The moving logo stays
(it is German). German theory-exam questions. Narrator: native German voice **Henry** `LMwgkTZL66bLQfT9Y7py`
(eleven_v4, excited). Folder `episodes/epNN_de/`. Example: `episodes/ep05_de/`.
Only when the user says «فارسی» (Persian) make the Persian format with the channel name + footer (ep03/ep04 style).

## Branding (user rule) — this channel only
Read `quiz/driving/brand/BRAND.md`. Channel «یادگیری گواهینامه با Quiz» (@گواهینامه), logo `quiz/driving/brand/logo_round.png`
(moving, top-left), channel name top-right with the episode line under it, and the channel line at the bottom:
`"ui": {"videoTitle": "یادگیری گواهینامه با Quiz", "videoSub": "قسمت N · <theme>", "footer": "یادگیری گواهینامه با Quiz · <b>@گواهینامه</b>"}`.
Never the Agetobudi logo on a quiz.

## Rules (from CLAUDE.md)
No hijab, flags, emblems, logos, place names or real-country signs with text. The video may end with one question to the viewer.
Persian text in Vazirmatn (`blender/fonts/Vazirmatn-FD-ExtraBold.ttf`). Times to the user in Berlin time.
