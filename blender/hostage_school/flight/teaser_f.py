"""Teaser Short of «پرواز بی‌بازگشت»: the most exciting minute of out/f_short.mp4 (the fight, the dive, the masks,
the brace) cut just before the impact, then a card «لطفاً ادامه‌اش رو داخل کانال ببینید». -> out/f_teaser.mp4"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from post_f import font, TITLE, FPS, OUT  # noqa: E402
from brand import overlay  # noqa: E402
A, B, CARD = 109.6, 165.2, 4.0          # cut before the white flash of the impact (165.43)
VW, VH = 1080, 1920
TMP = os.path.join(HERE, "teaser_tmp")


def card(t):
    img = Image.new("RGB", (VW, VH))
    d = ImageDraw.Draw(img)
    al = min(1.0, t / 0.4)
    c = int(255 * al)
    for k, (txt, size, col) in enumerate([("لطفاً ادامه‌اش رو", 96, (c, c, c)),
                                          ("داخل کانال ببینید", 96, (c, c, c)),
                                          ("👇 پرواز بی‌بازگشت — نسخه‌ی کامل", 54, (c, int(c * 0.82), 0))]):
        y = VH // 2 - 160 + k * 150 + (40 if k == 2 else 0)
        d.text((VW // 2, y), txt.replace("👇 ", ""), font=font(size), fill=col, anchor="mm", direction="rtl",
               language="fa", stroke_width=int(7 * al), stroke_fill=(0, 0, 0))
    # a small down arrow under the last line
    x, y = VW // 2, VH // 2 + 300
    d.polygon([(x - 40, y), (x + 40, y), (x, y + 50)], fill=(c, int(c * 0.82), 0))
    overlay(img, TITLE, B - A + t)
    return img


def main():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    for i in range(int(CARD * FPS)):
        card(i / FPS).save(os.path.join(TMP, f"k_{i:04d}.png"))
    clip, crd = os.path.join(TMP, "clip.mp4"), os.path.join(TMP, "card.mp4")
    d = B - A
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(A), "-i", os.path.join(OUT, "f_short.mp4"), "-t", str(d),
                    "-af", f"afade=t=in:d=0.15,afade=t=out:st={d - 0.12}:d=0.12", "-c:v", "libx264", "-crf", "20",
                    "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", clip], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(TMP, "k_%04d.png"),
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(CARD), "-c:v", "libx264", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", crd], check=True)
    lst = os.path.join(TMP, "list.txt")
    open(lst, "w").write(f"file '{clip}'\nfile '{crd}'\n")
    out = os.path.join(OUT, "f_teaser.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", out], check=True)
    shutil.rmtree(TMP, ignore_errors=True)
    print(out)


if __name__ == "__main__":
    main()
