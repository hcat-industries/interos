#!/usr/bin/env python3
"""Generate the InterOS boot splash for syslinux (BIOS) and GRUB (UEFI).

Output:
  iso/config/bootloaders/isolinux/splash.png
  iso/config/bootloaders/grub-pc/splash.png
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


if __name__ == '__main__':
    main()
