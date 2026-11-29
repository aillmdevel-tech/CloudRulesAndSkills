#!/usr/bin/env python3
"""Competition check for an idea on Roblox, Steam and the web portals (CrazyGames, Playgama).

usage: scout_compete.py "kw1|kw2|kw3" [--out FILE.json] [--top 8]
  keywords = the fantasy and the main verb in English, as players would search them
  ("raccoon steal|steal from house|monster hotel|clean hotel").
Per keyword and platform: how many games exist, the leaders with their numbers, how young the
successful ones are, and a verdict:
  пусто    — nobody strong: the fantasy is free (check demand elsewhere: Steam wishlists, Roblox charts)
  лидер    — 1–2 strong games: demand is proven, we enter with our twist
  забито   — ≥ 3 strong games: only a new verb/fantasy, or skip
Strong = Roblox ≥ 5 000 playing now · Steam ≥ 1 000 reviews released in the last 2 years (older hits shown as
«+старые хиты» = evergreen demand) · CrazyGames ≥ 50 000 votes. Multi-word CrazyGames queries fall back to single words.
Only games whose name matches the keyword (1 word) or ≥ 2 of its words count as strong on CrazyGames/Playgama;
other search hits are listed as «(не по теме?)».
Roblox: only games whose name matches count for the verdict; strong ones with other names are printed as
«другие названия»: open them, a direct analog often has another name. Extra analogs by hand: --also placeId,placeId; off-topic matches out: --skip placeId,placeId.
Small online is diagnosed over all keywords together (diagnose), with a warning and the gap score.
  --roblox-only   skip the other platforms
"""
import datetime as dt, html, json, re, sys, time, urllib.parse, urllib.request, uuid

H = {'User-Agent': 'Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/130 Safari/537.36', 'Accept-Language': 'en'}
TODAY = dt.date.today()
STRONG = 5000  # Roblox players now


def get(u, as_json=False):
    for i in range(3):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=25).read().decode('utf8', 'replace')
            return json.loads(b) if as_json else b
        except Exception as e:
            err = e; time.sleep((20 if '429' in str(e) else 1.5) * (i + 1))
    print(f'  ! {u[:80]}: {err}', file=sys.stderr); return None


STOPW = {'a', 'an', 'the', 'of', 'to', 'in', 'my', 'for', 'and', 'on', 'with', 'your', 'game'}


def kw(q):
    return [w for w in re.findall(r'[a-z]+', q.lower()) if w not in STOPW]


def relevant(name, q):
    """Name has the keyword (1-word query) or ≥ 2 of its words as word beginnings (longer queries)."""
    ws = kw(q); nm = name.lower().replace('-', ' ')
    n = sum(bool(re.search(r'\b' + w, nm)) for w in ws)
    return n >= (1 if len(ws) == 1 else 2) or q.lower() in nm


def verdict(strong):
    return 'забито' if strong >= 3 else 'лидер' if strong else 'пусто'


def rows_of(uids):
    """Live rows for universe ids: online, like, votes, age, visits."""
    uids = [str(u) for u in uids if u]
    if not uids: return []
    ids = ','.join(uids)
    meta = (get('https://games.roblox.com/v1/games?universeIds=' + ids, True) or {}).get('data', [])
    votes = {v['id']: v for v in (get('https://games.roblox.com/v1/games/votes?universeIds=' + ids, True) or {}).get('data', [])}
    r = []
    for m in meta:
        v = votes.get(m['id'], {}); up, down = v.get('upVotes', 0), v.get('downVotes', 0)
        r.append({'name': m['name'], 'universe': m['id'], 'place': m['rootPlaceId'], 'playing': m.get('playing') or 0, 'votes': up + down,
                  'like': round(100 * up / max(1, up + down)), 'age_d': (TODAY - dt.date.fromisoformat(m['created'][:10])).days,
                  'visits': m.get('visits') or 0, 'url': f"https://www.roblox.com/games/{m['rootPlaceId']}"})
    for x in r:  # online without matching visits and votes = bots or AFK: not demand
        x['fake'] = x['playing'] >= 500 and (x['visits'] / max(1, x['age_d']) < 2 * x['playing'] or x['votes'] < x['playing'] / 20)
    return r


def universe(place):
    return (get(f'https://apis.roblox.com/universes/v1/places/{place}/universe', True) or {}).get('universeId')


def roblox(q, top):
    d = get('https://apis.roblox.com/search-api/omni-search?searchQuery=' + urllib.parse.quote(q) + f'&sessionId={uuid.uuid4()}&pageType=all', True)
    if d is None: return {'found': 0, 'strong': 0, 'young_strong': 0, 'verdict': 'нет данных', 'direct': [], 'other': [], 'top': []}
    games = [c for g in d.get('searchResults', []) if g.get('contentGroupType') == 'Game' for c in g.get('contents', [])]
    rows = rows_of([g['universeId'] for g in games if not g.get('isSponsored')][:40])
    direct = sorted([r for r in rows if relevant(r['name'], q)], key=lambda r: -r['playing'])
    other = sorted([r for r in rows if not relevant(r['name'], q) and r['playing'] >= STRONG], key=lambda r: -r['playing'])
    strong = [r for r in direct if r['playing'] >= STRONG and not r['fake']]
    return {'found': len(rows), 'strong': len(strong), 'young_strong': sum(r['age_d'] <= 90 for r in strong),
            'verdict': verdict(len(strong)), 'direct': direct, 'other': other, 'top': direct[:top]}


GAP = {'забито': -4, 'узкая ниша': -4, 'цепляет, не держит': 0, 'не доказано': 0, 'слабое исполнение': 0, 'прямых нет': 4, 'лидер': 2}


def diagnose(rows):
    """Why the direct games are small → (code, gap score, text). `прямых нет` earns +4 only with demand proven next door (checked by the agent)."""
    rows = [r for r in {r['universe']: r for r in rows}.values() if not r['fake']]; n = lambda f: [r for r in rows if f(r)]
    strong = n(lambda r: r['playing'] >= STRONG)
    show = lambda rs: '; '.join(f"{r['name'][:28]} {r['playing']} онлайн, {r['like']}%, {r['visits'] / 1e6:.1f}M визитов, {r['age_d']} д" for r in sorted(rs, key=lambda r: -r['visits'])[:4])
    small = n(lambda r: r['playing'] < 1500)
    faded = [r for r in small if r['visits'] >= 10_000_000 and r['age_d'] <= 400]
    narrow = [r for r in small if r not in faded and r['age_d'] <= 400 and r['like'] >= 80 and r['votes'] >= 1000 and r['visits'] >= 1_000_000]  # older ones played in another market
    good = [r for r in small if r['like'] >= 80 and r['votes'] >= 100]
    weak = [r for r in small if r['like'] < 70 or r['votes'] < 100]
    if len(strong) >= 3: c, t = 'забито', 'сильных ≥ 3: ' + show(strong)
    elif strong: c, t = 'лидер', 'спрос доказан, нужен заметный твист: ' + show(strong)
    elif len(narrow) >= 2 and len(narrow) > len(faded): c, t = 'узкая ниша', '⚠️ возможно узкая ниша: хорошие игры с лайком ≥ 80 % и ≥ 1M визитов остались маленькими: ' + show(narrow)
    elif faded: c, t = 'цепляет, не держит', '⚠️ визиты были, онлайн упал; без причины остаться повторим спад: ' + show(faded)
    elif good: c, t = 'не доказано', '⚠️ людям нравится, но онлайна нет ни у кого: ' + show(good)
    elif weak: c, t = 'слабое исполнение', '⚠️ игры слабые или их никто не видел, вывод об идее делать рано: ' + show(weak)
    elif rows: c, t = 'не доказано', '⚠️ средний онлайн 1500–5000: ' + show(rows)
    else: c, t = 'прямых нет', 'по этим словам пусто; проверь другие названия и спрос рядом (тот же цикл ≥ 10k онлайн под другой темой или Steam ≥ 3k), без него пробел = 0'
    return c, GAP[c], t


def steam(q, top):
    d = get('https://store.steampowered.com/search/results/?term=' + urllib.parse.quote(q) + '&infinite=1&count=25&json=1&cc=us&l=english', True)
    if not d: return {'found': 0, 'verdict': 'нет данных', 'top': []}
    rows = []
    for blk in re.split(r'<a href="https://store\.steampowered\.com/app/', d['results_html'].replace('\\/', '/'))[1:]:
        appid = re.match(r'(\d+)', blk).group(1)
        name = html.unescape((re.search(r'class="title">([^<]+)', blk) or [None, '?'])[1])
        rel = (re.search(r'search_released[^>]*>\s*([^<]*?)\s*<', blk) or [None, ''])[1]
        tip = html.unescape(html.unescape((re.search(r'data-tooltip-html="([^"]+)"', blk) or [None, ''])[1]))
        m = re.search(r'(\d+)% of the ([\d,]+) user reviews', tip)
        pos, n = (int(m[1]), int(m[2].replace(',', ''))) if m else (None, 0)
        date = None
        for f in ('%d %b, %Y', '%b %d, %Y', '%d %B, %Y', '%B %d, %Y'):
            try: date = dt.datetime.strptime(rel, f).date(); break
            except ValueError: pass
        rows.append({'name': name, 'reviews': n, 'positive': pos, 'release': rel or '—', 'released': bool(date and date <= TODAY),
                     'recent': bool(date and (TODAY - date).days <= 730), 'url': f'https://store.steampowered.com/app/{appid}/'})
    strong = [r for r in rows if r['reviews'] >= 1000]
    recent = sum(r['recent'] for r in strong)  # saturation = strong games of the last 2 years; older hits = evergreen demand
    return {'found': d.get('total_count', len(rows)), 'strong': len(strong), 'strong_recent': recent,
            'upcoming': sum(not r['released'] for r in rows), 'verdict': verdict(recent) + (' (+старые хиты)' if len(strong) > recent else ''),
            'top': sorted(rows, key=lambda r: -r['reviews'])[:top]}


def crazygames(q, top):
    games, seen = [], set()
    for qq in [q] + ([w for w in q.split() if len(w) > 3] if ' ' in q else []):  # phrase often finds nothing: then each word
        d = get('https://api.crazygames.com/v3/en_US/search?q=' + urllib.parse.quote(qq), True)
        for x in (d or {}).get('result', []):
            if x.get('recordType') == 'game' and x['slug'] not in seen: seen.add(x['slug']); games.append(x)
        if games and qq == q: break
    words = [w for w in q.lower().split() if len(w) > 3]
    if len(words) > 1:  # several words searched separately: games matching more words first
        games.sort(key=lambda x: -sum(w in x['name'].lower() for w in words))
    rows = []
    for g in games[:top]:
        b = get(f"https://www.crazygames.com/game/{g['slug']}") or ''
        m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', b, re.S)
        p = json.loads(m.group(1))['props']['pageProps'].get('game', {}) if m else {}
        votes = (p.get('upvotes') or 0) + (p.get('downvotes') or 0)
        rows.append({'name': g['name'], 'rating': p.get('rating'), 'votes': votes, 'mobile': g.get('mobileFriendly'),
                     'url': f"https://www.crazygames.com/game/{g['slug']}"})
        time.sleep(0.3)
    for r in rows: r['match'] = relevant(r['name'], q)
    strong = [r for r in rows if r['votes'] >= 50000 and r['match']]  # loosely related search hits are shown but not counted
    return {'found': len(games), 'matching': sum(r['match'] for r in rows), 'strong': len(strong), 'verdict': verdict(len(strong)),
            'top': sorted(rows, key=lambda r: (-r['match'], -r['votes']))}


def playgama(q, top):
    b = get('https://playgama.com/search?q=' + urllib.parse.quote(q)) or ''
    slugs = list(dict.fromkeys(re.findall(r'href="/game/([a-z0-9-]+)"', b)))
    rel = [s for s in slugs if relevant(s, q)]  # search page also lists unrelated featured games
    return {'found': len(rel), 'verdict': 'забито' if len(rel) >= 10 else 'лидер' if len(rel) >= 3 else 'пусто',
            'top': [{'name': s, 'url': f'https://playgama.com/game/{s}'} for s in rel[:top]]}


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith('-'): print(__doc__); return
    opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    top, out, solo, also = opt('--top', 8), opt('--out', ''), '--roblox-only' in a, opt('--also', '')
    direct = rows_of([universe(p) for p in also.split(',') if p])
    res = {'date': TODAY.isoformat(), 'keywords': {}}
    for q in [k.strip() for k in a[0].split('|') if k.strip()]:
        r = {'roblox': roblox(q, top)}; direct += r['roblox']['direct']
        if not solo: r.update(steam=steam(q, top), crazygames=crazygames(q, top), playgama=playgama(q, top))
        res['keywords'][q] = r
        print(f'\n## «{q}»')
        x = r['roblox']; print(f"Roblox: {x['verdict']} · найдено {x['found']}, по названию {len(x['direct'])}, сильных (≥5k онлайн) {x['strong']}, из них моложе 90 д {x['young_strong']}")
        for g in x['top'][:6]: print(f"   {g['playing']:>7} онлайн  {g['like']}% из {g['votes']} гол  {g['visits'] / 1e6:.2f}M визитов  {g['age_d']} д  {'(накрутка?) ' if g['fake'] else ''}{g['name'][:40]}  {g['url']}")
        if x['other']: print('   другие названия (открой, нет ли прямого аналога): ' + '; '.join(f"{g['name'][:30]} {g['playing']}" for g in x['other'][:6]))
        if solo: continue
        x = r['steam']; print(f"Steam: {x['verdict']} · найдено {x['found']}, сильных (≥1000 отзывов) {x.get('strong', 0)}, из них за 2 года {x.get('strong_recent', 0)}, не вышли {x.get('upcoming', 0)}")
        for g in x['top'][:5]: print(f"   {g['reviews']:>7} отз  {g['positive'] or '—'}%  {g['release']:>12}  {g['name'][:40]}  {g['url']}")
        x = r['crazygames']; print(f"CrazyGames: {x['verdict']} · найдено {x['found']}, по названию {x['matching']}, сильных (≥50k голосов) {x['strong']}")
        for g in x['top'][:5]: print(f"   {g['votes']:>8} гол  {g['rating']}  {'' if g['match'] else '(не по теме?) '}{g['name'][:40]}  {g['url']}")
        x = r['playgama']; print(f"Playgama: {x['verdict']} · совпадений по названию {x['found']}: " + ', '.join(g['name'] for g in x['top'][:5]))
    res['diagnosis'] = dict(zip(('code', 'gap', 'text'), diagnose([r for r in direct if str(r['place']) not in opt('--skip', '').split(',')])))
    print(f"\n## Диагноз Roblox: {res['diagnosis']['code']} (пробел {res['diagnosis']['gap']:+d})\n{res['diagnosis']['text']}")
    if out:
        json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1); print(f'\n→ {out}')


if __name__ == '__main__': main()
