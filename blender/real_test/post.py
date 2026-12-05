"""Post for the realistic test: film look (gentle grade, grain, vignette), branding, ElevenLabs rain + footsteps.
    python3 post.py -> out/real_test.mp4"""
import os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from brand import overlay  # noqa: E402
FPS, N = 24, 120
TMP, OUT = os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
os.makedirs(TMP, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
H, W = 720, 1280
yy, xx = np.mgrid[0:H, 0:W]
vig = 1.0 - 0.35 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2
for i in range(N):
    a = np.asarray(Image.open(os.path.join(HERE, "frames", f"f_{i + 1:04d}.png")).convert("RGB")).astype(np.float32) / 255
    a = a * vig[..., None]
    a = np.clip((a - 0.5) * 1.05 + 0.5, 0, 1)                       # a touch of contrast
    a[..., 2] = a[..., 2] * 0.97 + 0.02                              # lift the shadows slightly cool
    a = a + rng.normal(0, 0.018, a.shape[:2])[..., None]             # film grain
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((1920, 1080), Image.LANCZOS)
    overlay(img, "آزمایش واقعی", i / FPS)
    img.save(os.path.join(TMP, f"p_{i:04d}.jpg"), quality=94)
sfx = os.path.join(HERE, "sfx")
mix = os.path.join(TMP, "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(sfx, "rain_cobble.mp3"), "-i", os.path.join(sfx, "steps_wet.mp3"),
                "-filter_complex",
                "[0]atrim=2:7.5,asetpts=N/SR/TB,volume=0.8[r];[1]atrim=0:5.5,asetpts=N/SR/TB,volume=0.9[s];"
                "[r][s]amix=inputs=2:normalize=0,afade=t=in:d=0.4,afade=t=out:st=4.6:d=0.4,loudnorm=I=-18:TP=-1.5",
                "-ar", "48000", mix], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(TMP, "p_%04d.jpg"), "-i", mix,
                "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                "-movflags", "+faststart", os.path.join(OUT, "real_test.mp4")], check=True)
print("ok")
