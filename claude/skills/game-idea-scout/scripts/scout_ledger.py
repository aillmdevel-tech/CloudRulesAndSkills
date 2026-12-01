#!/usr/bin/env python3
"""Candidate ledger: no game whose numbers were collected may be left without a verdict.
  known "<name>" ["<name>" ...]   earlier mentions in $S (reports, idea base, ledgers)
  check <ledger.tsv> [--pool names.txt]   exit 1 if any row is incomplete or a pool name is missing; prints the ranking
TSV columns: name url playtime target digits demand gap speed competitors verdict reason
digits = answers 4..15, 12 digits 0-2; verdict = брать|резерв|нет. «нет» needs a reason of >= 15 chars; the rest only for брать/резерв."""
import sys, os, re, csv, glob
S = os.path.expanduser('~/Downloads/WebAIGames/Rules/GameFactory/DesignLibrary/scout')
COL = 'name url playtime target digits demand gap speed competitors verdict reason'.split()

def known(names):
    files = [f for p in ('*.md', 'roblox-ideas/*.md', 'candidates/*.tsv') for f in glob.glob(os.path.join(S, p))]
    for n in names:
        hits = [(f, i, l) for f in sorted(files) for i, l in enumerate(open(f, errors='ignore'), 1) if n.lower() in l.lower()]
        print(f'{n}: ' + ('раньше не встречалась' if not hits else f'{len(hits)} упоминаний'))
        for f, i, l in hits[:6]: print(f'  {os.path.relpath(f, S)}:{i} {l.strip()[:160]}')

def check(path, pool):
    bad, out, seen = [], [], set()
    for k, r in enumerate(csv.reader(open(path, encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE), 1):
        if not r or r[0].startswith('#') or r[0] == 'name': continue
        if len(r) != len(COL): bad.append(f'строка {k}: колонок {len(r)}, нужно {len(COL)}'); continue
        d = dict(zip(COL, (x.strip() for x in r))); n = d['name']; seen.add(n.lower())
        if not d['url'].startswith('http'): bad.append(f'{n}: нет ссылки')
        if d['verdict'] not in ('брать', 'резерв', 'нет'): bad.append(f'{n}: нет вердикта'); continue
        if not d['playtime']: bad.append(f'{n}: плейтайм пуст (пиши «нет данных»)')
        if len(d['reason']) < 15: bad.append(f'{n}: нет причины')
        if d['verdict'] == 'нет': out.append((-1, d)); continue
        if not re.fullmatch('[012]{12}', d['digits']): bad.append(f'{n}: вопросы 4–15 не заполнены'); continue
        if not ('http' in d['competitors'] or 'прямых нет' in d['competitors']): bad.append(f'{n}: конкуренты не проверены'); continue
        q = sum(map(int, d['digits']))
        if q < 12 and d['verdict'] == 'брать': bad.append(f'{n}: вопросы {q} < 12, «брать» нельзя')
        try: out.append((q + int(d['demand']) + int(d['gap']) + int(d['speed']), d))
        except ValueError: bad.append(f'{n}: спрос/пробел/скорость не числа')
    for n in pool:
        if not any(n.lower() in s or s in n.lower() for s in seen): bad.append(f'{n}: собрана, но нет в реестре')
    for sc, d in sorted(out, key=lambda x: -x[0]):
        if sc >= 0: print(f"{sc:>3} {d['verdict']:<6} {d['name']} → {d['target']}")
    print(f"строк {len(out)}, «нет» {sum(s < 0 for s, _ in out)}, ошибок {len(bad)}")
    for b in bad: print('✗', b)
    return 1 if bad else 0

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'known': known(a[1:])
    elif len(a) >= 2 and a[0] == 'check':
        p = a[a.index('--pool') + 1] if '--pool' in a else None
        sys.exit(check(a[1], [l.strip() for l in open(p, encoding='utf8') if l.strip()] if p else []))
    else: sys.exit(__doc__)
