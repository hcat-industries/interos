#!/usr/bin/env python3
"""Build the InterOS branding kit from the attached source images."""
from pathlib import Path
import shutil

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ATT = ROOT / '.cloud-attachments'
OUT = ROOT / 'branding'

SRC = {
    'red': ATT / '7f22d5ea8be622168166181fc015fbe456faad972ed71338a0aef3c70e1686c4.webp',
    'light': ATT / '822f1906f86925a1410a523ea9811cb2d25ccb77af7e67e06735fb9a70f2aa02.webp',
    'dolomite': ATT / '44dafb921ffd8c1a64324e793ef1a85abe25d90b2c2af9496f3052308e86129f.webp',
    'os_logo': ATT / 'aff2b8663dd8d6d79b026acfa12861435b228014b4f7e0ce09f2fbd1b358436b.webp',
    'wordmark': ATT / '738ca0ae8f25b6f3677893aaaa988f37f4acf52b7a4a27184e2dd80b1ccb4426.webp',
}


def ensure_dirs():
    for sub in ('wallpapers', 'logos', 'icons/hicolor/status/scalable',
                'icons/hicolor/scalable/apps', 'pixmaps', 'gdm', 'plymouth',
                'calamares'):
        (OUT / sub).mkdir(parents=True, exist_ok=True)


def process_logo(src, white=False):
    """Remove the white background and return a tightly cropped RGBA logo."""
    im = Image.open(src).convert('RGB')
    px = im.load()
    w, h = im.size
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    opx = out.load()

    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            hi = max(r, g, b)
            lo = min(r, g, b)
            sat = hi - lo

            if sat > 36 and r > g + 20 and r > b + 20:
                # Red accent: keep the color, use the white background as alpha.
                a = int(min(255, max(0, 255 - lo) * 1.12))
                opx[x, y] = (r, g, b, a)
            else:
                # Black/gray (or white) text: alpha from whiteness.
                a = 255 - hi
                if a < 8:
                    a = 0
                if white:
                    opx[x, y] = (255, 255, 255, a)
                else:
                    opx[x, y] = (17, 17, 19, a)

    bbox = out.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox()
    out = out.crop(bbox)
    return out


def fit_square(logo, size, margin=0.06):
    """Put a logo on a transparent square canvas."""
    canvas = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    inner = int(size * (1 - 2 * margin))
    scale = min(inner / logo.width, inner / logo.height)
    new_w, new_h = max(1, int(logo.width * scale)), max(1, int(logo.height * scale))
    resized = logo.resize((new_w, new_h), Image.LANCZOS)
    canvas.alpha_composite(resized, ((size - new_w) // 2, (size - new_h) // 2))
    return canvas


def save_png(img, path):
    img.save(path, 'PNG')
    print('wrote', path.relative_to(ROOT), img.size)


def save_wallpaper(src, name, size=(1920, 1080)):
    im = Image.open(src).convert('RGB')
    im = im.resize(size, Image.LANCZOS)
    path = OUT / 'wallpapers' / name
    im.save(path, 'JPEG', quality=93, subsampling=0, optimize=True)
    print('wrote', path.relative_to(ROOT), im.size)
    return path


def main():
    ensure_dirs()

    # ---- wallpapers ----
    wp_dolomite = save_wallpaper(SRC['dolomite'], 'interos-dolomite.jpg')
    save_wallpaper(SRC['red'], 'interos-red.jpg')
    save_wallpaper(SRC['light'], 'interos-light.jpg')

    # GDM background: Dolomite photo with a soft dark fade at the bottom.
    gdm = Image.open(wp_dolomite).convert('RGBA')
    overlay = Image.new('RGBA', gdm.size, (0, 0, 0, 0))
    opx = overlay.load()
    w, h = gdm.size
    for y in range(h):
        t = max(0.0, (y - h * 0.45) / (h * 0.55))
        alpha = int(120 * t)
        for x in range(w):
            opx[x, y] = (10, 10, 14, alpha)
    gdm.alpha_composite(overlay)
    gdm_path = OUT / 'gdm' / 'interos-gdm-background.jpg'
    gdm.convert('RGB').save(gdm_path, 'JPEG', quality=92, subsampling=0)
    print('wrote', gdm_path.relative_to(ROOT))

    # ---- logos ----
    logo_dark = process_logo(SRC['os_logo'], white=False)
    logo_white = process_logo(SRC['os_logo'], white=True)
    word_dark = process_logo(SRC['wordmark'], white=False)
    word_white = process_logo(SRC['wordmark'], white=True)

    logo_dark.save(OUT / 'logos' / 'interos-logo-src.png')
    save_png(fit_square(logo_dark, 1024, 0.04), OUT / 'logos' / 'interos-logo.png')
    save_png(fit_square(logo_white, 1024, 0.04), OUT / 'logos' / 'interos-logo-white.png')
    save_png(fit_square(logo_dark, 256, 0.02), OUT / 'logos' / 'inter-mark.png')
    save_png(fit_square(logo_white, 256, 0.02), OUT / 'logos' / 'inter-mark-white.png')

    # Wordmark on a wide transparent canvas.
    def wide(logo, height, name):
        scale = height / logo.height
        resized = logo.resize((int(logo.width * scale), height), Image.LANCZOS)
        canvas_w = int(resized.width * 1.15)
        canvas = Image.new('RGBA', (canvas_w, height), (0, 0, 0, 0))
        canvas.alpha_composite(resized, ((canvas_w - resized.width) // 2, 0))
        save_png(canvas, OUT / 'logos' / name)

    wide(word_dark, 200, 'inter-wordmark.png')
    wide(word_white, 200, 'inter-wordmark-white.png')

    # Light-background square icon (for app launchers / about dialogs).
    def on_background(logo, size, bg, name):
        canvas = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        # Rounded square background.
        radius = int(size * 0.22)
        from PIL import ImageDraw
        draw = ImageDraw.Draw(canvas)
        draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=bg)
        inner = int(size * 0.68)
        scale = min(inner / logo.width, inner / logo.height)
        nw, nh = int(logo.width * scale), int(logo.height * scale)
        resized = logo.resize((nw, nh), Image.LANCZOS)
        canvas.alpha_composite(resized, ((size - nw) // 2, (size - nh) // 2))
        save_png(canvas, OUT / name)

    on_background(logo_dark, 1024, (255, 255, 255, 255),
                  'logos/interos-icon-white.png')
    on_background(logo_white, 1024, (200, 36, 46, 255),
                  'logos/interos-icon-red.png')

    # ---- hicolor icons (multiple sizes) ----
    apps_dir = OUT / 'icons' / 'hicolor'
    for size in (16, 24, 32, 48, 64, 128, 256, 512):
        d = apps_dir / f'{size}x{size}' / 'apps'
        d.mkdir(parents=True, exist_ok=True)
        icon = on_background(logo_dark, size, (255, 255, 255, 255),
                             f'logos/tmp-{size}.png')
        (OUT / 'logos' / f'tmp-{size}.png').replace(d / 'interos-logo.png')
        # Round look: also save as interos-welcome icon.
        shutil.copyfile(d / 'interos-logo.png', d / 'interos-welcome.png')
    # Transparent mark for the About panel.
    save_png(fit_square(logo_dark, 256, 0.02),
             apps_dir / '256x256' / 'apps' / 'interos-logo-transparent.png')

    # ---- pixmaps (system logo) ----
    fit_square(logo_dark, 256, 0.03).save(OUT / 'pixmaps' / 'interos-logo.png')
    fit_square(logo_white, 256, 0.03).save(OUT / 'pixmaps' / 'interos-logo-white.png')
    print('wrote pixmaps')

    # ---- GDM logo ----
    fit_square(logo_white, 512, 0.03).save(OUT / 'gdm' / 'interos-gdm-logo.png')
    print('wrote gdm logo')

    # ---- Plymouth watermark ----
    fit_square(logo_white, 256, 0.03).save(OUT / 'plymouth' / 'interos-watermark.png')
    print('wrote plymouth watermark')

    # ---- Calamares branding ----
    fit_square(logo_dark, 512, 0.03).save(OUT / 'calamares' / 'logo.png')
    fit_square(logo_white, 256, 0.03).save(OUT / 'calamares' / 'logo-white.png')
    for i, (name, label) in enumerate((('interos-dolomite.jpg', 'Dolomite'),
                                       ('interos-red.jpg', 'Made for people'),
                                       ('interos-light.jpg', 'Open source'))):
        im = Image.open(OUT / 'wallpapers' / name).convert('RGB')
        im = im.resize((600, 338), Image.LANCZOS)
        im.save(OUT / 'calamares' / f'slide-{i + 1}.jpg', 'JPEG', quality=90)
    print('wrote calamares assets')

    # ---- symbolic workspace icon ----
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">
  <rect x="1.5" y="1.5" width="5.5" height="5.5" rx="1.4" fill="#ffffff"/>
  <rect x="9" y="1.5" width="5.5" height="5.5" rx="1.4" fill="#ffffff"/>
  <rect x="1.5" y="9" width="5.5" height="5.5" rx="1.4" fill="#ffffff"/>
  <rect x="9" y="9" width="5.5" height="5.5" rx="1.4" fill="#ffffff" fill-opacity="0.6"/>
</svg>
'''
    status = apps_dir / 'scalable' / 'status'
    status.mkdir(parents=True, exist_ok=True)
    (status / 'inter-workspace-symbolic.svg').write_text(svg, encoding='utf-8')
    shutil.copyfile(status / 'inter-workspace-symbolic.svg',
                    OUT / 'icons' / 'hicolor' / 'status' / 'scalable' /
                    'inter-workspace-symbolic.svg')
    print('wrote inter-workspace-symbolic.svg')


if __name__ == '__main__':
    main()
