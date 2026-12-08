"""Put a new sound mix (out/t1_mix.wav) onto the finished «۱۲ دقیقه» ep1 videos without re-rendering the picture:
t1_final, t1_clean and t1_wide get the new mix (video stream copied); t1_captions (silent) and t1_sfx_captions
(effects only) stay as they are. Then run hook_t1.py to rebuild the *_hook versions."""
import os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
mix = os.path.join(OUT, "t1_mix.wav")
for name in ("t1_final", "t1_clean", "t1_wide"):
    src, tmp = os.path.join(OUT, name + ".mp4"), os.path.join(OUT, name + "_tmp.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, src)
    print(src, flush=True)
