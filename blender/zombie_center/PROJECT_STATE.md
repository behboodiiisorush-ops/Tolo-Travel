# PROJECT_STATE — THE ZOMBIE CENTER (مرکز زامبی‌ها) · subtitle: PATIENT ZERO
**Last updated:** 2026-11-26 23:12 (Berlin) · Production: AGETOBUDI · Branch: `claude/great-newton-w2xf6z`
Read this file first at the start of every new conversation. Never continue from guesswork.

---

## 0b. STYLE LAW — POV only, user voices (set by the user, 2026-11-30)
- **The whole series is POV only: the camera is always Arin's eyes.** No outside shots of him; the viewer sees his hands,
  his body from his own eyes, a phone in his hands, and the world. EP01 is being remade in this style.
- **Natural motion matters even more now** — the user found many motions wrong; every motion is QC'd and fixed.
- **No character voices from us.** The user records all dialogue himself. We put only the world's sound: ambience and
  real ElevenLabs effects (steps, breathing, doors, zombies, cars, phone). Deliver the episode without voices plus a
  line sheet (who, exact start time and length per line) so he can record to it.

## 0. PERMANENT PROJECT LAW — quality before speed (set by the user, 2026-11-26)
**The two-day release rhythm is a production target, not permission to deliver unfinished work.**
If an episode needs more time to reach this standard, say so honestly and deliver it late. Never trade quality for the date.
The goal is a professional cinematic horror film, not an ordinary animation.

Every episode is checked before delivery — whole motions frame by frame AND at real speed, never only first/last frame:
1. **Walking / running** — human gait; no foot sliding; feet never sink into the ground; knees bend naturally;
   pelvis, shoulders and spine move together; weight shifts between the feet; running has balance and acceleration;
   stops and turns are never abrupt or artificial.
2. **Arms / hands** — arm swing matches the gait; natural elbows and wrists; no broken fingers; hands never pass
   through the body or objects; exact contact when grabbing; logical hands in fear, defence and fights.
3. **Head / face** — eyes look at the right target; natural blinking; the head is not frozen while walking;
   expressions match the emotion; lip movement matches the dialogue; fear, shock, anger and pain are readable.
4. **Physics / contact** — no impossible contact between characters; real weight when sitting, standing up and falling;
   clothes and hair react to the body; correct contact with walls, doors, tables and props; nothing sinks into objects.
5. **Animation tests in Blender** — Foot Contact Test · Walk Cycle Test · Run Cycle Test · IK/FK Validation ·
   Ground Contact · Collision Check · Root Motion · Graph Editor curve inspection · Facial Animation Review ·
   Motion Continuity Check (done with scripts that measure, plus frame-by-frame contact sheets and a real-speed preview).
6. **Cinematic QC** — same characters, clothes, faces, proportions in every shot; no unneeded camera shake;
   lighting fits the scene; sound in sync; no black, broken or incomplete frames; no contradiction with earlier episodes.
7. **Delivery rule** — every episode ships with a QC report: 1 feet · 2 hands · 3 body/balance · 4 face/eyes ·
   5 environment contact · 6 camera · 7 light & sound · 8 story continuity · 9 render errors · 10 final verdict.
   **If even one important problem remains, fix it first, then deliver.**

## 1. Project identity
| | |
|---|---|
| Title | THE ZOMBIE CENTER — مرکز زامبی‌ها (subtitle PATIENT ZERO / بیمار صفر) |
| Genre | cinematic horror · zombie thriller · psychological horror · survival |
| Format (current) | **series of 12 episodes × ~5 min**, long-form 16:9, **1280×720**, 24 fps, EEVEE; one episode every 2 days, user publishes on YouTube at **19:00 Berlin** (`docs/SERIES_PLAN.md`) |
| Story runtime | 60:00 · 8 chapters × 7:30 (screenplay v1.0) |
| Format | 1920×1080, 16:9, Blender Cycles, photorealistic |
| Dialogue | Persian; the user connected ElevenLabs — Claude generates the voices (one fixed designed voice per character, v3 tags); Persian captions (Vazirmatn) |
| Project rules | no hijab · no flags/emblems/logos/real places · ends with one question to the viewer · silent version + lip movement on every line · times in Berlin time |

## 2. Story canon (locked — changes only with the user's approval)
- Secret research centre; medical on the surface, illegal human experiments underground. Virus destroys the nervous system and makes people aggressive.
- **Arin = SUBJECT 001.** 19, black centre-parted hair, dark eyes, small eyebrow scar, dark practical jacket and trousers. Not the creator of the virus — the first carrier who spread it outside the centre (Patient Zero).
- **Nika = SUBJECT 002.** Arin's sister, held inside; infection progresses; recognises Arin for part of the story.
- **Dr. Elena** — scientist in charge; knows Arin's past; hides the truth; morally complicated.
- **Sara** — survivor, suspicious of the centre, joins Arin's mission.
- **Mark** — security; knows more than he says; history with the centre.
- Supporting (defined by Claude, awaiting approval): **Sam** (survivor, causes the power failure), **Kaveh** (lucid infected researcher).
- Ending must be tragic, shocking, unpredictable, emotionally strong.

## 3. Open decisions (need the user)
| # | decision | options | status |
|---|---|---|---|
| D1 | **Chapter structure** (series uses the screenplay v1.0 scenes; chapter names matter only for titles) — two different structures were given | A) first brief: 1 THE LAST MESSAGE · 2 THE SAFE SHELTER · 3 THE RED DOOR · 4 THE LABORATORY TRUTH · 5 THE FALL OF THE CENTER · 6 MY SISTER · 7 THE LAST EXIT · 8 PATIENT ZERO (screenplay v0.1 is written to this) · B) master prompt: 1 THE FACILITY · 2 SUBJECT 001 · 3 THE FIRST OUTBREAK · 4 LOCKDOWN · 5 THE UNDERGROUND · 6 NO WAY OUT · 7 THE LAST EXPERIMENT · 8 THE ZOMBIE CENTER | **OPEN** |
| D2 | Render engine | user has only a phone → EEVEE on this server, 720p (measured ~20–37 s/frame) | **DECIDED** |
| D3 | Folder structure — two trees were given | keep everything under `blender/zombie_center/` using the master-prompt tree (00_PROJECT … 17_BACKUPS) | proposed |
| D4 | Screenplay story, ending and v1.0 additions | — | **APPROVED** |
| D5 | New cast separate from the permanent Tolo cast (keys `zc_arin`, …) | — | proposed |

## 4. Production phases (master-prompt order) and status
| # | phase | status | deliverables |
|---|---|---|---|
| 01 | Project setup | **DONE (awaiting approval)** | master .blend, collections, settings, test render (§5) |
| 02 | Character design | not started | 02_CHARACTER_BIBLE.md, sheets |
| 03 | Character modeling | not started | CHAR_*_MASTER.blend |
| 04 | Character rigging | feasibility tested only | Rigify rig per character |
| 05 | Facial rigging | not started | face rig + expression set |
| 06 | Human animation tests | not started | 07_ANIMATION_LIBRARY.md, tests |
| 07 | Zombie animation system | not started | Z1–Z7, ZOMBIE_ANIMATION_LIBRARY |
| 08 | Environment modeling | not started | 03_LOCATION_BIBLE.md, ENV_*.blend |
| 09 | Props and materials | not started | 04_PROP_LIST.md, PROP_*.blend |
| 10 | Lighting | not started | per-location rigs |
| 11 | Camera and cinematography | not started (brief received: CAM_POV / WIDE / MEDIUM / CLOSE / DETAIL / OTS / TRACK / STATIC / ORBIT) | 08_CAMERA_PLAN.md, 06_SHOT_LIST.csv |
| 12 | Scene production | not started | CHxx_SCxxx.blend, one scene at a time |
| 13 | VFX | not started | fog, blood, sparks, screens |
| 14 | Sound design | not started (brief received) | 09_SOUND_PLAN.md, AUDIO_ASSET_CHECKLIST.md |
| 15 | Editing | not started (brief received) | FINAL_EDIT_PLAN.md |
| 16 | Color grading | not started | — |
| 17 | Rendering | not started | 11_RENDER_PLAN.md, FINAL_RENDER_SETTINGS.md |
| 18 | Quality control | not started (brief received) | 12_QC_REPORT.md |
| 19 | Final export | not started | FINAL.mp4, SUBTITLES.srt, CREDITS.txt |
| — | Story (runs before 02) | **v1.0 DONE (awaiting approval)**: 64 scenes, 20-field format, 60:00 validated, no gap | 00_MASTER_BIBLE.md, 01_FULL_SCREENPLAY.md, 05_SCENE_BREAKDOWN.md, 10_CONTINUITY_LEDGER.md |

## 5. Files that exist (verified on disk)
| file | what |
|---|---|
| `docs/00_MASTER_BIBLE.md` | story bible v0.1 (canon, hidden backstory, reveal order, zombie types, night timeline, feasibility) |
| `docs/01_FULL_SCREENPLAY.md` | screenplay v1.0: 64 scenes, 20 fields each, 60:00 validated (structure A); v0.1 kept in `docs/versions/` |
| `docs/05_SCENE_BREAKDOWN.md` | one row per scene (64) |
| `docs/10_CONTINUITY_LEDGER.md` | cross-chapter facts + end state of all 64 scenes |
| `docs/PROJECT_SETTINGS.json` | project settings |
| `init_master.py` | script that builds the master project (re-runnable, never overwrites a version) |
| `blend/THE_ZOMBIE_CENTER_MASTER.blend` | master: 11 collections 00_MASTER…10_RENDER, 1920×1080, 24 fps, Cycles, test scene |
| `blend/versions/THE_ZOMBIE_CENTER_MASTER_v001.blend` | preserved version |
| `test/phase4_test_frame.png` | Cycles test frame (64 samples, denoised, 43 s on CPU) — inspected: correct |
Incomplete / in progress: none.

## 6. Technical reality (checked, not guessed)
**Claude ↔ Blender connection:** there is **no Blender MCP / live Blender session** connected. What does work:
Blender 5.3 as a Python module (`bpy`) inside this cloud container, run headless through `blender/cast/bpy.sh script.py`.
So Claude can: build and save .blend files, rig, animate, render stills and sequences, inspect renders as images,
mix audio (ffmpeg), make captions (Pillow + raqm, Vazirmatn), check sync (faster-whisper), time-stretch (rubberband).
Claude cannot: watch a live viewport, scrub the timeline interactively, or use a GPU.

| tool | state |
|---|---|
| bpy 5.3 + numpy (venv) | working |
| MPFB 2.0.18 + MakeHuman assets (CC0/CC-BY) | working (human 1.70 m built in test) |
| Rigify (via MPFB `rigify.human_toes`) | working: 1,090 bones, IK/FK, root, torso, foot, eye and jaw controls, generated in ~1 s |
| Mixamo FBX clips `blender/mocap/` | 44 clips; retargeting onto Rigify still to be built |
| ffmpeg 6.1, Pillow+raqm, faster-whisper, rubberband, libEGL | working |
| Hardware | 4 CPU cores, 15 GB RAM, **no GPU**; container is reclaimed when idle (work must be committed) |

**Render cost:** test frame 43 s (empty scene). Real film frames (people, hair, glass, fog) ≈ 3–10 min each on this CPU →
86,400 frames = months of rendering. This is decision D2.

**What the user must do:** approve phases; record voices (ElevenLabs); download extra Mixamo clips (crying, falling,
dying, grabbing, crawling, arguing, sitting down/standing up…); provide GPU rendering if Cycles is kept for the whole film;
optional: open the .blend files in desktop Blender to review.

## 7. Approved changes
- (user, via CLAUDE.md) Clear voices: Persian lines with eleven_multilingual_v2, loudness-matched, effects ducked ~13 dB under speech, final mix transcribed with faster-whisper before delivery; garbled lines regenerated.
- (user, via CLAUDE.md) Every sound is a real ElevenLabs sound effect, never synthesised — doors above all: one precise effect per action (material, size, distance, motion), separate clips for unlock / open / creak / slam / knock, placed on the exact frame; bad takes are regenerated.
- (user, via CLAUDE.md) **Branding on every frame of every delivered episode:** `overlay(img, title)` from `blender/brand/brand.py` in the post step — episode name top-right + Agetobudi round logo top-left. (Updated by the user: «ساخته شده توسط بلندر» / "Blender" is never shown on screen, also not on closing cards.)
- 2026-11-26 (user) **Render method for every episode:** split the render over new chats made with create_session (model **sonnet**), **~140 frames each**; each worker renders its range, encodes its piece as **mp4** and pushes it to its own branch (`claude/zc-ep<NN>-part-<k>`); this chat renders from the **start** of the episode and, after its own piece, keeps going into the following pieces so any failed worker's range is already covered; at the end all mp4 pieces are checked (frame count, no black/broken frames) and joined in order. (720p episode ≈ 7,200 frames ≈ 50 workers.)
- From CLAUDE.md (set in other chats, apply here too): voices AND sound effects from ElevenLabs (one designed voice per character, reused); logo + episode name in every episode (no «ساخته شده توسط بلندر» — removed by the user); long renders split over ~6 worker chats (`chain.sh A B` pattern, frames pushed to `claude/<film>-frames-a…f`); push notification + SendUserFile when an episode is finished. Render splitting makes 720p episodes ≈ 6–8 h wall-clock instead of ~40 h.
- 2026-11-26 (user): screenplay v1.0 additions approved (drawing in Arin's pocket, second drawing hint for Mark, music motifs, fevered man at the gate, route «۴» bus clue, merge fixes).
- 2026-11-26 (user): phone only; one episode every 2 days at 720p; YouTube release 19:00 Berlin; ElevenLabs connected for Claude to use; PERMANENT QUALITY LAW (§0).
- 2026-11-26 (user): format changes to a **series of 12 × ~5 min long-form episodes**, released one by one (`docs/SERIES_PLAN.md`). Release time, pace and visual style still open.

## 8. Current state (2026-11-27, update every session)
**EP01 in production.** Done: cast sheets (6 + 4 zombies), motion QC/foot lock, city set, SC001 scene script
(`episodes/ep01/sc001.py`, 7 shots, acting layer), Nika video scene (`episodes/ep01/sc002_video.py`: white room
`sets/nika_room.py`, selfie cam, forearm veins `zc_look.veins`, red-thread bracelet, cannula, lipsync), designed
voices (`audio/VOICES.md`: Arin, Nika, Mark), all 14 EP01 lines (`episodes/ep01/audio/voice/LINES.md`, whisper-checked),
SC001 sound effects (`episodes/ep01/audio/sfx/SFX.md`).
Fixed bugs (do not reintroduce): head look tracked the bone Y (crown) -> now `perform.face_axis`; hand-IK pole
parented to the upper arm (dependency cycle) -> clavicle; glossy eyes in bright rooms wash the iris out.
**Local machine limit:** EEVEE runs on CPU (llvmpipe); one SC001 frame ≈ 50–70 s even at 480x270 and a process
needs 5–6 GB — never run more than 2 Blender processes here (OOM kills). Previews and finals go to worker chats:
`tools/render_part.sh <scene.py> <preview|final> A B <outdir>` (setup + crash-restart), each worker pushes PNGs to
`claude/zc-ep01-prev-*` / `claude/zc-ep01-part-*`.
Workers running (2026-11-27 ~19:00 Berlin): SC001 preview a1 (1–179), a2 (181–359), b (361–719), c (721–1079).
**Next:** QC the SC001 preview (motion, hands, phone, face, cuts); SC002 scene (`sc002.py`: Arin behind the bus,
POV phone playing the video frames, scrub-back, the Driver Z6 stops far down the avenue and turns his head);
then SC003–SC005, captions, sound mix, branding, QC report, final render split over workers.

### EP01 final render (started 28 Nov 2026, 20:56 Berlin)
- Look: Cycles CPU 24 spp + OIDN, `ZC_FOG=0`, `finalize.py` (city: sky ×0.22, moon ×0.3, exposure −1.5; interiors −1.6).
- 23 sonnet worker chats, branches `claude/zc-ep01-final-01..23` (SC001 4 parts, SC002 6, SC003 2, SC004 4, SC005 7, ~270 frames each).
- 22:14 UTC: SC002 renders ~1.6 min/frame, so helpers 24–29 render the second half of each SC002 part.
- QC fix 23:55 UTC: SC001 bin bags moved out of the shambler path (she walked through one at f826–856); shot 5 (f505–888) re-rendered by workers 30–32, whose branches override 02–04 in collect (ascending order).
- QC fix 00:20 UTC: SC003 shot 11 (f3060–3252) new camera in front of Arin's face (old top camera: driver's shoulder covered 3/4 of the frame); re-rendered by workers 33–34.
- 30 Nov night shift: SC005 call cameras now follow his face (CALL_CUTS), flash exposure 2.5; SC005 577–648 + 937–1919 re-rendered by workers 35–41. SC004 opening (3253–3396) reuses SC003 shot-11 camera, re-render on 42–43.
  This chat also renders the SC005 call backwards; its new frames are kept in the scratchpad new5/ folder — copy them over out/sc005 AFTER collect_final.sh (collect writes old branches 20–23 first). SC004 opening: line-of-sight camera, workers 42–43.
- out/sc002_screen is no longer in git (750 MB once rebuilt): run `python3 episodes/ep01/sc002_screen.py` before SC002 renders or post. post.py composites these screens onto the rendered phone (the render shows a blank panel).
- Collect with `blender/zombie_center/tools/collect_final.sh` (prints missing frames per scene), then `post.py`.

### ▶ Resumed 30 Nov 00:00 Berlin, night shift (was paused 29 Nov 00:05; keep-alive trig_01Hc9izPeND9o2wmkwh2tMBU on until 09:00)
- All local renders stopped; all EP01 worker chats told to stop and push the frames they had.
- Hourly keep-alive task "ادامه‌ی بی‌وقفه‌ی ساخت…" (trig_01Hc9izPeND9o2wmkwh2tMBU) and check task trig_01CCBYjdQbe2pyp4RFiLuaAZ are DISABLED;
  re-enable the keep-alive with update_trigger when the user says to continue.
- To resume: `tools/collect_final.sh` (branches 01–34, later override earlier) shows what is missing.
- Open QC work: SC005 call shot split into cameras CAM5_S7a..e (code in sc005.py, NOT yet layout-tested) → then re-render
  SC005 577–648 (flash exposure 2.5) and 937–1919; SC004 opening (3253–~3310) must match the new SC003 shot 11 camera;
  SC001 505–888 (bag fix, workers 30–32) and SC003 3060–3252 (camera fix, 33–34) were in progress.
- Sound mix + whisper check done (QC_EP01.md §1).

### ✅ EP01 delivered — 30 Nov 2026, 07:30 Berlin
- `episodes/ep01/out/EP01/`: EP01_final.mp4 (captions + sound), EP01_nocaptions.mp4, EP01_silent.mp4, EP01_captions.srt —
  4:29.5, 1 s hook cover (sc004 f3300) + 8 s cold open + SC001–SC005. QC report: `episodes/ep01/QC_EP01.md`.
- Night-shift keep-alive task disabled after delivery. Worker chats archived.
- Lessons for EP02: build phone screens AFTER their video exists (or composite in post); test every camera with a
  line-of-sight check (ray_cast to the eyes) before the final render; worker containers restart — tell workers to
  push every ~15 frames and wake every ~15 min; one local render job is limited to 2 h in this chat.

### ▶ EP01 POV remake (30 Nov, from ~10:00 Berlin)
- `pov_cam.py`: camera = Arin's eyes (ahead 9 cm, smoothed head motion, up 85% world-Z), his hair/eyes/brows hidden from
  the camera; `GAZE` schedule per scene [(frame, target|None|"ahead", turn frames)]; `hook(sc, arin, OUT, gaze=, keep=)`
  in every scene: `ZC_POV=1` -> frames in `out/<scene>_pov`, `ZC_POVTEST=N` -> 480x270 test stills every N frames.
- SC002: phone screen in POV = post lays out/sc002_screen into the exact screen quad (`sc002_screen_quads.json`, made
  by `ZC_POV=1 ZC_QUADS=1 sc002.py`; REDO it whenever sc002 motion changes). Screens need out/sc002_video (local only).
- SC003/SC004 pin redone for POV: the Driver on all fours (zombie_running_crawl, speed 0.09) over his legs, head at his
  eye level; root placed by measurement (3 passes). SC005: arms bent, elbows down (pole_at), call gaze door<->TV.
- post.py: `ZC_POV=1` default -> POV frames, no character voices (effects still duck under the line windows),
  `EP01_line_sheet.md` (who/start/end/length per line, +1 s cover) for the user's own recording.
- Final render: worker branches `claude/zc-ep01-pov-NN`, collect with `tools/collect_pov.sh`.
- ✅ EP01 POV delivered 30 Nov ~21:20 Berlin: out/EP01/EP01_{final,nocaptions,silent}.mp4 (269.5 s, 1 s cover = Driver's
  face SC004 f3300), line sheet `episodes/ep01/EP01_line_sheet.md` (16 lines), QC `episodes/ep01/QC_EP01_POV.md`.
  Frames: branches claude/zc-ep01-pov-09..19 (SC002), 32–39 (SC001), 40–51 (SC005), 52–63 (SC003/SC004, new camera;
  20–31 and 01–08 are older and overridden). Next: when the user sends his recordings, cut per line, place at the
  sheet's start times, loudnorm −16, mix over EP01_mix.wav (effects already duck there), mux onto nocaptions/silent.
