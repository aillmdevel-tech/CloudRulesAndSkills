#!/usr/bin/env python3
"""Следит за официальными страницами правил: что изменилось с прошлой сверки.

rules_watch.py check  [--set play|networks]      сеть -> сравнение со снимком, код 1 при изменениях, 2 если страница недоступна
rules_watch.py diff   [--set …] [--id ID]        показать изменения текста
rules_watch.py accept [--set …] --id ID …        принять новый снимок ПОСЛЕ правки data/play_rules.json или network_specs.json
Снимки: ~/.cache/google-play-publisher/rules (в Git не попадают: тексты чужие), хэши — data/rules_state.json.
"""
import argparse, difflib, html, re, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *
CACHE = Path.home() / '.cache/google-play-publisher/rules'; STATE = SKILL / 'data/rules_state.json'
SRC = jread(SKILL / 'data/rules_sources.json')


def text(url):
    t = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept-Language': 'en'}), timeout=60).read().decode('utf8', 'ignore')
    t = re.sub(r'(?is)<(script|style|nav|footer|header|svg|noscript)\b.*?</\1>', ' ', t); t = re.sub(r'(?i)<(/p|/li|/tr|/h\d|br)[^>]*>', '\n', t); t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    t = re.sub(r'\b\d{15,}\b', '', t)  # служебные номера страницы меняются при каждом запросе
    return '\n'.join(x for x in (re.sub(r'\s+', ' ', l).strip() for l in t.splitlines()) if len(x) > 25 and not re.search(r'(?i)cookie|last updated|was this helpful|^Post to the help community', x))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('cmd', choices=['check', 'diff', 'accept']); ap.add_argument('--set'); ap.add_argument('--id', nargs='*')
    a = ap.parse_args(); CACHE.mkdir(parents=True, exist_ok=True); st = jread(STATE, {}); ch = bad = 0
    for s in SRC:
        i = s['id']
        if (a.set and s['set'] != a.set) or (a.id and i not in a.id): continue
        new, old = CACHE / f'{i}.new.txt', CACHE / f'{i}.txt'
        if a.cmd == 'check':
            try: t = text(s['url'])
            except Exception as e: print(f'⏳ {i}: недоступно {str(e)[:80]}'); bad += 1; continue
            if len(t) < 400: print(f'⏳ {i}: страница без текста (рендер JS), сверь в браузере'); bad += 1; continue
            new.write_text(t); h = hashlib.sha256(t.encode()).hexdigest(); k = st.get(i, {}).get('hash'); d = k != h; ch += d
            print(f'{"✗ изменилось" if k and d else "! нет снимка" if d else "✓"} {i} {s["url"]} (сверка {st.get(i, {}).get("date", "—")})'); time.sleep(1)
        elif a.cmd == 'diff':
            for l in list(difflib.unified_diff(old.read_text().splitlines() if old.exists() else [], new.read_text().splitlines() if new.exists() else [], lineterm='', n=0))[2:40]: print(i, l[:300])
        else:
            if not a.id: sys.exit('accept требует --id')
            if not new.exists(): print(f'{i}: сначала check'); continue
            t = new.read_text(); old.write_text(t); st[i] = {'hash': hashlib.sha256(t.encode()).hexdigest(), 'date': TODAY}; jwrite(STATE, st); print('принято', i)
    sys.exit(1 if ch else 2 if bad else 0)


if __name__ == '__main__': main()
