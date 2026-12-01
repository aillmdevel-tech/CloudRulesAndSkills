"""Public catalogues of CrazyGames and Playgama (page metadata only).
cases [--since YYYY-MM-DD] [--tags Idle,Collect,…] [--top 15]  → recent accepted games, best rated first
twins --words "throw food,feed animals" [--skip slug,…] [--names "My Title"]  → games whose title/description match; exit 1 if found
Cache: ~/.cache/game-catalog/*.json, 3 days; --fresh reloads (2–3 min)."""
import argparse, concurrent.futures as cf, html, json, os, re, sys, time, urllib.request
C = os.path.expanduser('~/.cache/game-catalog'); os.makedirs(C, exist_ok=True)


def get(u):
    for _ in range(2):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 Chrome/131'}), timeout=30).read().decode('utf8', 'ignore')
        except Exception: time.sleep(1)
    return ''


def nd(t):
    m = re.search(r'__NEXT_DATA__"[^>]*>(.*?)</script>', t, re.S); return json.loads(m.group(1))['props']['pageProps'] if m else {}


def strip(t): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t or ''))).strip()


def cg():
    sl = []
    for u in ('new', 'new/2', 'new/3', 'new/4', 'new/5', 'new/6', 'hot', 'updated'):
        g = nd(get('https://www.crazygames.com/' + u)).get('games'); sl += [x['slug'] for x in ((g.get('items') if isinstance(g, dict) else g) or [])]
    def one(s):
        g = nd(get('https://www.crazygames.com/game/' + s)).get('game')
        # basicLaunchOn = Basic Launch start, addedOn = promoted to Full Launch
        return g and dict(site='CG', slug=s, name=g['name'], dev=g.get('developer'), rating=g.get('rating'), votes=(g.get('upvotes') or 0) + (g.get('downvotes') or 0), basic=g.get('basicLaunchOn'), date=g.get('addedOn') or '', tags=[g['category']['name']] + [t['name'] for t in g.get('tags', [])],
                          orient=g.get('orientation'), url='https://www.crazygames.com/game/' + s, text=strip(g.get('descriptionFirst')) + ' ' + strip(g.get('descriptionRest')))
    with cf.ThreadPoolExecutor(6) as ex: return [x for x in ex.map(one, dict.fromkeys(sl)) if x]


def pg():
    sl = []
    for c in ('category/new', 'category/trending_now', 'category/top_playgama', 'category/obby', 'category/simulation', 'category/idle', 'category/clicker', 'category/arcade', 'category/funny', 'tag/pet', 'tag/incremental', 'collections/top-tycoon-games'):
        sl += re.findall(r'href="/game/([A-Za-z0-9\-_]+)"', get('https://playgama.com/' + c))
    def one(s):
        t = get('https://playgama.com/game/' + s)
        if not t: return None
        f = lambda p: (re.search(p, t) or [None, ''])[1]
        h = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S); x = strip(re.sub(r'<(script|style).*?</\1>', '', t, flags=re.S)); nm = strip(h.group(1)) if h else s; i = x.find('About ' + nm[:12])
        dev = re.search(r'Developer: (.{1,40}?) Game Orientation', x); tg = re.search(r'Categories: (.{1,160}?) (Collections|Leaderboard|About)', x)
        return dict(site='PG', slug=s, name=nm, dev=dev and dev.group(1), rating=float(f(r'"ratingValue":"?([\d.]+)') or 0), votes=int(f(r'"ratingCount":"?(\d+)') or 0), basic='', date=f(r'"datePublished":"([\d-]{10})'), tags=[y.strip() for y in (tg.group(1) if tg else '').split(',')],
                    orient=(re.search(r'Game Orientation: (Landscape, Portrait|Landscape|Portrait)', x) or [None, ''])[1], url='https://playgama.com/game/' + s, text=x[i:i + 1600] if i > 0 else '')
    with cf.ThreadPoolExecutor(6) as ex: return [x for x in ex.map(one, dict.fromkeys(sl)) if x]


ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['cases', 'twins']); ap.add_argument('--since', default='2026-09-01'); ap.add_argument('--tags', default=''); ap.add_argument('--top', type=int, default=15)
ap.add_argument('--words', default=''); ap.add_argument('--skip', default=''); ap.add_argument('--names', default=''); ap.add_argument('--fresh', action='store_true'); a = ap.parse_args()
A = []
for n, fn in (('cg', cg), ('pg', pg)):
    p = os.path.join(C, n + '.json')
    if a.fresh or not os.path.exists(p) or time.time() - os.path.getmtime(p) > 3 * 86400:
        r = fn()
        if len(r) < 50: print(f'{n}: каталог не прочитан ({len(r)})', file=sys.stderr); sys.exit(2)
        json.dump(r, open(p, 'w'), ensure_ascii=False)
    A += json.load(open(p))
if a.cmd == 'cases':
    tg = {x.strip().lower() for x in a.tags.split(',') if x.strip()}
    for site in ('CG', 'PG'):
        r = [x for x in A if x['site'] == site and x['date'] >= a.since and (not tg or tg & {t.lower() for t in x['tags']})]
        for x in sorted(r, key=lambda x: -x['votes'])[:a.top]: print(site, x['name'], x['dev'], f"basic {x['basic']} → {x['date']}" if x['basic'] else x['date'], x['rating'], f"{x['votes']} голосов", '/'.join(x['tags'][:5]), x['url'], sep=' | ')
    sys.exit(0)
ws = [w.strip().lower() for w in a.words.split(',') if w.strip()]; nm = re.sub(r'\W', '', a.names.lower()); sk = set(a.skip.split(','))
if not ws and not nm: print('нет слов: twinWords в tools/moderator/game.json', file=sys.stderr); sys.exit(2)
hit = [x for x in A if x['slug'] not in sk and (any(all(re.search(r'\b' + re.escape(k), (x['name'] + ' ' + x['slug'].replace('-', ' ')).lower()) for k in w.split()) for w in ws) or (nm and nm in re.sub(r'\W', '', x['name'].lower())))]
for x in hit: print(f"{x['site']} «{x['name']}» ({x['dev']}, {x['date']}, {x['rating']}) {x['url']}")
sys.exit(1 if hit else 0)
