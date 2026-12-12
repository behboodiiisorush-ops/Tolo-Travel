"""Delivery sample in the «مدرسه‌ی گروگان‌ها» look: graded + fisheye + captions -> out/sample_pp.png"""
import subprocess
from PIL import Image
from grade import grade
import sample as S

def prep(src, dst):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf",
                    "scale=1080:1920:flags=lanczos,lenscorrection=k1=0.18:k2=0.04:i=bilinear", dst], check=True)
    return grade(Image.open(dst), 1)

a = prep("out/pp_me.png", "out/_a.png")
b = prep("out/pp_mom.png", "out/_b.png")
S.cap(a, [("مامان...", S.W), ("خوابم", S.W), ("نمی‌بره", S.Y)])
S.cap(b, [("باشه", S.W), ("عزیزم،", S.W), ("الان", S.W), ("برات", S.W), ("میارم", S.Y)])
S.label(a, "از چشم من", (40, 60, 120))
S.label(b, "از چشم مامان", (120, 90, 50))
c = Image.new("RGB", (2200, 1920))
c.paste(a, (0, 0)); c.paste(b, (1120, 0))
c.save("out/sample_pp.png")
c.resize((1100, 960)).save("out/sample_pp_small.png")
