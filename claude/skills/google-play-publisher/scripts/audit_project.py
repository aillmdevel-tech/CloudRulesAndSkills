#!/usr/bin/env python3
"""Аудит игры перед Google Play: стек, сборка, готовность к Android, SDK, сеть, события.

audit_project.py --project ПАПКА [--slug имя] -> publish-output/<slug>/reports/project-audit.{md,json}
Игру не меняет. Секреты не читает: файлы .env*, *.jks, *.keystore, *service-account*.json только перечисляются.
"""
import argparse, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *

SKIP = {'node_modules', '.git', '.claude', '.studioigor', 'build', '.gradle', 'Library', 'Temp', 'references', 'promo', 'publish', 'artifacts', 'vendor', 'logs', '.vite', 'release'}
EVENTS = ['first_open', 'tutorial_complete', 'level_start', 'level_complete', 'rewarded_show', 'rewarded_complete', 'purchase', 'session_start']
SECRET = re.compile(r'(^\.env|\.jks$|\.keystore$|\.p12$|service.?account.*\.json$|google-services\.json$|keystore\.properties$)', re.I)


def files(root, ext):
    for p in root.rglob('*'):
        rel = p.relative_to(root).parts
        if any(x in SKIP for x in rel[:-1]) or p.is_dir() or p.suffix.lower() not in ext: continue
        yield p


def engine(root, pkg):
    if (root / 'ProjectSettings/ProjectVersion.txt').exists(): return 'unity', (root / 'ProjectSettings/ProjectVersion.txt').read_text().splitlines()[0]
    d = {**pkg.get('dependencies', {}), **pkg.get('devDependencies', {})}
    for k in ('three', 'phaser', 'pixi.js', 'playcanvas', '@babylonjs/core'):
        if k in d: return k, d[k]
    return ('html5', '') if (root / 'index.html').exists() or (root / 'dist/index.html').exists() else ('unknown', '')


def grep(texts, rx):
    r = re.compile(rx); return sorted({n for n, t in texts.items() if r.search(t)})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--project', required=True); ap.add_argument('--slug'); ap.add_argument('--out')
    a = ap.parse_args(); root = Path(a.project).resolve()
    if not root.is_dir(): sys.exit(f'нет папки {root}')
    pkg = jread(root / 'package.json', {}); eng, ver = engine(root, pkg); slug = a.slug or slugify(pkg.get('name') or root.name)
    out = Path(a.out) if a.out else out_dir(slug) / 'reports'
    texts = {str(p.relative_to(root)): p.read_text('utf-8', 'ignore') for p in files(root, {'.ts', '.tsx', '.js', '.mjs', '.html', '.css', '.cs', '.gd', '.kt', '.java'}) if p.stat().st_size < 600_000 and 'dist' not in p.relative_to(root).parts and not re.search(r'(^|/)(tools|tests?|gyms)/', str(p.relative_to(root)))}
    dist = next((root / d for d in ('dist-android', 'dist', 'build-web', 'www') if (root / d / 'index.html').exists()), None)
    size = sum(f.stat().st_size for f in dist.rglob('*') if f.is_file()) if dist else 0
    big = sorted(((f.stat().st_size, str(f.relative_to(dist))) for f in dist.rglob('*') if f.is_file()), reverse=True)[:6] if dist else []
    dtext = '\n'.join(f.read_text('utf-8', 'ignore') for f in dist.rglob('*') if f.suffix in ('.js', '.html', '.css')) if dist else ''
    ext = sorted({h for h in re.findall(r'https?://([a-z0-9.-]+\.[a-z]{2,})', dtext) if not re.search(r'w3\.org|github|threejs|mozilla|khronos|example|reactjs|polyhaven|localhost|apache\.org|mit-license', h)})[:25]
    secrets = [str(p.relative_to(root)) for p in root.rglob('*') if p.is_file() and 'node_modules' not in p.parts and SECRET.search(p.name)]
    ig = (root / '.gitignore').read_text() if (root / '.gitignore').exists() else ''
    j = {'project': str(root), 'slug': slug, 'date': TODAY, 'engine': eng, 'engine_version': ver, 'bundler': 'vite' if 'vite' in {**pkg.get('dependencies', {}), **pkg.get('devDependencies', {})} else '', 'scripts': list(pkg.get('scripts', {})),
         'dist': str(dist) if dist else '', 'dist_mb': round(size / 1e6, 1), 'largest': [f'{n} {s / 1e6:.1f} МБ' for s, n in big], 'external_hosts_in_build': ext, 'secrets_listed_not_read': secrets, 'secrets_not_ignored': [s for s in secrets if Path(s).name not in ig and Path(s).suffix not in ig],
         'capacitor': {k: v for k, v in {**pkg.get('dependencies', {}), **pkg.get('devDependencies', {})}.items() if k.startswith('@capacitor')}, 'android_dir': (root / 'android').is_dir(), 'docs': [d for d in ('docs/PROJECT_STATE.md', 'docs/STATUS.md', 'docs/ART_SPEC.md') if (root / d).exists()]}
    feats = {'тач-управление': r'pointerdown|touchstart|Input\.touches', 'пауза при сворачивании': r'visibilitychange|OnApplicationPause|appStateChange', 'системная Назад': r'backButton|onBackPressed|OnBackInvoked|KeyCode\.Escape', 'безопасные зоны': r'safe-area-inset|Screen\.safeArea', 'сохранения': r'localStorage|indexedDB|PlayerPrefs|Preferences\.set', 'звук: разблокировка жестом': r'AudioContext|audio\.unlock|AudioListener', 'потеря WebGL-контекста': r'webglcontextlost|contextlost', 'локализация': r'i18n|navigator\.language|LocalizationSettings',
             'SDK CrazyGames': r'crazygames', 'SDK Playgama': r'playgama', 'реклама AdMob': r'admob|GoogleMobileAds', 'покупки': r'purchase|billing|IStoreListener', 'аналитика': r'firebase|gtag\(|GameAnalytics|analytics', 'сеть/мультиплеер': r'new WebSocket|RTCPeerConnection|socket\.io|colyseus|Photon|Netcode', 'CMP/согласие': r'user-messaging-platform|UserMessagingPlatform|ConsentInformation|__tcfapi|consentForm|showConsent'}
    j['features'] = {k: grep(texts, '(?i)' + v)[:6] for k, v in feats.items()}; alltext = '\n'.join(texts.values())
    j['events'] = {e: bool(re.search(rf"['\"]{e}['\"]", alltext)) for e in EVENTS}
    route, why = ('native-unity', 'проект Unity: сборка AAB из Unity (IL2CPP, arm64)') if eng == 'unity' else ('capacitor', 'веб-движок: WebView-оболочка Capacitor, ассеты внутри пакета')
    gaps = []
    for k in ('тач-управление', 'пауза при сворачивании', 'безопасные зоны', 'сохранения', 'потеря WebGL-контекста'):
        if not j['features'][k]: gaps.append(f'не найдено: {k}')
    if not j['features']['системная Назад']: gaps.append('не найдена обработка Назад (проверь MainActivity)')
    if ext: gaps.append('внешние хосты в сборке: проверь офлайн-старт и Data Safety')
    if j['secrets_not_ignored']: gaps.append('секреты вне .gitignore: ' + ', '.join(j['secrets_not_ignored']))
    if not dist and eng != 'unity': gaps.append('нет готовой веб-сборки')
    if size > 150e6: gaps.append('сборка > 150 МБ: сжать или вынести в asset pack')
    miss = [e for e, v in j['events'].items() if not v]
    if miss: gaps.append('нет событий: ' + ', '.join(miss))
    j.update(route=route, route_reason=why, gaps=gaps); jwrite(out / 'project-audit.json', j)
    L = [f'# Аудит: {root.name}', '', f'{TODAY} · движок **{eng}** {ver} · путь в Android: **{route}** ({why})', '', f'- Сборка: `{dist or "нет"}` {j["dist_mb"]} МБ; крупное: {", ".join(j["largest"]) or "—"}', f'- Capacitor: {j["capacitor"] or "нет"}; папка android: {"есть" if j["android_dir"] else "нет"}', f'- Внешние хосты в сборке: {", ".join(ext) or "нет"}', f'- Секреты (не читались): {", ".join(secrets) or "нет"}', '', '| Возможность | Где найдено (поиск по коду, не проверка работы) |', '|---|---|']
    L += [f'| {k} | {", ".join(v[:3]) or "**не найдено**"} |' for k, v in j['features'].items()]
    L += ['', '## События', '', ', '.join(f'{k} {"✓" if v else "✗"}' for k, v in j['events'].items()), '', '## Пробелы', ''] + [f'- {g}' for g in gaps or ['нет']] + ['', 'Поиск по тексту ловит упоминания. Работу на телефоне подтверждает только запуск.']
    out.mkdir(parents=True, exist_ok=True); (out / 'project-audit.md').write_text('\n'.join(L) + '\n', 'utf-8')
    print(f'{eng} {ver} → {route} · dist {j["dist_mb"]} МБ · пробелов {len(gaps)}\n' + '\n'.join(' - ' + g for g in gaps) + f'\n{out / "project-audit.md"}')


if __name__ == '__main__': main()
