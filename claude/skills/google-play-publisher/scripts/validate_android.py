#!/usr/bin/env python3
"""Проверка Android-проекта и пакета.

validate_android.py [--project ИГРА] [--aab file.aab] [--apk file.apk] [--expect-package a.b.c] [--last-version-code N] [--release] [--out report.json]
--release: тестовая подпись = FAIL (без флага — предупреждение). Требования — data/play_rules.json.
"""
import argparse, re, sys, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *
from lib import axml

RULES = jread(SKILL / 'data/play_rules.json')
DANGEROUS = {'CAMERA', 'RECORD_AUDIO', 'ACCESS_FINE_LOCATION', 'ACCESS_COARSE_LOCATION', 'READ_CONTACTS', 'READ_SMS', 'SEND_SMS', 'READ_PHONE_STATE', 'QUERY_ALL_PACKAGES', 'REQUEST_INSTALL_PACKAGES', 'SYSTEM_ALERT_WINDOW', 'READ_MEDIA_IMAGES', 'MANAGE_EXTERNAL_STORAGE', 'READ_CALL_LOG', 'ACCESS_BACKGROUND_LOCATION'}


def check_perms(rep, perms, where):
    bad = sorted(p for p in perms if p.split('.')[-1] in DANGEROUS); rep.add(not bad, f'{where}: нет опасных разрешений', bad or '')
    if any('AD_ID' in p for p in perms): rep.warn(f'{where}: есть AD_ID', 'заполни Advertising ID и Data Safety')


def check_signature(rep, f, release):
    """Кто подписал: debug-ключ в Play не примут."""
    if str(f).endswith('.apk'):
        t = sdk_tool('apksigner')
        if not t: rep.blocked('подпись APK', 'нет apksigner'); return
        r = run([t, 'verify', '--print-certs', f]); txt = r.stdout + r.stderr; signed = r.returncode == 0
    else:
        kt = shutil.which('keytool')
        if not kt: rep.blocked('подпись AAB', 'нет keytool'); return
        r = run([kt, '-printcert', '-jarfile', f]); txt = r.stdout + r.stderr; signed = bool(re.search(r'Owner|Владелец', txt)) and 'Not a signed' not in txt
    if not signed: rep.add(False, 'пакет подписан', 'подписи нет', None if release else 'warn'); return
    dbg = 'CN=Android Debug' in txt; m = re.search(r'SHA-?256[^:]*:\s*([0-9A-Fa-f:]{64,95})', txt)
    rep.add(True, 'пакет подписан', (m.group(1)[:23] + '…') if m else '')
    if dbg: rep.add(False, 'ключ подписи релизный', 'debug-ключ (CN=Android Debug): Google Play отклонит', None if release else 'warn')


def check_numbers(rep, where, pkg, vc, vn, mn, tg, a):
    rep.add(bool(pkg) and re.fullmatch(r'[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+', str(pkg), re.I), f'{where}: package', pkg)
    if a.expect_package: rep.add(pkg == a.expect_package, f'{where}: package = {a.expect_package}', pkg)
    rep.add(not str(pkg).startswith(('com.example', 'io.ionic')), f'{where}: package не шаблонный', pkg)
    rep.add(0 < int(vc or 0) <= RULES['max_version_code'], f'{where}: versionCode', vc)
    if a.last_version_code is not None: rep.add(int(vc or 0) > a.last_version_code, f'{where}: versionCode > {a.last_version_code}', vc)
    rep.add(bool(vn), f'{where}: versionName', vn); rep.add(int(tg or 0) >= RULES['target_api'], f'{where}: targetSdk ≥ {RULES["target_api"]}', tg); rep.add(int(mn or 0) >= 23, f'{where}: minSdk', mn)


def gradle_value(txt, var, root):
    m = re.search(rf'\b{var}(?:Version)?\s*=?\s*([\w."\']+(?:\.[\w]+)*)', txt)
    if not m: return None
    v = m.group(1).strip('"\'')
    if v.isdigit() or not v.startswith('rootProject'): return v
    g = root / 'android/variables.gradle'; k = v.split('.')[-1]; x = re.search(rf'{k}\s*=\s*["\']?([\w.]+)', g.read_text()) if g.exists() else None
    return x.group(1) if x else None


def check_project(rep, root, a):
    f = next((root / p for p in ('android/app/build.gradle', 'android/app/build.gradle.kts') if (root / p).exists()), None)
    if not f: rep.add(False, 'android/app/build.gradle', 'нет папки android: scaffold_android.py'); return
    t = re.sub(r'//.*', '', f.read_text()); g = lambda v: gradle_value(t, v, root)
    check_numbers(rep, 'gradle', g('applicationId'), g('versionCode'), g('versionName'), g('minSdk'), g('targetSdk'), a)
    rep.add(int(g('compileSdk') or 0) >= RULES['target_api'], 'gradle: compileSdk', g('compileSdk'))
    rel = re.search(r'buildTypes\s*\{[\s\S]*?release\s*\{([\s\S]*?)\n\s*\}', t); rb = rel.group(1) if rel else ''
    if 'signingConfigs.debug' in rb: rep.add(False, 'gradle: release подписан debug-ключом', 'нужен upload key из переменных окружения', None if a.release else 'warn')
    rep.add(not re.search(r'debuggable\s*=?\s*true', rb), 'gradle: release не debuggable')
    rep.add(not re.search(r'(store|key)Password\s*=?\s*["\'][^"\']+["\']', t), 'gradle: пароль ключа не записан в файле')
    ks = [str(p.relative_to(root)) for p in root.rglob('*') if p.suffix in ('.jks', '.keystore') and 'node_modules' not in p.parts]
    ig = ''.join(p.read_text() for p in (root / '.gitignore', root / 'android/.gitignore') if p.exists())
    rep.add(not ks or re.search(r'\*\.(jks|keystore)', '\n'.join(l for l in ig.splitlines() if not l.strip().startswith('#'))), 'ключи в .gitignore', ks or '')
    mf = root / 'android/app/src/main/AndroidManifest.xml'
    if mf.exists():
        m = mf.read_text(); check_perms(rep, re.findall(r'uses-permission[^>]*android:name="([^"]+)"', m), 'manifest')
        rep.add('usesCleartextTraffic="true"' not in m, 'manifest: нет cleartext'); rep.add('android:debuggable="true"' not in m, 'manifest: не debuggable')
    java = ''.join(p.read_text('utf-8', 'ignore') for p in (root / 'android/app/src/main').rglob('*') if p.suffix in ('.java', '.kt'))
    (rep.add(True, 'Назад обработан') if re.search(r'OnBackPressed|onBackPressed|OnBackInvoked|backButton', java) else rep.warn('Назад', 'обработчик в MainActivity не найден'))
    (rep.add(True, 'полный экран и вырезы') if re.search(r'WindowInsets|IMMERSIVE|layoutInDisplayCutout', java + (mf.read_text() if mf.exists() else '')) else rep.warn('полный экран', 'не найдено'))
    res = root / 'android/app/src/main/res'; ad = list(res.glob('mipmap-anydpi*/ic_launcher.xml')); rep.add(bool(ad), 'адаптивная иконка')
    cap = jread(root / 'capacitor.config.json', {})
    if cap: rep.add(not cap.get('server', {}).get('url'), 'capacitor: нет server.url (ассеты внутри)'); 


def check_zip(rep, path, a):
    z = zipfile.ZipFile(path); names = z.namelist(); aab = path.suffix == '.aab'; kind = 'AAB' if aab else 'APK'
    libs = [n for n in names if re.search(r'(^|/)lib/[^/]+/[^/]+\.so$', n)]; abis = {re.search(r'lib/([^/]+)/', n).group(1) for n in libs}
    rep.add(not libs or 'arm64-v8a' in abis, f'{kind}: есть arm64-v8a', sorted(abis) or 'нативных библиотек нет')
    if 'x86' in abis: rep.add('x86_64' in abis, f'{kind}: x86_64 рядом с x86')
    bad = []
    for n in libs:
        if 'arm64-v8a' in n or 'x86_64' in n:
            al = axml.elf_align(z.read(n))
            if al is not None and al < 16384: bad.append(f'{n} {al}')
    rep.add(not bad, f'{kind}: 16 KB страницы', bad[:4] or ('нативных библиотек нет' if not libs else f'{len(libs)} .so'))
    junk = [n for n in names if re.search(r'(\.jks$|\.keystore$|/\.env|service.?account.*\.json$|\.map$)', n, re.I)]; rep.add(not junk, f'{kind}: нет ключей, .env и sourcemap', junk[:4] or '')
    web = [n for n in names if n.endswith('assets/public/index.html')]
    if web: rep.add(True, f'{kind}: веб-ассеты внутри', web[0])
    mb = path.stat().st_size / 1e6; rep.add(mb <= RULES['base_max_mb'], f'{kind}: размер', f'{mb:.1f} МБ' + ('' if mb <= RULES['base_max_mb'] else ' — Play предупредит игрока о большом размере'), None if mb <= RULES['base_max_mb'] else 'warn')
    if aab:
        if 'base/manifest/AndroidManifest.xml' not in names: rep.add(False, 'AAB: манифест', 'нет base/manifest'); return
        e = axml.manifest(z.read('base/manifest/AndroidManifest.xml')); at = e['attrs']; els = list(axml.walk(e)); sdk = next((x['attrs'] for x in els if x['name'] == 'uses-sdk'), {}); app = next((x['attrs'] for x in els if x['name'] == 'application'), {})
        check_numbers(rep, 'AAB', at.get('package'), at.get('versionCode'), at.get('versionName'), sdk.get('minSdkVersion'), sdk.get('targetSdkVersion'), a)
        rep.add(str(app.get('debuggable', 0)) not in ('1', 'true'), 'AAB: не debuggable'); check_perms(rep, [x['attrs'].get('name', '') for x in els if x['name'] == 'uses-permission'], 'AAB')
    else:
        t = sdk_tool('aapt2')
        if not t: rep.blocked('APK: манифест', 'нет aapt2')
        else:
            o = run([t, 'dump', 'badging', path]).stdout; q = lambda r: (re.search(r, o) or [None, ''])[1]
            check_numbers(rep, 'APK', q(r"package: name='([^']+)"), q(r"versionCode='(\d+)"), q(r"versionName='([^']+)"), q(r"(?:minSdkVersion|sdkVersion):'(\d+)"), q(r"targetSdkVersion:'(\d+)"), a); rep.add('application-debuggable' not in o, 'APK: не debuggable'); check_perms(rep, re.findall(r"uses-permission: name='([^']+)", o), 'APK')
        rep.warn('Google Play принимает AAB', 'APK годится для проверки и предрегистрационной рекламы')
    check_signature(rep, path, a.release)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--project'); ap.add_argument('--aab'); ap.add_argument('--apk'); ap.add_argument('--expect-package'); ap.add_argument('--last-version-code', type=int); ap.add_argument('--release', action='store_true'); ap.add_argument('--out'); ap.add_argument('-v', action='store_true')
    a = ap.parse_args(); rep = Report('Android')
    if not (a.project or a.aab or a.apk): ap.error('нужен --project, --aab или --apk')
    if a.project: check_project(rep, Path(a.project), a)
    for f in (a.aab, a.apk):
        if f: check_zip(rep, Path(f), a) if Path(f).exists() else rep.add(False, 'файл пакета', f'нет {f}')
    if not a.aab: rep.warn('AAB не проверялся')
    rep.print(a.v)
    if a.out: rep.save(a.out)
    sys.exit(rep.code)


if __name__ == '__main__': main()
