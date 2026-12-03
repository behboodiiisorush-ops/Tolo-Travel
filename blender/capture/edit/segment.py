"""Person mattes for every frame of every shot: u2net_human_seg (clean body edges) united with isnet-general-use
(keeps what the person holds, e.g. the phone) inside the person's box -> mask/<shot>/f_XXXX.png (8-bit)."""
import os, sys, glob
import numpy as np
from PIL import Image
from rembg import new_session, remove
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import SHOTS
human = new_session("u2net_human_seg")
gen = new_session("isnet-general-use")
only = sys.argv[1:]
for name, *_ in SHOTS:
    if only and name not in only:
        continue
    os.makedirs(f"mask/{name}", exist_ok=True)
    for f in sorted(glob.glob(f"src/{name}/f_*.jpg")):
        out = f"mask/{name}/" + os.path.basename(f).replace(".jpg", ".png")
        if os.path.exists(out):
            continue
        im = Image.open(f).convert("RGB")
        small = im.resize((540, 960))
        a = np.asarray(remove(small, session=human, only_mask=True), dtype=np.float32)
        b = np.asarray(remove(small, session=gen, only_mask=True), dtype=np.float32)
        ys, xs = np.where(a > 128)
        if len(xs):
            x0, x1 = max(0, xs.min() - 60), min(540, xs.max() + 60)
            y0, y1 = max(0, ys.min() - 60), min(960, ys.max() + 60)
            box = np.zeros_like(a)
            box[y0:y1, x0:x1] = 1
            m = np.maximum(a, b * box)
        else:
            m = a
        Image.fromarray(m.clip(0, 255).astype(np.uint8)).save(out)
    print(name, "done", flush=True)
