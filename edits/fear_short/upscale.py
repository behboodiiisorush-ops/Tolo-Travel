# Real-ESRGAN x4 of the used source frames -> cache/up/NNNN.jpg (1440x2560)
import cv2, numpy as np, sys, os
sys.path.insert(0, '/home/user/models/esr'); from up import up
A, B = 22, 466
part, n = int(sys.argv[1]), int(sys.argv[2])
cap = cv2.VideoCapture('src/clip.mp4'); i = -1
while True:
    ok, f = cap.read(); i += 1
    if not ok or i > B: break
    if i < A or (i - A) % n != part: continue
    p = f'cache/up/{i:04d}.jpg'
    if not os.path.exists(p): cv2.imwrite(p, up(f), [cv2.IMWRITE_JPEG_QUALITY, 93])
print('done')
