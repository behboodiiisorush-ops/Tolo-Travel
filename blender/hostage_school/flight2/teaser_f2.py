"""Teaser Short (2 moments, < 1 min) of «پرواز بی‌بازگشت ۲»: the most exciting minute of out/f_short.mp4 (the asphalt runway, the night radio,
Bardia) cut before the black, then a card «ادامه‌اش رو توی پست لطفاً ببینید». -> out/f2_teaser.mp4"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from post_f2 import font, TITLE, FPS, OUT  # noqa: E402
from brand import overlay  # noqa: E402
# two of the best moments (the user, 2026-12-07: «از یک دقیقه کمترش کن، دوتا جای جذابش رو کات کن»):
# the sand turns out to be asphalt (a runway!) -> the night: the lamp on the hill, the radio, Bardia at the end
SEGS = [(66.0, 90.5), (128.6, 157.0)]
CARD = 3.6
A, B = SEGS[0][0], SEGS[-1][1]
VW, VH = 1080, 1920
TMP = os.path.join(HERE, "teaser_tmp")


def card(t):
    img = Image.new("RGB", (VW, VH))
    d = ImageDraw.Draw(img)
    al = min(1.0, t / 0.4)
    c = int(255 * al)
    for k, (txt, size, col) in enumerate([("ادامه‌اش رو", 96, (c, c, c)),
                                          ("توی پست لطفاً ببینید", 96, (c, c, c)),
                                          ("👇 پرواز بی‌بازگشت — نسخه‌ی کامل", 54, (c, int(c * 0.82), 0))]):
        y = VH // 2 - 160 + k * 150 + (40 if k == 2 else 0)
        d.text((VW // 2, y), txt.replace("👇 ", ""), font=font(size), fill=col, anchor="mm", direction="rtl",
               language="fa", stroke_width=int(7 * al), stroke_fill=(0, 0, 0))
    # a small down arrow under the last line
    x, y = VW // 2, VH // 2 + 300
    d.polygon([(x - 40, y), (x + 40, y), (x, y + 50)], fill=(c, int(c * 0.82), 0))
    overlay(img, TITLE, sum(b - a for a, b in SEGS) + t)
    return img


def main():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    for i in range(int(CARD * FPS)):
        card(i / FPS).save(os.path.join(TMP, f"k_{i:04d}.png"))
    clips, crd = [], os.path.join(TMP, "card.mp4")
    for k, (a, b) in enumerate(SEGS):
        c = os.path.join(TMP, f"clip{k}.mp4")
        d = b - a
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", os.path.join(OUT, "f2_short.mp4"), "-t", str(d),
                        "-vf", f"fade=t=in:d=0.12,fade=t=out:st={d - 0.12}:d=0.12" if k else f"fade=t=out:st={d - 0.12}:d=0.12",
                        "-af", f"afade=t=in:d=0.12,afade=t=out:st={d - 0.12}:d=0.12", "-c:v", "libx264", "-crf", "20",
                        "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", c], check=True)
        clips.append(c)
    d = sum(b - a for a, b in SEGS)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(TMP, "k_%04d.png"),
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(CARD), "-c:v", "libx264", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", crd], check=True)
    lst = os.path.join(TMP, "list.txt")
    open(lst, "w").write("".join(f"file '{c}'\n" for c in clips + [crd]))
    out = os.path.join(OUT, "f2_teaser.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", out], check=True)
    shutil.rmtree(TMP, ignore_errors=True)
    print(out)


if __name__ == "__main__":
    main()
