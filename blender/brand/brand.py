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


def cliffhanger_overlay(W, H, text="ادامه‌اش رو اینجا ببین", sub="روی ویدیوی کامل پایینِ صفحه بزن"):
    """transparent RGBA layer for the end of a Short that has a long version (the user, 2026-12-09): a dark veil,
    the call to action big in the middle and a fat arrow pointing down-left, at YouTube's related-video link
    (the pill under the channel name, about 4-45 % across and 74-78 % down the screen)."""
    u = min(W, H) / 1080.0
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 120))
    d = ImageDraw.Draw(ov)
    size = int(104 * u)
    while size > 50 and d.textlength(text, font=_font(size), direction="rtl", language="fa") > W * 0.9:
        size -= 4
    ty = int(H * 0.47)
    d.text((W // 2, ty), text, font=_font(size), fill=(255, 225, 40, 255), anchor="mm", direction="rtl",
           language="fa", stroke_width=max(3, int(11 * u)), stroke_fill=(0, 0, 0, 255))
    if sub:
        fs = int(52 * u)
        while fs > 28 and d.textlength(sub, font=_font(fs), direction="rtl", language="fa") > W * 0.9:
            fs -= 2
        d.text((W // 2, ty + int(size * 0.95)), sub, font=_font(fs), fill=(255, 255, 255, 255), anchor="mm",
               direction="rtl", language="fa", stroke_width=max(2, int(6 * u)), stroke_fill=(0, 0, 0, 255))
    return ov


def cliffhanger_arrow(W, H):
    """RGBA arrow (pointing down-left) drawn on its own layer, to be moved by ffmpeg so it bobs"""
    u = min(W, H) / 1080.0
    s = int(260 * u)
    ar = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(ar)
    tip, tail = (int(s * 0.12), int(s * 0.88)), (int(s * 0.88), int(s * 0.12))
    for wdt, col in ((int(46 * u), (0, 0, 0, 255)), (int(30 * u), (255, 225, 40, 255))):
        d.line([tail, (int(s * 0.3), int(s * 0.7))], fill=col, width=wdt)
        h = int(s * 0.36)
        d.polygon([tip, (tip[0] + h + wdt // 3, tip[1] - wdt // 3), (tip[0] + wdt // 3, tip[1] - h - wdt // 3)], fill=col)
    return ar


def cliffhanger_end(video_in, t_cut, video_out, text="ادامه‌اش رو اینجا ببین", sub="روی ویدیوی کامل پایینِ صفحه بزن",
                    hold=3.5):
    """The Short of a film that also has a long version (the user's rule, 2026-12-09): cut video_in (the finished,
    branded Short, hook already in front) at its most exciting moment t_cut, freeze that frame for `hold` seconds
    with the call to action and an arrow bobbing towards the related-video link that YouTube shows bottom-left
    (set that link to the long video when uploading). The sound stops on the cut with a short fade."""
    import json, os, subprocess, tempfile
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", video_in],
                                   capture_output=True, text=True).stdout)["streams"]
    v = next(s for s in pr if s["codec_type"] == "video")
    has_a = any(s["codec_type"] == "audio" for s in pr)
    W, H = v["width"], v["height"]
    tmp = tempfile.mkdtemp()
    p_ov, p_ar = os.path.join(tmp, "cta.png"), os.path.join(tmp, "arrow.png")
    cliffhanger_overlay(W, H, text, sub).save(p_ov)
    ar = cliffhanger_arrow(W, H)
    ar.save(p_ar)
    ax, ay = int(W * 0.30), int(H * 0.74) - ar.height          # the arrow's tip sits just above the link pill
    amp = int(28 * min(W, H) / 1080.0)
    fc = (f"[0:v]trim=0:{t_cut},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={hold},setsar=1[b];"
          f"[1:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,setpts=PTS+{t_cut}/TB[o];"
          f"[2:v]format=rgba,setpts=PTS+{t_cut}/TB[a];"
          f"[b][o]overlay=0:0:enable='gte(t,{t_cut})':eof_action=repeat[bo];"
          f"[bo][a]overlay=x='{ax}-{amp}*abs(sin(6*t))':y='{ay}+{amp}*abs(sin(6*t))':enable='gte(t,{t_cut}+0.2)'"
          f":eof_action=repeat,format=yuv420p[v]")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", video_in, "-loop", "1", "-t", str(hold), "-i", p_ov,
           "-loop", "1", "-t", str(hold), "-i", p_ar]
    maps = ["-map", "[v]"]
    if has_a:
        fc += (f";[0:a]atrim=0:{t_cut},asetpts=PTS-STARTPTS,afade=t=out:st={max(0.0, t_cut - 0.25)}:d=0.25,"
               f"apad=pad_dur={hold}[a2]")
        maps += ["-map", "[a2]", "-c:a", "aac", "-b:a", "192k"]
    subprocess.run(cmd + ["-filter_complex", fc] + maps + ["-t", str(t_cut + hold), "-c:v", "libx264", "-crf", "18",
                                                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", video_out],
                   check=True)
    return video_out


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
