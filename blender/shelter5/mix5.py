"""Sound of «پناهگاه ۵»: the user's own voice lines + ElevenLabs effects (el/fx_*.mp3).
    python3 mix5.py  ->  out/sfx.wav (effects only), out/voice.wav (voices + effects)
Event times are the same formulas as scene5.py (from captions/times)."""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END, CARD_SECONDS, KEY_OF  # noqa: E402
EL, OUT = os.path.join(HERE, "el"), os.path.join(HERE, "out")
SR = 48000
N = int((END + CARD_SECONDS) * SR)


def at(k, i=0):
    return KEY_OF[k][i]


from captions import DIPS  # noqa: E402
C1, C2, C3 = DIPS
T_CAR_GO = 0.4
T_LAMP = at("n2") - 0.9
T_BUS_GO = at("mom1", 1) - 0.3
T_GATE0 = at("n4") + 0.2
T_WALK0, T_WALK1 = at("n4") + 0.9, at("me1", 1) + 0.6
T_MOM_GO = at("n5") - 0.4
T_CALL = at("str2b") - 0.8
T_COME = T_CALL + 1.6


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
    # A: night forest
    bed(b, fx("amb_forest"), 0, C1, 0.25)
    bed(b, fx("heartbeat"), 0, T_LAMP + 1.0, 0.28)
    put(b, fx("eyes_close"), 0.2, 0.55, 0.0, length=T_LAMP - 0.2, fade=0.8)
    put(b, fx("car_away"), T_CAR_GO, 0.7, -0.15, fade=0.8)
    put(b, fx("bus_start"), T_LAMP - 1.6, 0.8, 0.0, fade=0.3)
    put(b, fx("beast_scream"), T_LAMP + 0.15, 0.85, -0.1, length=5, fade=0.6)
    put(b, fx("dogs_flee"), T_LAMP + 1.6, 0.5, 0.3, length=5, fade=0.8)
    put(b, fx("bus_drive"), T_BUS_GO, 0.45, 0.0, length=C1 + 0.3 - T_BUS_GO, fade=0.5)
    # B: dawn, the bus rolls up to the wall and stops (the brake hiss at the end of the clip)
    drv = fx("bus_drive")
    put(b, drv, at("old1") - 0.9 - len(drv) / SR, 0.5, 0.0, fade=0.4)
    bed(b, fx("wind_wall"), C1, C3, 0.3)
    # C: at the wall, the gate, the city
    put(b, fx("pa_on"), at("str2a") - 1.1, 0.6, 0.0, fade=0.05)
    put(b, fx("gate_open"), T_GATE0 - 0.3, 0.95, 0.0, fade=0.3)
    bed(b, fx("city_amb"), T_GATE0 + 1.0, C3, 0.4)
    put(b, fx("steps_street"), T_WALK0, 0.4, 0.0, length=T_WALK1 - T_WALK0, fade=0.4)
    put(b, fx("suit_steps"), at("me1") - 0.5, 0.35, -0.1, length=at("str1a") - at("me1") + 0.3, fade=0.4)
    put(b, fx("suit_steps"), T_MOM_GO, 0.3, -0.3, length=4.5, fade=0.6)
    put(b, fx("steps_street"), T_MOM_GO, 0.25, -0.3, length=4.5, fade=0.6)
    put(b, fx("band_snap"), at("n5") - 0.1, 0.5, -0.3, fade=0.02)
    put(b, fx("band_snap"), at("n5") + 1.3, 0.7, -0.1, fade=0.02)
    # D: night, the children's hall
    bed(b, fx("hall_amb"), C3, total, 0.45)
    put(b, fx("hall_door"), C3 + 0.05, 0.45, 0.0, fade=0.1)
    put(b, fx("steps_hall"), C3 + 0.3, 0.5, 0.0, length=at("me2") + 0.4 - C3, fade=0.4)
    put(b, fx("steps_hall"), at("n7") + 0.2, 0.5, 0.0, length=at("n7", 1) - at("n7"), fade=0.4)
    put(b, fx("cages"), at("n7") + 1.0, 0.45, 0.0, length=at("str2b") - at("n7"), fade=1.0)
    put(b, fx("pa_chime"), T_CALL - 0.1, 0.7, 0.0, fade=0.02)
    put(b, fx("red_lamp"), T_CALL + 0.1, 0.4, 0.0, length=total - T_CALL, fade=0.6)
    put(b, fx("hall_door"), T_COME - 0.4, 0.6, 0.0, fade=0.1)
    put(b, fx("suit_steps"), T_COME, 0.4, 0.0, length=total - T_COME, fade=0.8)
    bed(b, fx("heartbeat"), at("n8"), total, 0.3)
    bed(b, fx("drone"), at("n6"), total, 0.15)
    fade = np.ones(N, np.float32)
    nf = int(0.8 * SR)
    fade[-nf:] = np.linspace(1, 0, nf)
    return b * fade[:, None]


def voices():
    b = np.zeros((N, 2), np.float32)
    duck = np.ones(N, np.float32)
    for key, who, _ in LINES:
        a = at(key)
        x = load(os.path.join(HERE, "voices", "clips", key + ".wav"), norm=False)
        put(b, x, a, 1.0, {"Lena": 0.12, "Mom": -0.12, "Old man": 0.15, "Stranger 1": 0.2,
                           "Speaker": 0.0}.get(who, 0.0), fade=0.02)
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
