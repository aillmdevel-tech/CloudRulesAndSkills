#!/usr/bin/env python3
"""Общая готовность релиза по release_manifest.json: READY / FAIL / BLOCKED / APPROVAL_REQUIRED.

validate_release.py --slug S [--manifest file] [--out report.json]
Коды: 0 READY, 1 FAIL, 2 BLOCKED, 3 APPROVAL_REQUIRED.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *
from lib.approval import check_approval
R = jread(SKILL / 'data/play_rules.json'); HERE = Path(__file__).parent


def sub(rep, name, cmd):
    r = run([sys.executable, HERE / cmd[0], *cmd[1:]]); line = (r.stdout.strip().splitlines() or [r.stderr[-200:]])
    rep.add(r.returncode in (0, 3), name, ' '.join(line[:4])[:400], 'blocked' if r.returncode == 2 else None)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--slug'); ap.add_argument('--manifest'); ap.add_argument('--out'); ap.add_argument('-v', action='store_true')
    a = ap.parse_args(); mp = Path(a.manifest) if a.manifest else out_dir(a.slug) / 'release_manifest.json'; m = jread(mp)
    if not m: sys.exit(f'нет {mp}')
    rep = Report(f'Релиз {m.get("slug", "")}'); o = mp.parent
    bad = [x['file'] for x in m.get('artifacts', []) if not (o / x['file']).exists() or sha256(o / x['file']) != x['sha256']]; rep.add(not bad, 'артефакты совпадают с SHA-256', bad[:5] or len(m.get('artifacts', [])))
    aab = m.get('aab') or {}
    if rep.add(bool(aab.get('file')) and Path(aab['file']).exists(), 'AAB на месте', aab.get('file', 'нет'), None if aab.get('file') else 'blocked'):
        rep.add(sha256(aab['file']) == aab['sha256'], 'AAB: SHA-256'); sub(rep, 'Android-проверка', ['validate_android.py', '--aab', aab['file'], '--expect-package', m.get('package', ''), '--release'])
    if (o / 'listing/listing.json').exists(): sub(rep, 'страница', ['validate_listing.py', '--dir', o / 'listing'])
    else: rep.add(False, 'страница: listing/listing.json')
    c = m.get('console', {}); q = m.get('qa', {}); p = m.get('privacy', {})
    rep.add(str(p.get('policy_url', '')).startswith('https://'), 'политика конфиденциальности: публичный URL', p.get('policy_url') or 'нет', None if p.get('policy_url') else 'blocked')
    for k, t in (('data_safety', 'Data Safety'), ('content_rating', 'возрастной рейтинг IARC'), ('target_audience', 'целевая аудитория'), ('ads_declaration', 'декларация рекламы')):
        s = c.get(k); rep.add(s == 'done', t, s or 'не заполнено', None if s == 'done' else 'blocked')
    if m.get('ads_enabled') and p.get('cmp') != 'done': rep.blocked('CMP для EEA/UK/Швейцарии', p.get('cmp') or 'реклама включена, согласия нет')
    if c.get('app_created') != 'done': rep.blocked('приложение создано в Play Console', 'только вручную: Create app → Alex')
    at = c.get('account_type'); ct = c.get('closed_test', {})
    if at == 'personal_new':
        ok = ct.get('testers', 0) >= R['closed_test']['testers'] and ct.get('days', 0) >= R['closed_test']['days']
        if not ok: rep.blocked('закрытый тест 12 тестеров × 14 дней', ct or 'не начат')
        if c.get('production_access') != 'done': rep.blocked('доступ к production', 'заявка после теста')
    elif not at: rep.blocked('тип аккаунта Play Console', 'personal_new / personal_old / organization')
    for k, t in (('physical_device', 'прогон на реальном телефоне'), ('upgrade_save', 'обновление поверх старой версии сохраняет прогресс'), ('offline', 'старт без сети'), ('back_pause', 'Назад, пауза, возврат')):
        s = q.get(k); rep.add(s == 'done', t, s or 'не проверено', None if s in ('done', 'fail') else 'blocked')
    pr = m.get('preregistration', {}); rep.add(pr.get('decision') in ('yes', 'no'), 'решение по предрегистрации', pr.get('reason') or 'нет решения')
    ap_ = jread(o / 'approval.json')
    if not ap_: rep.approval('approval.json', 'публикация требует отдельного «да» Alex')
    else:
        e = check_approval(ap_, {'action': 'release', 'package': m.get('package'), 'aab_sha256': aab.get('sha256')}); rep.add(not e, 'approval.json', '; '.join(e), 'approval' if e else None)
    rep.print(a.v)
    if a.out: rep.save(a.out)
    sys.exit(rep.code)


if __name__ == '__main__': main()
