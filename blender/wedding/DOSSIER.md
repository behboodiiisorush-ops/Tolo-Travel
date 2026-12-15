# DOSSIER — «سکه‌های عروس»

AGETOBUDI STUDIO standard (CLAUDE.md, 14 Dec 2026). Missing items are marked «نامشخص/ناقص».

## 1. Identity
| Field | Value |
|---|---|
| Title | سکه‌های عروس |
| Asset ID (film) | `FILM-WEDDING-01` |
| Date | started 14 Dec 2026, delivered: see §10 |
| Series / episode | «معما» whodunit Shorts (after «کی گردنبند رو برداشت؟» = `blender/necklace/`); episode number: نامشخص/ناقص |
| Format | vertical Short 1080x1920, 24 fps, ≈ 4 s hook + 7.4 s intro + 84.5 s film/end card |
| Country / place | Iran — a Tehran wedding hall at night (new location for the channel) |

## 2. Story
POV of «من», the bride's cousin. Mr Rezaei brings the family's gift: a khatam box of gold coins, put on the bride's
table. Everybody dances under disco lights; at 22:15 the bride finds the box empty and screams. I stop everyone at the
door and take three phones (Arin, Mahsa, Kian). We watch their three 4-second clips of the same dance. Each friend has
an excuse; Mr Rezaei says he was outside on the phone from 22:10 to 22:20.

**Hidden clue (never told):** in Mahsa's selfie clip the hall clock reads ≈ 22:13–22:14, and behind her Mr Rezaei stands
at the bride's table with his hand at the box. **Red herrings:** Arin filmed the box up close; Mahsa left her seat;
Kian's pocket bulges (cake). End card: the four suspects + «جوابت رو کامنت کن» + «جوابش توی فیلمه! با دقت نگاه کن».

Intro card (the user's request): the answer of the previous film — Mr Kazemi in prison stripes with a red «دزد!» sticker.

## 3. Script and dialogue
`captions.py` (LINES, 17 lines + intro L00). Voices: the user's own ElevenLabs recordings
(`voices/raw/`), cut into `voices/L00.wav`–`L17.wav`, used exactly as delivered (no pitch, no per-line processing).

## 4. Characters (asset IDs)
| ID | Character | Source |
|---|---|---|
| `CHR-ME-W` | من (POV, body hidden) | `build_cast.py` key `me_w` |
| `CHR-BRIDE-01` | عروس | `build_cast.py` key `bride` (new, this film) |
| `CHR-GROOM-01` | داماد | `build_cast.py` key `groom` (new, this film) |
| `CHR-REZAEI` | آقای رضایی | permanent cast, wedding suit (`rezaei`) |
| `CHR-ARIN` | آرین | permanent cast, wedding outfit (`arin_w`) |
| `CHR-MAHSA` | مهسا | permanent cast, wedding dress (`mahsa_w`) |
| `CHR-KIAN` | کیان | permanent cast, wedding outfit (`kian_w`) |
| `CHR-KAZEMI` | آقای کاظمی | permanent cast, prison stripes (`kazemi_jail`, intro only) |
| `CHR-GUEST-0..7` | guests (g5 = DJ) | `build_cast.py` keys `g0`–`g7` |

## 5. Settings / props (asset IDs)
| ID | Asset | File |
|---|---|---|
| `SET-WEDDING-HALL-01` | wedding hall: marble floor, mirrored columns, dance floor, stage, «مبارک باد» sign, DJ booth, 9 tables, 4 chandeliers, entrance door, welcome easel | `hall.py` |
| `PRP-KHATAM-BOX-01` | khatam coin box (+ lid, velvet, coins) | `hall.py` |
| `PRP-HALL-CLOCK-01` | wall clock with Persian numerals, animated hands (the clue) | `hall.py` (`set_clock`) |
| `PRP-PHONE-01` | phone (case, screen, lens) | `film.py` (`phone_obj`) |
| `SET-MUGSHOT-01` | mugshot wall (intro picture) | `intro.py` |

## 6. Camera / light / animation
- POV camera at my eyes, 26 mm on 36 mm (no fisheye), look targets per beat (`CAM` in `film.py`).
- Three phone cameras ("Cam arin" 27 mm, "Cam mahsa" 22 mm selfie, "Cam kian" 27 mm) rendered as separate clips.
- Lights: chandeliers, stage wash, hall fill; disco spots and dimmed hall during the dance (18.8–27.3 s).
- Body motion: Mixamo clips (`blender/mocap/`), dance styles by IK, phones held by IK; lip sync from the voices.

## 7. Sound / music
ElevenLabs sound effects + music (`sfx/`), mixed by `sound.py`; voices placed unprocessed, the bed ducked −13 dB under them.

## 8. Software and important settings
Blender (bpy 5.3) + MPFB/MakeHuman, Cycles CPU 540x960 (AgX Medium High Contrast), Python/Pillow/ffmpeg post
(`post.py`), faster-whisper QC.

## 9. Files
`hall.py`, `build_cast.py`, `film.py`, `intro.py`, `captions.py`, `sound.py`, `post.py`, `render_range.py`, `chain.sh`,
`thumb_wedding.py`. Outputs in `out/`.

## 10. Versions, delivery and publishing
- Render: 15 Dec 2026, Cycles 16 samples + denoise. Main frames 1–1045 and 1299–1885, phone clips Arin 457–553,
  Mahsa 529–625, Kian 601–697. Split across 6 helper sessions (branches `claude/wedding-frames-a…f`) and this machine.
- Post fix: the 4 s hook was first missing (seek past the end of the hook clip); `prepend_hook(v, 0.0, …)` fixed it.
- Outputs (1080x1920, 95.9 s = 4 s hook + 7.4 s intro + 84.5 s film/end card):
  `out/wedding_final.mp4` (the user's voices + effects + music), `out/wedding_sfx.mp4` (effects + music, no voices),
  `out/wedding_silent.mp4` (no sound), `out/wedding_thumb.png` (Short thumbnail, frame 664).
- QC: faster-whisper small (fa) on the final mix: every line present and in order; voices are the user's recordings,
  only cut, not processed.
- Delivered to the user: 15 Dec 2026. Related video to set on upload: «گردنبند» (the user has not published «پول»).
- **Answer changed after publishing (the user, 15 Dec):** the rendered Mahsa selfie clip came out from a wrong camera
  angle (no Mahsa face, no Rezaei at the box), so the planned clue (clock 22:14 + Rezaei at the box) is NOT in the film.
  The user published the film as it is. After reading the comments (most viewers wrote Arin) the user decided the
  answer told to viewers is **Arin**: he was the only one who filmed the box up close and says at once «دست بهش نزدم».
  (Kian's cake pocket, Mahsa leaving her seat and Rezaei's time story are the red herrings.) Nothing was re-rendered. Cause of the wrong selfie camera: نامشخص/ناقص.
- Published on YouTube: yes (15 Dec 2026); link: نامشخص/ناقص
- Known open item: the legs of the «خوش آمدید» easel pass in front of its text (hall.py); not re-rendered.
