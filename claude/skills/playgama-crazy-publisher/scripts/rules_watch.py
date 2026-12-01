"""Live platform rules vs the accepted snapshot (data/rules/<platform>/<page>.txt).
check  --platform crazygames|playgama|all [--rules tools/moderator/rules/X.json]  → 0 same, 1 changed / new rule ids, 2 network
diff   --platform X   → what changed, per page
accept --platform X   → store the live pages (only after the changes are read and carried into rules/*.json and references/)"""
import argparse, difflib, html, json, os, re, sys, urllib.request
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'rules')
CG, PG = 'https://docs.crazygames.com/', 'https://wiki.playgama.com/playgama/'
PAGES = {'crazygames': [CG + p for p in ('requirements/intro/', 'requirements/technical/', 'requirements/gameplay/', 'requirements/ads/', 'requirements/account-integration/', 'requirements/game-covers/', 'requirements/quality/', 'faq/')],
         'playgama': [PG + p for p in ('game-requirements/technical-requirements.md', 'game-requirements/advertising-requirements.md', 'game-requirements/user-experience-requirements.md', 'game-requirements/content-requirements.md', 'game-requirements/platform-specific-requirements.md', 'game-requirements/game-self-check.md', 'guides/game-development/first-session.md')]}


def get(u):
    t = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 Chrome/131'}), timeout=40).read().decode('utf8', 'ignore')
    if u.endswith('.md'): return t.strip()
    m = re.search(r'<(article|main)\b.*?</\1>', t, re.S); t = m.group(0) if m else t
    t = re.sub(r'<(script|style|svg|nav|button|form)\b.*?</\1>', '', t, flags=re.S); t = re.sub(r'</(p|li|h\d|tr|div)>|<br', '\n\\g<0>', t)
    return '\n'.join(l.strip() for l in html.unescape(re.sub(r'<[^>]+>', ' ', t)).splitlines() if l.strip())


def key(u): return re.sub(r'\W+', '_', re.sub(r'^https?://[^/]+/', '', u)).strip('_') + '.txt'


ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['check', 'diff', 'accept']); ap.add_argument('--platform', default='all'); ap.add_argument('--rules'); a = ap.parse_args()
bad, err = [], []
for pl in (PAGES if a.platform == 'all' else [a.platform]):
    d = os.path.join(DATA, pl); os.makedirs(d, exist_ok=True); ids = set()
    for u in PAGES[pl]:
        try: t = get(u)
        except Exception as e: err.append(f'{u}: {e}'); continue
        if len(t) < 300: err.append(f'{u}: пустая страница'); continue
        ids |= set(re.findall(r'\*\*(\d+\.\d+\.\d+)\*\*', t)); p = os.path.join(d, key(u)); old = open(p, encoding='utf-8').read() if os.path.exists(p) else None
        if a.cmd == 'accept': open(p, 'w', encoding='utf-8').write(t)
        elif old != t:
            bad.append(f'изменилась {u}' if old else f'нет снимка {u}')
            if a.cmd == 'diff' and old: print('\n'.join([u] + [l for l in difflib.unified_diff(old.splitlines(), t.splitlines(), lineterm='', n=0)][2:]) + '\n')
    if a.rules and ids:
        miss = sorted(ids - {r['id'] for r in json.load(open(a.rules, encoding='utf-8'))['rules']})
        if miss: bad.append(f'{pl}: пунктов нет в модераторе: {", ".join(miss)}')
    print(f'{pl}: страниц {len(PAGES[pl])}' + (', снимок обновлён' if a.cmd == 'accept' else ', совпадают со снимком' if not bad and not err else ''))
for x in bad + err: print(x)
sys.exit(1 if bad else 2 if err else 0)
