"""Depth maps for 2.5D parallax (Depth-Anything-V2-small ONNX). python3 depth.py img1.png ..."""
import sys, os, numpy as np, onnxruntime as ort
from PIL import Image
M = '/tmp/claude-0/-home-user-Tolo-Travel/ea4adb9f-4749-5562-99bd-ef71969f8cac/scratchpad/depth/model.onnx'
s = ort.InferenceSession(M, providers=['CPUExecutionProvider'])
inp = s.get_inputs()[0].name
for p in sys.argv[1:]:
    im = Image.open(p).convert('RGB'); W, H = im.size
    x = np.asarray(im.resize((518 * 16 // 9 // 14 * 14, 518)), np.float32) / 255
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    d = s.run(None, {inp: x.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze()
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'depth', os.path.basename(p))
    Image.fromarray((d * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).save(out)
    print(out)
