"""Make a «blocky-3d-story-video» studio work in Persian (run once on a fresh studio; safe to run again).
    python3 tools/blocky_persian.py blocky-studio
- captions: Vazirmatn Bold (blender/fonts), right-to-left, keeps the zero-width non-joiner (نیم‌فاصله)
- align.py: whisper language from ALIGN_LANG (default fa), Persian letters kept when matching words, model ALIGN_MODEL
- renders use the machine's own headless Chromium when remotion.media is unreachable (see lab/lessons.md)"""
import os, re, shutil, sys
S = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "blocky-studio")
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def patch(path, pairs):
    p = os.path.join(S, path); t = open(p, encoding="utf-8").read(); o = t
    for a, b in pairs:
        if b in t:
            continue
        if a not in t:
            raise SystemExit(f"{path}: cannot find {a[:60]!r}")
        t = t.replace(a, b, 1)
    if t != o:
        open(p, "w", encoding="utf-8").write(t); print("patched", path)


for f in ("Vazirmatn-FD-ExtraBold.ttf",):
    src = os.path.join(R, "blender", "fonts", f)
    if os.path.exists(src):
        shutil.copy(src, os.path.join(S, "public", "fonts", f))
patch("src/remotion/Captions.tsx", [
    ('staticFile("fonts/Poppins-Bold.ttf")', 'staticFile("fonts/Vazirmatn-FD-ExtraBold.ttf")'),
    ('position: "absolute", left: 0, width, textAlign: "center",', 'position: "absolute", left: 0, width, textAlign: "center", direction: "rtl",'),
    ("replace(/[^\\p{L}\\p{N}'’-]/gu, \"\")", "replace(/[^\\p{L}\\p{M}\\p{N}\\u200c'’-]/gu, \"\")"),
])
patch("scripts/build-video.ts", [
    ("spoken.replace(/[^\\p{L}\\p{N}'’-]/gu, \"\")", "spoken.replace(/[^\\p{L}\\p{M}\\p{N}\\u200c'’-]/gu, \"\")"),
])
patch("scripts/align.py", [
    ("import sys, json, re, subprocess, difflib", "import sys, os, json, re, subprocess, difflib"),
    ('WhisperModel("small", device="cpu", compute_type="int8").transcribe(audio, word_timestamps=True, vad_filter=False, language="en")',
     'WhisperModel(os.environ.get("ALIGN_MODEL", "small"), device="cpu", compute_type="int8").transcribe(audio, word_timestamps=True, vad_filter=False, language=os.environ.get("ALIGN_LANG", "fa"))'),
    ('norm = lambda s: re.sub(r"[^a-z0-9\']", "", s.lower().replace("’", "\'"))',
     'norm = lambda s: re.sub(r"[^\\w\']", "", s.lower().replace("’", "\'").replace("\\u200c", "").replace("ي", "ی").replace("ك", "ک"))'),
])
patch("src/engine/programs/reel.ts", [
    ("const SAMPLES = 8;", "const SAMPLES = Number(process.env.REMOTION_BLUR_SAMPLES ?? 8);"),
])
L = os.path.join(S, "lab", "lessons.md")
note = """
## Persian channel (Tolo Travel, 13 Dec 2026) — overrides the English defaults
- Everything the viewer reads or hears is Persian: titles, script, captions. Captions use Vazirmatn Bold, right-to-left
  (tools/blocky_persian.py). Caption rules for Persian: no lower-casing matters; keep نیم‌فاصله inside words.
- `script_check.py` measures against the English samples: use it only for structure and length; Persian scripts are
  ~330–380 words for 2 minutes (Persian narration is slower per word). Write original Persian worlds, never translate the samples.
- Voice-over: ElevenLabs, ONLY a voice from blender/voice_previews/VOICES.md (the user picks it). Align with
  `ALIGN_LANG=fa .venv/bin/python scripts/align.py ...` (ALIGN_MODEL=medium if many words are interpolated).
- Word times: ElevenLabs returns word timestamps with each generation; strip the [tags] and use them as words.json
  (a word right after a tag gets a near-zero length: start it at the tag's start). Effects too come from ElevenLabs (sfx/el_*.wav).
- Python here is `.venv/bin/python` (Linux), not `.venv/Scripts/python`.
- Remotion cannot download its browser here (remotion.media is blocked): add
  `--browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`
  to every `npx remotion still/render` command.
- This machine has no GPU (SwiftShader): the default supersampling (scale 2) x 8 motion-blur samples costs ~20 s a frame.
  Put `"scale": 1` in final.json and render with `REMOTION_BLUR_SAMPLES=3 ... --concurrency=4`: about 1 frame a second.
- mix_audio.py without `--music` synthesises a pad: always pass an ElevenLabs music file (`--music sfx/el_music_*.wav`).
- Channel rules still hold: no hijab, no flags, emblems or logos, nothing tied to a real place; brand overlay
  (blender/brand/brand.py `overlay` + `prepend_hook`) on the delivered video; also deliver a version without sound.
"""
t = open(L, encoding="utf-8").read()
if "Persian channel" not in t or "REMOTION_BLUR_SAMPLES" not in t:
    t = t.split("\n## Persian channel")[0]
    open(L, "w", encoding="utf-8").write(t)
    open(L, "a", encoding="utf-8").write(note); print("lessons.md: Persian notes added")
