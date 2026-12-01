#!/usr/bin/env python3
"""База рекламных референсов: сбор публичных карточек -> просмотр в движении -> запись.

  collect  --packages a.b.c …      публичная страница SocialPeta приложения (robots.txt её разрешает)
           --feed admob [--format video|playable|image]  публичная лента сети (последние объявления)
           --genre obby --bucket direct
  list     [--bucket direct] [--unseen] [--genre …]     кандидаты
  sheet    --id ID [ID …]          лист кадров с таймкодами (видео читается потоком, файл не сохраняется)
  library  --dir <папка mp4>       листы для локальных роликов PromoLibrary
  view     --file записи.json      внести просмотр (без листа/показа запись не принимается)
  check    [--min 50]              сколько уникальных просмотрено, пропорции, дубли; код 2 = BLOCKED
  report                           marketing-intel/benchmark-report.md + source-links.md

Кандидат != просмотр. В библиотеку попадает только то, для чего построен лист кадров
(или есть отметка played для playable) и заполнены хук, таймлайн и выводы.
"""
import argparse, json, re, sys, time, io, subprocess, urllib.request, urllib.robotparser
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *

UA = 'Mozilla/5.0 (compatible; research-reader)'
I = intel_dir()
CAND, LIB, REFS = I / 'evidence/candidates.jsonl', I / 'creative-library.jsonl', I / 'references.jsonl'
SHEETS = I / 'evidence/sheets'
TYPES = {1: 'image', 2: 'video', 7: 'playable'}
TARGET = {'direct': .40, 'similar': .25, 'other_hit': .20, 'weak': .15}
_robots = {}


def allowed(url):
    """robots.txt сайта. Недоступен -> считаем, что запрещено."""
    base = re.match(r'https?://[^/]+', url).group(0)
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            t = urllib.request.urlopen(urllib.request.Request(base + '/robots.txt', headers={'User-Agent': UA}), timeout=30).read().decode('utf8', 'ignore')
            rp.parse(t.splitlines())
        except Exception as e:
            print(f'robots.txt недоступен у {base}: {e}')
            rp.disallow_all = True
        _robots[base] = rp
    return _robots[base].can_fetch('*', url)


def fetch(url):
    if not allowed(url):
        raise PermissionError('запрещено robots.txt')
    time.sleep(1.5)  # вежливая пауза: не создаём нагрузку на сайт
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en'}), timeout=60).read().decode('utf8', 'ignore')


def parse_creatives(page):
    """Карточки креативов из данных страницы."""
    t, out = page.replace('\\\\', '\\').replace('\\"', '"'), {}
    for m in re.finditer(r'\{"id":"[0-9a-f]{32}","platform".*?"call_to_action":"[^"]*"\}', t):
        try:
            d = json.loads(m.group(0), strict=False)
        except json.JSONDecodeError:
            continue
        out[d['id']] = d
    return list(out.values())


def cmd_collect(a):
    rows = {r['id']: r for r in read_jsonl(CAND)}
    jobs = [(f'https://socialpeta.com/en/google-play/{p}', p) for p in a.packages or []]
    jobs += [(f'https://socialpeta.com/zh/ad-library/{f}' + (f'?format={a.format}' if a.format else ''), '') for f in a.feed or []]
    new = 0
    for url, pkg in jobs:
        try:
            cs = parse_creatives(fetch(url))
        except Exception as e:
            print(f'access_blocked {url}: {e}')
            continue
        for d in cs:
            old = rows.get(d['id'], {})
            new += d['id'] not in rows
            rows[d['id']] = {**old, 'id': d['id'], 'source_url': url, 'package_id': pkg or old.get('package_id', 'unverified'),
                'game_name': d.get('advertiser', ''), 'advertiser': d.get('page_name') or 'unverified', 'network': d.get('platform') or 'unknown',
                'format': TYPES.get(d.get('ads_type'), 'other'), 'title': d.get('title', ''), 'copy': d.get('copy', ''),
                'image': d.get('previewImage', ''), 'video': d.get('videoUrl', ''), 'html': d.get('htmlUrl', ''),
                'duration': d.get('video_duration', 0), 'first_seen': d.get('firstSeen') or dt.date.fromtimestamp(d['first_seen']).isoformat(),
                'last_seen': d.get('lastSeen') or dt.date.fromtimestamp(d['last_seen']).isoformat(), 'observed_days': d.get('days_count', 0),
                'impressions_estimate': d.get('impression', 0), 'cta': d.get('call_to_action', ''),
                'genre': a.genre or old.get('genre', ''), 'bucket': a.bucket or old.get('bucket', ''), 'observed_at': TODAY}
        print(f'{pkg or url}: {len(cs)} карточек {dict(Counter(TYPES.get(d.get("ads_type"), "other") for d in cs))}' + ('' if cs else ' — публичная страница пуста (нужна подписка или записей нет)'))
    write_jsonl(CAND, rows.values())
    print(f'кандидатов всего {len(rows)}, новых {new}')


def seen_ids():
    return {r['creative_id'] for r in read_jsonl(LIB)}


def cmd_list(a):
    s = seen_ids()
    for r in sorted(read_jsonl(CAND), key=lambda r: -r['impressions_estimate']):
        if (a.bucket and r['bucket'] != a.bucket) or (a.unseen and r['id'] in s) or (a.genre and r['genre'] != a.genre) or (a.format and r['format'] != a.format):
            continue
        print(r['id'], r['bucket'] or '-', r['network'], r['format'], f'{r["duration"]}s', r['observed_days'], 'дн', r['impressions_estimate'], r['game_name'][:40], '| видео' if r['video'] else '| html' if r['html'] else '| картинка')


def grid(src, dst, dur, cols=6, cell=170):
    """Лист 24 кадра: 0–3 с часто (хук), дальше равномерно. Возвращает (таймкоды, dHash)."""
    from PIL import Image, ImageDraw
    ts = [0.1, .6, 1.1, 1.6, 2.2, 2.9] if dur > 8 else [dur * i / 6 for i in range(6)]
    start, n = (3.8, 18) if dur > 8 else (dur * .9, 2)
    ts += [round(start + (max(dur - .3, start) - start) * i / max(n - 1, 1), 1) for i in range(n)]
    if str(src).startswith('http'):  # один проход по потоку, без сохранения ролика
        fps = 5
        p = subprocess.run(['ffmpeg', '-v', 'error', '-user_agent', UA, '-i', src, '-vf', f'fps={fps},scale={cell}:-2', '-f', 'image2pipe', '-vcodec', 'mjpeg', '-q:v', '5', '-'], capture_output=True, timeout=240)
        raw, frames, i = p.stdout, [], 0
        while True:
            s = raw.find(b'\xff\xd8', i)
            e = raw.find(b'\xff\xd9', s)
            if s < 0 or e < 0:
                break
            frames.append(raw[s:e + 2]); i = e + 2
        if not frames:
            raise RuntimeError('нет кадров: ' + p.stderr.decode('utf8', 'ignore')[:150])
        dur = len(frames) / fps
        ts = [t for t in ts if t < dur] or [0]
        ims = [Image.open(io.BytesIO(frames[min(int(t * fps), len(frames) - 1)])).convert('RGB') for t in ts]
    else:
        ims = []
        for t in ts:
            p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', str(src), '-frames:v', '1', '-vf', f'scale={cell}:-2', '-f', 'image2pipe', '-vcodec', 'mjpeg', '-'], capture_output=True, timeout=60)
            if p.stdout:
                ims.append(Image.open(io.BytesIO(p.stdout)).convert('RGB'))
        ts = ts[:len(ims)]
    h = ims[0].height
    W, H = cols * cell, ((len(ims) + cols - 1) // cols) * (h + 14)
    sh = Image.new('RGB', (W, H), 'black'); d = ImageDraw.Draw(sh)
    for i, im in enumerate(ims):
        x, y = (i % cols) * cell, (i // cols) * (h + 14)
        sh.paste(im, (x, y + 14)); d.text((x + 3, y + 1), f'{ts[i]:.1f}s', fill='yellow')
    if H > 1700:
        sh = sh.resize((int(W * 1700 / H), 1700))
    sh.save(dst, quality=72)
    pick = [ims[int(k * (len(ims) - 1) / 3)] for k in range(4)]
    return ts, [dhash(x) for x in pick], dur


def dhash(im):
    g = im.convert('L').resize((9, 8)); p = list(g.tobytes())
    return f'{sum((p[r * 9 + c] > p[r * 9 + c + 1]) << (r * 8 + c) for r in range(8) for c in range(8)):016x}'


def dist(a, b):
    """Среднее расстояние Хэмминга между отпечатками; <10 = тот же монтаж."""
    n = min(len(a), len(b))
    return sum(bin(int(x, 16) ^ int(y, 16)).count('1') for x, y in zip(a, b)) / n if n else 64


def cmd_sheet(a):
    rows = {r['id']: r for r in read_jsonl(CAND)}
    for cid in a.id:
        r = rows.get(cid) or sys.exit(f'нет кандидата {cid}')
        dst = SHEETS / f'{cid}.jpg'
        try:
            if r['video']:
                ts, fp, dur = grid(r['video'], dst, r['duration'] or 15)
                w = run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', r['video']], timeout=60).stdout.strip().split(',')
                r['aspect_ratio'] = ratio(int(w[0]), int(w[1])) if len(w) >= 2 and w[0].isdigit() else 'n/a'
                r['duration'] = round(dur, 1)
                r['access'] = 'full_video'
            else:
                from PIL import Image
                b = urllib.request.urlopen(urllib.request.Request(r['image'], headers={'User-Agent': UA}), timeout=60).read()
                im = Image.open(io.BytesIO(b)).convert('RGB'); r['aspect_ratio'] = ratio(*im.size); fp = [dhash(im)]
                im.thumbnail((900, 900)); im.save(dst, quality=75); r['access'] = 'image' if r['format'] == 'image' else 'frames_only'
            r.update(fingerprint=fp, sheet=str(dst.relative_to(I)))
            print('OK', cid, r['game_name'], f'{r["duration"]}s', r['aspect_ratio'], dst)
        except Exception as e:
            r['access'] = 'access_blocked'; print('access_blocked', cid, str(e)[:160])
        time.sleep(1)
    write_jsonl(CAND, rows.values())


def cmd_library(a):
    """Локальные ролики: те же листы и отпечатки, файлы не трогаем."""
    rows = {r['id']: r for r in read_jsonl(CAND)}
    for f in sorted(Path(a.dir).rglob('*.mp4')):
        cid = 'pl_' + sha256(f)[:16]
        if cid in rows:
            continue
        p = probe(f); dst = SHEETS / f'{cid}.jpg'
        try:
            ts, fp, _ = grid(f, dst, p['dur'])
        except Exception as e:
            print('пропуск', f.name, e); continue
        rows[cid] = {'id': cid, 'source_url': '', 'package_id': 'unverified', 'game_name': f.parent.parent.name if f.parent.name == 'Видео' else f.stem, 'advertiser': 'unverified', 'network': 'unknown', 'format': 'video', 'title': '', 'copy': '', 'image': '', 'video': '', 'html': '', 'local': str(f), 'duration': round(p['dur'], 1), 'aspect_ratio': ratio(p['w'], p['h']), 'first_seen': '', 'last_seen': '', 'observed_days': 0, 'impressions_estimate': 0, 'cta': '', 'genre': a.genre or '', 'bucket': a.bucket or '', 'observed_at': TODAY, 'fingerprint': fp, 'sheet': str(dst.relative_to(I)), 'access': 'full_video'}
        print('OK', cid, rows[cid]['game_name'], dst)
    write_jsonl(CAND, rows.values())


def validate_entry(e, schema=None):
    """Минимальная проверка по reference-schema.json без внешних библиотек."""
    schema = schema or json.loads((SKILL / 'assets/reference-schema.json').read_text('utf-8'))
    errs = [f'нет поля {k}' for k in schema['required'] if k not in e or e[k] in (None, '', [])]
    py = {'string': str, 'number': (int, float), 'integer': int, 'array': list}
    for k, s in schema['properties'].items():
        if k not in e or e[k] is None:
            continue
        v = e[k]
        if 'enum' in s and v not in s['enum']: errs.append(f'{k}: {v} не из {s["enum"]}')
        if 'type' in s and not isinstance(v, py[s['type']]): errs.append(f'{k}: тип')
        elif s.get('type') == 'string':
            if len(v) < s.get('minLength', 0): errs.append(f'{k}: слишком коротко')
            if 'pattern' in s and not re.search(s['pattern'], v): errs.append(f'{k}: формат')
        elif s.get('type') == 'array' and len(v) < s.get('minItems', 0): errs.append(f'{k}: мало элементов')
    return errs


def cmd_view(a):
    """Внести просмотры: файл JSON = список {creative_id, first_3s_hook, timeline, …}."""
    cand, lib, refs = {r['id']: r for r in read_jsonl(CAND)}, read_jsonl(LIB), read_jsonl(REFS)
    bad = 0
    for v in json.loads(Path(a.file).read_text('utf-8')):
        c = cand.get(v['creative_id'])
        if not c or not c.get('sheet') or not (I / c['sheet']).exists() and v.get('view_access') != 'played':
            print(f'✗ {v["creative_id"]}: нет листа кадров — просмотр не подтверждён'); bad += 1; continue
        e = {'creative_id': c['id'], 'source_url': c['source_url'], 'media_url': c['video'] or c['html'] or c['image'], 'observed_at': TODAY, 'advertiser': c['advertiser'], 'game_name': c['game_name'], 'package_id': c['package_id'], 'network': c['network'], 'country': 'unknown', 'language': 'unknown', 'genre': c['genre'], 'format': c['format'], 'duration': c['duration'], 'aspect_ratio': c.get('aspect_ratio', 'n/a'), 'cta': c['cta'] or 'unknown', 'sound': 'не оценивался (просмотр по кадрам)', 'visual_style': '', 'gameplay_truthfulness': 'unknown', 'first_seen': c['first_seen'] or 'unknown', 'last_seen': c['last_seen'] or 'unknown', 'observed_days': c['observed_days'], 'impressions_estimate': c['impressions_estimate'], 'popularity_source': 'оценка SocialPeta (модель)', 'evidence_confidence': 'medium', 'source_type': 'third-party-estimate', 'bucket': c['bucket'], 'view_access': c['access'], 'viewed_how': 'лист кадров с таймкодами, 24 кадра', 'fingerprint': c['fingerprint'], 'notes': '', **v}
        e['media_url'] = e['media_url'] or 'local'
        errs = validate_entry(e)
        dup = next((x['creative_id'] for x in lib if x['creative_id'] != e['creative_id'] and dist(x['fingerprint'], e['fingerprint']) < 10), None)
        if dup: errs.append(f'дубль монтажа {dup}')
        if errs:
            print(f'✗ {e["creative_id"]}: ' + '; '.join(errs)); bad += 1; continue
        lib = [x for x in lib if x['creative_id'] != e['creative_id']] + [e]
        refs = [x for x in refs if x['id'] != e['creative_id']] + [{'id': e['creative_id'], 'source_url': e['source_url'], 'observed_at': TODAY, 'source_type': e['source_type'], 'confidence': e['evidence_confidence']}]
        print(f'✓ {e["creative_id"]} {e["game_name"]}')
    write_jsonl(LIB, lib); write_jsonl(REFS, refs)
    sys.exit(1 if bad else 0)


def cmd_check(a):
    lib = read_jsonl(LIB); rep = Report('Библиотека рекламы')
    uniq = []
    for e in lib:
        if not any(dist(e['fingerprint'], u['fingerprint']) < 10 for u in uniq): uniq.append(e)
    for e in lib:
        errs = validate_entry(e)
        if errs: rep.add(False, e['creative_id'], '; '.join(errs))
    rep.add(len(uniq) == len(lib), 'дубли', f'{len(lib) - len(uniq)} повторов монтажа')
    n, c = len(uniq), Counter(e['bucket'] for e in uniq)
    if n >= a.min: rep.add(True, f'уникальных просмотров {n}')
    else: rep.blocked(f'уникальных просмотров {n} из {a.min}', f'не хватает {a.min - n}; недоступные источники — в evidence/access-log.md')
    for k, v in TARGET.items():
        if n and abs(c[k] / n - v) > .15: rep.warn(f'доля {k}', f'{c[k]}/{n}, цель ~{v:.0%}')
    rep.print(); print('форматы', dict(Counter(e['format'] for e in uniq)), '· сети', dict(Counter(e['network'] for e in uniq)))
    sys.exit(rep.code)


def cmd_report(a):
    lib = read_jsonl(LIB); cand = read_jsonl(CAND)
    L = ['# Отчёт по рекламным референсам', '', f'Дата {TODAY}. Просмотрено уникальных: **{len(lib)}** из минимума 50, цель 100. Кандидатов собрано: {len(cand)}.',
         '', 'Показы и дни наблюдения — модельные оценки архива SocialPeta, слабый прокси. ROAS и бюджеты конкурентов неизвестны. Звук по листам кадров не оценивался, где не указано иное.', '']
    for title, key in (('Группы', 'bucket'), ('Форматы', 'format'), ('Сети', 'network'), ('Жанры', 'genre'), ('Правдивость геймплея', 'gameplay_truthfulness')):
        L.append(f'- {title}: ' + ', '.join(f'{k or "—"} {v}' for k, v in Counter(e[key] for e in lib).most_common()))
    tags = Counter(t for e in lib for t in e.get('hook_tags', []))
    if tags: L += ['', '## Хуки (сколько роликов используют)', ''] + [f'- {k}: {v}' for k, v in tags.most_common()]
    L += ['', '## Записи', '', '| игра | сеть | формат | длит. | хук 0–3 с | выводы | источник |', '|---|---|---|---|---|---|---|']
    for e in sorted(lib, key=lambda e: (e['bucket'], e['game_name'])):
        L.append(f'| {e["game_name"]} ({e["bucket"]}) | {e["network"]} | {e["format"]} {e["aspect_ratio"]} | {e["duration"]} | {e["first_3s_hook"]} | {e["takeaways"]} | [{e["creative_id"][:8]}]({e["source_url"]}) |'.replace('\n', ' '))
    (I / 'benchmark-report.md').write_text('\n'.join(L) + '\n', 'utf-8')
    (I / 'source-links.md').write_text('# Источники\n\n' + '\n'.join(f'- {u}' for u in sorted({e['source_url'] for e in lib})) + '\n', 'utf-8')
    print(I / 'benchmark-report.md')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='cmd', required=True)
    p = s.add_parser('collect'); p.add_argument('--packages', nargs='*'); p.add_argument('--feed', nargs='*'); p.add_argument('--format'); p.add_argument('--genre'); p.add_argument('--bucket', choices=list(TARGET))
    p = s.add_parser('list'); p.add_argument('--bucket'); p.add_argument('--genre'); p.add_argument('--format'); p.add_argument('--unseen', action='store_true')
    p = s.add_parser('sheet'); p.add_argument('--id', nargs='+', required=True)
    p = s.add_parser('library'); p.add_argument('--dir', required=True); p.add_argument('--genre'); p.add_argument('--bucket', choices=list(TARGET))
    p = s.add_parser('view'); p.add_argument('--file', required=True)
    p = s.add_parser('check'); p.add_argument('--min', type=int, default=50)
    s.add_parser('report')
    a = ap.parse_args(); globals()['cmd_' + a.cmd](a)
