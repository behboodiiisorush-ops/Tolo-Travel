# human-only masks (u2net_human_seg) for tracking and for keeping the fighters bright
import cv2, numpy as np, sys, os
from rembg import new_session, remove
RANGES=[(45,246),(396,641),(1097,1385),(1777,1906)]
part,np_=int(sys.argv[1]),int(sys.argv[2])
want=sorted(i for a,b in RANGES for i in range(a-3,b+4))[part::np_]
s=new_session('u2net_human_seg',providers=['CPUExecutionProvider'])
cap=cv2.VideoCapture('src/fight.mov')
for n in want:
    p=f'cache/hmask/{n:04d}.png'
    if os.path.exists(p): continue
    cap.set(1,n); ok,f=cap.read()
    cv2.imwrite(p,np.array(remove(cv2.cvtColor(f,cv2.COLOR_BGR2RGB),session=s,only_mask=True)))
print('done')
