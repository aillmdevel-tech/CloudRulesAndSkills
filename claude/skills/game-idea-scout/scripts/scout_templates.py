#!/usr/bin/env python3
"""Stock-simulator templates («Verb For Animals», «+1 X Evolution», «X Into Space» …): which still let newcomers in.
usage: scout_templates.py scan      ~10–20 min of Roblox search → $S/snapshots/templates/DATE.json
       scout_templates.py report [--verbs "cannon,tickle"]   hit rate per template, age cohorts, young climbers, changes since the last scan;
                                    --verbs: every game with that word, alive or dead (is the noun taken or already failed?)
Take-off median is 16 days after creation, so a 0–14-day cohort with no hit is not a verdict; judge by the 15–45 cohort.
Search hides dead games: real hit rates are lower. Online swings by hour: compare scans of the same time of day."""
import datetime as dt, glob, json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scout_origin import search, SCOUT
import scout_compete as sc
D = os.path.join(SCOUT, 'snapshots/templates')
VERBS = 'throw|shoot arrows|fish|snipe|wake up|lasso|kick|blow|slingshot|cannon|catapult|bowling|golf|hook|magnet|net|vacuum|drop|dig|drill|climb|swim|slide|fly|boomerang|frisbee|spear|whistle|sing|rocket|snowball|paper plane|bomb|grapple|whip|roll|spin|pull|swing|skip stone|hammer|punch|baseball|basketball|flash camera|drone|ufo abduct|trap|feed|cut|break|smash|hike|run'.split('|')
NOUNS = 'speed|jump|strength|size|arm length|tongue|hair|eat|punch|kick|sword|mine|dig|drill|drain water|melt ice|crush floor|break|rock|lift|throw|wings|climb|stairs|bike|rocket|snowball|sled|magnet|vacuum|bomb|gun forge|bow forge|forge|arrow|aura|zombie|dragon|snake|spider|axe|domino|keyboard|escape|evolution|army|muscle|height|tower|slayer|samurai|vs platforms'.split('|')
EXTRA = ['throw a', 'pull a', 'catch a', 'and ride it', 'into space', 'throw to escape', 'for monsters', 'for dinos', 'for eggs', 'for treasure', 'for dragons', 'for secrets', 'launch a', 'wake up a', 'hatch a']
FAM = {'… For Animals/Monsters': r'for .*(animal|monster)', 'Verb a Noun': r'^\W*(\[.*?\]\W*)?(throw|pull|kick|net|catch|wake up|fish|cut|cook|hatch|launch|hit) an? ', '… For Eggs': r'for .*eggs',
       '+1 … Evolution': r'\+1.*evol', '+1 … Forge': r'\+1.*forge|forge.*\+1', '+1 … for (награда)': r'\+1.*\bfor\b', '+1 … Escape/Keyboard': r'\+1.*(escape|keyboard)', '+1 … Vs': r'\+1.*\bvs\b', '+1 любое': r'\+1',
       'And Ride It': r'ride it', 'to Space': r'to space', 'Throw … to Escape': r'throw.*escape'}


def scan():
    us = []
    for q in [v + ' for animals' for v in VERBS] + ['+1 ' + n for n in NOUNS] + EXTRA:
        for _ in range(2):
            try: us += search(q); break
            except Exception as e: print('!', q, e, file=sys.stderr); time.sleep(20)
        time.sleep(1)
    us = list(dict.fromkeys(us)); rows = {}
    for k in range(0, len(us), 40):
        for r in sc.rows_of(us[k:k + 40]): rows[str(r['universe'])] = r
        time.sleep(2.5)
    rows = {u: r for u, r in rows.items() if r['age_d'] <= 400}
    if len(rows) < 500: sys.exit(f'только {len(rows)} игр: поиск не отвечает, снимок не записан')
    os.makedirs(D, exist_ok=True)
    with open(f'{D}/{dt.date.today()}.json', 'w') as f: json.dump({'taken': dt.datetime.now().isoformat(timespec='minutes'), 'games': rows}, f, default=str, ensure_ascii=False)
    for f in sorted(glob.glob(D + '/*.json'))[:-3]: os.remove(f)  # own scans only, three kept
    print(len(rows), 'игр')


def report(verbs):
    fs = sorted(glob.glob(D + '/*.json'))
    if not fs: sys.exit('сначала scan')
    s = json.load(open(fs[-1])); old = json.load(open(fs[-2]))['games'] if len(fs) > 1 else {}; R = list(s['games'].values())
    line = lambda r: f"{r['playing']}/{r['like']}%/{r['age_d']}д {r['name'][:38]} {r['url']}"
    print('Снимок', s['taken'], '| игр', len(R))
    for k, rx in FAM.items():
        l = sorted((r for r in R if re.search(rx, r['name'], re.I) and r['age_d'] <= 90), key=lambda r: -r['playing'])
        c = [(a, b, [r for r in l if a <= r['age_d'] <= b]) for a, b in ((0, 14), (15, 45), (46, 90))]
        print(f'\n{k}: ' + ' | '.join(f"{a}–{b}д: {len(x)} игр, ≥1k {sum(r['playing'] >= 1000 for r in x)}, ≥5k {sum(r['playing'] >= 5000 for r in x)}" for a, b, x in c))
        for r in l[:5]: print('   ', line(r))
    print('\nМолодые (≤ 21 дн, ≥ 400 онлайн):')
    for r in sorted((r for r in R if r['age_d'] <= 21 and r['playing'] >= 400), key=lambda r: -r['playing'])[:25]: print('   ', line(r))
    up = sorted(((r['playing'] - old[u]['playing'], r) for u, r in s['games'].items() if u in old and r['playing'] >= 500 and r['playing'] >= 1.5 * max(1, old[u]['playing'])), key=lambda x: -x[0])
    if old: print('\nВыросли ≥ ×1.5 с прошлого снимка:'); [print('   ', f'+{d}', line(r)) for d, r in up[:20]]
    for v in filter(None, verbs.split(',')):
        l = sorted((r for r in R if re.search(r'\b' + re.escape(v.strip()), r['name'], re.I)), key=lambda r: -r['playing'])
        print(f'\n[{v}] всего {len(l)}'); [print('   ', line(r)) for r in l[:10]]


if __name__ == '__main__':
    a = sys.argv
    if len(a) < 2: sys.exit(__doc__)
    if a[1] == 'scan': scan()
    elif a[1] == 'report': report(a[a.index('--verbs') + 1] if '--verbs' in a else '')
    else: sys.exit(__doc__)
