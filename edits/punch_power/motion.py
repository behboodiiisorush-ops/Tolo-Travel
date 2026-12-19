import cv2, numpy as np, sys, json
f=sys.argv[1]; cap=cv2.VideoCapture(f); fps=cap.get(5); prev=None; out=[]
while True:
    ok,fr=cap.read()
    if not ok: break
    g=cv2.cvtColor(cv2.resize(fr,(180,320)),cv2.COLOR_BGR2GRAY)
    if prev is not None:
        fl=cv2.calcOpticalFlowFarneback(prev,g,None,.5,3,15,3,5,1.2,0)
        m=np.linalg.norm(fl,axis=2)
        out.append(float(np.percentile(m,99.5)))
    else: out.append(0.)
    prev=g
print(fps); print(' '.join(f'{v:.1f}' for v in out))
