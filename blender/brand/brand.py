"""Channel branding for every Tolo Travel / agetobudi film (the user's rule, see CLAUDE.md).

    from brand import overlay
    overlay(img, "هشدار")      # PIL RGB image of any size (vertical or 16:9), drawn in place

Top-right: the film's name (big). (The user removed the «ساخته شده توسط بلندر» text — CREDIT is empty.)
Top-left:  the round channel logo (agetobudi_logo_round.png, the user's logo).
Use it on every frame of every delivered version (with and without captions, with and without sound).
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
LOGO = os.path.join(HERE, "agetobudi_logo_round.png")
CREDIT, CHANNEL = "", "agetobudi"     # no «ساخته شده توسط بلندر» text any more (user)
_cache = {}


def _font(size):
    if size not in _cache:
        _cache[size] = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    return _cache[size]


def _logo(size):
    key = ("logo", size)
    if key not in _cache:
        _cache[key] = Image.open(LOGO).convert("RGBA").resize((size, size), Image.LANCZOS)
    return _cache[key]


def overlay(img, title):
    W, H = img.size
    u = min(W, H) / 1080.0                      # 1.0 for 1080x1920, 0.67 for 1280x720
    m = int(34 * u)
    lg = _logo(int(170 * u))
    img.paste(lg, (m, m), lg)
    d = ImageDraw.Draw(img)
    d.text((W - m, m + int(52 * u)), title, font=_font(int(78 * u)), fill=(255, 255, 255), anchor="rm",
           direction="rtl", language="fa", stroke_width=max(2, int(7 * u)), stroke_fill=(0, 0, 0))
    if CREDIT:
        d.text((W - m, m + int(122 * u)), CREDIT, font=_font(int(32 * u)), fill=(235, 235, 235), anchor="rm",
               direction="rtl", language="fa", stroke_width=max(1, int(4 * u)), stroke_fill=(0, 0, 0))
    return img


# ---- Hook cover (the user's rule, 29 Nov): every short starts with a still of the film's hook moment
# (its most gripping frame) with the film's name written big on it, so the first frame / thumbnail grabs.
def hook_cover(img, title, sub=None):
    """img: PIL RGB frame of the hook moment (already at final size). Returns a new image: darkened edges,
    the film's name big in the lower third (white, thick black outline, red underline), optional sub-line,
    plus the normal branding (logo top-left, name top-right)."""
    from PIL import ImageFilter, ImageEnhance
    img = ImageEnhance.Contrast(img.convert("RGB")).enhance(1.12)
    W, H = img.size
    u = min(W, H) / 1080.0
    # vignette + dark band behind the title
    sh = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(sh)
    y0 = int(H * 0.70)
    for y in range(y0, H):
        dv.line([(0, y), (W, y)], fill=int(170 * min(1, (y - y0) / (H * 0.10))))
    sh = sh.filter(ImageFilter.GaussianBlur(int(20 * u)))
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, sh)
    d = ImageDraw.Draw(img)
    size = int(150 * u)
    while size > 60 and d.textlength(title, font=_font(size), direction="rtl", language="fa") > W * 0.88:
        size -= 6
    ty = int(H * 0.845)
    d.text((W // 2, ty), title, font=_font(size), fill=(255, 255, 255), anchor="mm", direction="rtl",
           language="fa", stroke_width=max(3, int(12 * u)), stroke_fill=(0, 0, 0))
    tw = d.textlength(title, font=_font(size), direction="rtl", language="fa")
    d.rectangle([W // 2 - tw * 0.4, ty + size * 0.62, W // 2 + tw * 0.4, ty + size * 0.62 + int(12 * u)], fill=(200, 20, 20))
    if sub:
        d.text((W // 2, ty + int(size * 1.05) + int(30 * u)), sub, font=_font(int(58 * u)), fill=(255, 225, 225),
               anchor="mm", direction="rtl", language="fa", stroke_width=max(2, int(6 * u)), stroke_fill=(0, 0, 0))
    return overlay(img, title)


def prepend_cover(video_in, cover_png, video_out, secs=1.0, sfx=None):
    """Put the hook cover in front of a finished mp4 (no re-render): `secs` of the still, then the film.
    sfx: optional real ElevenLabs effect file played under the cover (e.g. a whoosh/hit). Keeps the input's
    size/fps; works with or without an audio track."""
    import json, subprocess
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", video_in],
                                   capture_output=True, text=True).stdout)["streams"]
    v = next(s for s in pr if s["codec_type"] == "video")
    has_a = any(s["codec_type"] == "audio" for s in pr)
    W, Hh, fps = v["width"], v["height"], v["r_frame_rate"]
    cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", fps, "-t", str(secs), "-i", cover_png,
           "-i", video_in]
    vf = (f"[0:v]scale={W}:{Hh},setsar=1,format=yuv420p,fade=t=out:st={secs - 0.12}:d=0.12[c];"
          f"[1:v]setsar=1,format=yuv420p[m];")
    if has_a:
        if sfx:
            cmd += ["-i", sfx]
            vf += (f"[2:a]atrim=0:{secs},apad=whole_dur={secs},aformat=sample_rates=48000:channel_layouts=stereo,"
                   f"volume=0.8[ca];")
        else:
            vf += f"anullsrc=r=48000:cl=stereo,atrim=0:{secs}[ca];"
        vf += "[1:a]aformat=sample_rates=48000:channel_layouts=stereo[ma];[c][ca][m][ma]concat=n=2:v=1:a=1[v][a]"
        maps = ["-map", "[v]", "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    else:
        vf += "[c][m]concat=n=2:v=1:a=0[v]"
        maps = ["-map", "[v]"]
    subprocess.run(cmd + ["-filter_complex", vf] + maps + ["-c:v", "libx264", "-crf", "18", "-preset", "medium",
                                                          "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                                                          video_out], check=True)
    return video_out


# ---- 4-second hook (the user's rule, 7 Dec): every video starts with its most exciting ~4 s (picture + sound)
# with the film's name big on it, then the whole film from the start. Replaces the 1 s still cover.
def hook_overlay(W, H, title, sub=None):
    """transparent RGBA layer: dark band at the bottom + the film's name big (+ optional teaser line)"""
    from PIL import ImageFilter
    u = min(W, H) / 1080.0
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = Image.new("L", (W, H), 0)
    da = ImageDraw.Draw(a)
    y0 = int(H * 0.70)
    for y in range(y0, H):
        da.line([(0, y), (W, y)], fill=int(175 * min(1, (y - y0) / (H * 0.10))))
    a = a.filter(ImageFilter.GaussianBlur(int(20 * u)))
    ov.putalpha(a)
    d = ImageDraw.Draw(ov)
    size = int(150 * u)
    while size > 60 and d.textlength(title, font=_font(size), direction="rtl", language="fa") > W * 0.88:
        size -= 6
    ty = int(H * 0.845)
    d.text((W // 2, ty), title, font=_font(size), fill=(255, 255, 255, 255), anchor="mm", direction="rtl",
           language="fa", stroke_width=max(3, int(12 * u)), stroke_fill=(0, 0, 0, 255))
    tw = d.textlength(title, font=_font(size), direction="rtl", language="fa")
    d.rectangle([W // 2 - tw * 0.4, ty + size * 0.62, W // 2 + tw * 0.4, ty + size * 0.62 + int(12 * u)],
                fill=(200, 20, 20, 255))
    if sub:
        fs = int(58 * u)
        while fs > 30 and d.textlength(sub, font=_font(fs), direction="rtl", language="fa") > W * 0.92:
            fs -= 2
        d.text((W // 2, ty + int(size * 1.05) + int(30 * u)), sub, font=_font(fs), fill=(255, 225, 225, 255),
               anchor="mm", direction="rtl", language="fa", stroke_width=max(2, int(6 * u)), stroke_fill=(0, 0, 0, 255))
    return ov


def prepend_hook(video_in, t0, video_out, title, sub=None, secs=4.0):
    """Put the film's most exciting `secs` (from t0 in video_in, with its sound) in front of the whole film,
    with the film's name written on it. video_in = the finished, branded film (no cover in front)."""
    import json, os, subprocess, tempfile
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", video_in],
                                   capture_output=True, text=True).stdout)["streams"]
    v = next(s for s in pr if s["codec_type"] == "video")
    has_a = any(s["codec_type"] == "audio" for s in pr)
    W, Hh = v["width"], v["height"]
    png = os.path.join(tempfile.mkdtemp(), "hook.png")
    hook_overlay(W, Hh, title, sub).save(png)
    fo = secs - 0.2
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(secs), "-i", video_in, "-i", png, "-i", video_in]
    fc = (f"[0:v][1:v]overlay=0:0,setsar=1,format=yuv420p,fade=t=out:st={fo}:d=0.2[h];"
          f"[2:v]setsar=1,format=yuv420p[m];")
    if has_a:
        fc += (f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=out:st={fo}:d=0.2[ha];"
               f"[2:a]aformat=sample_rates=48000:channel_layouts=stereo[ma];[h][ha][m][ma]concat=n=2:v=1:a=1[v][a]")
        maps = ["-map", "[v]", "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    else:
        fc += "[h][m]concat=n=2:v=1:a=0[v]"
        maps = ["-map", "[v]"]
    subprocess.run(cmd + ["-filter_complex", fc] + maps + ["-c:v", "libx264", "-crf", "18", "-preset", "medium",
                                                          "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                                                          video_out], check=True)
    return video_out
