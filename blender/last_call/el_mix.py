"""Sound of «آخرین تماس»: the user's recorded lines (voices/clips/<key>.wav, as recorded; only the phone voice
and the platform speaker get a light colour) and real ElevenLabs effects (sfx_el/, see PROMPTS.md), each on its
moment.  Effects/music duck ~13 dB under every line.
    ../cast/bpy.sh el_mix.py      ->  out/sfx.wav (effects only), out/voiced.wav (voices + effects)
"""
import os
import subprocess
import sys
import wave

import bpy  # noqa: F401  (mathutils for beats)
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import beats as B  # noqa: E402
import times as TM  # noqa: E402

FX_DIR, OUT = os.path.join(HERE, "sfx_el"), os.path.join(HERE, "out")
SR = 48000
TOTAL = B.END + 0.5
PAN = {"Me": 0.0, "Masked": 0.1, "Phone": 0.25, "Officer1": -0.25, "Officer2": 0.2, "Speaker": -0.2}
COLOUR = {"Phone": "highpass=f=320,lowpass=f=3400,acompressor=threshold=-20dB:ratio=3,",
          "Speaker": "highpass=f=200,lowpass=f=6000,aecho=0.8:0.5:90|170:0.3|0.2,"}
NORM = "loudnorm=I=-16:TP=-1.5"


def load(path, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path] + (["-af", af] if af else [])
    raw = subprocess.run(cmd + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def fx(name, af="loudnorm=I=-18"):
    return load(os.path.join(FX_DIR, name + ".mp3"), af)


def put(buf, x, t, gain=1.0, pan=0.0, length=None, fade=0.05):
    if length is not None:
        x = x[:int(length * SR)].copy()
    x = x * gain
    nf = min(len(x) // 2, int(fade * SR))
    if nf:
        x[:nf] *= np.linspace(0, 1, nf)
        x[-nf:] *= np.linspace(1, 0, nf)
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    j = min(buf.shape[0], i + len(x))
    if j <= i:
        return
    buf[i:j, 0] += x[:j - i] * (1 - max(0, pan))
    buf[i:j, 1] += x[:j - i] * (1 + min(0, pan))


def loop(x, length):
    n = int(length * SR)
    return np.tile(x, int(np.ceil(n / len(x))) + 1)[:n]


def env(n, pts):
    ts = np.arange(n) / SR
    return np.interp(ts, [p[0] for p in pts], [p[1] for p in pts]).astype(np.float32)


def voices(buf):
    win = []
    for k, (a, b, who) in TM.T.items():
        p = os.path.join(HERE, "voices", "clips", k + ".wav")
        if not os.path.exists(p):
            continue
        x = load(p, COLOUR.get(who, "") + NORM)
        put(buf, x, a, 0.9, PAN[who])
        win.append((a, a + len(x) / SR))
    return win


def effects(buf, duck=()):
    n = buf.shape[0]
    d = np.ones(n, np.float32)
    for a, b in duck:
        d[max(0, int((a - 0.15) * SR)):int((b + 0.2) * SR)] = 10 ** (-17 / 20)
    d = np.convolve(d, np.ones(5760) / 5760, mode="same").astype(np.float32)
    # 1. platform: room tone, the message buzz, the train coming in, doors
    pa = loop(fx("platform_amb"), B.DEPART + 4)
    put(buf, pa * env(len(pa), [(0, 0.0), (0.5, 0.7), (B.IN_CAR, 0.5), (B.DOORS_CLOSE[1], 0.15), (B.DEPART + 4, 0.0)]),
        0.0, 1.0, fade=0.5)
    put(buf, fx("phone_buzz"), 0.15, 0.8, 0.1)
    arr = fx("train_arrive")
    put(buf, arr, B.ARRIVE - len(arr) / SR + 0.6, 1.0, 0.35, fade=0.4)
    put(buf, fx("doors_open"), B.DOORS_OPEN[0] - 0.6, 0.9, -0.2)
    put(buf, fx("steps_slow"), B.WALK0, 0.5, 0.0, length=B.SIT0 - B.WALK0, fade=0.3)
    put(buf, fx("doors_close"), B.DOORS_CLOSE[0] - 0.5, 0.85, 0.3)
    # 2. riding: the carriage loop, louder while moving, gone after the stop
    ride = loop(fx("ride_loop"), TOTAL)
    g = env(n, [(0, 0), (B.DEPART, 0.0), (B.DEPART + 8, 0.75), (B.BRAKE, 0.75), (B.STOP, 0.0), (TOTAL, 0.0)])
    put(buf, ride * g * (0.5 + 0.5 * d), 0.0, 1.0, fade=1.0)
    put(buf, fx("newspaper"), B.WINDOW1 + 4.0, 0.35, 0.3, length=4.0, fade=0.5)
    # music bed: comes in under the reflection, out at the moments of silence
    dr = loop(fx("drone"), TOTAL)
    g = env(n, [(0, 0), (B.WINDOW0, 0.0), (B.WINDOW0 + 4, 0.3), (B.DOOR_OPEN - 0.2, 0.3), (B.DOOR_OPEN, 0.0),
                (B.SHOT1 + 3, 0.0), (B.SHOT1 + 8, 0.4), (B.LIGHTS_OFF, 0.45), (B.LIGHTS_OFF + 0.2, 0.0),
                (B.LIGHTS_ON + 2, 0.0), (B.LIGHTS_ON + 6, 0.35), (B.FEED_HEAD - 4, 0.35), (B.FEED_HEAD - 3, 0.0),
                (B.TURN[1], 0.0), (B.TURN[1] + 4, 0.4), (B.ALARM, 0.4), (B.ALARM + 0.3, 0.0),
                (B.TORCHES, 0.0), (B.TORCHES + 5, 0.3), (B.RING - 0.5, 0.3), (B.RING, 0.0), (TOTAL, 0.0)])
    put(buf, dr * g * d, 0.0, 1.0, fade=1.0)
    # 3. the masked man: door slammed open, boots, scream, the boy runs, the shot
    put(buf, fx("door_slam"), B.DOOR_OPEN - 0.05, 1.0, 0.05)
    put(buf, fx("boots"), B.DOOR_OPEN + 0.3, 0.8, 0.05, length=B.MASK_STOP - B.DOOR_OPEN + 0.2, fade=0.2)
    put(buf, fx("scream"), TM.at("x1") + 0.3, 0.8, 0.35)
    put(buf, fx("newspaper")[int(4.5 * SR):], B.OLD_DOWN - 0.3, 0.5, -0.2, length=2.0)
    put(buf, fx("boy_run"), B.BOY_UP + 0.6, 0.8, 0.2, length=B.SHOT1 - B.BOY_UP - 0.3, fade=0.15)
    put(buf, fx("gunshot"), B.SHOT1 - 0.02, 1.0, 0.0, fade=0.01)
    put(buf, fx("casing"), B.SHOT1 + 0.35, 0.5, 0.15)
    put(buf, fx("body_fall"), B.SHOT1 + 0.7, 0.85, -0.3)
    put(buf, fx("scream"), B.SHOT1 + 0.15, 0.55, 0.35)
    put(buf, fx("me_drop"), B.DROP, 0.9, 0.0)
    put(buf, fx("breathing"), B.DROP + 1.0, 0.55, 0.0, length=B.APPROACH[0] - B.DROP, fade=0.4)
    put(buf, fx("boots"), B.APPROACH[0], 0.9, 0.0, length=B.APPROACH[1] - B.APPROACH[0] + 0.3, fade=0.2)
    # 4. the video, the watch
    put(buf, fx("watch_tick"), B.WATCH0, 0.8, -0.2, length=B.WATCH1 - B.WATCH0 + 0.4, fade=0.2)
    # 5. blackout
    put(buf, fx("lights_cut"), B.FLICKER0 - 0.2, 0.9, 0.0, length=B.LIGHTS_ON - B.FLICKER0 + 0.2, fade=0.3)
    put(buf, fx("breathing"), B.LIGHTS_OFF + 0.3, 0.7, 0.0, length=B.LIGHTS_ON - B.LIGHTS_OFF, fade=0.3)
    put(buf, fx("lights_on"), B.LIGHTS_ON - 0.3, 0.8, 0.0)
    put(buf, fx("sting"), B.LIGHTS_ON + 0.2, 0.5, 0.0)
    # 6. the gangway door, car 4, the staff door, the monitors
    put(buf, fx("gangway_door"), B.REAR_DOOR - 0.9, 0.8, 0.0, length=5.0, fade=0.3)
    put(buf, fx("steps_slow"), B.REAR_DOOR + 2.0, 0.55, 0.0, length=B.STAFF_DOOR - B.REAR_DOOR - 2.0, fade=0.3)
    put(buf, fx("staff_door"), B.STAFF_DOOR - 0.3, 0.85, 0.0)
    hum = loop(fx("monitors_hum"), TOTAL)
    g = env(n, [(0, 0), (B.STAFF_DOOR, 0.0), (B.IN_STAFF, 0.35), (B.VANISH, 0.35), (B.RUN0 + 1, 0.0), (TOTAL, 0)])
    put(buf, hum * g, 0.0, 1.0, fade=1.0)
    put(buf, fx("sting"), B.FEED_HEAD + 0.2, 0.7, 0.0)
    # 7. the double, the mask, the alarm and the brakes
    put(buf, fx("mask_off"), B.MASK_T - 0.5, 0.9, 0.05)
    put(buf, fx("sting"), B.MASK_T + 0.1, 0.55, 0.0)
    al = loop(fx("alarm"), B.STOP + 4 - B.ALARM)
    put(buf, al * env(len(al), [(0, 1), (B.STOP + 1 - B.ALARM, 1), (B.STOP + 4 - B.ALARM, 0)]), B.ALARM, 0.8, 0.0)
    put(buf, fx("brake"), B.BRAKE, 1.0, 0.0, fade=0.3)
    # 8. run back, silence, police
    put(buf, fx("run_steps"), B.RUN0, 0.8, 0.0, length=B.RUN1 - B.RUN0, fade=0.2)
    put(buf, fx("stopped_silence"), B.STOP, 0.6, 0.0, length=B.SIDE_OPEN - B.STOP + 1, fade=0.5)
    put(buf, fx("police_outside"), B.TORCHES - 1.0, 0.6, -0.4, length=B.SIDE_OPEN - B.TORCHES + 1.5, fade=0.5)
    put(buf, fx("doors_open"), B.SIDE_OPEN - 0.4, 0.8, -0.4)
    put(buf, fx("police_enter"), B.OFF1_IN[0] - 0.6, 0.55, -0.3)
    # 9. the call: buzz, end beeps, the shot, silence, a horn far away
    put(buf, fx("phone_ring"), B.RING, 0.8, 0.1, length=B.ANSWER - B.RING + 0.2, fade=0.1)
    put(buf, fx("call_end"), TM.at("x15", 1) + 0.25, 0.8, 0.25)
    put(buf, fx("final_shot"), B.SHOT - 0.01, 1.0, 0.0, fade=0.005)
    put(buf, fx("far_horn"), B.SHOT + 2.2, 0.4, 0.0, fade=0.6)
    # nothing after the shot but the horn
    m = env(n, [(0, 1), (B.SHOT + 0.25, 1), (B.SHOT + 0.3, 0), (B.SHOT + 2.1, 0), (B.SHOT + 2.2, 1), (TOTAL, 1)])
    buf[:, 0] *= m
    buf[:, 1] *= m


def write(path, buf):
    buf = buf / max(1e-9, np.abs(buf).max()) * 0.89
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype("<i2").tobytes())
    print(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    n = int(TOTAL * SR)
    v = np.zeros((n, 2), np.float32)
    win = voices(v)
    e = np.zeros((n, 2), np.float32)
    effects(e)
    write(os.path.join(OUT, "sfx.wav"), e)
    e2 = np.zeros((n, 2), np.float32)
    effects(e2, win)
    write(os.path.join(OUT, "voiced.wav"), e2 * 0.5 + v * 1.1)
