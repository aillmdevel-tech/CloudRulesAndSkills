#!/usr/bin/env python3
"""Публикация через Google Play Developer API v3. По умолчанию — сухой прогон.

  status   --package P                                   треки и версии (только чтение)
  release  --package P --aab F --track internal|alpha|beta|production [--status draft|completed|inProgress] [--fraction 0.1] [--notes notes.json] --approval approval.json [--execute]
  rollout  --package P --track production --version-code N --fraction 0.2 --approval A [--execute]    fraction 1 = полный
  halt     --package P --track production --version-code N --approval A [--execute]
  listing  --package P --dir listing --approval A [--execute]                                тексты и графика

Запись происходит только при --execute И approval.json, где совпали действие, package, track, SHA-256 AAB, статус, доля и срок.
Ключ: переменная GOOGLE_PLAY_SA_JSON = путь к JSON сервис-аккаунта ВНЕ репозитория. В лог ключ и токен не попадают.
Повторный запуск безопасен: тот же AAB не загружается второй раз, тот же релиз не создаётся.
Приложение создаётся и первый AAB загружается вручную в Play Console; предрегистрация и декларации — тоже вручную.
"""
import argparse, base64, datetime as dt, json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *
from lib.approval import check_approval

BASE = os.environ.get('PLAY_API_BASE', 'https://androidpublisher.googleapis.com').rstrip('/')
LOCAL = BASE.startswith('http://127.0.0.1')
SCOPE = 'https://www.googleapis.com/auth/androidpublisher'


class ApiError(Exception): pass


def log(slug, **kw):
    """Журнал действий (audit trail), без секретов."""
    p = out_dir(slug) / 'reports/publish-log.jsonl'; p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('a', encoding='utf-8') as f: f.write(redact(json.dumps({'at': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), **kw}, ensure_ascii=False)) + '\n')


def token():
    if LOCAL: return 'test-token'
    p = os.environ.get('GOOGLE_PLAY_SA_JSON')
    if not p or not Path(p).exists(): print('BLOCKED: нет GOOGLE_PLAY_SA_JSON (путь к ключу сервис-аккаунта)'); sys.exit(2)
    d = Path(p).resolve().parent
    if any((x / '.git').exists() for x in (d, *d.parents)): print('BLOCKED: ключ лежит внутри Git-репозитория, перенеси его'); sys.exit(2)
    k = json.loads(Path(p).read_text()); b = lambda x: base64.urlsafe_b64encode(x).rstrip(b'='); now = int(time.time())
    msg = b(json.dumps({'alg': 'RS256', 'typ': 'JWT'}).encode()) + b'.' + b(json.dumps({'iss': k['client_email'], 'scope': SCOPE, 'aud': 'https://oauth2.googleapis.com/token', 'iat': now, 'exp': now + 3000}).encode())
    rd, wr = os.pipe(); os.write(wr, k['private_key'].encode()); os.close(wr)  # ключ идёт через канал, на диск не пишется
    s = subprocess.run(['openssl', 'dgst', '-sha256', '-sign', f'/dev/fd/{rd}'], input=msg, capture_output=True, pass_fds=(rd,)); os.close(rd)
    if s.returncode: sys.exit('openssl: подпись JWT не удалась')
    body = urllib.parse.urlencode({'grant_type': 'urn:ietf:params:oauth:grant-type:jwt-bearer', 'assertion': (msg + b'.' + b(s.stdout)).decode()}).encode()
    try: return json.loads(urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', body), timeout=60).read())['access_token']
    except urllib.error.HTTPError as e: sys.exit(f'BLOCKED: вход сервис-аккаунта HTTP {e.code}')


class Api:
    def __init__(self, pkg): self.pkg, self.tok = pkg, token()
    def call(self, m, path, body=None, data=None, ctype='application/json', upload=False):
        u = f'{BASE}{"/upload" if upload else ""}/androidpublisher/v3/applications/{self.pkg}/{path}'
        q = urllib.request.Request(u, data=data if data is not None else json.dumps(body).encode() if body is not None else b'' if m == 'POST' else None, method=m, headers={'Authorization': 'Bearer ' + self.tok, 'Content-Type': ctype})
        for n in range(4):
            try:
                r = urllib.request.urlopen(q, timeout=900).read(); return json.loads(r) if r else {}
            except urllib.error.HTTPError as e:
                if e.code in (429, 500, 503) and n < 3 and m in ('GET', 'PUT'): time.sleep(2 ** n * (.01 if LOCAL else 2)); continue
                raise ApiError(f'HTTP {e.code} {m} {path}: {redact(e.read().decode("utf8", "ignore"))[:400]}')
    def edit(self): return self.call('POST', 'edits', {})['id']
    def drop(self, e):
        try: self.call('DELETE', f'edits/{e}')
        except ApiError: pass


def guard(a, want):
    """Сухой прогон, пока нет и --execute, и точного согласия."""
    print('План:', json.dumps(want, ensure_ascii=False)); ap = jread(a.approval) if a.approval else None
    errs = check_approval(ap, want) if ap else ['нет approval.json']
    if not a.execute: print('DRY-RUN: ничего не отправлено.' + (' Согласие: ' + ('; '.join(errs) or 'совпадает'))); sys.exit(0 if not errs else 3)
    if errs: print('APPROVAL_REQUIRED: ' + '; '.join(errs)); log(a.slug, action=want['action'], result='refused', errors=errs); sys.exit(3)
    log(a.slug, action=want['action'], result='start', approved_by=ap['approved_by'], approval_sha256=sha256(a.approval), params=want)


def finish(api, a, e, what):
    api.call('POST', f'edits/{e}:validate'); api.call('POST', f'edits/{e}:commit'); log(a.slug, result='committed', what=what); print('DONE:', what)


def releases(api, e, track):
    try: return api.call('GET', f'edits/{e}/tracks/{track}').get('releases', [])
    except ApiError as x:
        if 'HTTP 404' in str(x): return []
        raise


def cmd_status(a):
    api = Api(a.package); e = api.edit()
    try:
        for t in api.call('GET', f'edits/{e}/tracks').get('tracks', []):
            for r in t.get('releases', []) or [{}]: print(t['track'], r.get('status', 'пусто'), r.get('versionCodes', ''), r.get('userFraction', ''))
    finally: api.drop(e)


def cmd_release(a):
    st = a.status
    if not Path(a.aab).exists(): sys.exit(f'нет {a.aab}')
    if (st == 'inProgress') != (a.fraction is not None): sys.exit('--fraction нужен ровно для --status inProgress')
    if a.fraction is not None and not 0 < a.fraction < 1: sys.exit('0 < fraction < 1')
    h = sha256(a.aab); r = run([sys.executable, Path(__file__).parent / 'validate_android.py', '--aab', a.aab, '--expect-package', a.package, '--release'])
    if r.returncode and not (LOCAL and os.environ.get('PLAY_TEST_SKIP_AAB')): print(r.stdout); sys.exit('FAIL: AAB не прошёл проверку')
    notes = jread(a.notes, {}) if a.notes else {}
    long = [k for k, v in notes.items() if len(v) > 500]
    if long: sys.exit(f'заметки > 500 символов: {long}')
    guard(a, {'action': 'release', 'package': a.package, 'aab_sha256': h, 'track': a.track, 'status': st, 'user_fraction': a.fraction})
    api = Api(a.package); e = api.edit()
    try:
        have = {b.get('sha256'): b['versionCode'] for b in api.call('GET', f'edits/{e}/bundles').get('bundles', [])}
        vc = have.get(h)
        if vc is None: vc = api.call('POST', f'edits/{e}/bundles?uploadType=media', data=Path(a.aab).read_bytes(), ctype='application/octet-stream', upload=True)['versionCode']
        cur = releases(api, e, a.track); same = next((x for x in cur if str(vc) in x.get('versionCodes', [])), None)
        if same and same['status'] == st and same.get('userFraction') == a.fraction: api.drop(e); log(a.slug, result='noop', version=vc); print(f'DONE: версия {vc} уже на {a.track} ({st}), повтор не нужен'); return
        new = {'versionCodes': [str(vc)], 'status': st, 'releaseNotes': [{'language': k, 'text': v} for k, v in notes.items()]}
        if a.fraction is not None: new['userFraction'] = a.fraction
        keep = [x for x in cur if st in ('draft', 'inProgress') and x['status'] == 'completed' and str(vc) not in x.get('versionCodes', [])]
        api.call('PUT', f'edits/{e}/tracks/{a.track}', {'track': a.track, 'releases': [new, *keep]}); finish(api, a, e, f'{a.package} v{vc} → {a.track} {st} {a.fraction or ""}')
    except ApiError as x: api.drop(e); log(a.slug, result='error', error=str(x)); sys.exit(f'FAIL: {x}')


def change(a, action, mut, want):
    guard(a, want); api = Api(a.package); e = api.edit()
    try:
        cur = releases(api, e, a.track); t = next((x for x in cur if str(a.version_code) in x.get('versionCodes', [])), None)
        if not t: raise ApiError(f'версии {a.version_code} нет на {a.track}')
        before = json.dumps(t, sort_keys=True); cur = mut(t, cur)
        if json.dumps(t, sort_keys=True) == before: api.drop(e); print('DONE: уже так, повтор не нужен'); return
        api.call('PUT', f'edits/{e}/tracks/{a.track}', {'track': a.track, 'releases': cur}); finish(api, a, e, f'{action} v{a.version_code} {a.track}')
    except ApiError as x: api.drop(e); log(a.slug, result='error', error=str(x)); sys.exit(f'FAIL: {x}')


def cmd_rollout(a):
    if not 0 < a.fraction <= 1: sys.exit('0 < fraction ≤ 1')
    def mut(t, cur):
        if a.fraction == 1: t.pop('userFraction', None); t['status'] = 'completed'; return [t]
        t.update(status='inProgress', userFraction=a.fraction); return cur
    change(a, 'rollout', mut, {'action': 'rollout', 'package': a.package, 'track': a.track, 'version_code': a.version_code, 'user_fraction': a.fraction})


def cmd_halt(a):
    def mut(t, cur):
        if t['status'] == 'completed': raise ApiError('полный релиз API остановить не может: нужен новый versionCode с исправлением')
        t['status'] = 'halted'; return cur
    change(a, 'halt', mut, {'action': 'halt', 'package': a.package, 'track': a.track, 'version_code': a.version_code})


def cmd_listing(a):
    d = Path(a.dir); j = jread(d / 'listing.json') or sys.exit('нет listing.json'); r = run([sys.executable, Path(__file__).parent / 'validate_listing.py', '--dir', d])
    if r.returncode == 1: print(r.stdout); sys.exit('FAIL: страница не прошла проверку')
    fs = sorted(f for f in d.rglob('*') if f.is_file() and f.suffix in ('.png', '.jpg', '.jpeg', '.json')); h = hashlib.sha256(''.join(f'{f.relative_to(d)}{sha256(f)}' for f in fs).encode()).hexdigest()
    guard(a, {'action': 'listing', 'package': a.package, 'listing_sha256': h}); api = Api(a.package); e = api.edit()
    try:
        for loc, x in j['locales'].items(): api.call('PUT', f'edits/{e}/listings/{loc}', {'language': loc, 'title': x['title'], 'shortDescription': x['short'], 'fullDescription': x['full'], 'video': j.get('video', '')})
        loc = j['default_locale']; up = lambda kind, f: api.call('POST', f'edits/{e}/listings/{loc}/{kind}?uploadType=media', data=f.read_bytes(), ctype='image/png' if f.suffix == '.png' else 'image/jpeg', upload=True)
        shots = d / 'screenshots' / (loc if (d / 'screenshots' / loc).exists() else 'default')
        for kind, gl in (('icon', [d / 'icon_512.png']), ('featureGraphic', [f for f in d.glob('feature_1024x500.*')]), ('phoneScreenshots', sorted(shots.glob('phone_*')))):
            have = [i.get('sha256') for i in api.call('GET', f'edits/{e}/listings/{loc}/{kind}').get('images', [])]; want = [sha256(f) for f in gl if f.exists()]
            if not want or have == want: continue
            api.call('DELETE', f'edits/{e}/listings/{loc}/{kind}')
            for f in gl: up(kind, f)
        finish(api, a, e, f'страница {a.package}')
    except ApiError as x: api.drop(e); log(a.slug, result='error', error=str(x)); sys.exit(f'FAIL: {x}')


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='cmd', required=True)
for c in ('status', 'release', 'rollout', 'halt', 'listing'):
    p = s.add_parser(c); p.add_argument('--package', required=True); p.add_argument('--slug')
    if c != 'status': p.add_argument('--approval'); p.add_argument('--execute', action='store_true')
    if c in ('release', 'rollout', 'halt'): p.add_argument('--track', required=True, choices=['internal', 'alpha', 'beta', 'production'])
    if c == 'release': p.add_argument('--aab', required=True); p.add_argument('--status', default='draft', choices=['draft', 'completed', 'inProgress']); p.add_argument('--notes')
    if c in ('release', 'rollout'): p.add_argument('--fraction', type=float, required=c == 'rollout')
    if c in ('rollout', 'halt'): p.add_argument('--version-code', type=int, required=True)
    if c == 'listing': p.add_argument('--dir', required=True)
if __name__ == '__main__':
    a = ap.parse_args(); a.slug = a.slug or a.package.replace('.', '-')
    try: globals()['cmd_' + a.cmd](a)
    except ApiError as x: sys.exit(f'FAIL: {x}')
