"""Roblox charts: snapshots of the discovery lists (trending, up-and-coming, top rated, trending in every genre…).
  python3 scout_roblox.py snapshot OUTDIR      # -> OUTDIR/YYYY-MM-DDTHHMM.json (public explore + games API, no login)
  python3 scout_roblox.py report OUTDIR [--max-age 90] [--top 25] [--days 7]   # young games by players + fair growth
  python3 scout_roblox.py clusters OUTDIR [--max-age 120] [--min 3]            # saturated words
  python3 scout_roblox.py niches OUTDIR [--top 30]                             # subgenres: size, leader's share, do newcomers get in
Growth compares only snapshots of the same hour (scout_lib.pair); «к рынку» = change divided by the median change of all games."""
import datetime as dt, os, re, sys, time, urllib.parse
from scout_lib import get, save, load, pair, drift, label

MAIN = ('top-trending', 'up-and-coming', 'top-playing-now', 'fun-with-friends', 'top-revisited', 'top-rated', 'top-earning')
API = 'https://apis.roblox.com/explore-api/v1/get-sorts?sessionId=gf-scout&device=computer&country=all'


def snapshot(out):
    games, lists, tok = {}, {}, ''
    for _ in range(8):
        d = get(API + ('&sortsPageToken=' + urllib.parse.quote(tok) if tok else ''))
        for s in d['sorts']:
            sid = s.get('sortId', '')
            if sid not in MAIN and not (sid.startswith('trending-in-') and sid != 'trending-in-shopping'): continue
            lists[sid] = []
            for g in s.get('games') or []:
                if g.get('isSponsored'): continue
                u = g['universeId']; lists[sid].append(u)
                games.setdefault(u, dict(name=g['name'], place=g['rootPlaceId'], playing=g.get('playerCount', 0),
                                         up=g.get('totalUpVotes', 0), down=g.get('totalDownVotes', 0), genre=g.get('genreL1', '')))
        tok = d.get('nextSortsPageToken')
        if not tok: break
        time.sleep(0.3)
    ids = list(games)
    for k in range(0, len(ids), 50):
        for x in get('https://games.roblox.com/v1/games?universeIds=' + ','.join(map(str, ids[k:k + 50])))['data']:
            games[x['id']].update(created=x['created'][:10], updated=x['updated'][:10], visits=x['visits'],
                                  genre=x.get('genre_l1') or games[x['id']]['genre'], genre2=x.get('genre_l2') or '')
        time.sleep(2.5)  # faster → HTTP 429
    p = save(out, dict(lists=lists, games={str(k): v for k, v in games.items()}))
    print(f'{p}: {len(games)} games in {len(lists)} lists')


def growth(out, days=7):
    """{universe: (was, now, relative to market)} from the last fair pair, plus its label."""
    p = pair(load(out), days)
    if not p: return {}, None, 1.0
    o = {u: g['playing'] for u, g in p[0][1]['games'].items()}; n = {u: g['playing'] for u, g in p[1][1]['games'].items()}
    m = drift(o, n)
    return {u: (o[u], n[u], n[u] / o[u] / m) for u in n if o.get(u)}, label(p), m


def like(g): return round(100 * g['up'] / max(1, g['up'] + g['down']))


def age(g, day): return (dt.date.fromisoformat(day) - dt.date.fromisoformat(g.get('created', day))).days


def report(out, max_age=90, top=25, days=7):
    snaps = load(out)
    if not snaps: print('no snapshots'); return
    t, new = snaps[-1]; gr, lab, m = growth(out, days); where = {}
    for s, ids in new['lists'].items():
        for i, u in enumerate(ids): where.setdefault(str(u), []).append(f'{s}#{i + 1}')
    rows = sorted(((g['playing'], age(g, new['date']), u, g) for u, g in new['games'].items() if age(g, new['date']) <= max_age), key=lambda r: -r[0])
    print(f"young Roblox games (≤{max_age} d), online {t:%d.%m %H:%M}; growth " + (f"{lab}, рынок {100 * (m - 1):+.0f}%" if lab else 'нет сопоставимого снимка'))
    for pl, ag, u, g in rows[:top]:
        d = f"{gr[u][0]}→{gr[u][1]} к рынку {100 * (gr[u][2] - 1):+.0f}%" if u in gr else 'рост: нет данных'
        print(f"{pl:7d}  age {ag:3d}d  like {like(g):3d}%  {d:34s} {g['genre'][:12]:12s} {g['name'][:42]:42s} {','.join(where.get(u, [])[:3])}  https://www.roblox.com/games/{g['place']}")
    gen = {}
    for u in new['lists'].get('top-trending', []) + new['lists'].get('up-and-coming', []):
        gn = new['games'][str(u)]['genre'] or '—'; gen[gn] = gen.get(gn, 0) + 1
    print('genres in trending+up-and-coming:', ', '.join(f'{k} {v}' for k, v in sorted(gen.items(), key=lambda x: -x[1])[:10]))


def niches(out, top=30):
    """Subgenres (Roblox genre_l2; '—' = the developer set none). «Пускает новых»: ≥ 2 games ≤ 60 d with ≥ 1000 online and like ≥ 80 %, leader < 60 %."""
    t, new = load(out)[-1]; idx = {}
    for u, g in new['games'].items():
        idx.setdefault(f"{g['genre'] or '—'} / {g.get('genre2') or '—'}", []).append((u, g))
    gr, lab, _ = growth(out); rows = []
    for k, gs in idx.items():
        tot = sum(g['playing'] for _, g in gs)
        if len(gs) < 3 or not tot: continue
        gs.sort(key=lambda x: -x[1]['playing']); share = gs[0][1]['playing'] / tot
        yg = [g for _, g in gs if age(g, new['date']) <= 60 and g['playing'] >= 1000 and like(g) >= 80]
        v = 'пускает новых' if len(yg) >= 2 and share < .6 else 'держит лидер' if share >= .6 else 'новых мало'
        rows.append((tot, k, len(gs), share, yg, v, gs[0][1]['name']))
    print(f"niches {t:%d.%m %H:%M} (online only of games seen in the lists)")
    for tot, k, n, share, yg, v, lead in sorted(rows, key=lambda r: -r[0])[:top]:
        print(f"{tot:8d}  {n:3d} игр  лидер {100 * share:3.0f}% {lead[:22]:22s} {v:14s} {k:44s} " + '; '.join(f"{g['name'][:26]} {g['playing']}" for g in yg[:3]))


STOP = set('the a an of for to and in on my your you with game simulator sim tycoon obby new update upd beta alpha revamp event x 2 3 v2 1 best real realistic super mega ultra'.split())


def words(name):
    t = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', name.lower())
    return {w for w in re.findall(r"[a-z][a-z']+", t) if w not in STOP and len(w) > 2}


def clusters(out, max_age=120, min_games=3):
    """Saturation: words shared by ≥ min_games young chart games (throw/fish/ragdoll/steal…)."""
    new = load(out)[-1][1]; today = dt.date.fromisoformat(new['date'])
    idx = {}
    for u, g in new['games'].items():
        if (today - dt.date.fromisoformat(g.get('created', new['date']))).days > max_age: continue
        for w in words(g['name']): idx.setdefault(w, []).append(g)
    rows = sorted(((w, gs) for w, gs in idx.items() if len(gs) >= min_games), key=lambda r: -sum(g['playing'] for g in r[1]))
    print(f'saturation clusters on {new["date"]} (young ≤{max_age} d, ≥{min_games} games share a word)')
    for w, gs in rows[:15]:
        gs.sort(key=lambda g: -g['playing'])
        print(f"{w:12s} {len(gs):2d} games  {sum(g['playing'] for g in gs):8d} playing  " + '; '.join(f"{g['name'][:28]} {g['playing']}" for g in gs[:5]))


if __name__ == '__main__':
    a = sys.argv[1:]
    opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    if a[:1] == ['snapshot']: snapshot(a[1])
    elif a[:1] == ['report']: report(a[1], opt('--max-age', 90), opt('--top', 25), opt('--days', 7))
    elif a[:1] == ['clusters']: clusters(a[1], opt('--max-age', 120), opt('--min', 3))
    elif a[:1] == ['niches']: niches(a[1], opt('--top', 30))
    else: print(__doc__)
