#!/usr/bin/env python3
"""Steam games that already succeeded (any year), and whether Roblox has the same thing.
  scout_hits.py collect [--min 3000] [--years 8] [--max 160]   # SteamSpy fun tags, full price ≤ $25 (cuts AAA) → reviews, date, description → $S/snapshots/steam-hits.json (cards kept, numbers refreshed)
  scout_hits.py gaps [--top 60] [--new]                        # + Roblox search by name: hit on Steam, nothing strong on Roblox; --new = not shown before
Roblox column = same name only: an analog under another name is found by scout_compete.py with 3+ phrases, never by this column."""
import datetime as dt, json, os, re, sys, time, urllib.parse, uuid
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


def collect(mn, years, mx):
    tag = lambda t: get('https://steamspy.com/api.php?request=tag&tag=' + urllib.parse.quote_plus(t))
    pool, bad = {}, set()
    for t in BAD:
        try: bad |= set(tag(t))
        except Exception as e: print('!', t, e, file=sys.stderr)
        time.sleep(1.2)
    for t in TAGS:
        try:
            for a, g in tag(t).items():
                if a in bad or g['positive'] < mn or int(g.get('initialprice') or 0) > 2500 or g['positive'] < .82 * (g['positive'] + g['negative']): continue
                pool.setdefault(a, dict(appid=a, name=g['name'], pos=g['positive'], neg=g['negative'], two_weeks=g['average_2weeks'], price=int(g.get('initialprice') or 0), tags=[]))['tags'].append(t)
        except Exception as e: print('!', t, e, file=sys.stderr)
        time.sleep(1.2)
    old = rd(); n = 0
    for a, g in sorted(pool.items(), key=lambda x: -x[1]['pos']):
        if a in old: old[a].update(g); continue
        if n >= mx: continue
        n += 1; time.sleep(1.6)
        try: r = (get(f'https://store.steampowered.com/api/appdetails?appids={a}&cc=us&l=en') or {}).get(a, {})
        except Exception as e: print('!', a, e, file=sys.stderr); continue
        x = r.get('data') or {}; y = re.search(r'(20\d\d)', (x.get('release_date') or {}).get('date', ''))
        old[a] = {**g, 'year': int(y[1]) if y else 0, 'date': (x.get('release_date') or {}).get('date', ''), 'desc': x.get('short_description', ''), 'type': x.get('type')}
        if n % 20 == 0: wr(old)
    wr(old); print(f'пул {len(pool)}, новых карточек {n}, всего {len(old)} → {P}')


def norm(s): return re.sub(r'[^a-z0-9 ]', '', s.lower()).strip()


def rbx(name):
    q = re.sub(r'(:| [-–—]).*', '', name).strip() or name
    d = get('https://apis.roblox.com/search-api/omni-search?searchQuery=' + urllib.parse.quote(q) + f'&sessionId={uuid.uuid4()}&pageType=all')
    us = [c['universeId'] for g in d.get('searchResults', []) if g.get('contentGroupType') == 'Game' for c in g['contents'] if not c.get('isSponsored')][:8]
    rows = sc.rows_of(us) if us else []
    rows = [r for r in rows if re.search(r'\b' + re.escape(norm(q)) + r'\b', norm(r['name']))]
    return [dict(name=r['name'], playing=r['playing'], visits=r['visits'], url=r['url']) for r in sorted(rows, key=lambda r: -r['playing'])[:2]]


def gaps(top, new, years):
    d = rd(); L = [g for g in d.values() if g.get('type') == 'game' and 'price' in g and g.get('year', 0) >= TODAY.year - years and not (new and g.get('shown'))]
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
    if a[1] == 'collect': collect(o('--min', 3000), o('--years', 8), o('--max', 160))
    elif a[1] == 'gaps': gaps(o('--top', 60), '--new' in a, o('--years', 8))
    else: sys.exit(__doc__)
