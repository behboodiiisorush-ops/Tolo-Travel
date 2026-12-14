# «یخ‌زدگی» post: frames -> branded video, ElevenLabs sound mix, 4 s hook in front.  (system python3)
# usage: python3 post_freeze.py
import os, sys, subprocess, glob
from multiprocessing import Pool
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
import brand
TITLE = "یخ‌زدگی"; FPS = 24; END = 40.0; FADE = 39.0
FR = os.path.join(HERE, "frames", "freeze"); TMP = os.path.join(HERE, "frames", "freeze_post"); OUT = os.path.join(HERE, "out")
SFX = os.path.join(HERE, "sfx")

def frame(i):
    dst = os.path.join(TMP, f"c_{i:04d}.jpg")
    if os.path.exists(dst): return
    im = Image.open(os.path.join(FR, f"f_{i:04d}.png")).convert("RGB")
    t = (i - 1) / FPS
    if t > FADE: im = Image.eval(im, lambda v, k=max(0.0, 1 - (t - FADE) / (END - FADE - 1 / FPS)): int(v * k))
    brand.overlay(im, TITLE)
    im.save(dst + ".tmp.jpg", quality=93); os.replace(dst + ".tmp.jpg", dst)

def mix(path):
    # (file, start s, gain dB, trim length or None)
    ev = [("amb.mp3", 0.0, -16, 15.8), ("phone.mp3", 8.3, -4, None), ("gasp.mp3", 12.3, -6, None),
          ("hit.mp3", 13.7, -5, None), ("wind.mp3", 15.0, -9, None), ("run.mp3", 19.0, -5, None),
          ("land.mp3", 21.65, -4, None), ("pant_long.mp3", 22.8, -6, 3.2), ("wind.mp3", 21.9, -16, 1.6),
          # inside the shop: the door slides shut, room tone, Ash shivers, hums instead of words, the basement
          ("door_slide.mp3", 22.45, -6, None), ("shop_amb.mp3", 22.6, -19, None), ("shiver.mp3", 24.2, -9, None),
          ("shiver.mp3", 30.1, -15, None), ("hum_q.mp3", 27.3, -3, None), ("hum_ash.mp3", 29.5, -3, None),
          ("hum_no.mp3", 31.0, -3, None), ("knocks.mp3", 32.6, -3, None), ("hum_urgent.mp3", 34.0, -2, None),
          ("scrape.mp3", 35.0, -5, None), ("groan.mp3", 36.3, -4, None), ("thud.mp3", 38.5, -2, None)]
    for k, tf in enumerate([15.6, 16.1, 16.5, 17.0, 17.3, 17.6, 18.0]):
        ev.append(("ice1.mp3" if k % 2 == 0 else "ice2.mp3", tf - 0.05, -3 - k * 0.6, None))
    cmd = ["ffmpeg", "-v", "error", "-y"]; fc = []
    for i, (f, t, g, L) in enumerate(ev):
        cmd += ["-i", os.path.join(SFX, f)]
        tr = f"atrim=0:{L},afade=t=out:st={L - 0.8}:d=0.8," if L else ""
        fc.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,{tr}volume={g}dB,adelay={int(t * 1000)}|{int(t * 1000)}[a{i}]")
    fc.append("".join(f"[a{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev)}:normalize=0,atrim=0:{END},afade=t=out:st={END - 0.6}:d=0.6,"
              f"loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    subprocess.run(cmd + ["-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", path], check=True)

def main():
    os.makedirs(TMP, exist_ok=True)
    n = len(glob.glob(os.path.join(FR, "f_*.png"))); need = int(END * FPS)
    assert n >= need, f"only {n} of {need} frames"
    with Pool(os.cpu_count()) as p: p.map(frame, range(1, need + 1), chunksize=8)
    silent_body = os.path.join(TMP, "body_silent.mp4"); body = os.path.join(TMP, "body.mp4")
    wav = os.path.join(TMP, "mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(TMP, "c_%04d.jpg"),
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", silent_body], check=True)
    mix(wav)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent_body, "-i", wav, "-af", "apad", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", body], check=True)
    brand.prepend_hook(body, 15.4, os.path.join(OUT, "yakhzadegi_final.mp4"), TITLE)
    brand.prepend_hook(silent_body, 15.4, os.path.join(OUT, "yakhzadegi_silent.mp4"), TITLE)
    print("done")

if __name__ == "__main__":
    main()
