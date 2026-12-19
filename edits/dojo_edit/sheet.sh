#!/bin/bash
# stills -> contact sheet in the scratchpad
python3 render.py --still $1 || exit 1
cd out && python3 -c "
import cv2,glob,numpy as np
fs=sorted(glob.glob('still_*.jpg'));ims=[cv2.resize(cv2.imread(f),(270,480)) for f in fs]
for i,f in enumerate(fs): cv2.putText(ims[i],f[6:10],(8,24),0,.7,(0,255,255),2)
while len(ims)%6: ims.append(np.zeros_like(ims[0]))
cv2.imwrite('$2',np.vstack([np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)]))"
rm -f still_*.jpg
