#!/usr/bin/env python3
"""Сборка и раскладка релиза в publish-output/<slug>. Ничего не публикует.

prepare_release.py init    --project ИГРА --slug S --package a.b.c        папки + release_manifest.json (не затирает заполненное)
prepare_release.py build   --project ИГРА --slug S [--web "npm run build:android"]   gradlew bundleRelease -> android/<slug>-<vn>.aab
prepare_release.py collect --slug S [--aab FILE]                          пересчёт SHA-256 всех артефактов в манифест

Подпись берётся из переменных окружения: UPLOAD_KEYSTORE, UPLOAD_KEYSTORE_PASSWORD, UPLOAD_KEY_ALIAS, UPLOAD_KEY_PASSWORD.
"""
import argparse, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *
DIRS = ['android', 'listing/screenshots', 'screenshots', 'images', 'videos', 'playables/google-ads', 'playables/unity-ads', 'playables/applovin', 'analytics', 'campaign-plans', 'reports']


def mf(slug): return out_dir(slug) / 'release_manifest.json'


def init(a):
    o = out_dir(a.slug)
    for d in DIRS: (o / d).mkdir(parents=True, exist_ok=True)
    m = jread(mf(a.slug)) or jread(SKILL / 'assets/release_manifest.example.json'); m.update(slug=a.slug, project=str(Path(a.project).resolve()))
    if a.package: m['package'] = a.package
    m.pop('_about', None); jwrite(mf(a.slug), m); print(mf(a.slug))


def build(a):
    import shlex
    root = Path(a.project).resolve(); g = root / 'android/gradlew'
    if not g.exists(): sys.exit('BLOCKED: нет android/gradlew (scaffold_android.py или Unity-сборка)')
    if a.web:
        r = run(shlex.split(a.web), cwd=root)
        if r.returncode: sys.exit('веб-сборка: ' + (r.stderr or r.stdout)[-600:])
    env = dict(os.environ); jh = Path('/opt/homebrew/opt/openjdk@21'); env.setdefault('JAVA_HOME', str(jh)) if jh.exists() else None
    if Path('/usr/local/opt/openjdk@21').exists(): env.setdefault('JAVA_HOME', '/usr/local/opt/openjdk@21')
    r = run([g, 'bundleRelease', '--console=plain'], cwd=root / 'android', env=env, timeout=1800); log = out_dir(a.slug) / 'reports/gradle.log'; log.parent.mkdir(parents=True, exist_ok=True); log.write_text(redact(r.stdout + r.stderr))
    if r.returncode: sys.exit(f'gradle упал, лог {log}:\n' + redact((r.stderr or r.stdout)[-700:]))
    src = max((root / 'android/app/build/outputs/bundle').rglob('*.aab'), key=lambda p: p.stat().st_mtime); t = (root / 'android/app/build.gradle').read_text(); vn = (re.search(r'versionName\s*=?\s*"([^"]+)', t) or [0, '0'])[1]
    dst = out_dir(a.slug) / 'android' / f'{a.slug}-{vn}.aab'; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst); print(dst, sha256(dst))
    if not os.environ.get('UPLOAD_KEYSTORE'): print('! UPLOAD_KEYSTORE не задан: подпись может быть debug. validate_android.py --release это покажет')


def collect(a):
    o = out_dir(a.slug); m = jread(mf(a.slug)) or sys.exit('сначала init'); rows = []
    for f in sorted(o.rglob('*')):
        if f.is_file() and f.name not in ('release_manifest.json', '.DS_Store', 'render-cache.json') and not f.name.endswith('.tmp'):
            rows.append({'file': str(f.relative_to(o)), 'bytes': f.stat().st_size, 'sha256': sha256(f)})
    m['artifacts'] = rows; aab = Path(a.aab) if a.aab else next(iter(sorted((o / 'android').glob('*.aab'), key=lambda p: -p.stat().st_mtime)), None)
    if aab: m['aab'] = {'file': str(aab), 'sha256': sha256(aab)}
    jwrite(mf(a.slug), m); print(f'{len(rows)} файлов, AAB: {m.get("aab", {}).get("file", "нет")}')


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='cmd', required=True)
for c in ('init', 'build', 'collect'):
    p = s.add_parser(c); p.add_argument('--slug', required=True)
    if c != 'collect': p.add_argument('--project', required=True)
    if c == 'init': p.add_argument('--package')
    if c == 'build': p.add_argument('--web')
    if c == 'collect': p.add_argument('--aab')
if __name__ == '__main__': a = ap.parse_args(); globals()[a.cmd](a)
