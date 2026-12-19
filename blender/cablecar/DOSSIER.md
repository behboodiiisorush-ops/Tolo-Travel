# DOSSIER — «آخرین تله‌کابین»

AGETOBUDI STUDIO standard (CLAUDE.md, 14 Dec 2026). Missing items are marked «نامشخص/ناقص».

## 1. Identity
| Field | Value |
|---|---|
| Title | آخرین تله‌کابین |
| Asset ID (film) | `FILM-CABLECAR-01` |
| Date | started 18 Dec 2026; delivery: see §10 |
| Series / episode | stand-alone POV thriller Short (idea no. 2 from the 18 Dec idea list «مخاطبام هیجان رو دوست دارن»); episode number: نامشخص/ناقص |
| Format | vertical Short 1080x1920, 24 fps. v1: 4 s hook + 99 s film + 4.5 s end card. **v2: 4 s hook + 78 s film + 4.5 s end card** |
| Country / place | Switzerland (the user: «سوئیس باشه انگار ما اومدیم مسافرت»). A gondola line over a snowy gorge at dusk, with a German-language mountain station (Bergstation) and valley station (Talstation) and a chalet village. This location is new for the channel. |

## 2. Story
We are on a winter trip to Switzerland. We catch the last gondola of the day down to the valley: me (POV), Arin, Mahsa and Kian.
1. The cabin leaves the mountain station and passes the pylon. Kian won't look down.
2. A gust hits, then an emergency stop over the gorge. The light dies and the display says «STÖRUNG».
3. The intercom only hisses, and my phone shows «Kein Netz».
4. The roof clamp creaks. CRACK: the cabin drops and tilts.
5. The sliding door opens a gap. Mahsa's phone slides out and falls into the dark.
6. Kian slides towards the gap. I catch his hands, and Arin shoves the door shut.
7. A long silence. The light comes back and the cabin rolls on to the valley station.
8. Nobody is there: the booth is dark, the clock says 18:47 and the timetable says the last ride was at 17:30. Inside the booth the empty chair turns by itself.

**End question:** «به نظرت کی کابین رو راه انداخت؟». The answer is not given; the film ends on the question.

### Story v2 (the user, 19 Dec 2026, after v1: «هووک قوی نداشت ... در کابین باز میشه و یک نفر میخواد بیوفته نفر بعدی دستش رو میگیره و مهسا کمک نمیکنه اون دو نفر میوفتن و ارین ک اصلا مریض هیچ زوری نداره ... و کلا تله کابین خاموش میشه و وایمیسته»; the user's answers: the two who fall = Kian + Arin; at the end «من» says the question out loud, then the card; change this same film)
Steps 1–5 are the same as v1, and frames up to 46.8 s are reused. Arin is sick: he coughs off-screen at 26.6 s and 35.6 s, and again while he holds Kian.
6. The second lurch throws me onto my knees and I'm dazed (the picture blurs). Both doors bang fully open and Kian slides out over the sill, hanging on by his arms.
7. Arin throws himself on his belly in the door and holds Kian's wrists: «گرفتمت!». Then, coughing and weak: «مهسا! کمکم کن! زور ندارم!»
8. Mahsa stays frozen in her seat: «نمی‌تونم... نمی‌تونم!»
9. I crawl to Arin's boots: «آرین! دارم میام! ولش نکن!». My hand is too late. Arin is dragged over the sill, and both fall into the dark gorge.
10. All the power dies: the red lamp, the display and the hum. Only the wind comes through the open door. I switch on my phone torch, Mahsa whispers «آرین... کیان...», and I say «حالا... حالا چیکار کنیم؟!»

**End question v2:** «به نظرت الان باید چکار کنیم؟» (card subline «برق نیست... در بازه... زیر پامون دره‌ست»).

## 3. Script and dialogue
`captions.py` (`LINES`) holds 21 lines in v1 and **18 in v2**: L01–L11 are kept, L02 is regenerated, and L12–L18 are new. The speakers are me, Arin, Mahsa and Kian. The v3 delivery tags are in `PROMPTS`.

## 4. Characters (asset IDs)
| ID | Character | Source |
|---|---|---|
| `CHR-ME` | من (POV; the head, hair, scalp and brows are hidden from my own camera) | permanent cast, winter clothes |
| `CHR-ARIN` | آرین (glasses, blue hooded jacket) | permanent cast |
| `CHR-MAHSA` | مهسا (white sweater) | permanent cast |
| `CHR-KIAN` | کیان (green fisherman sweater) | permanent cast |

All four are in `cast_cable.blend`, built by `build_cast.py` with the realistic cast look of `night_bus/people.py`.

## 5. Settings / props (asset IDs)
| ID | Asset | File |
|---|---|---|
| `SET-ALPS-01` | the gondola line: terrain with snow and rock, gorge, river, 26 000 pines, lattice pylon (with the crossarm above the rope), ropes, Bergstation and Talstation (German signs, timetable, clock, warnings), the operator's booth with a chair that turns, chalet village with street lamps, cars, snowfall | `alps.py` |
| `PROP-GONDOLA-07` | the 8-seat cabin: glazing, benches, grab rails, hanger and clamp, sliding doors, LED light, red emergency lamp, display (Gute Fahrt! / STÖRUNG / BETRIEB), intercom, number 07 | `cabin.py` |
| `PRP-PHONES-01` | Mahsa's phone (filming, falls out) and my phone («Kein Netz», 17:52) | `film.py` |
| textures | the German signs and screens | `textures.py` → `tex/` |

## 6. Camera / light / animation
- **Camera:** POV at my eyes, 26 mm on a 36 mm sensor, no fisheye. About 45 aims (`CAM` in `film.py`):
  - the doors and the platform;
  - the gorge out of the side window, the pylon;
  - every speaker's face, the display, the intercom, my phone;
  - Mahsa's phone sliding out and falling, our hands;
  - Arin at the door, the valley station, the booth, the clock;
  - the turning chair.

  The horizon rolls with the cabin (70 %), and the camera shakes on the stop, the crack, the grab and the restart.
- **Cabin motion:** speed profile along the sagging rope (`alps.rope`). Pitch and roll come from a damped pendulum driven by the acceleration, plus a 9–12.5° tilt after the crack that eases back by 83.6 s, a drop and a rumble.
- **Lights:** blue dusk sky, a moon through clouds and warm village lights. In the cabin: LED (off 20.3–68.2 s with flicker) and the red emergency lamp. At the stations: cold tubes. In the booth: one monitor's standby glow over the empty chair.
- **Body motion:** Mixamo clips from `blender/mocap/` (sitting idle/talking, sit-to-stand, kneeling idle, walk, breathing idle). Hands use IK: the phones, Mahsa covering her face, Arin's intercom and door push, my hands holding Kian's. Blinks are automatic, and the lips follow the voices (`lipsync.py`).

## 7. Sound / music
- **Effects:** 22 ElevenLabs sound effects (`sfx/`, generation ids in `sfx/sessions.txt`): station, doors_shut, depart, ride, pylon, gust, stop, lights_die, still_wind, intercom, creak, crack, door_gap, phone_fall, door_push, restart, arrive, empty_station, hit, breathing, chair, footsteps.
- **Mix:** `sound.py` (beds + one effect per action at its film time). Effects are ducked 13 dB under the voices; loudnorm −16.
- **Music:** no music track, only wind, beds and hits.
- **Voices:** generated by Claude with ElevenLabs (the user: «تو با ElevenLabs بساز»), `eleven_v3` + `language_code: "fa"`, flow `A6unoxQOrUw6ewOgajHE`, one take per line (`voices/raw/Lnn.mp3`).
  - Voices by character: me Arash `Mn0jJ3FC9Ijz7lQe8ELI`; Arin amir `4COD2AbGomb4Znu8FPyr`; Mahsa Sara `RBEKbcQ62sKk2tsmPsAU`; Kian Danesh `yPRQMUW8csecd8blHFfA`.
  - `voice.py` trims, uses a tempo of at most 1.18 and loudnorm −16, with no pitch shift. Some caption ends were widened to fit.
  - QC: faster-whisper finds language fa for every speaker (arin 0.981, mahsa 0.995, kian 0.982, me 0.989). Speech is 13–34 dB over the ducked effects. L17's transcript is a little blurred but close; it was kept.

## 8. Software and important settings
- **Blender:** bpy 5.3 with MPFB/MakeHuman.
- **Render:** Cycles CPU at 540x960, 16 samples with denoise, AgX Medium High Contrast, 2377 frames. Rendered in parts: this session plus helper sessions (`chain.sh`, `render_range.py`; branches `claude/cablecar-frames-*`).
- **Post:** Python with Pillow (raqm, Vazirmatn) and ffmpeg (`post.py`): upscale to 1080x1920, a cold dusk grade, captions, `brand.overlay`, `brand.signature`, the end card and `brand.prepend_hook` (the hook from 42.2 s: the crack and the door gap). The thumbnail is `thumb_cable.py`.

## 9. Files
- **Scripts:** `alps.py`, `cabin.py`, `meshkit.py`, `textures.py`, `build_cast.py`, `film.py`, `captions.py`, `voice.py`, `sound.py`, `post.py`, `thumb_cable.py`, `chain.sh`, `render_range.py`.
- **Scene:** `film.blend`, kept as the parts `film.blend.part_*`.
- **Effects and voices:** `sfx/`, `voices/`.
- **Outputs:** `out/cable_final.mp4`, `out/cable_sfx.mp4`, `out/cable_silent.mp4` (stored in git as `.part_*`), `out/cable_thumb.png`.

## 10. Versions, delivery and publishing
- v1, 19 Dec 2026 (≈ 18:00 Berlin): `out/cable_final.mp4` (voices + effects), `out/cable_sfx.mp4` (effects only),
  `out/cable_silent.mp4`, 1080x1920, 107.5 s (4 s hook + 99 s film + 4.5 s end card); stored in git as `*.mp4.part_*`
  (rebuild with `cat`). Rendered by this session + 6 helper sessions (frames on `claude/cablecar-frames-a…f`).
- Fixes made before the render, after the POV still checks:
  - My own hair, scalp and brows were in front of the camera; they are now hidden.
  - The pylon crossarm went through the cabin; it now stands above the rope.
  - The Talstation sign was mirrored.
  - The booth's lower panel was solid and hid the chair; it is now four thin walls.
  - Characters collided when leaving the cabin; the exit order is now staggered.
  - The red light was too dark and the sky was too black; both were raised.
- **v2, 19 Dec 2026 (the user's new ending, see §2):**
  - The story changes from 46.8 s on.
  - L02 is regenerated with «کُلِّ» written with its diacritics (the user: «کُلِ اینجوری خوونده میشه»); frames 143–270 are re-rendered for the lips.
  - New lines L12–L18: eleven_v3, fa, strong excitement tags (the user: «صداها حتما باید هیجان داشته باشن»). faster-whisper finds language fa for every speaker (arin 0.982, mahsa 0.989, kian 0.948, me 0.974).
  - New ElevenLabs effects: doors_bang, body_slide, fall_screams, power_down, open_door_wind, cough, grip_slip, torch_on (ids in `sfx/sessions.txt`).
  - The cabin never restarts. It swings back when the two fall, the red lamp dies at the power cut, and the light then comes from my phone torch.
  - Hook: 60.2 s («ولش نکن!» → the hands slip → the fall), sub-line «دستش داره ول میشه!».
  - v1 scripts are in git history (commit 2028f6d6).
- Publishing on YouTube: نامشخص/ناقص.

- 2026-12-19 (v2 final): frames 143–270 and 1124–1873 re-rendered (6 helper sessions + this one); red spill light out of the open door so the fall is visible; post re-run (86.5 s with the 4 s hook and the end card); thumbnail = Kian hanging (frame 1297), «کیان از کابین آویزونه!».
