#!/usr/bin/env python3
"""Generate the InterOS boot splash for syslinux (BIOS) and GRUB (UEFI).

Output:
  iso/config/bootloaders/isolinux/splash.png
  iso/config/bootloaders/grub-pc/splash.png
  iso/config/bootloaders/grub-pc/live-theme/select_*.png
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG = os.path.join(ROOT, 'branding', 'wallpapers', 'interos-red.jpg')
LOGO = os.path.join(ROOT, 'branding', 'pixmaps', 'interos-logo-white.png')
OUTS = [
    os.path.join(ROOT, 'iso', 'config', 'bootloaders', 'isolinux', 'splash.png'),
    os.path.join(ROOT, 'iso', 'config', 'bootloaders', 'grub-pc', 'splash.png'),
]
THEME_DIR = os.path.join(ROOT, 'iso', 'config', 'bootloaders', 'grub-pc', 'live-theme')
SELECT_COLOR = (200, 36, 46, 255)

W, H = 640, 480
FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_REG = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def cover(im, w, h):
    iw, ih = im.size
    scale = max(w / iw, h / ih)
    nw, nh = int(iw * scale + 0.5), int(ih * scale + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    left = (nw - w) // 2
    top = (nh - h) // 2
    return im.crop((left, top, left + w, top + h))


def main():
    base = cover(Image.open(BG).convert('RGB'), W, H)
    base = ImageEnhance.Brightness(base).enhance(0.62)

    # Dark panel on the left for readable menu text.
    shade = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    px = shade.load()
    for x in range(W):
        if x < int(W * 0.58):
            a = 185 - int(x * 60 / (W * 0.58))
        else:
            a = max(0, 125 - int((x - W * 0.58) * 200 / (W * 0.42)))
        for y in range(H):
            px[x, y] = (18, 8, 10, a)
    img = Image.alpha_composite(base.convert('RGBA'), shade).convert('RGB')
    draw = ImageDraw.Draw(img)

    # Logo.
    logo = Image.open(LOGO).convert('RGBA')
    lw = 140
    lh = int(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    img.paste(logo, (30, 20), logo)

    # Title text.
    f_title = font(FONT_BOLD, 24)
    f_sub = font(FONT_REG, 14)
    f_small = font(FONT_REG, 11)
    draw.text((188, 24), 'InterOS 1.0.0', font=f_title, fill=(255, 255, 255))
    draw.text((188, 56), 'Dolomite', font=f_sub, fill=(255, 222, 222))
    draw.text((188, 78), 'Developer Preview', font=f_small, fill=(255, 255, 255))
    draw.text((30, H - 24), 'Inter Computing', font=f_small, fill=(255, 220, 220))

    # Thin red accent line under the header.
    draw.rectangle((30, 108, 300, 110), fill=(200, 36, 46))

    for out in OUTS:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        img.save(out, 'PNG', optimize=True)
        print('wrote', out)

    make_select_slices()


def make_select_slices():
    """Make the 9-slice red highlight used by the GRUB boot menu."""
    os.makedirs(THEME_DIR, exist_ok=True)
    # One rounded rectangle, split into 8x8 tiles for GRUB's 9-slice.
    full = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
    draw = ImageDraw.Draw(full)
    draw.rounded_rectangle((0, 0, 23, 23), radius=5, fill=SELECT_COLOR)
    names = ['nw', 'n', 'ne', 'w', 'c', 'e', 'sw', 's', 'se']
    for i, name in enumerate(names):
        row, col = divmod(i, 3)
        tile = full.crop((col * 8, row * 8, col * 8 + 8, row * 8 + 8))
        out = os.path.join(THEME_DIR, f'select_{name}.png')
        tile.save(out, 'PNG', optimize=True)
        print('wrote', out)


if __name__ == '__main__':
    main()
