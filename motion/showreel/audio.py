"""Synthesised 128 BPM track for the reel: kick, clap, hats, bass, risers into every cut,
impacts on the downbeats, a sub drop on the signature, all in numpy (no samples)."""
import numpy as np, subprocess, os
SR=48000; BPM=128; BEAT=60/BPM; BAR=4*BEAT; DUR=15.0
N=int(DUR*SR)+SR; L=np.zeros(N); R=np.zeros(N); t=np.arange(N)/SR
rng=np.random.default_rng(3)
def add(x, at, g=1.0, pan=0.0):
    i=int(at*SR); x=x[:max(0,N-i)]; L[i:i+len(x)]+=x*g*(1-pan); R[i:i+len(x)]+=x*g*(1+pan)
def env(n, a, d):
    e=np.ones(n); ka=int(a*SR); e[:ka]=np.linspace(0,1,ka) if ka else 1; tt=np.arange(n)/SR; return e*np.exp(-tt/d)
def kick():
    n=int(.45*SR); tt=np.arange(n)/SR; f=45+110*np.exp(-tt*28); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-tt*7)*1.0 + .3*rng.standard_normal(n)*np.exp(-tt*120)
def clap():
    n=int(.3*SR); x=rng.standard_normal(n); e=np.zeros(n)
    for o in (0,.011,.022): k=int(o*SR); e[k:]+=np.exp(-np.arange(n-k)/SR*40)
    x=x*e; return np.convolve(x, np.ones(6)/6, 'same')*.5
def hat(open_=False):
    n=int((.25 if open_ else .05)*SR); x=rng.standard_normal(n); x=np.diff(np.concatenate([[0],x]))
    return x*np.exp(-np.arange(n)/SR*(14 if open_ else 70))*.25
def saw(f, n):
    tt=np.arange(n)/SR; return 2*((tt*f)%1)-1
def lowpass(x, a):
    y=np.zeros_like(x); s=0.
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
def bass(f, dur):
    n=int(dur*SR); x=saw(f,n)+saw(f*1.01,n); x=lowpass(x,.06)
    return np.tanh(x*1.5)*env(n,.005,.22)*.45
def riser(dur):
    n=int(dur*SR); x=rng.standard_normal(n); k=np.linspace(0,1,n)
    out=np.zeros(n); s=0.
    for i in range(n): a=.01+.5*k[i]**2; s+=a*(x[i]-s); out[i]=s
    return out*k**2*.5
def impact():
    n=int(1.6*SR); tt=np.arange(n)/SR; f=60*np.exp(-tt*1.5)+30
    return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*2.2)*.9 + rng.standard_normal(n)*np.exp(-tt*9)*.35)
def blip(f, dur=.12):
    n=int(dur*SR); tt=np.arange(n)/SR; return np.sin(2*np.pi*f*tt)*np.exp(-tt*30)*.25
def pad(freqs, dur):
    n=int(dur*SR); tt=np.arange(n)/SR; x=sum(np.sin(2*np.pi*f*tt+np.sin(2*np.pi*.3*tt)) for f in freqs)/len(freqs)
    e=np.minimum(1,tt/.4)*np.minimum(1,(dur-tt)/.4); return x*e*.18

K=kick(); CL=clap(); HC=hat(); HO=hat(True); IM=impact()
roots=[55.0, 43.65, 65.41, 49.0]  # A1 F1 C2 G1
chords=[[220,261.6,329.6],[174.6,220,261.6],[261.6,329.6,392],[196,246.9,293.7]]
nb=int(DUR/BEAT)
for b in range(nb):
    tb=b*BEAT; bar=b//4; beat=b%4
    if bar<7 or beat==0: add(K, tb, .95)
    if beat in (1,3) and bar<7: add(CL, tb, .55)
    for s in range(4):
        if bar<7: add(HC if s%2==0 else HC, tb+s*BEAT/4, .5 if s==2 else .3, pan=.3*(1 if s%2 else -1))
    if beat%2==1 and bar<7: add(HO, tb+BEAT/2, .25)
    # off-beat bass
    if bar<7: add(bass(roots[bar%4], BEAT/2*.9), tb+BEAT/2, 1.0)
for bar in range(8):
    add(pad(chords[bar%4], BAR), bar*BAR, 1.0)
    if bar>0: add(IM, bar*BAR, .55); add(riser(BAR*.5), bar*BAR-BAR*.5, .5)
# kinetic-type scene: a blip per word, particle scene: arpeggio
for k in range(4): add(blip(880*(1.26**k)), 2*BAR+k*BEAT, 1.0)
for k in range(16): add(blip([440,523,659,880][k%4]*2, .08), 3*BAR+k*BEAT/4, .7, pan=.5*np.sin(k))
# signature: big sub drop + ring
add(IM, 7*BAR, 1.0)
n=int(2*SR); tt=np.arange(n)/SR; add(np.sin(2*np.pi*(40-10*tt)*tt)*np.exp(-tt*1.2)*.8, 7*BAR)
add(pad([220,329.6,440,554.4], BAR), 7*BAR, 1.4)
mix=np.stack([L,R],1)[:int(DUR*SR)]
mix=np.tanh(mix*1.2); mix*=.95/np.abs(mix).max()
fo=int(.35*SR); mix[-fo:]*=np.linspace(1,0,fo)[:,None]
D=os.path.dirname(os.path.abspath(__file__)); raw=f'{D}/audio/mix.raw'
(mix*32767).astype(np.int16).tofile(raw)
subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(SR),'-ac','2','-i',raw,'-af','loudnorm=I=-14:TP=-1',f'-ar',str(SR),f'{D}/audio/mix.wav'],check=True)
os.remove(raw); print('ok')
