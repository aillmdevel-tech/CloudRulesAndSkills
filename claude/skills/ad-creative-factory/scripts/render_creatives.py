#!/usr/bin/env python3
"""Сборка рекламных роликов из настоящих дублей по brief.json (hook / conflict / payoff / CTA).

render_creatives.py --brief brief.json --project ИГРА --out publish-output/<slug>/videos [--only id] [--draft] [--lang en]

Идемпотентно: ролик пересобирается, только когда изменились его исходники, текст или настройки (render-cache.json).
Текст рисует Pillow; звук — игры, приведён к −16 LUFS. Кадр другой ориентации кладётся
карточкой на размытом фоне, без чёрных полос и без растягивания.
"""
import argparse, json, sys, tempfile, textwrap
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SIZES = {'16:9': (1920, 1080), '9:16': (1080, 1920), '1:1': (1080, 1080)}
END = 2.0   # финальная карточка, с
FONTS = ['/System/Library/Fonts/Supplemental/Arial Black.ttf', '/System/Library/Fonts/Supplemental/Arial Unicode.ttf', '/Library/Fonts/Arial Unicode.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']


def font(size, path=''):
    for p in [path, *FONTS]:
        if p and Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def label(text, W, size, fill, bg, fpath, maxw=.86):
    """Плашка с текстом; перенос по словам, чтобы влезло в ширину кадра."""
    while True:
        f = font(size, fpath); d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
        for n in (40, 24, 16, 12):
            lines = textwrap.wrap(text, n) or ['']
            w = max(d.textlength(l, font=f) for l in lines)
            if w <= W * maxw: break
        if w <= W * maxw or size < 24: break
        size = int(size * .9)
    lh = int(size * 1.15); pad = int(size * .45)
    im = Image.new('RGBA', (int(w) + pad * 2, lh * len(lines) + pad * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=pad, fill=bg)
    for i, l in enumerate(lines):
        d.text((im.width / 2, pad + lh * i + lh / 2), l, font=f, fill=fill, anchor='mm', stroke_width=max(2, size // 18), stroke_fill='#00000088')
    return im


def overlay(W, H, im, y):
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c.alpha_composite(im, ((W - im.width) // 2, int(H * y - im.height / 2))); return c


def seg_file(s, rt, root):
    """Исходник сегмента; files["9:16"] — тот же момент, снятый в другом формате (тайминги общие)."""
    f = Path((s.get('files') or {}).get(rt, s['file'])); return f if f.is_absolute() else Path(root) / f


def fit_filter(W, H, src, mode=''):
    """Та же ориентация -> заполнение с кадрированием; иначе карточка на размытом фоне."""
    if mode == 'crop' or mode != 'card' and abs(src['w'] / src['h'] - W / H) < .35:
        return f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1'
    return f'split[a][b];[a]scale={W//4}:{H//4}:force_original_aspect_ratio=increase,crop={W//4}:{H//4},boxblur=12,scale={W}:{H},eq=brightness=-0.12[bg];[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1'


def plan(segs, total):
    """Режем сегменты под длину: сначала сокращаем середину, хук и развязка остаются. Возвращает [(seg,in,out)]."""
    out = [[s, float(s['in']), float(s['out'])] for s in segs]
    have = sum(o - i for _, i, o in out); want = total - END
    if have < want - .05:
        return out, have
    extra = have - want
    for x in sorted((x for x in out if x[0]['beat'] == 'conflict'), key=lambda x: x[1] - x[2]):
        cut = min(extra, max(0, x[2] - x[1] - 1.0)); x[2] -= cut; extra -= cut
    for x in sorted(out, key=lambda x: x[1] - x[2]):
        cut = min(extra, max(0, x[2] - x[1] - 1.2)); x[2] -= cut; extra -= cut
    return out, want


def endcard(W, H, g, c, b, lang, last):
    im = last.convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * .55)).convert('RGBA')
    ic = b.get('icon') and Path(b['icon']).exists()
    if ic:
        i = Image.open(b['icon']).convert('RGBA'); s = int(min(W, H) * .3); i = i.resize((s, s))
        m = Image.new('L', (s, s), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, s, s), s // 5, fill=255)
        im.paste(i, ((W - s) // 2, int(H * .32 - s / 2)), m)
    col = b.get('colors', {})
    im = Image.alpha_composite(im, overlay(W, H, label(g['name'], W, int(min(W, H) * .085), '#ffffff', (0, 0, 0, 0), b.get('font', '')), .57))
    return Image.alpha_composite(im, overlay(W, H, label(c['cta'][lang], W, int(min(W, H) * .07), col.get('text', '#fff'), col.get('cta', '#22c55e'), b.get('font', '')), .74)).convert('RGB')


def ff(args):
    r = run(['ffmpeg', '-y', '-v', 'error', *args], timeout=1200)
    if r.returncode:
        raise RuntimeError(r.stderr[-600:])


def render(b, c, lang, rt, total, root, out, draft):
    W, H = SIZES[rt]; k = .5 if draft else 1; W, H = int(W * k) // 2 * 2, int(H * k) // 2 * 2
    segs, _ = plan(c['segments'], total); col = b.get('colors', {})
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); parts = []; body = sum(o - i for _, i, o in segs)
        for n, (s, i, o) in enumerate(segs):
            f = seg_file(s, rt, root); src = probe(f); mode = (s.get('fit') or {}).get(rt, '')
            if o > src['dur'] + .05: raise RuntimeError(f'{f.name}: out {o} > длины {src["dur"]:.1f}')
            p = td / f'{n}.mp4'; aud = ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo'] if not src['acodec'] else []
            ff(['-ss', i, '-t', round(o - i, 3), '-i', f, *aud, '-filter_complex', f'[0:v]{fit_filter(W, H, src, mode)},fps=30,scale=out_range=tv:out_color_matrix=bt709,format=yuv420p[v]', '-map', '[v]', '-map', '1:a' if aud else '0:a', '-t', round(o - i, 3), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '48000', '-ac', '2', p])
            parts.append(p)
        (td / 'l.txt').write_text(''.join(f"file '{p}'\n" for p in parts))
        ff(['-f', 'concat', '-safe', '0', '-i', td / 'l.txt', '-c', 'copy', td / 'body.mp4'])
        ff(['-sseof', '-0.3', '-i', td / 'body.mp4', '-frames:v', '1', td / 'last.png'])
        endcard(W, H, b['game'], c, b, lang, Image.open(td / 'last.png')).save(td / 'end.png')
        ys = {'16:9': .91, '9:16': .74, '1:1': .91}[rt]  # низ 9:16 занят карточкой приложения сети
        overlay(W, H, label(c['caption'][lang], W, int(min(W, H) * .045), col.get('text', '#fff'), col.get('accent', '#ff3b30'), b.get('font', '')), (c.get('caption_y') or {}).get(rt, ys)).save(td / 'cap.png')
        overlay(W, H, label(c['payoff'][lang], W, int(min(W, H) * .058), col.get('text', '#fff'), col.get('accent', '#ff3b30'), b.get('font', '')), ys).save(td / 'pay.png')
        hook = sum(o - i for s, i, o in segs if s['beat'] == 'hook') or 2.5; hook = max(1.8, min(hook, 3.5))
        pay = body - sum(o - i for s, i, o in segs if s['beat'] == 'payoff')
        music = b.get('music') and (Path(root) / b['music']); mus = ['-stream_loop', '-1', '-i', music] if music and music.exists() else []
        rate = int(min(12000, float(b.get('max_mb', 9.7)) * 8192 / (body + END) - 200))  # Unity советует ≤10 МБ на ролик
        af = f'[0:a]apad=pad_dur={END}[g];' + (f'[4:a]volume=0.35[m];[g][m]amix=inputs=2:duration=first:normalize=0[x];' if mus else '[g]anull[x];') + f'[x]loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=out:st={body + END - .5:.2f}:d=0.5[a]'
        ff(['-i', td / 'body.mp4', '-i', td / 'cap.png', '-i', td / 'pay.png', '-i', td / 'end.png', *mus, '-filter_complex',
            f"[0:v]tpad=stop_mode=clone:stop_duration={END}[v0];[v0][1:v]overlay=enable='between(t,0.15,{hook})'[v1];[v1][2:v]overlay=enable='between(t,{pay:.2f},{min(pay + 2, body):.2f})'[v2];[v2][3:v]overlay=enable='gte(t,{body:.2f})',scale=out_range=tv:out_color_matrix=bt709,format=yuv420p[v];" + af,
            '-map', '[v]', '-map', '[a]', '-t', round(body + END, 3), '-c:v', 'libx264', '-preset', 'veryfast' if draft else 'slow', '-crf', '24' if draft else '20', '-maxrate', f'{rate}k', '-bufsize', f'{rate}k', '-color_range', 'tv', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', out])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--brief', required=True); ap.add_argument('--project', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--only', nargs='*'); ap.add_argument('--lang', nargs='*'); ap.add_argument('--ratio', nargs='*'); ap.add_argument('--draft', action='store_true')
    a = ap.parse_args(); need('ffmpeg')
    b = json.loads(Path(a.brief).read_text('utf-8')); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if b.get('icon') and not Path(b['icon']).is_absolute(): b['icon'] = str(Path(a.project) / b['icon'])
    cachef = out / 'render-cache.json'; cache = json.loads(cachef.read_text()) if cachef.exists() else {}
    for c in b['concepts']:
        if a.only and c['id'] not in a.only: continue
        if not {s['beat'] for s in c['segments']} >= {'hook', 'conflict', 'payoff'}:
            sys.exit(f'{c["id"]}: нужны биты hook, conflict, payoff')
        for total in c['durations']:
            have = sum(float(s['out']) - float(s['in']) for s in c['segments']) + END
            if have < total - .5:
                print(f'! {c["id"]}: материала {have:.1f} с, {total} с не собрать — пропуск'); continue
            for lang in a.lang or b['languages']:
                for rt in a.ratio or c['ratios']:
                    name = f'{c["id"]}_{rt.replace(":", "x")}_{total}s_{lang}{"_draft" if a.draft else ""}.mp4'; dst = out / name
                    files = []
                    for s in c['segments']:
                        f = seg_file(s, rt, a.project)
                        st = f.stat(); files.append([str(f), st.st_size, int(st.st_mtime)])
                    key = hashlib.sha256(json.dumps([c, b['game'], b.get('colors'), b.get('icon'), b.get('max_mb'), b.get('music'), lang, rt, total, a.draft, files, Path(__file__).stat().st_mtime], ensure_ascii=False).encode()).hexdigest()
                    if dst.exists() and cache.get(name) == key:
                        print('= ', name); continue
                    render(b, c, lang, rt, total, a.project, dst, a.draft)
                    cache[name] = key; cachef.write_text(json.dumps(cache, indent=1)); p = probe(dst)
                    print('OK', name, f'{p["w"]}x{p["h"]} {p["dur"]:.1f}s {p["mb"]:.1f}MB')


if __name__ == '__main__':
    main()
