# pass 1: person mask (u2net) -> darken+blur the wall behind the fighters (hides the gym banner),
# store composed 640x360 frames and the fighters' x-centre for the vertical crop
import cv2, numpy as np, json, sys
from rembg import new_session, remove
RANGES=[(45,246),(396,641),(1097,1385),(1777,1906)]
s=new_session('u2net',providers=['CPUExecutionProvider'])
cap=cv2.VideoCapture('src/fight.mov')
want=set(i for a,b in RANGES for i in range(a,b+1))
info={}
n=-1
while True:
    ok,f=cap.read(); n+=1
    if not ok: break
    if n not in want: continue
    mp=f'cache/mask/{n:04d}.png'
    import os
    if not os.path.exists(mp): cv2.imwrite(mp,np.array(remove(cv2.cvtColor(f,cv2.COLOR_BGR2RGB),session=s,only_mask=True)))
    m=cv2.imread(mp,0).astype(np.float32)/255
    # floor top: first row whose yellow share is large
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
    yel=((hsv[...,0]>18)&(hsv[...,0]<38)&(hsv[...,1]>110)&(hsv[...,2]>110)).mean(1)
    rows=np.where(yel>0.10)[0]; ft=int(rows.min()) if len(rows) else 250
    # person mask, grown and feathered
    mm=m.copy()   # temporal max over +-3 frames fills drop-outs of the mask
    for dn in (-2,-1,1,2):
        q=f'cache/mask/{n+dn:04d}.png'
        if os.path.exists(q): mm=np.maximum(mm,cv2.imread(q,0).astype(np.float32)/255)
    pm=(mm>0.35).astype(np.uint8)
    pm=cv2.dilate(pm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
    pm=cv2.GaussianBlur(pm.astype(np.float32),(0,0),4)
    wall=np.zeros((360,640),np.float32); wall[:ft+6]=1
    wall=cv2.GaussianBlur(wall,(0,0),4)
    k=np.clip(wall*(1-pm),0,1)[...,None]
    bl=cv2.GaussianBlur(f,(0,0),11).astype(np.float32)
    g=bl.mean(2,keepdims=True); bl=(bl*.3+g*.7)*0.26   # desaturate + darken
    out=(f*(1-k)+bl*k).astype(np.uint8)
    cv2.imwrite(f'cache/comp/{n:04d}.png',out)
    # centre: window (220px) with most person mass, rows below 60
    col=(m[60:]>0.5).sum(0).astype(np.float32)
    win=np.convolve(col,np.ones(220),'same')
    info[n]=[int(np.argmax(win)),float(win.max()),ft]
    if n%50==0: print(n,info[n],flush=True)
json.dump(info,open('cache/track.json','w'))
print('done')
