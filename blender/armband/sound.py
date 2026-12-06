"""Sound of «آرم‌بند سفید»: the voices (voices/) over a city that turns into panic — crowd, screams, sirens,
explosions, running feet, a heartbeat and a tension score that climbs to the count. Effects in sfx/ come from the
earlier films (city_war, shelter6, hotel).   python3 sound.py  ->  out/armband_mix.wav (+ out/armband_sound_preview.mp3)
"""
import os, subprocess, wave
import numpy as np
import captions as C

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
END = C.FILM_END + 5.5                      # the question card plays out over the last seconds
N = int(END * SR)
T = np.arange(N) / SR
rng = np.random.default_rng(7)
L = np.zeros(N)
R = np.zeros(N)


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768


SFX = {f[:-4]: load(os.path.join(HERE, "sfx", f)) for f in os.listdir(os.path.join(HERE, "sfx")) if f.endswith(".mp3")}


def sm(a, b, t):
    x = np.clip((t - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def put(x, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N or i + len(x) <= 0:
        return
    j = max(0, -i)
    x = x[j:N - i] * gain
    i = max(i, 0)
    L[i:i + len(x)] += x * (1 - max(0, pan))
    R[i:i + len(x)] += x * (1 + min(0, pan))


def bed(name, t0, t1, gain, fade=1.0, pan=0.0):
    """loop an effect from t0 to t1 with fades"""
    x = SFX[name]
    n = int((t1 - t0) * SR)
    y = np.tile(x, n // len(x) + 1)[:n]
    tt = np.arange(n) / SR
    y = y * sm(0, fade, tt) * (1 - sm((t1 - t0) - fade, t1 - t0, tt))
    put(y, t0, gain, pan)


def whistle(t0, length=0.9, gain=0.25):
    n = int(length * SR)
    tt = np.arange(n) / SR
    f = 1900 - 1300 * tt / length
    put(np.sin(2 * np.pi * np.cumsum(f) / SR) * sm(0, 0.15, tt) * (1 - sm(length - 0.1, length, tt)), t0, gain)


def boom(t0, gain, pan=0.0):
    put(SFX["cw_fx_boom"], t0, gain, pan)


def score():
    """low pulse that speeds up and rises from the first fire to the count, then stops dead at black"""
    k = sm(C.FIRE, C.FIRE + 4, T) * (1 - sm(C.BLACK - 0.05, C.BLACK, T))
    rate = 1.2 + 2.4 * sm(C.FIRE, C.BLACK, T)
    ph = np.cumsum(rate) / SR
    pulse = np.exp(-((ph % 1.0) * 6)) * np.sin(2 * np.pi * 55 * T)
    drone = np.sin(2 * np.pi * (73 + 8 * sm(C.SEEN, C.BLACK, T)) * T) * 0.5 + np.sin(2 * np.pi * 110 * T) * 0.2
    strings = np.sin(2 * np.pi * (220 + 40 * sm(C.BAND, C.BLACK, T)) * T) * 0.12 * sm(C.SEEN, C.BLACK, T)
    return (pulse * 0.35 + drone * 0.18 + strings) * k


def voice(f, t0, who):
    x = load(os.path.join(HERE, "voices", f))
    gain = {"man": 0.75, "soldier": 1.0}.get(who, 1.05)
    pan = {"man": -0.3, "soldier": 0.15}.get(who, 0.0)
    put(x, t0, gain, pan)


def main():
    # before the war: a calm evening street
    bed("cw_fx_city_amb", 0.0, C.FIRE + 1.0, 0.16, fade=0.6)
    bed("ht_crowd_murmur", 0.0, C.FIRE + 0.5, 0.12, fade=0.6)
    # the first whistle and the first fire
    whistle(C.WHISTLE)
    boom(C.FIRE, 0.9)
    put(SFX["cw_fx_impacts"], C.FIRE + 0.4, 0.6)
    # war: alarm, sirens, battle far away, the crowd in panic
    bed("cw_fx_alert", C.FIRE + 0.8, C.FIRE + 5.8, 0.35)
    bed("sh6_fx_siren", C.FIRE + 1.5, C.BLACK, 0.22, fade=2.0, pan=0.4)
    bed("cw_fx_battle", C.FIRE + 0.5, C.BLACK, 0.3, fade=2.0)
    bed("ht_crowd_panic", C.FIRE + 1.0, C.BLACK, 0.65, fade=1.5)
    bed("sh6_fx_adults_amb", C.DOOR - 2, C.BLACK, 0.7, fade=1.5, pan=-0.3)      # the crowd at the barrier
    # fire keeps falling: whistles and booms all the way, a near one when Lena falls
    t = C.FIRE + 3.0
    while t < C.BLACK - 3:
        whistle(t - 0.8, gain=0.12)
        boom(t, rng.uniform(0.35, 0.65), rng.uniform(-0.6, 0.6))
        t += rng.uniform(3.0, 5.5)
    whistle(C.HIT - 0.9, gain=0.3)
    boom(C.HIT, 1.2)
    put(SFX["cw_fx_impacts"], C.HIT + 0.2, 0.9)
    # running: our feet and the crowd's
    bed("cw_fx_alley_run", C.RUN, C.HIT, 0.5, fade=0.4)
    bed("sh6_fx_kids_run", C.RUN + 1, C.HIT, 0.3, fade=0.4, pan=0.3)
    bed("cw_fx_alley_run", C.UP, C.DOOR + 1, 0.3, fade=0.5)                        # limping on
    # my heart from the moment the soldier sees her to the count
    bed("sh6_fx_heartbeat", C.SEEN, C.BLACK, 0.55, fade=1.0)
    bed("cw_fx_drone", C.BAND - 4, C.BLACK, 0.25, fade=2.0)
    m = score()
    L[:] += m
    R[:] += m
    # around the count the world goes quiet so the numbers land
    duck = 1 - 0.6 * sm(C.COUNT[0] - 1.5, C.COUNT[0], T)
    L[:] *= duck
    R[:] *= duck
    for a, b, w, t_, f in C.LINES:
        if f:
            voice(f, a, w)
    # black: everything cut, one sting under the question
    cut = 1 - sm(C.BLACK, C.BLACK + 0.06, T)
    L[:] *= cut
    R[:] *= cut
    put(SFX["ht_end_sting"], C.BLACK + 0.3, 0.6)
    peak = max(np.abs(L).max(), np.abs(R).max())
    st = np.stack([L, R], 1) / peak * 0.89
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    out = os.path.join(HERE, "out", "armband_mix.wav")
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-b:a", "160k",
                    os.path.join(HERE, "out", "armband_sound_preview.mp3")], check=True)
    print(out)


if __name__ == "__main__":
    main()
