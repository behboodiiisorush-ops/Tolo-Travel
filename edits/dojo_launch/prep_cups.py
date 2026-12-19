"""For each trophy clip: sharpest frame -> Real-ESRGAN x4 -> rembg cutout -> src/cupN_cut.png"""
import sys, cv2, numpy as np
sys.path.insert(0, '/home/user/models/esr'); from up import up
from rembg import remove, new_session
from PIL import Image
sess = new_session('isnet-general-use')
LIMIT = {3: 20}          # cup3: camera moves away after ~0.7 s
for n in [int(a) for a in sys.argv[1:]]:
    cap = cv2.VideoCapture(f'src/cup{n}.mov'); best = (0, None, 0); i = 0
    while True:
        ok, f = cap.read()
        if not ok or i >= LIMIT.get(n, 10 ** 6): break
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        v = cv2.Laplacian(g[40:500, 60:300], cv2.CV_64F).var()
        if v > best[0]: best = (v, f, i)
        i += 1
    u = up(best[1]); cv2.imwrite(f'src/cup{n}_up.png', u)
    out = remove(Image.fromarray(u[..., ::-1]), session=sess); out.save(f'src/cup{n}_cut.png')
    a = np.asarray(out)[..., 3]; ys, xs = np.where(a > 128)
    print(n, 'frame', best[2], 'bbox', xs.min(), xs.max(), ys.min(), ys.max(), flush=True)
