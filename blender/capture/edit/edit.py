"""The modern reel: cuts on the beat (120 bpm), speed ramps, punch-in zooms, a whip-pan and a flash transition,
a soft teal/warm grade, vignette, grain, fade out on the last smile. -> out/city_reel.mp4 (+ music) and
out/city_reel_nomusic.mp4"""
import os, glob, subprocess, math
import numpy as np
import cv2

FPS, W, H = 30, 1080, 1920
BEAT = 0.5
# (shot, out beats, speed curve (start, end), transition INTO this shot)
TL = [
    ("s1_tree", 4, (1.0, 1.0), "fade"),
    ("s2_glasses", 4, (1.15, 0.55), "punch"),       # ramps into slow motion as the glasses come off
    ("s3_toward", 3, (1.0, 1.0), "whip"),
    ("s4_close", 4, (1.0, 1.0), "punch"),
    ("s5_back", 4, (1.2, 1.2), "whip"),
    ("s6_look", 4, (1.0, 0.7), "punch"),
    ("s7_phone", 3, (1.0, 1.0), "flash"),
    ("s8_call", 6, (1.0, 0.8), "punch"),
]


SRC = os.environ.get("SRC", "comp")
NAME = os.environ.get("NAME", "city_reel")


def frames(shot):
    return sorted(glob.glob(f"{SRC}/{shot}/f_*.jpg"))


def grade(img):
    x = img.astype(np.float32) / 255
    # contrast S-curve, teal shadows, warm highlights, a touch less saturation
    x = np.clip((x - 0.5) * 1.12 + 0.5, 0, 1)
    lum = x.mean(axis=2, keepdims=True)
    sh = (1 - lum) ** 2
    hi = lum ** 2
    x = x + sh * np.array([0.035, 0.02, -0.01]) * 1.0 + hi * np.array([-0.025, 0.005, 0.03])   # BGR
    x = lum + (x - lum) * 0.92
    return np.clip(x, 0, 1)


Y, X = np.mgrid[0:H, 0:W]
VIG = 1 - 0.16 * (((X - W / 2) / (W / 2)) ** 2 + ((Y - H / 2) / (H / 2)) ** 2) ** 1.4
VIG = np.clip(VIG, 0, 1)[..., None].astype(np.float32)
rng = np.random.default_rng(1)


def finish(x):
    x = x * VIG
    g = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    x = x + g * 0.018
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)


def zoom(img, s, dx=0.0, dy=0.0):
    M = cv2.getRotationMatrix2D((W / 2 + dx, H / 2 + dy), 0, s)
    return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)


def motion_blur(img, length, horizontal=True):
    if length < 2:
        return img
    k = np.zeros((length, length), np.float32)
    if horizontal:
        k[length // 2, :] = 1
    else:
        k[:, length // 2] = 1
    return cv2.filter2D(img, -1, k / length)


def main():
    os.makedirs("out", exist_ok=True)
    tmp = "edit_tmp"
    os.makedirs(tmp, exist_ok=True)
    for f in glob.glob(f"{tmp}/*.jpg"):
        os.remove(f)
    k = 0
    total_beats = sum(b for _, b, _, _ in TL)
    for si, (shot, beats, (s0, s1), trans) in enumerate(TL):
        fs = frames(shot)
        n_out = int(round(beats * BEAT * FPS))
        pos = 0.0
        for j in range(n_out):
            u = j / max(1, n_out - 1)
            sp = s0 + (s1 - s0) * (u * u * (3 - 2 * u))
            src = min(len(fs) - 1, int(pos))
            pos += sp
            img = cv2.imread(fs[src])
            x = grade(img)
            # transitions in
            if trans == "punch" and j < 8:
                e = 1 - j / 8
                x = zoom(x, 1 + 0.12 * e * e)
            if trans == "whip" and j < 6:
                e = 1 - j / 6
                x = motion_blur(zoom(x, 1.0, dx=-260 * e * e), int(1 + 120 * e * e))
            if trans == "flash" and j < 5:
                x = x + (1 - j / 5) ** 2 * 0.9
            if trans == "fade" and j < 12:
                x = x * (j / 12)
            # whip out of the shot before a whip
            nxt = TL[si + 1][3] if si + 1 < len(TL) else None
            if nxt == "whip" and j >= n_out - 5:
                e = (j - (n_out - 5)) / 5
                x = motion_blur(zoom(x, 1.0, dx=260 * e * e), int(1 + 120 * e * e))
            # gentle push-in through each shot + beat bump (tiny zoom on every kick)
            beat_phase = (k / FPS) % BEAT
            bump = 0.012 * math.exp(-beat_phase * 14) if k / FPS >= 4 * BEAT * 1 else 0.0
            x = zoom(x, 1.0 + 0.03 * u + bump)
            # ending: hold the last smile, fade to black
            if si == len(TL) - 1 and j > n_out - 18:
                x = x * max(0.0, (n_out - j) / 18)
            cv2.imwrite(f"{tmp}/e_{k:05d}.jpg", finish(x), [cv2.IMWRITE_JPEG_QUALITY, 93])
            k += 1
    print(k, "frames =", k / FPS, "s; music bars:", total_beats / 4)
    base = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/e_%05d.jpg"]
    enc = ["-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    subprocess.run(base + enc + [f"out/{NAME}_nomusic.mp4"], check=True)
    subprocess.run(base + ["-i", "out/music.wav", "-c:a", "aac", "-b:a", "192k", "-shortest"] + enc
                   + [f"out/{NAME}.mp4"], check=True)
    print(f"out/{NAME}.mp4")


if __name__ == "__main__":
    main()
