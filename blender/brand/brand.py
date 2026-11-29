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
