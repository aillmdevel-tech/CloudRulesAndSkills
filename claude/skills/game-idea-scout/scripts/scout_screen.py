#!/usr/bin/env python3
"""Films and series as a source of game premises (no keys).
  scout_screen.py netflix [--weeks 8] [--top 40]        # official Top 10: last weeks, global + KR/JP/TH/TW local charts (a local hit not yet global = early signal)
  scout_screen.py alltime [--since YYYY-MM-DD] [--top 60]     # biggest titles that first charted in the last 2 years
  scout_screen.py anime [--top 40]                      # AniList: trending now and most popular of the last 2 years, with tags
  scout_screen.py premieres [--days 60]                 # TVmaze: new KR/JP/CN/TH/TW series with summary (first seasons)
  scout_screen.py about "Title|Title 2 (film)"          # Wikipedia summary + page views of 30 days against the 30 before (demand)
Netflix weeks lag by ~1 week. A premise is taken, never the title, characters, logo, costumes or scenes."""
import csv, datetime as dt, json, os, re, sys, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scout_lib import get, UA
from scout_origin import SCOUT
TODAY = dt.date.today(); LOCAL = ('KR', 'JP', 'TH', 'TW')


def tsv(name):
    """Cached 6 days outside git (33 MB)."""
    d = os.path.expanduser('~/.cache/game-idea-scout'); os.makedirs(d, exist_ok=True); p = os.path.join(d, name)
    if not (os.path.exists(p) and (TODAY - dt.date.fromtimestamp(os.path.getmtime(p))).days < 6):
        b = urllib.request.urlopen(urllib.request.Request('https://www.netflix.com/tudum/top10/data/' + name, headers=UA), timeout=180).read()
        with open(p, 'wb') as f: f.write(b)
    return csv.DictReader(open(p, encoding='utf8'), delimiter='\t')


def num(x):
    try: return float(x)
    except Exception: return 0.0


def netflix(weeks, top):
    cut = (TODAY - dt.timedelta(days=7 * weeks + 7)).isoformat(); g, loc = {}, {}
    for r in tsv('all-weeks-global.tsv'):
        if r['week'] < cut: continue
        x = g.setdefault(r['show_title'], dict(cat=r['category'], views=0, weeks=0, best=99)); x['views'] += num(r['weekly_views']); x['weeks'] += 1; x['best'] = min(x['best'], int(r['weekly_rank']))
    for r in tsv('all-weeks-countries.tsv'):
        if r['week'] < cut or r['country_iso2'] not in LOCAL: continue
        x = loc.setdefault(r['show_title'], {}); y = x.setdefault(r['country_iso2'], [99, 0]); y[0] = min(y[0], int(r['weekly_rank'])); y[1] += 1
    print(f'## Мир с {cut} (по просмотрам)')
    for t, x in sorted(g.items(), key=lambda k: -k[1]['views'])[:top]: print(f"{t} | {x['cat']} | {x['views'] / 1e6:.1f}M просм. | место {x['best']} | недель {x['weeks']} | " + ' '.join(f'{c}:{v[0]}' for c, v in loc.get(t, {}).items()))
    print('\n## Местные хиты KR/JP/TH/TW, которых нет в мировом топе (страна:лучшее место×недель)')
    L = [(t, v) for t, v in loc.items() if t not in g]
    for t, v in sorted(L, key=lambda k: -sum(11 - y[0] + y[1] for y in k[1].values()))[:top]: print(f'{t} | ' + ' '.join(f'{c}:{y[0]}×{y[1]}' for c, y in v.items()))


def alltime(since, top):
    g = {}
    for r in tsv('all-weeks-global.tsv'):
        x = g.setdefault((r['show_title'], r['category']), dict(h=0, w=0, first=r['week'])); x['h'] += num(r['weekly_hours_viewed']); x['w'] += 1; x['first'] = min(x['first'], r['week'])
    for cat in ('TV (Non-English)', 'Films (Non-English)', 'TV (English)', 'Films (English)'):
        print('##', cat)
        for (t, c), x in sorted((k for k in g.items() if k[0][1] == cat and k[1]['first'] >= since), key=lambda k: -k[1]['h'])[:top // 2]: print(f"{t} | {x['h'] / 1e6:.0f}M часов | недель {x['w']} | с {x['first']}")


def anime(top):
    def q(sort, extra=''):
        s = '{Page(perPage:%d){media(sort:%s,type:ANIME,isAdult:false%s){title{english romaji} popularity averageScore genres tags{name rank} startDate{year month}}}}' % (min(top, 50), sort, extra)
        r = urllib.request.Request('https://graphql.anilist.co', json.dumps({'query': s}).encode(), {'Content-Type': 'application/json', **UA})
        return json.loads(urllib.request.urlopen(r, timeout=30).read())['data']['Page']['media']
    for h, m in (('Сейчас в тренде', q('TRENDING_DESC')), ('Популярные за 2 года', q('POPULARITY_DESC', f',startDate_greater:{(TODAY - dt.timedelta(days=730)):%Y%m%d}'))):
        print('##', h)
        for x in m: print(f"{x['title']['english'] or x['title']['romaji']} | {x['startDate']['year']}-{x['startDate']['month']} | {x['popularity']:,} | {x['averageScore']} | {', '.join(x['genres'][:3])} | {', '.join(t['name'] for t in x['tags'] if t['rank'] >= 75)[:110]}")


def premieres(days):
    seen = {}
    for k in range(days):
        d = (TODAY - dt.timedelta(days=k)).isoformat()
        for c in ('KR', 'JP', 'CN', 'TH', 'TW'):
            for kind in ('schedule/web', 'schedule'):
                try: L = get(f'https://api.tvmaze.com/{kind}?country={c}&date={d}', tries=2)
                except Exception: continue
                for e in L:
                    s = e.get('show') or (e.get('_embedded') or {}).get('show') or {}
                    if e.get('season') == 1 and e.get('number') == 1 and s.get('type') in ('Scripted', 'Animation'): seen[s['id']] = (d, c, s)
                time.sleep(.55)
    for d, c, s in sorted(seen.values(), key=lambda x: (-(x[2].get('weight') or 0))):
        print(f"{s['name']} | {c} {d} | вес {s.get('weight')} | {', '.join(s.get('genres') or [])} | {re.sub('<.*?>', '', s.get('summary') or 'описания нет')[:260]} | {s['url']}")


def about(titles):
    H = {'User-Agent': 'game-idea-scout/1.0'}
    for t in titles.split('|'):
        t = t.strip()
        try:
            j = json.loads(urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/api/rest_v1/page/summary/' + urllib.parse.quote(t.replace(' ', '_')), headers=H), timeout=20).read())
            a = (TODAY - dt.timedelta(days=62)).strftime('%Y%m%d'); b = (TODAY - dt.timedelta(days=2)).strftime('%Y%m%d')
            v = json.loads(urllib.request.urlopen(urllib.request.Request('https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/' + urllib.parse.quote(j['title'].replace(' ', '_'), safe='') + f'/daily/{a}/{b}', headers=H), timeout=20).read())['items']
            n = sum(x['views'] for x in v[-30:]); o = sum(x['views'] for x in v[-60:-30])
            print(f"{j['title']} | {j['type']} | Википедия 30 д {n:,} (до того {o:,}) | {j['extract'][:420]} | {j['content_urls']['desktop']['page']}")
        except Exception as e: print(t, '| нет:', str(e)[:60])
        time.sleep(1.2)


if __name__ == '__main__':
    a = sys.argv; o = lambda n, v: a[a.index(n) + 1] if n in a else v
    if len(a) < 2: sys.exit(__doc__)
    {'netflix': lambda: netflix(int(o('--weeks', 8)), int(o('--top', 40))), 'alltime': lambda: alltime(o('--since', (TODAY - dt.timedelta(days=730)).isoformat()), int(o('--top', 60))), 'anime': lambda: anime(int(o('--top', 40))),
     'premieres': lambda: premieres(int(o('--days', 60))), 'about': lambda: about(a[2])}.get(a[1], lambda: sys.exit(__doc__))()
