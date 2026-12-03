"""«روپایی»: frames rendered on twos -> 24 fps, upscale to 1080x1920, channel branding on every frame (brand.overlay:
logo top-left, film name top-right).   python3 post.py -> out/keepy_uppy_sfx.mp4 (effects), out/keepy_uppy_silent.mp4"""
import os, shutil, subprocess, sys
from multiprocessing import Pool
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from brand import overlay  # noqa: E402
FILM = "روپایی"
FPS, W, H, END = 24, 1080, 1920, 12.5
FR, TMP, OUT = (os.path.join(HERE, d) for d in ("frames", "post_tmp", "out"))


def job(i):
    src = os.path.join(FR, f"f_{i if i % 2 else i - 1:04d}.png")   # on twos: frame i shows the odd frame at or before it
    img = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    overlay(img, FILM).save(os.path.join(TMP, f"c_{i:05d}.jpg"), quality=94)


if __name__ == "__main__":
    n = int(END * FPS)
    missing = [f for f in range(1, n + 1, 2) if not os.path.getsize(os.path.join(FR, f"f_{f:04d}.png"))]
    assert not missing, missing
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    with Pool(os.cpu_count()) as p:
        p.map(job, range(1, n + 1))
    silent, sfx = os.path.join(OUT, "keepy_uppy_silent.mp4"), os.path.join(OUT, "keepy_uppy_sfx.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", "1", "-i",
                    os.path.join(TMP, "c_%05d.jpg"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                    "-movflags", "+faststart", silent], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", os.path.join(OUT, "sfx.wav"), "-map", "0:v",
                    "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", sfx], check=True)
    print(silent, sfx, sep="\n")
