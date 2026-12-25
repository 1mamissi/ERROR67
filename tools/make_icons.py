#!/usr/bin/env python3
"""Generate ERROR 67 launcher icons: CRT background + glitch wordmark."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent.parent
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BASE = 512
DENSITIES = {
    "mdpi": 1.0,
    "hdpi": 1.5,
    "xhdpi": 2.0,
    "xxhdpi": 3.0,
    "xxxhdpi": 4.0,
}


def rounded_mask(size, radius):
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size - 1, size - 1), radius=radius, fill=255
    )
    return mask


def circle_mask(size):
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    return mask


def background(size=BASE):
    img = Image.new("RGBA", (size, size), (5, 14, 17, 255))
    draw = ImageDraw.Draw(img)

    for y in range(size):
        t = y / max(1, size - 1)
        r = round(3 + 5 * t)
        g = round(11 + 15 * t)
        b = round(14 + 15 * t)
        draw.line((0, y, size, y), fill=(r, g, b, 255))

    # CRT scanlines and a faint screen grid.
    for y in range(0, size, 4):
        draw.line((0, y, size, y), fill=(7, 23, 27, 110))
    for x in range(0, size, 32):
        draw.line((x, 0, x, size), fill=(10, 38, 42, 70))
    for y in range(0, size, 32):
        draw.line((0, y, size, y), fill=(10, 38, 42, 70))

    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(
        (size * 0.16, size * 0.16, size * 0.84, size * 0.84),
        fill=(31, 100, 97, 95),
    )
    glow = glow.filter(ImageFilter.GaussianBlur(size * 0.12))
    img = Image.alpha_composite(img, glow)

    # Darken the corners slightly to frame the CRT.
    shade = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.rectangle((0, 0, size, size), outline=(0, 0, 0, 160), width=round(size * 0.035))
    shade = shade.filter(ImageFilter.GaussianBlur(size * 0.025))
    img = Image.alpha_composite(img, shade)
    return img


def foreground(size=BASE):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    center = size / 2
    err_font = ImageFont.truetype(FONT_MONO, round(size * 0.083))
    num_font = ImageFont.truetype(FONT_BOLD, round(size * 0.34))
    sub_font = ImageFont.truetype(FONT_MONO, round(size * 0.029))

    err_y = size * 0.285
    num_y = size * 0.532
    sub_y = size * 0.748

    def text_layer(text, font, xy, fill):
        layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text(xy, text, font=font, fill=fill, anchor="mm")
        return layer

    # Red/cyan offset copies give the number a small analogue glitch.
    img = Image.alpha_composite(
        img, text_layer("67", num_font, (center - size * 0.018, num_y + size * 0.006), (255, 77, 65, 155))
    )
    img = Image.alpha_composite(
        img, text_layer("67", num_font, (center + size * 0.018, num_y - size * 0.004), (70, 215, 211, 120))
    )
    img = Image.alpha_composite(
        img, text_layer("67", num_font, (center, num_y), (225, 231, 216, 255))
    )
    img = Image.alpha_composite(
        img, text_layer("ERROR", err_font, (center, err_y), (255, 102, 76, 255))
    )

    draw = ImageDraw.Draw(img)
    line_y = size * 0.675
    draw.line(
        (size * 0.36, line_y, size * 0.64, line_y),
        fill=(76, 166, 155, 220),
        width=max(2, round(size * 0.006)),
    )
    img = Image.alpha_composite(
        img, text_layer("UNCLAIMED COMPUTER", sub_font, (center, sub_y), (157, 183, 172, 235))
    )
    return img


def main():
    bg = background()
    fg = foreground()
    composite = Image.alpha_composite(bg, fg).convert("RGB")
    composite.save(ROOT / "icon-source.png")

    # Legacy icons for Android 6/7 launchers.
    square_source = composite.resize((BASE, BASE), Image.Resampling.LANCZOS).convert("RGBA")
    square = Image.new("RGBA", (BASE, BASE), (0, 0, 0, 0))
    square.paste(square_source, (0, 0), rounded_mask(BASE, round(BASE * 0.22)))
    circle = Image.new("RGBA", (BASE, BASE), (0, 0, 0, 0))
    circle.paste(square_source, (0, 0), circle_mask(BASE))

    # Adaptive icons: full-bleed background layer, transparent glyph layer.
    for name, scale in DENSITIES.items():
        mipmap = ROOT / "res" / f"mipmap-{name}"
        mipmap.mkdir(parents=True, exist_ok=True)
        px = round(48 * scale)
        square.resize((px, px), Image.Resampling.LANCZOS).save(mipmap / "ic_launcher.png")
        circle.resize((px, px), Image.Resampling.LANCZOS).save(
            mipmap / "ic_launcher_round.png"
        )

        drawable = ROOT / "res" / f"drawable-{name}"
        drawable.mkdir(parents=True, exist_ok=True)
        layer_px = round(108 * scale)
        bg.resize((layer_px, layer_px), Image.Resampling.LANCZOS).save(
            drawable / "ic_launcher_background.png"
        )
        fg.resize((layer_px, layer_px), Image.Resampling.LANCZOS).save(
            drawable / "ic_launcher_foreground.png"
        )

    print("Icons generated.")


if __name__ == "__main__":
    main()
