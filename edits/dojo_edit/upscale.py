"""Real-ESRGAN (realesr-general-x4v3, ONNX/CPU) on every source frame the edit uses -> cache/<clip>_<idx>.jpg (1440x2560)."""
import sys, os, cv2, time
sys.path.insert(0, '/home/user/models/esr')
from up import up
from timeline import needed
os.makedirs('cache', exist_ok=True)
need = needed()
clips = {}
def frames(c):
    if c not in clips:
        cap = cv2.VideoCapture(f'src/{c}.mp4'); L = []
        while True:
            ok, f = cap.read()
            if not ok: break
            L.append(f)
        clips[c] = L
    return clips[c]
t0 = time.time(); done = 0
for c, i in need:
    p = f'cache/{c}_{i:04d}.jpg'
    if os.path.exists(p): continue
    F = frames(c); f = F[min(i, len(F) - 1)]
    cv2.imwrite(p, up(f), [cv2.IMWRITE_JPEG_QUALITY, 94])
    done += 1
    if done % 20 == 0: print(done, len(need), f'{time.time()-t0:.0f}s', flush=True)
print('DONE', done, f'{time.time()-t0:.0f}s')
