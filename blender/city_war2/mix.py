"""Sound of «شهر در آتش ۲»: the ElevenLabs voice lines + ElevenLabs effects (el/fx_*.mp3).
    python3 mix.py  ->  out/sfx.wav (effects only), out/voice.wav (voices + effects)
Event times come from shots.json, written by scene.py (every muzzle flash + story times)."""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END, CARD_SECONDS, KEY_OF  # noqa: E402
EL, OUT = os.path.join(HERE, "el"), os.path.join(HERE, "out")
SR = 48000
N = int((END + CARD_SECONDS) * SR)
S = json.load(open(os.path.join(HERE, "shots.json")))


def at(k, i=0):
    return KEY_OF[k][i]


def load(path, af=None, norm=True):
    flt = "aformat=channel_layouts=mono" + ("," + af if af else "")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", flt, "-ac", "1", "-ar", str(SR), "-f", "f32le",
                          "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return x / max(1e-6, np.abs(x).max()) if norm else x


def fx(name, af=None):
    return load(os.path.join(EL, f"fx_{name}.mp3"), af)


def put(buf, x, t, gain=1.0, pan=0.0, length=None, fade=0.05):
    if length is not None:
        x = x[:int(length * SR)]
    x = x * gain
    nf = min(len(x) // 2, int(fade * SR))
    if nf:
        x[:nf] *= np.linspace(0, 1, nf)
        x[-nf:] *= np.linspace(1, 0, nf)
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    j = min(buf.shape[0], i + len(x))
    if j > i:
        buf[i:j, 0] += x[:j - i] * (1 - max(0, pan))
        buf[i:j, 1] += x[:j - i] * (1 + min(0, pan))


def bed(buf, x, t0, t1, gain, pan=0.0):
    n, cf = int((t1 - t0) * SR), int(1.0 * SR)
    if n <= 0:
        return
    out = np.zeros(n + len(x), np.float32)
    i = 0
    while i < n:
        seg = x.copy()
        seg[:cf] *= np.linspace(0, 1, cf)
        seg[-cf:] *= np.linspace(1, 0, cf)
        out[i:i + len(seg)] += seg
        i += len(x) - cf
    put(buf, out[:n], t0, gain, pan, fade=1.5)


def effects():
    b = np.zeros((N, 2), np.float32)
    total = END + CARD_SECONDS
    cp, cl, cb = S["cut_p"], S["cut_l"], S["cut_b"]
    # ---- the street: the battle goes on round us
    bed(b, fx("battle"), 0, cp + 1.0, 0.5)
    put(b, fx("drag"), S["drag"][0], 0.8, -0.2, length=S["drag"][1] - S["drag"][0] + 0.3)
    # ---- the pharmacy
    bed(b, fx("battle"), cp, cl, 0.12)                    # muffled through the walls
    bed(b, fx("pharmacy_amb"), cp - 0.3, cl, 0.35)
    put(b, fx("belt"), S["belt"] - 1.4, 0.8, 0.1)
    put(b, fx("radio_on"), S["radio"], 0.55, 0.2)
    put(b, fx("glass_steps_in"), S["father_in"] - 0.3, 0.7, -0.4)
    put(b, fx("rifle_up"), at("arian3") - 0.35, 0.85, -0.2)
    put(b, fx("pills"), S["give"][0], 0.7, 0.1)
    put(b, fx("glass_steps_out"), S["father_out"][0], 0.6, -0.4)
    put(b, fx("back_door"), cl - 1.3, 0.75, 0.2)
    # ---- the lane, the bridge
    put(b, fx("lane_limp"), cl - 0.2, 0.6, length=cb - cl + 0.6, fade=0.4)
    bed(b, fx("battle"), cl, cb, 0.1)
    bed(b, fx("bridge_amb"), cb - 0.4, total - 0.5, 0.45)
    put(b, fx("lane_limp"), cb, 0.45, length=S["stop"] - cb + 0.3, fade=0.4)
    put(b, fx("soldiers_ready"), at("sol1") - 0.7, 0.75, 0.1)
    put(b, fx("rifle_down"), S["drop"][1] - 0.5, 0.85, 0.15)
    hb = fx("heartbeat")
    bed(b, hb, at("arian6") - 1.0, total - 0.5, 0.35)
    dr = fx("drone")
    bed(b, dr, 0, at("sol1") - 2, 0.08)
    bed(b, dr, at("sol1") - 2, total, 0.24)
    fade = np.ones(N, np.float32)
    nf = int(1.0 * SR)
    fade[-nf:] = np.linspace(1, 0, nf)
    return b * fade[:, None]


def voices():
    b = np.zeros((N, 2), np.float32)
    duck = np.ones(N, np.float32)
    for key, who, _ in LINES:
        a = at(key)
        x = load(os.path.join(HERE, "voices", "clips", key + ".wav"), norm=False)
        put(b, x, a, 1.0, {"Arian": 0.12, "Rezaei": -0.12, "Father": -0.25, "Soldier": 0.0, "Radio": 0.1}.get(who, 0.0),
            fade=0.02)
        i, j = int((a - 0.15) * SR), int((a + len(x) / SR + 0.15) * SR)
        duck[max(0, i):j] = 10 ** (-13 / 20)                 # effects -13 dB under every line
    duck = np.convolve(duck, np.ones(4800) / 4800, mode="same").astype(np.float32)
    return b, duck


def write(path, data):
    data = data / max(1e-6, np.abs(data).max()) * 0.89
    pcm = (np.clip(data, -1, 1) * 32767).astype(np.int16)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                    "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), path], input=pcm.tobytes(), check=True)
    print(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fxb = effects()
    write(os.path.join(OUT, "sfx.wav"), fxb)
    vo, duck = voices()
    fxd = fxb * duck[:, None]

    def db(x):
        return 20 * np.log10(max(1e-9, float(np.sqrt(np.mean(x ** 2)))))
    g, worst = 0.6, 99.0
    for key, _, _ in LINES:
        i, j = int(at(key) * SR), int(at(key, 1) * SR)
        worst = min(worst, db(vo[i:j]) - db(fxd[i:j] * g))
    if worst < 12.0:
        g *= 10 ** ((worst - 12.0) / 20)
    print(f"effects gain {g:.3f}; worst speech-over-effects {worst:.1f} dB -> {worst - 20 * np.log10(g / 0.6):.1f} dB")
    write(os.path.join(OUT, "voice.wav"), vo + fxd * g)
