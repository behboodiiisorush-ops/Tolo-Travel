# EP01 QC report — «مرکز زامبی‌ها · قسمت ۱»

Final: `out/EP01/EP01_final.mp4` (captions + sound), `EP01_nocaptions.mp4`, `EP01_silent.mp4` — 1280×720, 24 fps,
4:29.5 (1 s hook cover + 8 s cold-open hook + SC001–SC005). Rendered 28–30 Nov 2026 (Cycles CPU 24 spp + OIDN).

## 1. Voices clear — PASS
- faster-whisper (small, fa) on every line in the final mp4: all lines readable. Weakest: «نیکا؟» (0.55 s, heard «نکار») and
  «آخ —!» (a cry). Both have captions.
- Speech over effects in every line window: 12.8 … 50.9 dB (rule ≥ 10 dB). Mix loudnorm I=−16, effects ducked ≈13 dB.
- Cast: Arin = Mard, Nika = Rashnow, Mark = Wagon-Rahim (light voice changer), operator = Wagon-Mom; eleven_multilingual_v2.

## 2. Lip sync / caption timing — PASS
- Lines placed on the lip-sync windows; captions follow the real line lengths; SRT shifted +1 s for the hook cover.

## 3. Night look — PASS
- City: sky ×0.22, moon ×0.3, exposure −1.5; street lamps make pools of light; interiors −1.6. Readable, consistent.

## 4. Motion / contact — FIXED
- SC001: the shambler walked through a bin bag (f826–856) → bags kept 1.6 m clear of her path; shot f505–888 re-rendered.

## 5. Framing — FIXED (4 shots)
- SC003 last shot (f3060–3252): the driver's shoulder covered ¾ of the frame → camera in front of Arin's face.
- SC004 opening (f3253–3396): camera chosen by clear line of sight to Arin's eyes (eyes over the driver's shoulder).
- SC004 shot 3 (f3589–3708): camera behind a car wheel, 5 s of black → line-of-sight camera behind Arin's head, the
  driver standing then running off.
- SC005 phone call (f937–1848): one 38 s dolly started inside the drawer cabinet (11 s black) then showed the back of
  his head → cuts chosen from where his face points (≥ 2 s each), aim follows his eyes.

## 6. Story-critical image — FIXED
- SC002: the phone screen rendered as a blank light panel (screens built before Nika's video existed; emissive screen
  over-exposed) → in post the real player screen with Nika's video is laid onto the screen (thumbs stay in front);
  the extreme close-ups cut to the screen itself.

## 7. Memory flash — PASS (minor)
- SC005 f577–648: exposure lowered (3.2 → 2.5); a child's hand in white light reads. The second, smaller hand is
  barely visible — kept (3 s dream insert).

## 8. Branding / rules — PASS
- Logo top-left, «مرکز زامبی‌ها · قسمت ۱» top-right on every frame; no Blender credit; no hijab, flags or real places.
- 1 s hook cover (Arin's eyes over the driver's shoulder, title) with a real ElevenLabs hit, on all three versions.

## 9. Known minor issues (kept)
- Arin's thumbs carry dark dirt patches in the SC002 phone shots (texture); reads as grime.
- SC004 f3541–3580: the driver's body passes close to the lens as he rises (≈1.5 s).
- A few call frames catch Arin mid-turn (3/4 back) for under 1 s.

## 10. Versions — PASS
- With captions + sound, without captions, without sound (captions burned in).
