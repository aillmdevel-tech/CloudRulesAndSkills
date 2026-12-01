#!/usr/bin/env python3
"""Store covers from 16:9 / 2:3 / 1:1 sources: all CrazyGames + Playgama sizes, sharpness, upscale factor, contact sheet. See ../references/covers.md."""
import argparse, os, sys
from PIL import Image, ImageFilter

SIZES = [('landscape', 1920, 1080), ('portrait', 800, 1200), ('icon', 800, 800), ('icon', 512, 512), ('portrait', 1080, 1920)]
MAX_UP, MIN_SHARP = 1.25, 1.0


def sharp(im):
    L = im.convert('L'); w, h = L.size; s = L.resize((w // 2, h // 2)).resize((w, h))
    a, b = L.tobytes()[::7], s.tobytes()[::7]
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a)


def fit(im, w, h):
    s = max(w / im.width, h / im.height)
    r = im.resize((round(im.width * s), round(im.height * s)), Image.Resampling.LANCZOS)
    x, y = (r.width - w) // 2, (r.height - h) // 2
    return r.crop((x, y, x + w, y + h)), s


def tall(im, w, h):
    """2:3 source -> 9:16 without cutting the sides: the sky and ground bands are stretched."""
    s = w / im.width; r = im.resize((w, round(im.height * s)), Image.Resampling.LANCZOS)
    add = h - r.height
    if add <= 0: return fit(im, w, h)
    t, b = add * 3 // 5, add - add * 3 // 5
    ht, hb = max(40, r.height // 27), max(120, r.height // 7)
    out = Image.new('RGB', (w, h))
    out.paste(r.crop((0, 0, w, ht)).resize((w, ht + t), Image.Resampling.BICUBIC), (0, 0))
    out.paste(r.crop((0, ht, w, r.height - hb)), (0, ht + t))
    out.paste(r.crop((0, r.height - hb, w, r.height)).resize((w, hb + b), Image.Resampling.BICUBIC), (0, r.height - hb + t))
    return out, s


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ('landscape', 'portrait', 'icon'): p.add_argument('--' + k)
    p.add_argument('--out', required=True); p.add_argument('--force', action='store_true', help='overwrite existing covers')
    a = p.parse_args(); src = {k: Image.open(getattr(a, k)).convert('RGB') for k in ('landscape', 'portrait', 'icon') if getattr(a, k)}
    if not src: sys.exit('нужен хотя бы один источник')
    os.makedirs(a.out, exist_ok=True); made, bad = [], 0
    for k, w, h in SIZES:
        if k not in src: continue
        n = f"{'square' if (w, h) == (800, 800) else k}_{w}x{h}.jpg"; f = os.path.join(a.out, n)
        if os.path.exists(f) and not a.force: print(f'пропуск {n}: уже есть (--force заменит)'); made.append(f); continue
        im, s = tall(src[k], w, h) if (w, h) == (1080, 1920) else fit(src[k], w, h)
        raw = sharp(im); im = im.filter(ImageFilter.UnsharpMask(1.2, 60, 2))
        im.save(f, quality=93, subsampling=0); made.append(f)
        warn = ([f'растянуто ×{s:.2f}'] if s > MAX_UP else []) + ([f'мягко'] if w >= 1900 and sharp(im) < MIN_SHARP else []) + (['> 2 МБ'] if os.path.getsize(f) > 2e6 else [])
        bad += bool(warn)
        print(f"{'✗' if warn else 'OK'} {n} ×{s:.2f} резкость {raw:.2f} → {sharp(im):.2f} {os.path.getsize(f) // 1024} КБ {'; '.join(warn)}")
    ims = [Image.open(f) for f in made]; H = 420
    big = [i.resize((round(i.width * H / i.height), H)) for i in ims]; small = [i.resize((120, round(120 * i.height / i.width))) for i in ims]
    W = Image.new('RGB', (sum(i.width + 8 for i in big), H + 230), '#222'); x = 0
    for b, t in zip(big, small): W.paste(b, (x, 0)); W.paste(t, (x, H + 8)); x += b.width + 8
    os.makedirs(os.path.join(a.out, 'src'), exist_ok=True); W.save(os.path.join(a.out, 'src', 'sheet.jpg'), quality=88)
    print('лист:', os.path.join(a.out, 'src', 'sheet.jpg')); sys.exit(1 if bad else 0)


if __name__ == '__main__': main()
