# Glow thumbnail text renderer (glow-thumbnail-text)
# Glow spec measured from real thumbnail close-ups of a popular overseas
# mystery channel, distilled into numeric parameters + this renderer.
# Glow stack: 0.24x @0.55 / 0.11x @0.9 / 0.05x @1.0 (contour-hugging, 3 passes)
# Styles: SILVER / GOLD_B / RED / BLUE / NEON_BLUE / BACKLIGHT / DIVINE_GOLD
# API: lines are (segs, font, cx, top_y); fit(segs, start, max_w) returns a font;
# anchored(segs, start, maxw, cx, end_y) bottom-anchors a line. Canvas via W2/H2 globals.
# Requires: Pillow. Font: Zen Old Mincho Black (obtain separately; set FONT below
# or the GLOW_FONT environment variable).
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops

FONT = os.environ.get("GLOW_FONT", "fonts/ZenOldMincho-Black.ttf")
# style: (gradient top, gradient bottom, glow color, outline color)
SILVER = ((255, 255, 255), (205, 213, 224), None, (8, 8, 8))
GOLD_B = ((255, 247, 176), (255, 178, 0), (255, 200, 0), (88, 58, 0))
RED = ((255, 196, 178), (242, 30, 26), (208, 26, 26), (94, 0, 8))
BLUE = ((226, 248, 255), (38, 138, 255), (0, 92, 255), (0, 34, 96))
NEON_BLUE = ((248, 253, 255), (168, 214, 255), (0, 72, 255), (0, 32, 110))
BACKLIGHT = ((96, 76, 32), (16, 12, 4), (255, 216, 0), (26, 19, 3))
DIVINE_GOLD = ((255, 240, 180), (168, 108, 18), (255, 166, 0), (96, 58, 4), "DIVINE")
W2, H2 = 1920, 1080

def vgrad(w, h, top, bot):
    g = Image.new("RGBA", (w, h))
    gd = ImageDraw.Draw(g)
    for yy in range(h):
        t = yy / max(1, h - 1)
        gd.line([(0, yy), (w, yy)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
    return g

def vgrad_glyph(tw, th, mask, top, bot):
    # Vertical gradient mapped onto the glyph's own vertical extent, so the
    # documented top->bottom colors land on the glyph itself. A plain
    # tile-height ramp dilutes the gradient across the tile padding (the glyph
    # only occupies the middle band), which makes DIVINE_GOLD render as a flat
    # pale champagne instead of deep metallic gold.
    bbox = mask.getbbox()
    g = Image.new("RGBA", (tw, th))
    if bbox is None:
        return g
    gd = ImageDraw.Draw(g)
    y0, y1 = bbox[1], max(bbox[1] + 1, bbox[3] - 1)
    for yy in range(th):
        t = min(1.0, max(0.0, (yy - y0) / (y1 - y0)))
        gd.line([(0, yy), (tw, yy)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
    return g

def line_width(segs, font):
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    return sum(d.textlength(t, font=font) for t, _ in segs)

def fit(segs, start, max_w):
    s = start
    while s > 30:
        f = ImageFont.truetype(FONT, s)
        if line_width(segs, f) <= max_w:
            return f
        s -= 4
    return ImageFont.truetype(FONT, 30)

def line_h(font):
    a, d = font.getmetrics()
    return a + d


def _divine_effects(tile, m, tw, th):
    # inner bloom: pale gold light overflowing from inside the glyph
    bloom = Image.new("RGBA", (tw, th), (255, 244, 190, 0))
    # gain 0.5 (a natural first guess) washes the metallic gradient out to a
    # flat pale champagne at large glyph sizes. 0.25 keeps the inner glow
    # while preserving the deep gold.
    bloom.putalpha(m.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.25)))
    tile.alpha_composite(bloom)
    # bevel: top rim light / bottom rim shade (3px bands inside the glyph)
    def shift(img, dx, dy):
        out = Image.new("L", (tw, th), 0)
        out.paste(img, (dx, dy))
        return out
    top_rim = ImageChops.subtract(m, shift(m, 0, 3))
    bot_rim = ImageChops.subtract(m, shift(m, 0, -3))
    light = Image.new("RGBA", (tw, th), (255, 252, 230, 0))
    light.putalpha(top_rim.point(lambda v: int(v * 0.85)))
    tile.alpha_composite(light)
    shade = Image.new("RGBA", (tw, th), (96, 58, 4, 0))
    shade.putalpha(bot_rim.point(lambda v: int(v * 0.8)))
    tile.alpha_composite(shade)
    # sheen: soft highlight band around 30-45% height
    sheen = Image.new("RGBA", (tw, th), (255, 255, 255, 0))
    sa = Image.new("L", (tw, th), 0)
    sd = ImageDraw.Draw(sa)
    for yy in range(th):
        c = yy / max(1, th - 1)
        a = max(0.0, 1.0 - abs(c - 0.38) / 0.16) * 46
        sd.line([(0, yy), (tw, yy)], fill=int(a))
    sheen.putalpha(ImageChops.multiply(sa, m))
    tile.alpha_composite(sheen)

def draw_line(base, glow, segs, font, cx, top_y):
    stroke = max(6, int(font.size * 0.05))
    total = line_width(segs, font)
    x_start = cx - total / 2
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    asc, desc = font.getmetrics()
    # glow (contour-hugging, per segment)
    x = x_start
    for t, g in segs:
        if g and g[2]:
            dil = stroke + int(font.size * 0.07)
            for blur, gain in ((font.size * 0.24, 0.55), (font.size * 0.11, 0.9), (font.size * 0.05, 1.0)):
                lay = Image.new("RGB", (W2, H2), (0, 0, 0))
                ld = ImageDraw.Draw(lay)
                col = tuple(int(c * gain) for c in g[2])
                ld.text((x, top_y), t, font=font, fill=col, stroke_width=dil, stroke_fill=col)
                glow.paste(ImageChops.add(glow, lay.filter(ImageFilter.GaussianBlur(blur))), (0, 0))
        x += d.textlength(t, font=font)
    # glyph tile: soft shadow, then per-segment outline (dark shade of its own color) + gradient fill
    pad = int(font.size * 0.75) + stroke * 2
    tw, th = int(total) + pad * 2, asc + desc + pad
    tile = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    gy = pad // 2
    sh = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.text((pad + 5, gy + 8), "".join(t for t, _ in segs), font=font, fill=(0, 0, 0, 200),
            stroke_width=stroke + 2, stroke_fill=(0, 0, 0, 200))
    tile.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    td = ImageDraw.Draw(tile)
    x = pad
    for t, g in segs:
        top, bot, _, outline = (g[:4] if g else (SILVER[0], SILVER[1], None, SILVER[3]))
        td.text((x, gy), t, font=font, fill=(0, 0, 0, 0), stroke_width=stroke, stroke_fill=outline + (255,))
        m = Image.new("L", (tw, th), 0)
        md = ImageDraw.Draw(m)
        md.text((x, gy), t, font=font, fill=255)
        tile.paste(Image.composite(vgrad_glyph(tw, th, m, top, bot), tile, m), (0, 0))
        if g and len(g) == 5 and g[4] == "DIVINE":
            _divine_effects(tile, m, tw, th)
        x += d.textlength(t, font=font)
    base.alpha_composite(tile, (int(x_start - pad), int(top_y - pad // 2)))

def build(base_img, lines, out, bright=0.8, contrast=1.14, color=1.05):
    scale = max(W2 / base_img.width, H2 / base_img.height)
    im = base_img.resize((round(base_img.width * scale), round(base_img.height * scale)), Image.LANCZOS)
    x0 = (im.width - W2) // 2
    y0 = (im.height - H2) // 2
    im = im.crop((x0, y0, x0 + W2, y0 + H2)).convert("RGB")
    im = ImageEnhance.Brightness(im).enhance(bright)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(color)
    glow = Image.new("RGB", (W2, H2), (0, 0, 0))
    scratch = im.convert("RGBA")
    for segs, font, cx, ty in lines:
        draw_line(scratch, glow, segs, font, cx, ty)
    lit = ImageChops.screen(im, glow)
    lit = ImageChops.screen(lit, glow.point(lambda v: int(v * 0.38)))
    base = lit.convert("RGBA")
    dummy = Image.new("RGB", (W2, H2), (0, 0, 0))
    for segs, font, cx, ty in lines:
        draw_line(base, dummy, segs, font, cx, ty)
    base.convert("RGB").save(out, quality=92)
    print("saved", out)

def anchored(segs, start, maxw, cx, end_y=1015):
    f = fit(segs, start, maxw)
    return (segs, f, cx, end_y - line_h(f))
