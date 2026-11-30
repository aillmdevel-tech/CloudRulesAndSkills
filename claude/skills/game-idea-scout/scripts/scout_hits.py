#!/usr/bin/env python3
"""Steam games that already succeeded in the last 2 years (Steam release date, so an early-access game counts from its 1.0), and whether Roblox has the same thing.
  scout_hits.py collect [--min 1000] [--years 2] [--max 400] [--pages 3]   # Steam search per fun tag (top sellers + default order): ≥ 1000 reviews, ≥ 80 %, price ≤ $25 (cuts AAA), date inside the window → $S/snapshots/steam-hits.json; games that left the window drop out
  scout_hits.py gaps [--top 60] [--years 2] [--new]            # + Roblox search by name: hit on Steam, nothing strong on Roblox; --new = not shown before
Roblox column = same name only: an analog under another name is found by scout_compete.py with 3+ phrases, never by this column."""
import datetime as dt, html, json, os, re, sys, time, urllib.parse, uuid
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scout_lib import get
import scout_compete as sc
from scout_origin import SCOUT

P = os.path.join(SCOUT, 'snapshots/steam-hits.json'); TODAY = dt.date.today()
TAGS = ['Job Simulator', 'Online Co-Op', 'Party Game', 'Physics', 'Destruction', 'Idler', 'Incremental', 'Immersive Sim', 'Comedy', 'Funny', 'Parkour',
        'Psychological Horror', 'Survival Horror', 'Management', 'Cozy', 'Automation', 'Cooking', 'Farming Sim', 'Social Deduction', 'Hidden Object', 'Precision Platformer', 'Life Sim', 'Sandbox', 'Detective']
BAD = ['Souls-like', 'JRPG', 'Visual Novel', 'MMORPG', 'Nudity', 'Sexual Content', 'RTS', 'Grand Strategy', 'CRPG', 'Open World Survival Craft', 'Hentai', 'MOBA', 'Extraction Shooter', 'Turn-Based Strategy']


def rd(): return json.load(open(P)) if os.path.exists(P) else {}
def wr(d):
    with open(P + '.tmp', 'w') as f: json.dump(d, f, ensure_ascii=False, indent=0)
    os.replace(P + '.tmp', P)


def search(tag, flt, page):
    h = get('https://store.steampowered.com/search/results/?' + urllib.parse.urlencode(dict(start=page * 100, count=100, tags=tag, category1=998, cc='us', l='english', infinite=1, **({'filter': flt} if flt else {}))))['results_html']
    for r in re.split(r'(?=<a[^>]*search_result_row)', h)[1:]:
        f = lambda rx: (re.search(rx, r, re.S) or [0, ''])[1]
        m = re.search(r'(\d+)% of the ([\d,]+) user reviews', r)
        if not m or not re.search(r'data-ds-appid="\d+"', r): continue
        pr = f(r'data-price-final="(\d+)"')
        yield f(r'data-ds-appid="(\d+)"'), dict(name=html.unescape(f(r'<span class="title">(.*?)</span>')), date=re.sub(r'\s+', ' ', f(r'search_released[^>]*>(.*?)</div>')).strip(),
            pct=int(m[1]), reviews=int(m[2].replace(',', '')), price=int(pr or 0), tagids=[int(t) for t in f(r'data-ds-tagids="\[([^\]]*)\]').split(',') if t])


def collect(mn, years, mx, pages):
    cut = TODAY - dt.timedelta(days=365 * years); names = {t['tagid']: t['name'] for t in get('https://store.steampowered.com/tagdata/populartags/english')}
    ids = {v: k for k, v in names.items()}; pool = {}
    for t in TAGS:
        for flt in ('topsellers', ''):
            for p in range(pages):
                try: rows = list(search(ids[t], flt, p))
                except Exception as e: print('!', t, flt, p, e, file=sys.stderr); break
                for a, g in rows:
                    if rel(g) < cut or rel(g) > TODAY or g['reviews'] < mn or g['pct'] < 80 or g['price'] > 2500: continue
                    tg = [names.get(i, '') for i in g.pop('tagids')]
                    if set(tg) & set(BAD): continue
                    pool[a] = {**g, 'appid': a, 'tags': tg[:6], 'pos': g['reviews'] * g['pct'] // 100, 'neg': g['reviews'] - g['reviews'] * g['pct'] // 100, 'type': 'game'}
                if not rows: break
                time.sleep(1.2)
    old = {a: g for a, g in rd().items() if rel(g) >= cut}; n = 0
    for a, g in pool.items(): old[a] = {**old.get(a, {}), **g}
    for a, g in sorted(old.items(), key=lambda x: -x[1]['pos']):
        if g.get('desc') or n >= mx: continue
        n += 1; time.sleep(1.6)
        try: g['desc'] = (((get(f'https://store.steampowered.com/api/appdetails?appids={a}&cc=us&l=en&filters=basic') or {}).get(a, {}).get('data')) or {}).get('short_description', '')
        except Exception as e: print('!', a, e, file=sys.stderr)
        if n % 20 == 0: wr(old)
    wr(old); print(f'вышли с {cut}: всего {len(old)}, найдено сейчас {len(pool)}, описаний взято {n} → {P}')


def rel(g):
    for f in ('%b %d, %Y', '%d %b, %Y', '%b %Y', '%Y'):
        try: return dt.datetime.strptime(g.get('date', ''), f).date()
        except ValueError: pass
    return dt.date(g.get('year') or 1, 1, 1)


def norm(s): return re.sub(r'[^a-z0-9 ]', '', s.lower()).strip()


def rbx(name):
    q = re.sub(r'(:| [-–—]).*', '', name).strip() or name
    d = get('https://apis.roblox.com/search-api/omni-search?searchQuery=' + urllib.parse.quote(q) + f'&sessionId={uuid.uuid4()}&pageType=all')
    us = [c['universeId'] for g in d.get('searchResults', []) if g.get('contentGroupType') == 'Game' for c in g['contents'] if not c.get('isSponsored')][:8]
    rows = sc.rows_of(us) if us else []
    rows = [r for r in rows if re.search(r'\b' + re.escape(norm(q)) + r'\b', norm(r['name']))]
    return [dict(name=r['name'], playing=r['playing'], visits=r['visits'], url=r['url']) for r in sorted(rows, key=lambda r: -r['playing'])[:2]]


def gaps(top, new, years):
    d = rd(); L = [g for g in d.values() if g.get('type') == 'game' and rel(g) >= TODAY - dt.timedelta(days=365 * years) and rel(g) <= TODAY and not (new and g.get('shown'))]
    L.sort(key=lambda g: -g['pos']); done = 0
    for g in L:
        if done >= top: break
        if not g.get('rbx_date') or (TODAY - dt.date.fromisoformat(g['rbx_date'])).days > 14:
            try: g['rbx'] = rbx(g['name']); g['rbx_date'] = TODAY.isoformat()
            except Exception as e: print('!', g['name'], e, file=sys.stderr); continue
            time.sleep(1.5)
        done += 1; b = (g.get('rbx') or [None])[0]; g['shown'] = TODAY.isoformat()
        r = f"{b['name'][:26]} {b['playing']} онлайн, {b['visits'] / 1e6:.1f}M" if b else 'тёзки нет'
        mark = '★' if not b or b['playing'] < 500 else ' '
        print(f"{mark} {g['name'][:40]} | {g['date']} | {g['pos']:,} + | {100 * g['pos'] // (g['pos'] + g['neg'])}% | Roblox: {r} | {'/'.join(g['tags'][:3])} | {g['desc'][:150]}")
    wr(d)


if __name__ == '__main__':
    a = sys.argv; o = lambda n, v: int(a[a.index(n) + 1]) if n in a else v
    if len(a) < 2: sys.exit(__doc__)
    if a[1] == 'collect': collect(o('--min', 1000), o('--years', 2), o('--max', 400), o('--pages', 3))
    elif a[1] == 'gaps': gaps(o('--top', 60), '--new' in a, o('--years', 2))
    else: sys.exit(__doc__)
