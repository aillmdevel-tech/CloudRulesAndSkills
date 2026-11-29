#!/usr/bin/env python3
"""Status board of all games: <game>/docs/STATUS.md + git facts -> WebAIGames/STATUS.html + short text in stdout.

usage: status_board.py [--text]      (--text: no HTML, stdout only)
STATUS.md lines: «- Ключ: значение», keys in KEYS; several items in one value are separated by « ; ».
"""
import datetime as dt, html, os, re, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
EXTRA = [os.path.expanduser('~/ThrowForAninals')]          # games outside WebAIGames
KEYS = ['Этап', 'Готово', 'Дальше', 'Ждёт Alex', 'Площадки', 'Ссылки', 'Обновлено']


def git(p, *a):
    r = subprocess.run(['git', '-C', p, *a], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def code_safety(p):
    if not os.path.exists(os.path.join(p, '.git')): return ['нет git']
    w = []
    if git(p, 'log', '-1', '--format=%h') is None: w.append('нет коммитов')
    n = len((git(p, 'status', '--short') or '').splitlines())
    if n: w.append(f'не закоммичено: {n}')
    if not git(p, 'remote'): w.append('нет удалённой копии')
    else:
        u = git(p, 'rev-list', '--count', '@{u}..')
        if u is None: w.append('ветка без upstream')
        elif u != '0': w.append(f'не отправлено коммитов: {u}')
    return w


def read(p):
    f = os.path.join(p, 'docs', 'STATUS.md'); d = {}
    for l in open(f, encoding='utf-8'):
        m = re.match(r'-\s*([^:]+):\s*(.*)', l.strip())
        if m and m[1].strip() in KEYS: d[m[1].strip()] = m[2].strip()
    h = re.search(r'^#\s*STATUS\s*—\s*(.+)$', open(f, encoding='utf-8').read(), re.M)
    d['name'] = h[1].strip() if h else os.path.basename(p)
    try: d['age'] = (dt.date.today() - dt.date.fromisoformat(d.get('Обновлено', '')[:10])).days
    except ValueError: d['age'] = None
    d['path'] = p; d['git'] = code_safety(p); return d


def has(v): return bool(v) and v not in ('—', '-', 'нет')


def rich(v):
    t = html.escape(v or '—')
    t = re.sub(r'(https?://[^\s;,)]+)', r'<a href="\1">\1</a>', t)
    return '<br>'.join(x.strip() for x in t.split(' ; '))


def main():
    dirs = [os.path.join(ROOT, x) for x in sorted(os.listdir(ROOT))] + EXTRA
    games = [read(p) for p in dirs if os.path.isfile(os.path.join(p, 'docs', 'STATUS.md'))]
    games.sort(key=lambda g: (not has(g.get('Ждёт Alex')), g['name'].lower()))
    print(f'Игр: {len(games)}. Ждёт Alex:')
    for g in games:
        if has(g.get('Ждёт Alex')): print(f"  {g['name']}: {g['Ждёт Alex']}")
    print('Код без страховки:')
    for g in games:
        if g['git']: print(f"  {g['name']}: {', '.join(g['git'])}")
    if '--text' in sys.argv: return
    wait = ''.join(f"<li><b>{html.escape(g['name'])}</b><br>{rich(g['Ждёт Alex'])}</li>" for g in games if has(g.get('Ждёт Alex')))
    cards = ''
    for g in games:
        old = g['age'] is None or g['age'] > 2
        rows = ''.join(f'<dt>{k}</dt><dd>{rich(g.get(k))}</dd>' for k in KEYS[1:6])
        warn = f"<p class=w>Код: {html.escape(', '.join(g['git']))}</p>" if g['git'] else ''
        cards += (f"<section><h2>{html.escape(g['name'])}</h2><p class=s>{rich(g.get('Этап'))}</p><dl>{rows}</dl>{warn}"
                  f"<p class='f{' old' if old else ''}'>Обновлено {html.escape(g.get('Обновлено', '?'))}{' — проверь, запись старая' if old else ''}<br>{html.escape(g['path'])}</p></section>")
    page = f"""<!doctype html><html lang=ru><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Доска игр</title><style>
:root{{--b:#f6f5f1;--c:#fff;--t:#22252b;--m:#6b7078;--l:#dcd9d0;--a:#a8480c}}
@media(prefers-color-scheme:dark){{:root{{--b:#17191d;--c:#202328;--t:#e8e6e1;--m:#9a9ea6;--l:#363a41;--a:#f0a05c}}}}
*{{box-sizing:border-box}}body{{margin:0;padding:24px;background:var(--b);color:var(--t);font:15px/1.5 system-ui,sans-serif}}
main{{max-width:1240px;margin:auto}}h1{{margin:0 0 4px;font-size:26px}}h2{{margin:0;font-size:18px}}a{{color:var(--a);overflow-wrap:anywhere}}
.top{{border:2px solid var(--a);background:var(--c);border-radius:10px;padding:14px 18px;margin:16px 0 24px}}.top ul{{margin:8px 0 0;padding-left:20px}}.top li{{margin-bottom:8px}}
.g{{display:grid;gap:16px;grid-template-columns:repeat(auto-fill,minmax(min(340px,100%),1fr))}}section{{background:var(--c);border:1px solid var(--l);border-radius:10px;padding:16px}}
.s{{margin:4px 0 12px;color:var(--a)}}dt{{color:var(--m);font-size:13px}}dd{{margin:0 0 10px;overflow-wrap:anywhere}}.w{{margin:0 0 8px;color:var(--a);font-weight:600}}.f{{margin:0;color:var(--m);font-size:13px;overflow-wrap:anywhere}}.old{{color:var(--a)}}
</style><main><h1>Доска игр</h1><div>{dt.datetime.now():%d.%m.%Y %H:%M}</div><div class=top><h2>Ждёт Alex</h2><ul>{wait or '<li>Ничего</li>'}</ul></div><div class=g>{cards}</div></main></html>"""
    out = os.path.join(ROOT, 'STATUS.html'); open(out, 'w', encoding='utf-8').write(page); print('->', out)


main()
