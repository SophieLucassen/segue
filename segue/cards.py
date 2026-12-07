"""Branded graphics drawn with Pillow as transparent full-frame PNGs."""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")


def font(theme, weight, size):
    custom = theme.get("font")
    path = custom if custom and os.path.exists(custom) else os.path.join(FONTS, f"Inter-{weight}.otf")
    return ImageFont.truetype(path, size)


def rgb(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def on_colour(h):
    """Dark or white text, whichever reads better on colour `h`."""
    r, g, b, _ = rgb(h)
    lum = 0.2126 * (r / 255) ** 2.2 + 0.7152 * (g / 255) ** 2.2 + 0.0722 * (b / 255) ** 2.2
    return "#111111" if lum > 0.35 else "#FFFFFF"


def wrap_text(draw, text, f, max_w):
    lines, cur = [], ""
    for word in text.split():
        cand = (cur + " " + word).strip()
        if draw.textlength(cand, font=f) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def load_logo(path, white=False):
    if not path:
        return None
    im = Image.open(path).convert("RGBA")
    if white:
        a = im.getchannel("A")
        im = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im.putalpha(a)
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def fit(im, max_w, max_h):
    k = min(max_w / im.width, max_h / im.height)
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)


def shadowed(canvas, im, xy, blur=10, alpha=110):
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    a = im.getchannel("A").point(lambda v: v * alpha // 255)
    blk = Image.new("RGBA", im.size, (0, 0, 0, 255))
    blk.putalpha(a)
    sh.paste(blk, (xy[0], xy[1] + 3), blk)
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    canvas.alpha_composite(im, xy)


def logo_bug(theme, W, H, path):
    """Small logo in a corner of the video."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    logo = load_logo(theme.get("logo"), theme.get("logo_white"))
    if logo:
        logo = fit(logo, W * 0.26, H * 0.055)
        m = round(W * 0.055)
        corner = theme.get("logo_corner", "top-left")
        x = m if "left" in corner else W - m - logo.width
        y = m if "top" in corner else H - m - logo.height
        shadowed(img, logo, (x, y))
    img.save(path)
    return path


def blocks(img, lines, f, x, y, fill, text_col, pad_x, pad_y, gap, radius, draw=True):
    """Stack one rounded block per line. Returns the y just below the last block."""
    d = ImageDraw.Draw(img)
    top, bottom = f.getbbox("Hgjy")[1], f.getbbox("Hgjy")[3]
    cap = f.getbbox("H")
    lh = bottom - top
    for line in lines:
        w = d.textlength(line, font=f)
        if draw:
            d.rounded_rectangle([x, y, x + w + 2 * pad_x, y + lh + 2 * pad_y], radius=radius, fill=fill)
            # Centre capitals and lowercase optically: cap-height plus a little descender room.
            d.text((x + pad_x, y + pad_y - top + (lh - (bottom - cap[1])) / 2), line, font=f, fill=text_col)
        y += lh + 2 * pad_y + gap
    return y - gap


def _overlap(a, b):
    if not a or not b:
        return 0
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return max(0, w) * max(0, h)


def title_overlay(theme, W, H, title, path, avoid=None):
    """Hook title: one accent block per line, placed where it won't cover the speaker's face.

    avoid: (x0, y0, x1, y1) of the face in output pixels, if known."""
    from .captions import caption_y
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    acc = theme["colors"]["accent"]
    size = round(W * 0.066)
    f = font(theme, "Bold", size)
    d = ImageDraw.Draw(img)
    m = round(W * 0.055)
    pad_x, pad_y, gap, rad = round(size * 0.36), round(size * 0.2), round(size * 0.16), round(size * 0.14)
    lines = wrap_text(d, title, f, W - 2 * m - 2 * pad_x)
    hgt = blocks(img, lines, f, m, 0, None, None, pad_x, pad_y, gap, rad, draw=False)
    wid = max(d.textlength(t, font=f) for t in lines) + 2 * pad_x
    top = round(H * (0.15 if H / W > 1.5 else 0.12))
    low = round(H * caption_y(theme["captions"], W, H) - H * 0.09) - hgt
    options = [top, low, (top + low) // 2]
    if avoid:
        pad = (avoid[3] - avoid[1]) * 0.12
        face = (avoid[0] - pad, avoid[1] - pad, avoid[2] + pad, avoid[3] + pad)
        y0 = min(options, key=lambda y: (_overlap(face, (m, y, m + wid, y + hgt)), options.index(y)))
    else:
        y0 = top
    blocks(img, lines, f, m, y0, rgb(acc), rgb(on_colour(acc)), pad_x, pad_y, gap, rad)
    img.save(path)
    return path


def name_overlay(theme, W, H, name, role, path):
    """Lower-third name tag: name on a dark block, role on an accent block just below."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dark, acc = theme["colors"]["dark"], theme["colors"]["accent"]
    m = round(W * 0.055)
    from .captions import caption_y
    fn = font(theme, "Bold", round(W * 0.05))
    fr = font(theme, "SemiBold", round(W * 0.032))
    d = ImageDraw.Draw(img)
    nl = wrap_text(d, name, fn, W - 3 * m)
    rl = wrap_text(d, role, fr, W - 3 * m) if role else []
    args_n = (round(W * 0.026), round(W * 0.016), round(W * 0.008), round(W * 0.01))
    args_r = (round(W * 0.022), round(W * 0.012), round(W * 0.006), round(W * 0.01))
    spacing = round(W * 0.012)
    h = blocks(img, nl, fn, m, 0, None, None, *args_n, draw=False)
    if rl:
        h += spacing + blocks(img, rl, fr, m, 0, None, None, *args_r, draw=False)
    # Sit clear above the subtitles.
    y = round(H * caption_y(theme["captions"], W, H) - H * 0.09) - h
    y = blocks(img, nl, fn, m, y, rgb(dark, 235), rgb("#FFFFFF"), *args_n)
    if rl:
        blocks(img, rl, fr, m, y + spacing, rgb(acc), rgb(on_colour(acc)), *args_r)
    img.save(path)
    return path


def end_card(theme, W, H, path):
    dark, acc = theme["colors"]["dark"], theme["colors"]["accent"]
    img = Image.new("RGBA", (W, H), rgb(dark))
    # Soft accent glow in one corner gives depth without a stock photo.
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    r = round(W * 0.75)
    gd.ellipse([W - r * 0.9, H - r * 0.9, W + r * 1.1, H + r * 1.1], fill=rgb(acc, 90))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(W * 0.18)))
    d = ImageDraw.Draw(img)
    ec = theme.get("end_card", {})
    logo = load_logo(theme.get("logo_end") or theme.get("logo"), theme.get("logo_white"))
    y = round(H * 0.34)
    if logo:
        logo = fit(logo, W * 0.5, H * 0.16)
        img.alpha_composite(logo, ((W - logo.width) // 2, y - logo.height // 2))
        y += logo.height // 2 + round(H * 0.06)
    elif theme.get("brand"):
        fb = font(theme, "Bold", round(W * 0.085))
        d.text((W / 2, y), theme["brand"], font=fb, fill=rgb("#FFFFFF"), anchor="mm")
        y += round(H * 0.08)
    if ec.get("headline"):
        fh = font(theme, "Bold", round(W * 0.06))
        for line in wrap_text(d, ec["headline"], fh, W * 0.8):
            d.text((W / 2, y), line, font=fh, fill=rgb("#FFFFFF"), anchor="mt")
            y += round(W * 0.075)
        y += round(H * 0.01)
    if ec.get("cta"):
        d.rounded_rectangle([W / 2 - W * 0.06, y, W / 2 + W * 0.06, y + 6], 3, fill=rgb(acc))
        fc = font(theme, "SemiBold", round(W * 0.046))
        d.text((W / 2, y + round(H * 0.035)), ec["cta"], font=fc, fill=rgb(acc), anchor="mt")
    img.convert("RGB").save(path)
    return path
