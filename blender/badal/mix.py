"""Sound of «بدل»: the user's own voice lines + ElevenLabs effects (el/fx_*.mp3).
    python3 mix.py  ->  out/sfx.wav (effects only), out/voice.wav (voices + effects)
Event times are the same formulas as scene.py (from captions/times)."""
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


from captions import DIPS, PEEP  # noqa: E402
CUT_C = DIPS[0]
T_SWAP = at("n2", 1) - 1.0
T_TURN = at("rahim1") - 1.0
T_RUN = at("mom2") + 0.8
T_OUT = at("n4") + 0.9
T_CRACK = at("mom3") - 0.4
T_REV = at("fake2", 1) + 0.15
T_WIN, T_BALC, T_JUMP, T_LAND = T_REV + 1.0, T_REV + 1.6, T_REV + 2.0, T_REV + 2.7
T_L2 = at("lena3") - 0.15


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
    # A: the street under the window
    bed(b, fx("amb_street"), 0, T_TURN + 0.3, 0.35)
    bed(b, fx("chew"), 0.6, T_SWAP + 0.1, 0.55, 0.1)
    put(b, fx("lamp_die"), T_SWAP - 0.6, 0.8, 0.1, fade=0.05)
    put(b, fx("sting"), T_SWAP + 0.95, 0.85, 0.0, fade=0.02)
    bed(b, fx("heartbeat"), T_SWAP + 0.5, T_TURN + 0.5, 0.35)
    # B: the door
    put(b, fx("knock"), T_TURN + 0.2, 0.9, -0.2, fade=0.02)
    put(b, fx("knock"), at("rahim2") - 0.9, 0.6, -0.2, length=2.2, fade=0.1)
    put(b, fx("peephole"), PEEP[0] - 0.15, 0.7, -0.1, fade=0.01)
    bed(b, fx("heartbeat"), PEEP[0], PEEP[1] + 0.3, 0.4)
    bed(b, fx("drone"), at("rahim2"), total, 0.18)
    put(b, fx("run_floor"), T_RUN - 0.1, 0.8, 0.0, fade=0.05)
    put(b, fx("bed_door"), CUT_C - 0.45, 0.85, 0.0, fade=0.02)
    # C: the dark bedroom
    bed(b, fx("room_dark"), CUT_C, T_WIN, 0.4)
    put(b, fx("power_off"), T_OUT - 0.15, 0.85, 0.0, fade=0.03)
    put(b, fx("wardrobe_creak"), T_CRACK - 0.1, 0.75, 0.3, fade=0.03)
    bed(b, fx("heartbeat"), at("fake1"), T_REV, 0.4)
    put(b, fx("sting"), T_REV - 0.1, 1.0, 0.0, fade=0.01)
    put(b, fx("shriek"), T_REV, 1.0, -0.15, fade=0.01)
    put(b, fx("run_floor"), T_REV + 0.35, 0.7, 0.0, fade=0.05)
    # D: window, balcony, the jump
    put(b, fx("window_open"), T_WIN - 0.25, 0.9, 0.0, fade=0.02)
    bed(b, fx("wind_high"), T_WIN, total, 0.35)
    put(b, fx("balcony_run"), T_BALC - 0.4, 0.8, 0.0, fade=0.03)
    put(b, fx("jump_land"), T_LAND - 0.35, 0.95, 0.0, fade=0.02)
    put(b, fx("shriek"), T_LAND + 0.4, 0.5, -0.4, fade=0.05)
    # E: the neighbour's balcony; the second Lena
    put(b, fx("nb_door"), T_L2 - 1.2, 0.6, -0.3, fade=0.05)
    bed(b, fx("heartbeat"), at("lena3") - 0.5, total, 0.45)
    put(b, fx("sting"), at("lena3", 1) + 1.2, 0.95, 0.0, fade=0.02)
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
        put(b, x, a, 1.0, {"Lena": 0.12, "Lena2": -0.35, "Mom": -0.12, "FakeMom": 0.2, "Rahim": -0.2}.get(who, 0.0), fade=0.02)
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
    if not os.path.isdir(os.path.join(HERE, "voices", "clips")):
        sys.exit("no voices yet: only out/sfx.wav")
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
