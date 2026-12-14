"""Hook source without captions (so the big title is clean), then rebuild the delivered mp4s."""
import os, sys, subprocess
import post as P
import captions as C
sys.path.insert(0, "../brand"); import brand
from multiprocessing import Pool
D = os.path.join(P.TMP, "hook"); os.makedirs(D, exist_ok=True)
i0 = int(round(C.HOOK * P.FPS)); n = int(4 * P.FPS) + 2
P.caption = lambda img, t: None
def one(k):
    P.frame_img(i0 + k).save(os.path.join(D, f"h_{k:04d}.jpg"), quality=92)
if __name__ == "__main__":
    with Pool(os.cpu_count()) as p: p.map(one, range(n))
    for k in ("silent", "sfx", "final"):
        body = os.path.join(P.OUT, f"body_{k}.mp4")
        if not os.path.exists(body): continue
        src = os.path.join(P.TMP, f"hooksrc_{k}.mp4")
        a = ["-ss", str(C.HOOK), "-i", body, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-shortest"] if k != "silent" else []
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(P.FPS), "-i", os.path.join(D, "h_%04d.jpg")] + a +
                       ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", src], check=True)
        brand.prepend_hook(body, 0.0, os.path.join(P.OUT, f"necklace_{k}.mp4"), C.TITLE, "گردنبندم کو؟!", hook_src=src)
        print(k)
