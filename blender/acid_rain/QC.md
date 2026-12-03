# «باران» — QC (3 Dec 2026)

- Frames: all 1585 story frames present (Cycles 32 spp, 1080×1920, 24 fps), rendered across 8 worker chats + this chat.
- Videos (76.0 s each = 1 s hook cover + 4 s hook + 66 s story + 5 s question card):
  `baran.mp4` (user's voices + ElevenLabs effects + captions), `baran_sfx.mp4` (effects only), `baran_silent.mp4` (captions, no sound), `baran_clean.mp4` (no captions, no sound).
- Branding on every frame (logo top-left, «باران» top-right); hook cover = frame 1273 with title + «یه دکمه… یه انتخاب».
- Voices: the user's own ElevenLabs take (Sara), used unchanged — only cut into 16 lines (10 ms fades). Captions follow the real line timings (voice/placed.json).
- Mix: effects ducked under every line; speech sits 10–18 dB above effects in every line window.
- faster-whisper (small, fa) on baran.mp4 recognises 15 of 16 lines; the last whispered line «برفی هم می‌ترسه…» is soft by design (12 dB over the bed).
- Montage spot check: cover, flashback text, street, rain, man, shutter, Lena behind the mesh, woman, button, question card — no artefacts seen.
