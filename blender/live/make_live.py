"""One video for the nightly YouTube live: every voiced film, each after a short title card.
    python3 make_live.py  ->  out/ToloLive/tolo_live.mp4 (+ the Windows/Mac scripts, zipped in out/ToloLive.zip)
Encoded once in a live-friendly form (H.264 CBR ~3 Mb/s, keyframe every 2 s, AAC 44.1 kHz) so the home
computer only copies it to YouTube (`-c copy`, almost no CPU)."""
import os, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "..")
# episodes made in other sessions were pulled from their git branches into src/ (git-ignored, see README)
FILMS = [("واگن آخر ۱", "train_pov/out/last_wagon_voiced.mp4"), ("واگن آخر ۲", "train_pov2/out/last_wagon2_voiced.mp4"),
         ("واگن آخر ۳", "train_pov3/out/last_wagon3_voiced.mp4"), ("واگن آخر ۴", "train_pov4/out/last_wagon4_voiced.mp4"),
         ("واگن آخر ۵", "train_pov5/out/last_wagon5_voiced.mp4"), ("واگن آخر ۶", "live/src/wagon6.mp4"),
         ("واگن آخر ۷", "live/src/wagon7.mp4"),
         ("پناهگاه ۱", "shelter1/out/shelter1_voiced.mp4"), ("پناهگاه ۲", "shelter2/out/shelter2_voiced.mp4"),
         ("پناهگاه ۳", "live/src/shelter3.mp4"), ("پناهگاه ۴", "live/src/shelter4.mp4"), ("پناهگاه ۵", "live/src/shelter5.mp4"),
         ("زنگ آخر", "last_bell_real/out/last_bell_real_voice.mp4"), ("آستین", "live/src/sleeve.mp4"),
         ("انباری", "live/src/storeroom.mp4"), ("زره‌پوش", "live/src/armored.mp4"),
         ("قانون‌ها", "studio/out/rules_voice.mp4"), ("دیوار", "wall/out/wall_voiced.mp4"), ("دیوار ۲", "live/src/wall2.mp4"),
         ("جرقه", "spark/out/spark_full.mp4"), ("جرقه ۲", "live/src/spark2.mp4"),
         ("در رو باز نکن", "live/src/door.mp4"), ("آخرین تماس", "live/src/last_call.mp4"),
         ("پنج ثانیه بعد", "five_sec/out/five_sec_voice.mp4")]
W, H, FPS, CARD = 1080, 1920, 24, 2.5
OUT = os.path.join(HERE, "out", "ToloLive")
TMP = os.path.join(HERE, "out", "tmp")
FONT = os.path.join(B, "fonts", "Vazirmatn-FD-ExtraBold.ttf")


def card(title, path):
    img = Image.new("RGB", (W, H), (8, 8, 10))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, 110, layout_engine=ImageFont.Layout.RAQM)
    d.text((W // 2, H // 2), title, font=f, fill=(240, 240, 240), anchor="mm", direction="rtl", language="fa")
    d.line((W // 2 - 160, H // 2 + 110, W // 2 + 160, H // 2 + 110), fill=(200, 40, 50), width=6)
    img.save(path)


def main():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    args, parts = [], []
    for k, (title, f) in enumerate(FILMS):
        c = os.path.join(TMP, f"card{k}.png")
        card(title, c)
        args += ["-loop", "1", "-t", str(CARD), "-framerate", str(FPS), "-i", c,
                 "-f", "lavfi", "-t", str(CARD), "-i", "anullsrc=r=44100:cl=stereo", "-i", os.path.join(B, f)]
        i = 3 * k
        parts.append(f"[{i}:v]scale={W}:{H},setsar=1,fps={FPS},format=yuv420p,fade=in:d=0.4,fade=out:st={CARD-0.4}:d=0.4[cv{k}];"
                     f"[{i+1}:a]aformat=sample_rates=44100:channel_layouts=stereo[ca{k}];"
                     f"[{i+2}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={FPS},format=yuv420p[fv{k}];"
                     f"[{i+2}:a]aresample=44100,aformat=sample_rates=44100:channel_layouts=stereo[fa{k}]")
    chain = "".join(f"[cv{k}][ca{k}][fv{k}][fa{k}]" for k in range(len(FILMS)))
    fc = ";".join(parts) + f";{chain}concat=n={2 * len(FILMS)}:v=1:a=1[v][a]"
    out = os.path.join(OUT, "tolo_live.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "medium", "-profile:v", "high", "-b:v", "2500k", "-maxrate", "2500k",
                    "-bufsize", "5000k", "-g", str(2 * FPS), "-keyint_min", str(2 * FPS), "-sc_threshold", "0",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
                    "-movflags", "+faststart", out], check=True)
    # the app takes files up to 500 MB: two halves, played in a row by list.txt
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-c", "copy", "-map", "0", "-f", "segment",
                    "-segment_times", "1150", "-reset_timestamps", "1", "-segment_start_number", "1",
                    "-movflags", "+faststart", os.path.join(OUT, "tolo_live_%d.mp4")], check=True)
    os.remove(out)
    shutil.rmtree(TMP, ignore_errors=True)
    print(OUT)


if __name__ == "__main__":
    main()
