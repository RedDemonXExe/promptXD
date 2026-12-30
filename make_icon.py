"""Generate PromptXD's custom Windows icon and high-resolution logo."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


OUTPUT_DIR = Path(__file__).resolve().parent
BLUE = "#2563EB"
GOLD = "#FACC15"
WHITE = "#FFFFFF"
SIZES = (256, 128, 64, 32, 16)


def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def squircle_mask(size: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    margin = max(2, size // 18)
    radius = max(8, size // 5)
    draw.rounded_rectangle(
        (margin, margin, size - margin - 1, size - margin - 1),
        radius=radius,
        fill=255,
    )
    return mask


def draw_logo(size: int) -> Image.Image:
    scale = size / 256
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    margin = max(3, round(8 * scale))
    shadow_draw.rounded_rectangle(
        (margin, margin + round(5 * scale), size - margin, size - margin + round(5 * scale)),
        radius=max(10, round(52 * scale)),
        fill=(15, 23, 42, 90),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(max(1, round(5 * scale))))
    canvas.alpha_composite(shadow)

    background = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    background_draw = ImageDraw.Draw(background)
    inset = max(2, round(8 * scale))
    background_draw.rounded_rectangle(
        (inset, inset, size - inset - 1, size - inset - 1),
        radius=max(8, round(52 * scale)),
        fill=BLUE,
    )
    background.putalpha(squircle_mask(size))
    canvas.alpha_composite(background)

    overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    border = max(1, round(3 * scale))
    inset = max(4, round(12 * scale))
    draw.rounded_rectangle(
        (inset, inset, size - inset - 1, size - inset - 1),
        radius=max(8, round(46 * scale)),
        outline=(255, 255, 255, 72),
        width=border,
    )

    bolt_points = [
        (round(64 * scale), round(48 * scale)),
        (round(128 * scale), round(48 * scale)),
        (round(104 * scale), round(108 * scale)),
        (round(146 * scale), round(108 * scale)),
        (round(74 * scale), round(210 * scale)),
        (round(94 * scale), round(142 * scale)),
        (round(54 * scale), round(142 * scale)),
    ]
    draw.polygon(bolt_points, fill=GOLD)
    draw.polygon(
        [(round(x + 4 * scale), round(y + 4 * scale)) for x, y in bolt_points],
        fill=(255, 255, 255, 120),
    )

    x_text = "xD"
    text_size = max(12, round(74 * scale))
    text_font = font(text_size)
    bbox = draw.textbbox((0, 0), x_text, font=text_font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    text_x = round((size - text_width) / 2 + 24 * scale)
    text_y = round((size - text_height) / 2 - 4 * scale - bbox[1])
    draw.text((text_x + round(3 * scale), text_y + round(4 * scale)), x_text, font=text_font,
              fill=(15, 23, 42, 110))
    draw.text((text_x, text_y), x_text, font=text_font, fill=WHITE)
    canvas.alpha_composite(overlay)
    return canvas


def main() -> None:
    frames = [draw_logo(size) for size in SIZES]
    frames[0].save(
        OUTPUT_DIR / "promptxd_logo.png",
        format="PNG",
        optimize=True,
    )
    frames[0].save(
        OUTPUT_DIR / "promptxd.ico",
        format="ICO",
        sizes=[(size, size) for size in SIZES],
        append_images=frames[1:],
    )
    print("Generated promptxd_logo.png and promptxd.ico")


if __name__ == "__main__":
    main()
