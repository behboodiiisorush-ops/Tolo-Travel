"""Builds sfx/music_full.wav (FILM_END s) from the one ElevenLabs track sfx/fear_music.mp3 — no new credits.
Track shape: 0-15 s rising tension, 16 s big hit, 18-28 s low drone tail.
Film: quiet mysterious drone bed under everything; the rise starts 16 s before HIT so the hit lands when the
police finish «اصلاً همچین ایستی نبوده»; the tail decays; then the quiet bed again until the end."""
import subprocess, numpy as np, captions_full as c
SR = 48000
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],
                         capture_output=True).stdout, np.float32).copy()
src = load("sfx/fear_music.mp3")
seg = lambda a, b: src[int(a*SR):int(b*SR)].copy()
db = lambda d: 10 ** (d / 20)
N = int(c.FILM_END * SR); out = np.zeros(N, np.float32)
def put(x, t, gain=1.0, fin=0.0, fout=0.0):
    x = x * gain; n = len(x)
    if fin:  x[:int(fin*SR)] *= np.linspace(0, 1, int(fin*SR))
    if fout: x[-int(fout*SR):] *= np.linspace(1, 0, int(fout*SR))
    i = int(t*SR); j = min(N, i+n); out[i:j] += x[:j-i]
HIT = 69.4                       # end of police_3 «...اصلاً همچین ایستی نبوده»
BED = seg(19.0, 26.0)            # low drone, ~-25 dB
def bed(t0, t1, g):
    t = t0
    while t < t1:
        L = min(len(BED)/SR, t1 - t + 1.5)
        put(BED[:int(L*SR)], t, g, fin=1.5, fout=1.5); t += L - 1.5
bed(0.0, HIT - 16.0 + 1.0, db(-12))            # quiet mystery bed under the opening
put(seg(0.0, 18.0), HIT - 16.0, db(-4), fin=2.0, fout=1.0)   # rise -> hit exactly at HIT
put(seg(18.0, 28.5), HIT + 2.0, db(-4), fin=0.5, fout=3.0)   # tail
bed(HIT + 11.0, c.FILM_END, db(-12))           # quiet bed again to the end
out[-int(2*SR):] *= np.linspace(1, 0, int(2*SR))
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-","sfx/music_full.wav"],
               input=out.tobytes(), check=True)
print("music_full.wav", c.FILM_END, "s, hit at", HIT)
