# QC — EP01 POV remake (30 Nov 2026)

Style law §0b: POV only (Arin's eyes), no character voices (the user records them), ambience + real ElevenLabs effects only.

| # | Check | Result |
|---|---|---|
| 1 | Every frame from Arin's eyes | PASS — one POV camera per scene (`pov_cam.py`); the SC005 memory flash keeps its own shot (a memory) |
| 2 | His own head never in view | PASS after fixes — camera in front of the FACE (eyes turn, skull stays), near clip 8 cm, gaze ≤ 50° from the face in SC005; SC001/SC003/SC004 re-rendered with the new camera |
| 3 | Line of sight | PASS — gaze lifts automatically when his own body blocks the look (ray cast per sample) |
| 4 | Natural motion | Fixed: Driver pin (on all fours over his legs, face at his eye level, placed by measurement); SC005 opening (walks in, pushes the shelf with his hands on it, looks at the door); bandaging hands near the body, elbows down; call on speaker, nervous stance (the pacing clip swung his arm across his eyes); SC002 thumbs on the phone edges |
| 5 | Phone screen readable | PASS — post lays Nika's video into the exact screen quad per frame, fingers stay in front |
| 6 | Frames complete / black frames | 6251/6251 present; 17 near-black frames are real night darkness (beside a car, crawling at the ground, looking at the night sky), kept |
| 7 | No character voices in the mix | PASS — speech bus muted; effects still duck −13 dB inside every line window |
| 8 | Line sheet | `out/EP01/EP01_line_sheet.md` — 16 lines, who / start / end / length, +1 s cover included |
| 9 | Branding + hook cover | logo top-left, title top-right on every frame; 1 s cover = the Driver's face over him (SC004 f3300) |

Minor, kept: brief views of his own shoulder/jacket when lying or crawling (natural in POV); hands on the SC002 phone look a little blocky.
