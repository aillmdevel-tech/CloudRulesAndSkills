#!/usr/bin/env python3
"""Living base of Roblox ideas: <GameFactory>/DesignLibrary/scout/roblox-ideas/
  ideas.json   active ideas (source of truth) · archive.json  retired ones with the reason · inbox.json  raw candidates, no AI
  signals.json latest phrases, forum topics and news · IDEAS.md  generated view
usage: roblox_ideas.py refresh [--if-older 3]   numbers + diagnosis + inbox + signals + cleaning (no AI, run by daily.sh)
       roblox_ideas.py add FILE.json            add or update ideas (one object or a list; fields below), score counted here
       roblox_ideas.py list | inbox [--top 40] | signals
       roblox_ideas.py status ID new|top|in_work|shipped   ·  archive ID "reason"  ·  restore ID  ·  dismiss KEY[,KEY] "reason"
Idea fields: id, title, pitch, derived (how it was made up, from which facts), refs [{name, url, take, skip}], sources [{what, url, number, date}],
  keywords [..], also [placeId], skip [placeId], questions {"1": [0-2, "evidence"], … "15"}, demand 0-6, demand_why, gap_proof (next-door demand,
  needed for +4 at «прямых нет»), mvp_days, first_minute, goals {now, session, week}, twist, retention (reason to stay/return/friends), risks, verdict.
Cleaning at refresh (in_work/shipped are never touched; nothing is deleted, only archived):
  space closed: 3+ strong direct games · demand gone: every tracked source ≤ 50 % of its number at adding, two refreshes in a row
  not reviewed by AI for 21 days (warning at 10) · inbox entry unseen for 9 days"""
import datetime as dt, glob, html, json, os, re, sys, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scout_lib import load, get
import scout_compete as sc, scout_roblox as sr, scout_steam as ss

SCOUT = os.environ.get('SCOUT_DIR') or os.path.join(re.search(r'^- GameFactory: `(.*?)`', open(os.path.expanduser('~/.claude/CLAUDE.md')).read(), re.M)[1], 'DesignLibrary/scout')
B = os.path.join(SCOUT, 'roblox-ideas'); SN = os.path.join(SCOUT, 'snapshots'); TODAY = dt.date.today()
NEED = ('id', 'title', 'pitch', 'derived', 'refs', 'sources', 'keywords', 'questions', 'demand', 'demand_why', 'mvp_days', 'first_minute', 'goals', 'twist', 'retention', 'risks', 'verdict')


def rd(n, d):
    p = os.path.join(B, n); return json.load(open(p)) if os.path.exists(p) else d


def wr(n, x):
    os.makedirs(B, exist_ok=True); p = os.path.join(B, n)
    with open(p + '.tmp', 'w') as f: json.dump(x, f, ensure_ascii=False, indent=1)
    os.replace(p + '.tmp', p)


def days(d): return (TODAY - dt.date.fromisoformat(d[:10])).days


def score(i):
    q = {k: v[0] for k, v in i['questions'].items()}; g = i['diag']['gap']
    if i['diag']['code'] == 'прямых нет' and not i.get('gap_proof'): g = 0
    sp = 3 if i['mvp_days'] <= 5 else 1 if i['mvp_days'] <= 10 else 0
    base = sum(q[str(n)] for n in range(4, 16))
    i['score'] = dict(questions=base, demand=i['demand'], gap=g, speed=sp, total=base + i['demand'] + g + sp,
                      stop=[n for n in (1, 2, 3) if q[str(n)] == 0])


def source_now(u):
    m = re.search(r'roblox\.com/games/(\d+)', u)
    if m:
        r = sc.rows_of([sc.universe(m[1])]); return r[0]['playing'] if r else None
    m = re.search(r'steampowered\.com/app/(\d+)', u)
    return ss.players(m[1]) if m else None


def check(i):
    rows = sc.rows_of([sc.universe(p) for p in i.get('also', [])])
    for q in i['keywords']:
        x = sc.roblox(q, 8)
        if x['verdict'] == 'нет данных': print(f"  {i['id']}: поиск «{q}» не ответил, диагноз прежний"); return False
        rows += x['direct']
    skip = {str(p) for p in i.get('skip', [])}; rows = [r for r in rows if str(r['place']) not in skip]
    c, g, t = sc.diagnose(rows); old = i.get('diag', {}).get('code')
    i['diag'] = dict(code=c, gap=g, text=t, date=TODAY.isoformat())
    i['competitors'] = sorted({r['universe']: {k: r[k] for k in ('name', 'playing', 'like', 'visits', 'age_d', 'url')} for r in rows}.values(), key=lambda r: -r['playing'])[:8]
    now = {s['url']: source_now(s['url']) for s in i['sources'] if re.search(r'roblox\.com/games/|steampowered\.com/app/', s['url'])}
    now = {k: v for k, v in now.items() if v is not None}
    i.setdefault('base', {}); [i['base'].setdefault(k, v) for k, v in now.items()]
    low = bool(now) and all(v <= .5 * i['base'][k] for k, v in now.items() if i['base'][k])
    i.setdefault('history', []).append(dict(date=dt.datetime.now().isoformat(timespec='minutes'), diag=c, sources=now, low=low)); i['history'] = i['history'][-20:]
    i['checked'] = TODAY.isoformat(); score(i)
    if old and old != c: i['alert'] = f"{TODAY}: диагноз изменился «{old}» → «{c}»"; print('  !', i['id'], i['alert'])
    return True


def clean(ideas, arch):
    keep = []
    for i in ideas:
        why = None
        if i['status'] not in ('in_work', 'shipped'):
            h = i.get('history', [])
            if i['diag']['code'] == 'забито': why = 'место занято: сильных прямых игр ≥ 3'
            elif len(h) >= 2 and h[-1]['low'] and h[-2]['low']: why = 'спрос упал: источники ≤ 50 % две проверки подряд'
            elif days(i['reviewed']) > 21: why = 'ИИ-оценка старше 21 дня'
        if why: arch.append({**i, 'archived': TODAY.isoformat(), 'reason': why}); print(f"  в архив: {i['title']} — {why}")
        else: keep.append(i)
    return keep


def inbox():
    old = rd('inbox.json', {'items': {}, 'dismissed': {}}); it = old['items']; today = TODAY.isoformat()
    def put(k, **x):
        if k in old['dismissed']: return
        x['first'] = it.get(k, {}).get('first', today); x['seen'] = today
        if k in it and it[k].get('online'): x['was'] = it[k].get('was0') or it[k]['online']; x['was0'] = x['was']
        it[k] = {**x}
    sn = load(os.path.join(SN, 'roblox'))
    if sn and (dt.datetime.now() - sn[-1][0]).days < 2:
        t, n = sn[-1]; gr, lab, _ = sr.growth(os.path.join(SN, 'roblox'), 3)
        for u, g in n['games'].items():
            ag = sr.age(g, n['date']); rel = gr[u][2] if u in gr else None; young = ag <= 45 and g['playing'] >= 1000
            if sr.like(g) >= 78 and (young or (rel and rel >= 1.5 and g['playing'] >= 1500)):
                put('r' + u, name=g['name'], url=f"https://www.roblox.com/games/{g['place']}", online=g['playing'], like=sr.like(g), age_d=ag,
                    genre=f"{g['genre']} / {g.get('genre2') or '—'}", growth=f"{100 * (rel - 1):+.0f}% к рынку" if rel else 'нет данных')
    st = load(os.path.join(SN, 'steam-new'))
    if st and (dt.datetime.now() - st[-1][0]).days < 2:
        names = ss.tagnames(os.path.join(SN, 'steam'))
        for x in st[-1][1]['items']:
            tags = {names.get(str(t), '') for t in x['tags']}; ag = days(x['released'])
            if (x.get('players') or 0) >= 500 and ag <= 45 and tags & ss.FUN and not tags & ss.HEAVY:
                put(f"s{x['appid']}", name=x['name'], url=f"https://store.steampowered.com/app/{x['appid']}/", online=x['players'], age_d=ag, genre='Steam: ' + ', '.join(sorted(t for t in tags if t)[:5]))
    for k in [k for k, x in it.items() if days(x['seen']) > 9]: del it[k]
    old['items'] = dict(sorted(it.items(), key=lambda kv: (kv[1]['first'], kv[1]['online'] or 0), reverse=True)); wr('inbox.json', old)
    return sum(x['first'] == today for x in it.values()), len(it)


def signals():
    """Phrases players type (YouTube, Google, Roblox search), DevForum week top, news. Reddit/TikTok refuse scripts: the agent covers them by web search."""
    out = {'date': TODAY.isoformat(), 'phrases': {}, 'devforum': [], 'news': [], 'errors': [], 'new_phrases': []}; prev = rd('signals.json', {}).get('phrases', {})
    def safe(name, f):
        try: f()
        except Exception as e: out['errors'].append(f'{name}: {str(e)[:120]}')
    def sug(q, yt): out['phrases'][('YouTube: ' if yt else 'Google: ') + q] = json.loads(get('https://suggestqueries.google.com/complete/search?client=firefox&hl=en&gl=us' + ('&ds=yt' if yt else '') + '&q=' + urllib.parse.quote(q), False, 2))[1]
    for q in ('roblox game where you', 'roblox new game', 'roblox games like', 'new roblox simulator', 'roblox game about'):
        for yt in (True, False): safe(q, lambda: sug(q, yt))
    def rb(q): out['phrases']['Roblox: ' + q] = [e['searchQuery'] for e in get('https://apis.roblox.com/games-autocomplete/v1/get-suggestion/' + urllib.parse.quote(q))['entries']]
    for q in ('clean', 'build', 'run a', 'fix', 'dig', 'escape', 'grow', 'steal', 'my', 'throw', 'break', 'restaurant', 'shop', 'make', 'save', 'survive', 'cut', 'feed', 'sell', 'drive', 'hide', 'catch', 'paint', 'cook', 'wash', 'pack', 'mine'): safe(q, lambda: rb(q))
    def df():
        for t in get('https://devforum.roblox.com/top.json?period=weekly')['topic_list']['topics'][:25]:
            out['devforum'].append(dict(title=t['title'], url=f"https://devforum.roblox.com/t/{t['slug']}/{t['id']}", views=t['views'], likes=t['like_count']))
    safe('devforum', df)
    def nw(q):
        for m in re.finditer(r'<item><title>(.*?)</title><link>(.*?)</link>.*?<pubDate>(.*?)</pubDate>', get('https://news.google.com/rss/search?hl=en-US&gl=US&ceid=US:en&q=' + urllib.parse.quote(q + ' when:7d'), False, 2), re.S):
            if len(out['news']) < 40 and not re.search(r'\bcodes?\b|tier list', m[1], re.I): out['news'].append(dict(title=html.unescape(m[1]), url=m[2], date=m[3][:16]))
    for q in ('roblox new game popular', 'roblox viral experience players'): safe('news', lambda: nw(q))
    out['new_phrases'] = [f'{k} → {w}' for k, v in out['phrases'].items() if k in prev for w in v if w not in prev[k]]
    wr('signals.json', out); return len(out['phrases']), out['errors']


def md(note=''):
    ideas = rd('ideas.json', []); arch = rd('archive.json', []); ib = rd('inbox.json', {'items': {}})['items']; meta = rd('meta.json', {})
    ideas.sort(key=lambda i: (i['status'] != 'top', -i['score']['total'])); o = ['# База идей Roblox', '', f"Обновлено {meta.get('refreshed', '—')}. Править через `roblox_ideas.py`, этот файл создаётся сам.", '',
      '| Итог | Идея | Статус | Диагноз | MVP | Оценка ИИ | Числа |', '|---|---|---|---|---|---|---|']
    for i in ideas: o.append(f"| **{i['score']['total']}** | {i['title']} | {i['status']} | {i['diag']['code']} ({i['score']['gap']:+d}) | {i['mvp_days']} д | {i['reviewed']}{' ⚠️ пора пересмотреть' if days(i['reviewed']) > 10 else ''} | {i['checked']} |")
    for i in ideas:
        s = i['score']; o += ['', f"## {i['title']} — {s['total']}", f"`{i['id']}` · {i['status']} · вопросы {s['questions']}/24 + спрос {s['demand']} + пробел {s['gap']:+d} + скорость {s['speed']}" + (f" · **СТОП: вопросы {s['stop']} = 0**" if s['stop'] else '')]
        if i.get('alert'): o.append(f"- ⚠️ {i['alert']}")
        o += [f"- **Суть:** {i['pitch']}", f"- **Как придумал:** {i['derived']}", '- **Референсы:**'] + [f"  - [{r['name']}]({r['url']}) — берём: {r.get('take', '—')}; не берём: {r.get('skip', '—')}" for r in i['refs']]
        o += ['- **Доказательства спроса:** ' + i['demand_why']] + [f"  - [{x['what']}]({x['url']}) — {x['number']}, {x['date']}" for x in i['sources']]
        o += [f"- **Диагноз конкуренции ({i['diag']['date']}):** {i['diag']['code']} — {i['diag']['text']}"] + ([f"  - спрос рядом: {i['gap_proof']}"] if i.get('gap_proof') else [])
        o += [f"- **Первая минута:** {i['first_minute']}", f"- **Цели:** сейчас — {i['goals']['now']}; сессия — {i['goals']['session']}; неделя — {i['goals']['week']}",
              f"- **Почему останутся и вернутся:** {i['retention']}", f"- **Твист:** {i['twist']}", f"- **Риски:** {i['risks']}", f"- **Вердикт:** {i['verdict']}",
              '- **15 вопросов:** ' + ' · '.join(f"{n}) {i['questions'][str(n)][0]} {i['questions'][str(n)][1]}" for n in range(1, 16))]
        h = i.get('history', [])
        if len(h) > 1: o.append('- **История:** ' + '; '.join(f"{x['date'][5:]} {x['diag']} {'/'.join(str(v) for v in x['sources'].values())}" for x in h[-5:]))
    new = [x for x in ib.values() if x['first'] == TODAY.isoformat()]
    o += ['', f'## Входящие без оценки: {len(ib)}, новых сегодня {len(new)}', 'Смотреть: `roblox_ideas.py inbox`.', '', f'## Архив: {len(arch)}'] + [f"- {a['title']} ({a['archived']}): {a['reason']}" for a in arch[-30:]]
    open(os.path.join(B, 'IDEAS.md'), 'w').write('\n'.join(o) + '\n')


def add(f):
    xs = json.load(open(f)); xs = xs if isinstance(xs, list) else [xs]; ideas = rd('ideas.json', []); bad = False
    for x in xs:
        miss = [k for k in NEED if k not in x or x[k] in ('', [], {}, None)]
        if sorted(x.get('questions', {}), key=int) != [str(n) for n in range(1, 16)]: miss.append('questions 1–15')
        elif any(v[0] not in (0, 1, 2) or not str(v[1]).strip() for v in x['questions'].values()): miss.append('каждый вопрос: 0/1/2 и доказательство')
        if any(not str(r.get('url', '')).startswith('http') for r in x.get('refs', []) + x.get('sources', [])): miss.append('url у каждого refs/sources')
        if any(not s.get('date') or not str(s.get('number', '')).strip() for s in x.get('sources', [])): miss.append('number и date у sources')
        if not 0 <= x.get('demand', -1) <= 6: miss.append('demand 0–6')
        if miss: bad = True; print(f"ОТКАЗ {x.get('id')}: {', '.join(miss)}"); continue
        old = next((i for i in ideas if i['id'] == x['id']), {})
        i = {'status': 'new', 'added': TODAY.isoformat(), **old, **x, 'reviewed': TODAY.isoformat()}; i.pop('alert', None)
        if not check(i): bad = True; continue
        ideas = [k for k in ideas if k['id'] != i['id']] + [i]; wr('ideas.json', ideas)
        print(f"{i['id']}: итог {i['score']['total']} {i['score']} · {i['diag']['code']}\n   {i['diag']['text'][:300]}")
    md(); return bad


def refresh(older):
    meta = rd('meta.json', {})
    if older and meta.get('refreshed') and days(meta['refreshed']) < older: print(f"база свежая ({meta['refreshed']})"); return
    ideas, arch = rd('ideas.json', []), rd('archive.json', [])
    for i in ideas:
        i.pop('alert', None)
        try: check(i)
        except Exception as e: print(f"  {i['id']}: не обновлено ({str(e)[:100]})")
    ideas = clean(ideas, arch); wr('ideas.json', ideas); wr('archive.json', arch)
    n, tot = inbox(); ph, err = signals(); meta['refreshed'] = dt.datetime.now().isoformat(timespec='minutes'); wr('meta.json', meta); md()
    print(f"база: {len(ideas)} идей, архив {len(arch)}, входящих {tot} (новых {n}), фраз {ph}" + (f", ошибки: {err}" if err else ''))


def move(id_, f):
    ideas = rd('ideas.json', []); i = next((x for x in ideas if x['id'] == id_), None)
    if not i: raise SystemExit(f'нет идеи {id_}')
    f(ideas, i); wr('ideas.json', ideas); md(); print('ok')


def main():
    a = sys.argv[1:]; opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d; c = a[0] if a else ''
    if c == 'refresh': refresh(opt('--if-older', 0))
    elif c == 'add': sys.exit(1 if add(a[1]) else 0)
    elif c == 'list':
        for i in sorted(rd('ideas.json', []), key=lambda i: -i['score']['total']): print(f"{i['score']['total']:3d} {i['status']:8s} {i['id']:22s} {i['title']} · {i['diag']['code']} · ИИ {i['reviewed']} · числа {i['checked']}{' · ' + i['alert'] if i.get('alert') else ''}")
    elif c == 'inbox':
        for k, x in list(rd('inbox.json', {'items': {}})['items'].items())[:opt('--top', 40)]:
            print(f"{k:14s} {x['first'][5:]} {x['online']:7d}{' (было %d)' % x['was'] if x.get('was', x['online']) != x['online'] else ''} {x['age_d']:4d} д {str(x.get('like', ''))+'%' if x.get('like') else '':5s} {x.get('growth', ''):18s} {x['genre'][:40]:40s} {x['name'][:40]} {x['url']}")
    elif c == 'signals':
        s = rd('signals.json', {}); [print('НОВОЕ', w) for w in s.get('new_phrases', [])]; [print(k, '→', '; '.join(v)) for k, v in s.get('phrases', {}).items()]
        [print(f"DevForum {t['views']} просм  {t['title']}  {t['url']}") for t in s.get('devforum', [])]; [print('News', n['date'], n['title']) for n in s.get('news', [])]; print('ошибки:', s.get('errors'))
    elif c == 'status' and a[2] in ('new', 'top', 'in_work', 'shipped'): move(a[1], lambda l, i: i.update(status=a[2]))
    elif c == 'archive':
        def f(l, i): ar = rd('archive.json', []); ar.append({**i, 'archived': TODAY.isoformat(), 'reason': a[2]}); wr('archive.json', ar); l.remove(i)
        move(a[1], f)
    elif c == 'restore':
        ar = rd('archive.json', []); i = next(x for x in ar if x['id'] == a[1]); ar.remove(i); i.pop('archived'); i.pop('reason'); i['reviewed'] = TODAY.isoformat(); i['history'] = []; i['base'] = {}
        wr('ideas.json', rd('ideas.json', []) + [i]); wr('archive.json', ar); md(); print('ok: пересчитай через add или refresh')
    elif c == 'dismiss':
        ib = rd('inbox.json', {'items': {}, 'dismissed': {}})
        for k in a[1].split(','): x = ib['items'].pop(k, {}); ib['dismissed'][k] = f"{TODAY} {x.get('name', '')}: {a[2]}"
        wr('inbox.json', ib); md(); print('ok')
    else: print(__doc__)


if __name__ == '__main__': main()
