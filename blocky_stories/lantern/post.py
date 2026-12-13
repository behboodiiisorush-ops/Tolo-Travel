# «آخرین فانوس» — vertical 1080x1920 delivery from the blocky render (720x960, captions burnt in).
#   picture: 1080x1440 in the middle of a blurred fill, channel branding (logo + name) on every frame,
#   sound: blocky-studio/public/audio/lantern.wav (Arash narration + ElevenLabs music and effects),
#   then the 4-second hook in front (brand.prepend_hook). Also a version without sound.
# python3 post.py [hook_seconds]
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "blender", "brand"))
from PIL import Image
import brand
STUDIO = os.path.join(ROOT, "blocky-studio")
RAW = os.path.join(STUDIO, "out", "lantern_raw.mp4"); WAV = os.path.join(STUDIO, "public", "audio", "lantern.wav")
TITLE, SUB = "آخرین فانوس", "هیچ‌وقت آخرین فانوس رو خاموش نکن"
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
HOOK_T = float(sys.argv[1]) if len(sys.argv) > 1 else 104.0

png = os.path.join(OUT, "brand_layer.png")
brand.overlay(Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)), TITLE).save(png)
fc = ("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.12[bg];"
      "[b]scale=1080:1440:flags=lanczos[fg];[bg][fg]overlay=0:240[v0];[v0][2:v]overlay=0:0,format=yuv420p[v];[1:a]apad=whole_dur=176.235[au]")
body = os.path.join(OUT, "lantern_body.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", RAW, "-i", WAV, "-i", png, "-filter_complex", fc, "-map", "[v]", "-map", "[au]",
                "-c:v", "libx264", "-crf", "23", "-preset", "slow", "-c:a", "aac", "-b:a", "192k", "-t", "176.235", body], check=True)
final = os.path.join(OUT, "lantern_final.mp4")
brand.prepend_hook(body, HOOK_T, final, TITLE, SUB)
silent = os.path.join(OUT, "lantern_final_nosound.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", final, "-an", "-c:v", "copy", silent], check=True)
os.remove(body)
print("wrote", final, silent)
