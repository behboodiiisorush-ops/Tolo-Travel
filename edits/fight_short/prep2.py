# pass 2: track the two fighters with the human masks (feet rows weigh most), crop 288x360 of the
# RAW frame and upscale x4 (Real-ESRGAN) -> cache/up/NNNN.jpg (1152x1440). Darkening happens in render.py.
import cv2, numpy as np, json, sys, os
sys.path.insert(0,'/home/user/models/esr'); from up import up
from scipy.ndimage import gaussian_filter1d
RANGES=[(45,246),(396,641),(1097,1385),(1777,1906)]
if not os.path.exists('cache/cx.json') or sys.argv[1]=='track':
    cx={}
    w=np.linspace(0.3,1.6,360)[:,None]; w[:120]=0.2
    for a,b in RANGES:
        xs=[]
        for n in range(a,b+1):
            m=cv2.imread(f'cache/hmask/{n:04d}.png',0).astype(np.float32)/255
            col=((m>0.4)*w).sum(0)
            win=np.convolve(col,np.ones(240),'same')
            xs.append(np.argmax(win) if win.max()>40 else (xs[-1] if xs else 320))
        xs=gaussian_filter1d(np.array(xs,np.float32),6,mode='nearest')
        for n,x in zip(range(a,b+1),xs): cx[n]=float(np.clip(x,144,640-144))
    json.dump(cx,open('cache/cx.json','w'))
    if sys.argv[1]=='track': sys.exit()
cx={int(k):v for k,v in json.load(open('cache/cx.json')).items()}
part,nparts=int(sys.argv[1]),int(sys.argv[2])
todo=sorted(cx)[part::nparts]
cap=cv2.VideoCapture('src/fight.mov')
for n in todo:
    p=f'cache/up/{n:04d}.jpg'
    if os.path.exists(p): continue
    cap.set(1,n); ok,f=cap.read(); x0=int(round(cx[n]-144))
    cv2.imwrite(p,up(np.ascontiguousarray(f[:,x0:x0+288])),[cv2.IMWRITE_JPEG_QUALITY,94])
print('done',part)
