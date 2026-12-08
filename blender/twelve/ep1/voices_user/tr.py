import os,numpy as np,json
os.environ["HF_HUB_DISABLE_XET"]="1"
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
a=np.fromfile("voices_user/all.f32",np.float32)
out=[]
for s in m.transcribe(a,language="fa",beam_size=5,word_timestamps=True,vad_filter=True)[0]:
    print(f"{s.start:7.2f}-{s.end:7.2f} {s.text}",flush=True)
    out.append(dict(s=s.start,e=s.end,t=s.text,w=[(w.start,w.end,w.word) for w in s.words]))
json.dump(out,open("voices_user/all2.json","w"),ensure_ascii=False)
