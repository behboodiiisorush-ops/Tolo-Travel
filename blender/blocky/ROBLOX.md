# Blocky film in Roblox Studio — handoff

The user has Roblox Studio on a Windows laptop (German UI, places «soso» and «Unbenannte…»).
Plan: Claude Desktop on that laptop + the official Roblox Studio MCP (github.com/Roblox/studio-rust-mcp-server),
so Claude builds the scene inside Studio. Same test also exists in Blender here (`test_ears.py`, `city.py`, `faces.py`).

## 5-second test «گوش‌های آرین» (vertical 9:16, 30 fps, 150 frames)
- A sunny blocky city street: road, checker sidewalk, benches, lamps, trees, colourful shops with striped awnings,
  pitched-roof houses, towers, a red block car. No logos, flags or real-place signs; no Roblox name in the video.
- Arian: blocky R6-style body, slate-blue polo, jeans, white shoes, black hair block, cookie crumbs on face and shirt.
- Camera = the eyes of «من» (first person), my hand holding an empty white plate with crumbs at bottom right.
- 0–2.5 s: close-up on his face; flat 2D face decals swap: sly smirk ↔ talking (he lies «من؟ من اصلاً شیرینی‌ها رو نخوردم!»),
  arms shrug, head tilts innocently.
- 2.5 s: his ears shoot up (stretch ~7×, overshoot, wobble — BOING); face → shock (big eyes, O mouth);
  hard cut to a wider shot; he grabs his head; my hand drops.
- Post: bold white captions with black outline, one word yellow (Vazirmatn): «من؟» → «اصلاً نخوردم!» → «گوشاش!»;
  ElevenLabs city ambience + boing (`sfx/`), `post.py` assembles; also keep a version without sound.
