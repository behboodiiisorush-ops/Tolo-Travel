"""Channel branding for every Tolo Travel / agetobudi film (the user's rule, see CLAUDE.md).

    from brand import overlay
    overlay(img, "هشدار")      # PIL RGB image of any size (vertical or 16:9), drawn in place

Top-right: the film's name (big). (The user removed the «ساخته شده توسط بلندر» text — CREDIT is empty.)
Top-left:  the round channel logo (agetobudi_logo_round.png, the user's logo).
           New films (the user, 2026-11-29): pass the film time — overlay(img, title, t) — and the logo is fainter
           (about 35 % opacity) and moves: it bobs up and down along the left edge, sways a little and rocks;
           «Agetobudi» stays fixed, small, at the bottom-right corner (the user, 2026-11-29).
Use it on every frame of every delivered version (with and without captions, with and without sound).
"""
import math, os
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


LOGO_ALPHA = 0.35


def _moving_logo(size, t):
    """The faint logo at film time t, rocking a few degrees (cached per 1/4 degree)."""
    ang = round(9.0 * math.sin(2 * math.pi * t / 5.2) * 4) / 4
    key = ("mlogo", size, ang)
    if key not in _cache:
        lg = _logo(size).copy()
        a = lg.getchannel("A").point(lambda v: int(v * LOGO_ALPHA))
        lg.putalpha(a)
        _cache[key] = lg.rotate(ang, resample=Image.BICUBIC, expand=True)
    return _cache[key]


def logo_pos(W, H, t, size):
    """Up and down along the left edge (top to about a third of the height), with a slow sideways sway."""
    u = min(W, H) / 1080.0
    m = int(34 * u)
    span = max(0, int(H * 0.36) - size)
    y = m + span * 0.5 * (1 - math.cos(2 * math.pi * t / 9.0))
    x = m + int(W * 0.018) * (1 + math.sin(2 * math.pi * t / 6.7))
    return int(x), int(y)


def overlay(img, title, t=None):
    W, H = img.size
    u = min(W, H) / 1080.0                      # 1.0 for 1080x1920, 0.67 for 1280x720
    m = int(34 * u)
    size = int(170 * u)
    if t is None:                               # old films: the fixed logo
        lg = _logo(size)
        img.paste(lg, (m, m), lg)
    else:
        lg = _moving_logo(size, t)
        x, y = logo_pos(W, H, t, size)
        img.paste(lg, (x - (lg.width - size) // 2, y - (lg.height - size) // 2), lg)
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((W - m, H - m), "Agetobudi", font=_font(int(36 * u)), fill=(255, 255, 255, 190),
                                   anchor="rd", stroke_width=max(1, int(3 * u)), stroke_fill=(0, 0, 0, 150))
        img.paste(layer, (0, 0), layer)
    d = ImageDraw.Draw(img)
    d.text((W - m, m + int(52 * u)), title, font=_font(int(78 * u)), fill=(255, 255, 255), anchor="rm",
           direction="rtl", language="fa", stroke_width=max(2, int(7 * u)), stroke_fill=(0, 0, 0))
    if CREDIT:
        d.text((W - m, m + int(122 * u)), CREDIT, font=_font(int(32 * u)), fill=(235, 235, 235), anchor="rm",
               direction="rtl", language="fa", stroke_width=max(1, int(4 * u)), stroke_fill=(0, 0, 0))
    return img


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


def prepend_hook(video_in, t0, video_out, title, sub=None, secs=4.0, hook_src=None):
    """Put the film's most exciting `secs` (from t0 in video_in, with its sound) in front of the whole film,
    with the film's name written on it. video_in = the finished, branded film (no cover in front).
    hook_src: take the 4 s from another version (e.g. the one without captions, so they don't clash with the name)."""
    import json, os, subprocess, tempfile
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", video_in],
                                   capture_output=True, text=True).stdout)["streams"]
    v = next(s for s in pr if s["codec_type"] == "video")
    has_a = any(s["codec_type"] == "audio" for s in pr)
    W, Hh = v["width"], v["height"]
    png = os.path.join(tempfile.mkdtemp(), "hook.png")
    hook_overlay(W, Hh, title, sub).save(png)
    fo = secs - 0.2
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(secs), "-i", hook_src or video_in, "-i", png, "-i", video_in]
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
