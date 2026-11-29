#!/usr/bin/env python3
"""Where a Roblox hit came from and whether its formula is still open.
  scout_origin.py roots [--max-age 120] [--fresh 14]      # young chart games by the day they first averaged ≥ 5k / ≥ 10k online
  scout_origin.py wave "kw1|kw2|kw3" --match REGEX [--since YYYY-MM-DD] [--root PLACE]
                                                          # all games of one formula: hit rate, who entered when, window verdict
  scout_origin.py dossier PLACE[,PLACE]                   # daily online, take-off, creator's other games, description, media count
Daily online: RoWatcher (rowatcher.com, CC BY 4.0, no key, 500 requests/day), cached 2 days in $S/snapshots/rowatcher; a game with no
row for a day was outside its tracked set, so dates mean «not later than». Limit reached: the cache is used, missing games show «нет данных». Wave counts come from Roblox search, which hides dead games:
the real hit rate is lower. Averages are per day, live numbers are higher in the evening."""
import datetime as dt, os, re, sys, time, urllib.parse, urllib.request, uuid
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scout_lib import get, load, UA
import scout_compete as sc

SCOUT = os.environ.get('SCOUT_DIR') or os.path.join(re.search(r'^- GameFactory: `(.*?)`', open(os.path.expanduser('~/.claude/CLAUDE.md')).read(), re.M)[1], 'DesignLibrary/scout')
C = os.path.join(SCOUT, 'snapshots/rowatcher'); TODAY = dt.date.today(); LIMIT = [False]


def history(u):
    """[(date, average online)] oldest first; [] when RoWatcher does not track the game."""
    os.makedirs(C, exist_ok=True); p = os.path.join(C, f'{u}.csv')
    if not (os.path.exists(p) and (TODAY - dt.date.fromtimestamp(os.path.getmtime(p))).days < 2) and not LIMIT[0]:
        b = None
        try:
            b = urllib.request.urlopen(urllib.request.Request(f'https://rowatcher.com/api/v1/games/{u}/history.csv?days=120', headers=UA), timeout=20).read().decode()
        except Exception as e:
            if '429' in str(e): LIMIT[0] = True; print('! RoWatcher: дневной лимит исчерпан, дальше только кеш', file=sys.stderr)
            if '404' in str(e): b = ''
        if b is not None:
            with open(p, 'w') as f: f.write(b)
            time.sleep(0.4)
    if not os.path.exists(p): return []
    rows = [l.strip().split(',') for l in open(p) if l[:2] == '20']
    return [(dt.date.fromisoformat(r[0]), float(r[1])) for r in rows if len(r) > 1 and r[1]]


def first(h, t): return next((d for d, v in h if v >= t), None)
def dd(d): return f'{d:%d.%m}' if d else '—'


def phase(h):
    if not h: return 'нет данных'
    peak = max(v for _, v in h); last = h[-1][1]
    if last < 0.5 * peak: return f'гаснет ({100 * last / peak:.0f} % пика)'
    return 'на пике' if last >= 0.9 * peak else 'держится'


def roots(max_age=120, fresh=14):
    s = load(os.path.join(SCOUT, 'snapshots/roblox'))[-1][1]; out = []
    for u, g in s['games'].items():
        if not g.get('created') or g['playing'] < 3000: continue
        if (TODAY - dt.date.fromisoformat(g['created'])).days > max_age: continue
        h = history(u)
        out.append((first(h, 10000) or first(h, 5000) or dt.date(2000, 1, 1), g, h))
    out.sort(key=lambda x: x[0], reverse=True)
    print(f"Снимок {s['taken'] if s.get('taken') else s['date']}. Корень = игра, чья формула только что доказана; окно для новых участников 4–19 дней после ≥10k.")
    print('созд. → ≥1k → ≥5k → ≥10k | дней от ≥10k | фаза | сейчас | лайк | название')
    for _, g, h in out:
        t = first(h, 10000); n = (TODAY - t).days if t else None
        mark = '★' if n is not None and n <= fresh else ' '
        lk = round(100 * g['up'] / max(1, g['up'] + g['down']))
        print(f"{mark} {g['created'][5:]} → {dd(first(h, 1000))} → {dd(first(h, 5000))} → {dd(t)} | {n if n is not None else '—'} | {phase(h)} | {g['playing']} | {lk}% | {g['name'][:44]} | https://www.roblox.com/games/{g['place']}")


def search(q):
    us, tok = [], ''
    for _ in range(2):
        d = get('https://apis.roblox.com/search-api/omni-search?searchQuery=' + urllib.parse.quote(q) + f'&sessionId={uuid.uuid4()}&pageType=all' + (f'&pageToken={urllib.parse.quote(tok)}' if tok else ''))
        for g in d.get('searchResults', []):
            if g.get('contentGroupType') == 'Game': us += [c['universeId'] for c in g['contents'] if not c.get('isSponsored')]
        tok = d.get('nextPageToken')
        if not tok: break
        time.sleep(1.2)
    return us


def wave(kws, match, since, root=None):
    us = []
    for q in kws.split('|'):
        try: us += search(q.strip())
        except Exception as e: print('!', q, e, file=sys.stderr)
        time.sleep(1.2)
    us = list(dict.fromkeys(us)); rows = []
    for k in range(0, len(us), 40): rows += sc.rows_of(us[k:k + 40]); time.sleep(2.5)
    rows = [r for r in rows if re.search(match, r['name'], re.I)]
    for r in rows: r['born'] = TODAY - dt.timedelta(days=r['age_d'])
    old = sorted((r for r in rows if r['born'] < since), key=lambda r: -r['visits'])[:8]
    new = sorted((r for r in rows if r['born'] >= since), key=lambda r: r['born'])
    print(f'До волны (предки, по визитам): ' + (' · '.join(f"{r['name'][:28]} {r['born']:%m.%Y} {r['visits'] / 1e6:.1f}M, {r['playing']} онлайн" for r in old) or 'нет'))
    k1 = [r for r in new if r['playing'] >= 1000]; k5 = [r for r in new if r['playing'] >= 5000]
    print(f'Волна с {since:%d.%m}: {len(new)} игр в поиске, ≥1k {len(k1)} ({100 * len(k1) // max(1, len(new))} %), ≥5k {len(k5)} ({100 * len(k5) // max(1, len(new))} %)')
    big = sorted(k1, key=lambda r: r['born']); rt = None
    for r in big:
        h = history(r['universe']); t = first(h, 10000)
        if t and (rt is None or t < rt): rt = t
        print(f"  {r['born']:%d.%m} ≥10k {dd(t)} | {phase(h)} | {r['playing']} | {r['like']}% | {r['name'][:44]} | {r['url']}")
    if root:
        t = first(history(sc.universe(root)), 10000); rt = t or rt
    if rt is None: print('Окно: корня ≥10k нет, формула не доказана'); return
    n = (TODAY - rt).days; after = [r for r in new if r['born'] > rt]; late = [r for r in after if r['playing'] >= 1000]
    print(f'Корень ≥10k с {rt:%d.%m} ({n} дн.). После него вышло {len(after)} игр, живы ≥1k {len(late)}.')
    v = 'ОТКРЫТО' if n <= 10 and len(k5) < 3 else 'ТОЛЬКО С ДРУГИМ ГЛАГОЛОМ ИЛИ ОБЪЕКТОМ' if n <= 19 and len(k5) <= 6 else 'ПОЗДНО для той же формулы: брать модификатор в другой жанр'
    print('Окно:', v)


def dossier(places):
    for p in places.split(','):
        u = sc.universe(p); m = get(f'https://games.roblox.com/v1/games?universeIds={u}')['data'][0]; c = m['creator']
        print(f"\n## {m['name']} · https://www.roblox.com/games/{p}\nсоздана {m['created'][:10]}, обновлена {m['updated'][:10]}, {m['playing']} онлайн, {m['visits'] / 1e6:.1f}M визитов, {m.get('genre_l1')}/{m.get('genre_l2')}, сервер {m['maxPlayers']}")
        h = history(u); print('онлайн по дням:', ' '.join(f'{d:%d.%m}:{v:.0f}' for d, v in h[-25:]) or 'нет', '|', phase(h))
        kind = 'groups' if c['type'] == 'Group' else 'users'
        try:
            o = get(f"https://games.roblox.com/v2/{kind}/{c['id']}/games" + ('V2' if kind == 'groups' else '') + '?accessFilter=2&limit=50&sortOrder=Desc')['data']
            o = sorted((x for x in o if x['id'] != u), key=lambda x: -x.get('placeVisits', 0))
            print(f"автор {c['name']} ({c['type']}): ещё {len(o)} игр: " + ', '.join(f"{x['name'][:26]} {x.get('placeVisits', 0) / 1e6:.1f}M" for x in o[:6]))
        except Exception as e: print('автор', c['name'], '| портфель не отдал:', e)
        try: print('медиа:', len(get(f'https://games.roblox.com/v2/games/{u}/media')['data']))
        except Exception: pass
        print('описание:', re.sub(r'\s+', ' ', m.get('description') or '')[:500]); time.sleep(1.5)


if __name__ == '__main__':
    a = sys.argv; opt = lambda n, d: a[a.index(n) + 1] if n in a else d
    if len(a) < 2: sys.exit(__doc__)
    if a[1] == 'roots': roots(int(opt('--max-age', 120)), int(opt('--fresh', 14)))
    elif a[1] == 'wave': wave(a[2], opt('--match', '.'), dt.date.fromisoformat(opt('--since', (TODAY - dt.timedelta(days=90)).isoformat())), opt('--root', None))
    elif a[1] == 'dossier': dossier(a[2])
    else: sys.exit(__doc__)
