#!/usr/bin/env python3
"""Проверка страницы Google Play: тексты по языкам, графика, правдивость.

validate_listing.py --dir publish-output/<slug>/listing [--out report.json]

listing/listing.json: {"package","default_locale","facts":{"multiplayer":false,"offline":true,"ads":false,"iap":false},
  "locales":{"en-US":{"titles":["a","b","c"],"title":"a","short":"","full":"","keywords":["…"],"alt":{"phone_1.png":"…"}}},
  "video":"https://www.youtube.com/watch?v=…","sources":{"phone_1.png":"дубль/команда запуска"}}
Графика: icon_512.png, feature_1024x500.(png|jpg), screenshots/<locale|default>/phone_*.png|jpg, tablet_*.
"""
import argparse, re, sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *

R = jread(SKILL / 'data/play_rules.json')
BAN = r'\b(best|top|#\s?1|number one|free|no ads|ad[- ]free|sale|discount|% off|million downloads|new|editor.?s choice|app of the year|лучш\w+|бесплатн\w*|скидк\w*|топ)\b|№\s?1'
CTA = r'\b(download now|install now|play now|update now|try now|скачай(те)?|установи(те)?)\b'
BRANDS = r'(?i)\b(roblox|minecraft|fortnite|brawl stars|among us|steal a brainrot|grow a garden|gta|pokemon|pokémon|mario|subway surfers|stumble guys)\b'
EMOJI = re.compile('[\U0001F000-\U0001FAFF☀-➿⭐⭕]')


def text_checks(rep, loc, d, facts):
    t, s, f = d.get('title', ''), d.get('short', ''), d.get('full', ''); L = R['text']
    rep.add(0 < len(t) <= L['title'], f'{loc}: название ≤{L["title"]}', len(t)); rep.add(0 < len(s) <= L['short'], f'{loc}: краткое ≤{L["short"]}', len(s)); rep.add(0 < len(f) <= L['full'], f'{loc}: полное ≤{L["full"]}', len(f))
    vs = d.get('titles', [])
    if vs:
        rep.add(len({v.lower() for v in vs}) >= 3, f'{loc}: 3 варианта названия', vs); rep.add(all(len(v) <= L['title'] for v in vs), f'{loc}: все варианты ≤30', [v for v in vs if len(v) > L['title']] or ''); rep.add(t in vs, f'{loc}: название из вариантов')
        near = [(a, b) for i, a in enumerate(vs) for b in vs[i + 1:] if SequenceMatcher(None, a.lower(), b.lower()).ratio() > .85]; rep.add(not near, f'{loc}: варианты различаются', near or '')
    for n, x in (('название', t), ('краткое', s)):
        m = re.search(BAN, x, re.I); rep.add(not m, f'{loc}: {n} без рекламных слов', m.group(0) if m else '')
        rep.add(not EMOJI.search(x), f'{loc}: {n} без эмодзи'); rep.add(not re.search(r'[!?.]{2,}|[★☆•~*]{2,}', x), f'{loc}: {n} без повторов знаков')
        caps = [w for w in re.findall(r'[A-ZА-ЯЁ]{4,}', x)]; rep.add(not caps, f'{loc}: {n} без КАПСА', caps or '')
    m = re.search(CTA, s, re.I); rep.add(not m, f'{loc}: краткое без призыва', m.group(0) if m else '')
    br = set(re.findall(BRANDS, ' '.join((t, s, f, *vs)))); rep.add(not br, f'{loc}: без чужих брендов', br or '')
    ks = d.get('keywords', []); low = f.lower(); words = re.findall(r'\w+', low)
    for k in ks:
        n = low.count(k.lower()); dens = n * len(k.split()) / max(len(words), 1)
        if n > 5 or dens > .03 and n > 2: rep.add(False, f'{loc}: переспам «{k}»', f'{n} раз')
    for w, n in Counter(w for w in words if len(w) > 4).most_common(3):
        if n > 8 and n / max(len(words), 1) > .05: rep.warn(f'{loc}: слово «{w}» {n} раз')
    if len(f) < 500: rep.warn(f'{loc}: полное описание короткое', len(f))
    claims = {'multiplayer': r'multiplayer|online with friends|real players|мультиплеер|с друзьями онлайн', 'ads': None, 'offline': r'\boffline\b|без интернета'}
    if not facts.get('multiplayer') and re.search(claims['multiplayer'], f + s, re.I): rep.add(False, f'{loc}: обещан мультиплеер, которого нет')
    if not facts.get('offline') and re.search(claims['offline'], f + s, re.I): rep.add(False, f'{loc}: обещан офлайн, которого нет')
    if facts.get('ads') and re.search(r'\bno ads\b|без рекламы', f + s, re.I): rep.add(False, f'{loc}: «без рекламы», но реклама есть')


def img(p):
    from PIL import Image
    i = Image.open(p); i.load(); return i


def graphics(rep, d, j):
    ic = d / 'icon_512.png'
    if rep.add(ic.exists(), 'иконка icon_512.png'):
        i = img(ic); rep.add(list(i.size) == R['icon']['size'] and i.format == 'PNG' and i.mode in ('RGBA', 'RGB'), 'иконка 512×512 PNG', f'{i.size} {i.format} {i.mode}'); rep.add(ic.stat().st_size <= R['icon']['max_kb'] * 1024, 'иконка ≤1 МБ', ic.stat().st_size)
        if i.mode != 'RGBA': rep.warn('иконка: спецификация 32-bit PNG с альфой', i.mode)
        if i.mode == 'RGBA' and i.getpixel((2, 2))[3] < 250: rep.warn('иконка: прозрачные углы', 'Play сам скругляет; нужен полный квадрат')
    fg = next((d / f'feature_1024x500.{e}' for e in ('png', 'jpg', 'jpeg') if (d / f'feature_1024x500.{e}').exists()), None)
    if rep.add(bool(fg), 'feature graphic'):
        i = img(fg); rep.add(list(i.size) == R['feature']['size'], 'feature 1024×500', i.size); rep.add(i.mode == 'RGB', 'feature без альфы', i.mode)
    S = R['screens']; sd = d / 'screenshots'; hashes = {}
    for loc in sorted(x for x in sd.iterdir() if x.is_dir()) if sd.exists() else []:
        for kind in ('phone', 'tablet'):
            fs = sorted(f for f in loc.iterdir() if f.name.startswith(kind + '_') and f.suffix.lower() in ('.png', '.jpg', '.jpeg'))
            if not fs:
                if kind == 'phone': rep.add(False, f'{loc.name}: скриншоты телефона')
                else: rep.warn(f'{loc.name}: нет скриншотов планшета')
                continue
            rep.add(S['min'] <= len(fs) <= S['max'], f'{loc.name}/{kind}: {S["min"]}–{S["max"]} штук', len(fs)); good = 0
            for f in fs:
                i = img(f); w, h = i.size; ok = S['side_min'] <= min(w, h) and max(w, h) <= S['side_max'] and max(w, h) <= S['max_ratio'] * min(w, h)
                rep.add(ok, f'{f.name}: размер', (w, h)); rep.add(i.mode == 'RGB', f'{f.name}: без альфы', i.mode); rep.add(f.stat().st_size <= S['max_mb'] * 1e6, f'{f.name}: вес')
                good += min(w, h) >= S['promo_min_side'] and round(max(w, h) / min(w, h), 2) == 1.78
                g = i.convert('L').resize((16, 16)); px = g.tobytes(); rep.add(max(px) - min(px) > 40, f'{f.name}: не пустой'); hashes.setdefault(sha256(f), []).append(f.name)
                if f.name not in j.get('sources', {}): rep.add(False, f'{f.name}: указан источник (реальный запуск игры)', 'listing.json → sources')
            if kind == 'phone': (rep.add(True, 'промо-показ: ≥3 скриншота 16:9 / 9:16 ≥1080') if good >= S['promo_min_count'] else rep.warn('промо-показ: нужно ≥3 скриншота 1920×1080 или 1080×1920', good))
    if not sd.exists(): rep.add(False, 'папка screenshots')
    for k, v in hashes.items():
        if len(v) > 1: rep.warn('одинаковые скриншоты', v)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--dir', required=True); ap.add_argument('--out'); ap.add_argument('-v', action='store_true')
    a = ap.parse_args(); d = Path(a.dir); j = jread(d / 'listing.json'); rep = Report('Страница Google Play')
    if j is None: rep.add(False, 'listing.json'); rep.print(); sys.exit(1)
    rep.add(j.get('default_locale') in j.get('locales', {}), 'основной язык заполнен')
    for loc, x in j.get('locales', {}).items():
        text_checks(rep, loc, x, j.get('facts', {}))
        for n, al in x.get('alt', {}).items(): rep.add(len(al) <= R['screens']['alt_max'], f'{loc}: alt {n}', len(al))
    graphics(rep, d, j); v = j.get('video', '')
    if v: rep.add(bool(re.match(r'https://(www\.)?youtube\.com/watch\?v=[\w-]{11}|https://youtu\.be/[\w-]{11}', v)), 'видео: ссылка YouTube', v)
    else: rep.warn('видео не указано', 'трейлер → game-promo-kit → YouTube unlisted (загружает Alex)')
    rep.print(a.v)
    if a.out: rep.save(a.out)
    sys.exit(rep.code)


if __name__ == '__main__': main()
