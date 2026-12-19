"""Real-ESRGAN x4 on extra raw karate frames (30 fps) -> cache/K_<frame>.jpg"""
import sys, os, cv2, time
sys.path.insert(0, '/home/user/models/esr'); from up import up
want = set(list(range(850, 882)) + list(range(1306, 1342)))
cap = cv2.VideoCapture('../punch_power/src/karate.mov'); i = 0; t0 = time.time(); n = 0
while True:
    ok, f = cap.read()
    if not ok or i > max(want): break
    if i in want and not os.path.exists(f'cache/K_{i:04d}.jpg'):
        cv2.imwrite(f'cache/K_{i:04d}.jpg', up(f), [cv2.IMWRITE_JPEG_QUALITY, 94]); n += 1
    i += 1
print('DONE', n, time.time() - t0)
