#!/usr/bin/env python3
"""Explainer video: voice clean-up, scene timeline, sound mix (one ElevenLabs effect per on-screen action).
usage: build.py <story_dir> [--tempo 1.1]
Needs <story_dir>/audio/raw/s1..sN.mp3 (narrator, one per scene) + effects (whoosh, hit, cash, counter, rocket, vs,
card, option, wrong, ding, confetti, progress, comment) + music_*.mp3. Writes timeline.json and audio/mix.wav."""
import json, subprocess, os, argparse, glob
import numpy as np
SR = 48000
ap = argparse.ArgumentParser(); ap.add_argument("dir"); ap.add_argument("--tempo", type=float, default=1.1)
A = ap.parse_args(); D = A.dir
story = json.load(open(f"{D}/story.json")); RAW = f"{D}/audio/raw"
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
def load(path, filt=""):
    cmd = ["ffmpeg", "-v", "error", "-i", path] + (["-af", filt] if filt else []) + ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()
def find(name):
    for c in (f"{RAW}/{name}_a.mp3", f"{RAW}/{name}.mp3"):
        if os.path.exists(c): return c
    return None
def sfx(name):
    p = find(name)
    if not p: return None
    x = load(p, f"{TRIM},loudnorm=I=-18:TP=-2")
    return x if len(x) > SR // 20 else load(p, "loudnorm=I=-18:TP=-2")
n = len(story["scenes"])
V = [load(f"{RAW}/s{i+1}.mp3", f"{TRIM},atempo={A.tempo},highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5") for i in range(n)]
GAP, LEAD, TAILEND = 0.45, 0.3, 1.8
t = LEAD; scenes = []
for i, v in enumerate(V):
    d = len(v) / SR
    start = 0.0 if i == 0 else t - 0.3
    scenes.append({"start": round(start, 3), "vstart": round(t, 3), "vend": round(t + d, 3)})
    t += d + GAP
for i in range(n - 1): scenes[i]["end"] = scenes[i + 1]["start"]
scenes[-1]["end"] = round(scenes[-1]["vend"] + TAILEND, 3)
dur = scenes[-1]["end"]
json.dump({"fps": 30, "duration": dur, "scenes": scenes}, open(f"{D}/timeline.json", "w"), indent=1)
print(f"duration {dur:.1f}s")

N = int(dur * SR); vo = np.zeros(N, np.float32); fx = np.zeros(N, np.float32)
def put(buf, x, at, g=1.0):
    if x is None: return
    i = int(max(0, at) * SR); j = min(N, i + len(x))
    if j > i: buf[i:j] += g * x[: j - i]
for v, s in zip(V, scenes): put(vo, v, s["vstart"])
E = {k: sfx(k) for k in "whoosh hit cash counter rocket vs card option wrong ding confetti progress comment".split()}
def peak(x): return int(np.argmax(np.convolve(np.abs(x), np.ones(2400) / 2400, "same"))) / SR if x is not None else 0
wp = peak(E["whoosh"])
for i, (sc, s) in enumerate(zip(story["scenes"], scenes)):
    T0, d = s["start"], s["end"] - s["start"]
    if i: put(fx, E["whoosh"], T0 + 0.15 - wp, .75)
    ty = sc["type"]
    if ty == "hook":   put(fx, E["hit"], 0.3, .9); put(fx, E["cash"], T0 + .55 * d, .6)
    if ty == "channel": put(fx, E["card"], T0 + .1, .5); put(fx, E["option"], T0 + .42 * d, .5)
    if ty == "stats":
        for k in range(4): put(fx, E["counter"] if k % 2 == 0 else E["option"], T0 + .08 * d + k * .13 * d, .35)
        put(fx, E["progress"], T0 + .64 * d, .4)
    if ty == "versus": put(fx, E["option"], T0 + .48 * d, .5); put(fx, E["option"], T0 + .75 * d, .5); put(fx, E["vs"], T0 + .82 * d, .8)
    if ty == "shorts_money": put(fx, E["card"], T0 + .1, .4); put(fx, E["wrong"], T0 + .5 * d + .3, .5)
    if ty == "long_money": put(fx, E["cash"], T0 + .35 * d, .7)
    if ty == "requirements":
        put(fx, E["option"], T0 + .17 * d, .45); put(fx, E["ding"], T0 + .17 * d + .35, .55)
        put(fx, E["option"], T0 + .48 * d, .45); put(fx, E["card"], T0 + .68 * d, .4); put(fx, E["option"], T0 + .76 * d, .45)
    if ty == "plan": put(fx, E["progress"], T0 + .2 * d, .45); put(fx, E["confetti"], T0 + .87 * d, .5)
    if ty == "dont": put(fx, E["wrong"], T0 + .3, .5); put(fx, E["vs"], T0 + .5 * d, .55); put(fx, E["vs"], T0 + .72 * d, .55)
    if ty == "patience": put(fx, E["card"], T0 + .5 * d, .4); put(fx, E["progress"], T0 + .75 * d, .5); put(fx, E["ding"], T0 + d - .6, .45)
    if ty == "cta": put(fx, E["wrong"], T0 + .3 * d, .5); put(fx, E["ding"], T0 + .45 * d, .6); put(fx, E["rocket"], T0 + .78 * d, .8); put(fx, E["confetti"], T0 + .8 * d, .5)
    if ty == "outro": put(fx, E["card"], T0 + .1, .4); put(fx, E["comment"], T0 + .9, .6)
mus = load(sorted(glob.glob(f"{RAW}/music_*.mp3"))[0], "loudnorm=I=-20:TP=-3")
if len(mus) < N: mus = np.tile(mus, N // len(mus) + 1)
mus = mus[:N]
env = np.convolve(np.abs(vo), np.ones(SR // 20) / (SR // 20), "same")
duck = np.convolve(np.where(env > .01, .27, .6).astype(np.float32), np.ones(SR // 8) / (SR // 8), "same")
fade = np.ones(N, np.float32); fade[-int(1.5 * SR):] = np.linspace(1, 0, int(1.5 * SR))
mix = vo + fx * .8 + mus * duck * fade
mix /= max(1.0, np.abs(mix).max() / .97)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.0",
                "-ar", str(SR), f"{D}/audio/mix.wav"], input=mix.astype(np.float32).tobytes(), check=True)
print("wrote timeline.json + audio/mix.wav")
