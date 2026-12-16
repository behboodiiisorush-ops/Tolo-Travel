# DOSSIER — «کی انگشتر رو برداشت؟»

AGETOBUDI STUDIO standard (CLAUDE.md, 14 Dec 2026). Missing items are marked «نامشخص/ناقص».

## 1. Identity
| Field | Value |
|---|---|
| Title | کی انگشتر رو برداشت؟ |
| Asset ID (film) | `FILM-GOLDSHOP-01` |
| Date | started 15 Dec 2026; delivery: see §10 |
| Series / episode | «معما» whodunit Shorts (after «کی گردنبند رو برداشت؟» `blender/necklace/` and «سکه‌های عروس» `blender/wedding/`); episode number: نامشخص/ناقص |
| Format | vertical Short 1080x1920, 24 fps: 4 s hook, then a 7 s intro, an 86.8 s film and an end card (to 92 s) |
| Country / place | Iran: the gold shop «گالری طلای مهتاب» in a Tehran shopping arcade (پاساژ) in the evening. This location is new for the channel. |

## 2. Story
Mr Rezaei sells gold. Four customers are at his counter:
- Mom and Mahsa are looking at sets and bangles.
- Arin wants a cheap engagement ring.
- Mr Kazemi says he is "just looking".

Rezaei brings out three trays: the sets, the rings and the bridal sets. A courier comes in wanting a signature, and a woman asks the price of a coin. In the confusion Rezaei steps away. When he counts the rings again, one is missing. He locks the door: nobody leaves. Every suspect has an excuse. Rezaei turns to the CCTV monitor, and the film cuts on his face in the monitor light.

**Hidden clue (never told):**
- Mahsa took the ring.
- In the back-wall mirror, over her head, her right hand slides the ring into her left sleeve (≈ 36.9–37.5 s).
- The camera is behind her, so her back hides the direct view.

**Red herrings:**
- Kazemi has stolen before, and he drifts to the bridal tray.
- Arin can't afford a ring.
- Mom's bag flap snaps shut (37.55–37.8 s).
- The courier and the woman came in during the confusion.

**End card:** the 6 suspects, «به نظرت کار کیه؟», «جوابت رو کامنت کن» and «جوابش توی فیلمه! با دقت نگاه کن».

**Intro (the user's request):** the answer to «سکه‌های عروس». Viewers' comments say «آرین!», then a red stamp reads «درسته! آرین بود», then «ولی این یکی... خیلی سخت‌تره!». The comment names are made up.

## 3. Script and dialogue
`captions.py` (`LINES`) holds 26 lines plus the intro line L00. The speakers are Rezaei, Mom, Mahsa, Arin, Kazemi, the courier and the woman.

At first the user planned to record the voices himself. On 16 Dec he asked Claude to generate them instead: measured, clear, without mistakes and human-sounding («شمرده ... بدون غلط ... انسانی»). The lines were generated with ElevenLabs (see §7). A few caption times were moved by 0.1–1.15 s so that no two lines overlap (L03–L09, L13, L17). The lips were rendered on the old caption times (boolean talking), so they can be up to ~1 s off on those lines.

## 4. Characters (asset IDs)
| ID | Character | Source |
|---|---|---|
| `CHR-REZAEI-02` | آقای رضایی (seller) | permanent cast, shop clothes (same ID as in «سکه‌های عروس») |
| `CHR-MAHSA` | مهسا (the thief) | permanent cast |
| `CHR-MOM` | مامان | permanent cast |
| `CHR-ARIN` | آرین | permanent cast (glasses) |
| `CHR-KAZEMI` | آقای کاظمی | permanent cast |
| `CHR-COURIER-01` | پیک (courier) | new: orange jacket, dark cap, no logo (`build_cast.py` key `courier`) |
| `CHR-LADY-01` | خانمِ مشتری (customer) | new: dark green coat, no hijab (`build_cast.py` key `lady`) |

All are in `cast_gold.blend`, built by `build_cast.py`.

## 5. Settings / props (asset IDs)
| ID | Asset | File |
|---|---|---|
| `SET-GOLDSHOP-01` | the gold shop: glass counters, gold walls, back mirror, busts with sets, coins, stools, glass door with an electric lock, CCTV monitor, arcade outside | `shop.py` |
| `PRP-GOLD-TRAYS-01` | three velvet trays: sets, rings, bridal | `film.py` (`tray_group`) |
| `PRP-RING-RED-01` | the stolen ring | `film.py` |
| `PRP-MOM-BAG-01` | Mom's handbag with an animated flap | `film.py` |

## 6. Camera / light / animation
- **Camera:** free 3D camera with about 40 shots (`SHOTS` in `film.py`):
  - an arcade push-in, orbits over the trays, low and high angles;
  - a cut to every speaker's face;
  - the clue shot at 36.0 s, high and behind Mahsa, looking at the mirror;
  - the final face in the monitor light.
- **Lights:** warm shop light and an arcade light (dimmed after the lock). The monitor glow rises at 84–85 s.
- **Body motion:** Mixamo clips from `blender/mocap/` (walk, `dismissing_gesture`, `opening_door_inwards`, `nervously_look_around`, idle). Hands use IK on the trays, the bangle, the ring, the counting finger and the bag. Blinks are automatic. Lips follow the caption timings.

## 7. Sound / music
- **Effects:** ElevenLabs sound effects (`sfx/`, 17 clips): arcade, chime, door open/close, tray, bangles, steps, pen, hit, lock, rattle, drone, gasp, heart, pops, stamp, monitor.
- **Mix:** `sound.py`. Effects are ducked 13 dB under the voices; loudnorm −16.
- **Music:** no separate music track, only the drone and hits.
- **Voices (v2, 16 Dec):** ElevenLabs `eleven_v3` with `language_code: "fa"`, flow `A6unoxQOrUw6ewOgajHE`, one take per line (`voices/raw/Lnn.mp3`).
  - Voices by character: intro L00 Arash `Mn0jJ3FC9Ijz7lQe8ELI`; Rezaei Kasra `A61IUh0giTaWzZ84XQwV`; Mom Hengameh `9HVxKdwDzPJv4huwQfAt`; Mahsa Sara `RBEKbcQ62sKk2tsmPsAU`; Arin amir `4COD2AbGomb4Znu8FPyr`; Kazemi Javid `TXoBVQ9S1J8PyUCOfL3s`; courier Farshad `4Uw730VKF274NsJJmpdv`; the woman Leili `erDXAXYfyESLe4hXMyU3`.
  - `voice.py` makes `voices/Lnn.wav`: trims silence, shortens pauses to 0.28 s, uses a gentle tempo (at most 1.18, 1.25 for L00/L04) and loudnorm −16. There is no pitch shift.
  - QC: faster-whisper small finds language fa for every speaker (0.958–0.999). Speech is 17–41 dB over the ducked effects (`sound.py` prints QC lines).

## 8. Software and important settings
- **Blender:** bpy 5.3 with MPFB/MakeHuman.
- **Render:** Cycles CPU at 540x960, 16 samples with denoise, AgX Medium High Contrast. Rendered in parts: this session plus 6 helper sessions (`chain.sh`, `render_range.py`).
- **Post:** Python with Pillow (raqm, Vazirmatn) and ffmpeg (`post.py`). Branding comes from `blender/brand/brand.py`: overlay, signature and prepend_hook. The thumbnail is `thumb_gold.py`.

## 9. Files
- **Scripts:** `shop.py`, `build_cast.py`, `film.py`, `captions.py`, `sound.py`, `post.py`, `thumb_gold.py`, `chain.sh`, `render_range.py`.
- **Scene:** `film.blend`, kept as the parts `film.blend.part_*`.
- **Effects:** `sfx/`.
- **Outputs:** `out/gold_final.mp4`, `out/gold_sfx.mp4`, `out/gold_silent.mp4` (stored in git as `.part_*`), `out/gold_thumb.png`.

## 10. Versions, delivery and publishing
- v1, 15 Dec 2026 (≈ 23:40 Berlin): `out/gold_final.mp4` (= `gold_sfx.mp4`, sound effects only, no voices yet) and
  `out/gold_silent.mp4`, 1080x1920, 103 s. They are stored in git as `*.mp4.part_*` (rebuild with `cat`). Fixes made
  before delivery:
  - Mom's bag shot camera raised, so her hair no longer reads black from below.
  - Frontal portraits for Arin (intro), and for Mom, the woman and Arin (end card).
- v2, 16 Dec 2026: the clue is made visible and the generated voices are added.
  - The user said the theft could not be seen. The ring is now 1.5× bigger, with a small red glint while it is in Mahsa's hand, and her hand lifts it clearly to the left sleeve (`THEFT` 36.8–38.0).
  - The clue shot is now 95 mm and aims at the back mirror. Frames 865–951 were re-rendered.
  - Outputs: `out/gold_final.mp4` (voices + effects), `out/gold_sfx.mp4` and `out/gold_silent.mp4`.
- Publishing on YouTube: نامشخص/ناقص.
