# Mix: original audio (cleaned + loudness) + ElevenLabs SFX from edit.json -> audio/mix.wav
import json, subprocess, numpy as np
E = json.load(open('edit.json')); SR = 48000
def load(p, filt=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', filt] if filt else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
N = int(E['duration'] * SR); mix = np.zeros((N, 2), np.float32)
o = load('audio/orig.wav', 'highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=10:release=150,loudnorm=I=-15:TP=-2:LRA=9')
o = o[:int(E['videoEnd'] * SR)]; f = int(0.12 * SR); o[-f:] *= np.linspace(1, 0, f)[:, None]
mix[:len(o)] += o
cache = {}
def add(name, t, vol):
    if name not in cache: cache[name] = load(f'audio/{name}.mp3', 'silenceremove=start_periods=1:start_threshold=-50dB,loudnorm=I=-16:TP=-2')
    s = cache[name]; i = int(t * SR); s = s[:N - i]; mix[i:i + len(s)] += s * vol
for n, t, v in E['sfx']: add(n, t, v)
for c in E['cuts']:
    if not any(abs(c - t) < 0.3 for _, t, _ in E['sfx']): add('whoosh', c - 0.12, E['cutWhoosh'])
pk = np.abs(mix).max(); mix /= max(1, pk / 0.97)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5', '-ar', str(SR), 'audio/mix.wav'], input=mix.tobytes())
print('peak', pk)
