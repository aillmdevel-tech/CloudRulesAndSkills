#!/usr/bin/env python3
"""Медиаплан: сеть × страна, диапазоны CPI с неопределённостью, размер выборки, лимиты, правила остановки.

plan_campaigns.py --plan campaign_plan.json --out publish-output/<slug>/campaign-plans [--approval approval.json]
Образец — assets/campaign_plan.example.json. Ничего не запускает и не тратит.
CPI — только допущение с источником. Без бюджета план получает статус PLAN_ONLY.
Коды: 0 согласован, 1 ошибка, 2 BLOCKED, 3 нужен approval.
"""
import argparse, csv, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *
from lib.approval import check_approval
from lib import stats
NETS = {'google_ads': 'Google App campaign', 'unity_ads': 'Unity Ads', 'applovin': 'AppLovin'}


def validate(p):
    e = []
    for k in ('slug', 'package', 'phase', 'period_days', 'countries', 'cells', 'economics'):
        if k not in p: e.append(f'нет {k}')
    if e: return e
    if p['phase'] not in ('preregistration', 'soft_launch', 'launch'): e.append('phase: preregistration / soft_launch / launch')
    for c in p['cells']:
        n = f'{c.get("network")}/{c.get("country")}'
        if c.get('network') not in NETS: e.append(f'{n}: сеть неизвестна')
        a = c.get('cpi', {})
        if not all(isinstance(a.get(k), (int, float)) and a[k] > 0 for k in ('low', 'mid', 'high')) or not a['low'] <= a['mid'] <= a['high']: e.append(f'{n}: cpi low ≤ mid ≤ high')
        if not a.get('source') or a.get('source_type') not in ('own_data', 'official', 'third-party-estimate', 'hypothesis'): e.append(f'{n}: источник CPI и source_type')
        if not c.get('creatives'): e.append(f'{n}: креативы не назначены')
        if p['phase'] == 'preregistration':
            if c.get('network') != 'google_ads': e.append(f'{n}: предрегистрационные кампании есть только в Google Ads')
            if any(str(x).endswith('.zip') or 'playable' in str(x) for x in c.get('creatives', [])): e.append(f'{n}: playable в предрегистрации не принимаются')
    if p['phase'] == 'preregistration' and p.get('child_directed'): e.append('детская аудитория: предрегистрационная реклама недоступна')
    b = p.get('budget') or {}
    if b.get('total'):
        s = sum(c.get('budget', 0) for c in p['cells'])
        if s > b['total'] + .01: e.append(f'сумма ячеек {s} > бюджета {b["total"]}')
        if not b.get('daily_cap') or b['daily_cap'] > b['total']: e.append('daily_cap обязателен и ≤ total')
        if not b.get('currency'): e.append('currency')
    return e


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--plan', required=True); ap.add_argument('--out', required=True); ap.add_argument('--approval')
    a = ap.parse_args(); p = jread(a.plan) or sys.exit('нет плана'); e = validate(p)
    if e: print('FAIL\n' + '\n'.join(' ✗ ' + x for x in e)); sys.exit(1)
    b = p.get('budget') or {}; cur = b.get('currency', 'USD'); ec = p['economics']; d1 = ec.get('d1_expected', .30); half = ec.get('d1_precision', .05); need = stats.n_prop(d1, half); rows = []; warns = []
    tgt = ec.get('max_cpi')  # предельный CPI = LTV × (1 − маржа); задаёт владелец из своих данных
    for c in p['cells']:
        bud = c.get('budget', 0); q = c['cpi']; inst = [round(bud / q[k]) for k in ('high', 'mid', 'low')]
        stop0 = round(3 * q['high'], 2); st_n = need if bud else need
        rows.append({'network': c['network'], 'country': c['country'], 'budget': bud, 'cpi_low': q['low'], 'cpi_mid': q['mid'], 'cpi_high': q['high'], 'cpi_source': q['source'], 'source_type': q['source_type'], 'installs_low': inst[0], 'installs_mid': inst[1], 'installs_high': inst[2], 'installs_needed_d1': need, 'budget_for_d1_mid': round(need * q['mid'], 2), 'budget_for_d1_high': round(need * q['high'], 2), 'stop_no_installs_spend': stop0, 'creatives': ' '.join(c['creatives'])})
        if bud and inst[1] < need: warns.append(f'{c["network"]}/{c["country"]}: при среднем CPI {inst[1]} установок < {need} — D1 с точностью ±{half:.0%} не увидим; объедини ячейки или смотри только CPI/IPM')
        if tgt and q['low'] > tgt: warns.append(f'{c["network"]}/{c["country"]}: даже нижний CPI выше предельного {tgt}')
        if q['source_type'] == 'hypothesis': warns.append(f'{c["network"]}/{c["country"]}: CPI — гипотеза, замени своими данными после первых 50 установок')
    if not tgt: warns.append('economics.max_cpi не задан: окупаемость не оценить, тест только на CPI, IPM, D1')
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    with (out / 'campaign-plan.csv').open('w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    h = sha256(a.plan); status = 'PLAN_ONLY'; errs = []
    if b.get('total'):
        want = {'action': 'campaign', 'package': p['package'], 'plan_sha256': h, 'networks': sorted({c['network'] for c in p['cells']}), 'countries': sorted({c['country'] for c in p['cells']}), 'total': b['total'], 'daily_cap': b['daily_cap'], 'currency': cur, 'period_days': p['period_days']}
        jwrite(out / 'budget-approval-request.json', {'_about': 'Запрос. Согласием становится approval.json, где Alex подтвердил эти же значения', **want}); g = jread(a.approval) if a.approval else None; errs = check_approval(g, want) if g else ['нет approval.json']; status = 'APPROVAL_REQUIRED' if errs else 'APPROVED'
    L = [f'# Медиаплан: {p["slug"]} · {p["phase"]}', '', f'Статус **{status}** · {p["period_days"]} дней · бюджет {b.get("total", "не задан")} {cur}, дневной потолок {b.get("daily_cap", "—")} · план sha256 `{h[:16]}…`', '', f'D1 ожидаем {d1:.0%}, точность ±{half:.0%} → нужно **{need}** установок на ячейку. Чтобы отличить {d1:.0%} от {d1 + .05:.0%}: {stats.n_compare(d1, d1 + .05)} на группу.', '', '| сеть | страна | бюджет | CPI низ/сред/верх (тип) | установки | бюджет под D1 (сред…верх) | стоп без установок |', '|---|---|---|---|---|---|---|']
    L += [f'| {r["network"]} | {r["country"]} | {r["budget"]} | {r["cpi_low"]}/{r["cpi_mid"]}/{r["cpi_high"]} ({r["source_type"]}) | {r["installs_low"]}–{r["installs_high"]} | {r["budget_for_d1_mid"]}…{r["budget_for_d1_high"]} | {r["stop_no_installs_spend"]} |' for r in rows]
    L += ['', '## Остановка', '', '- Потрачено 3× верхнего CPI, установок 0 → пауза ячейки (при верном CPI вероятность ≈5%).', '- Нижняя граница 95% интервала CPI выше предельного → пауза.', '- Дневной потолок или общий бюджет достигнут → стоп всего теста. Потолки ставятся и в кабинете сети.', '- Падение crash-free или ANR в Play Console → стоп всего теста.', *[f'- {x}' for x in p.get('extra_stops', [])], '', '## Предупреждения', ''] + [f'- {w}' for w in warns or ['нет']] + ['', 'CPI и установки — диапазоны допущений, не обещание. Кампании создаёт Alex в кабинете или агент после согласия по [campaign-approval].']
    (out / 'campaign-plan.md').write_text('\n'.join(L) + '\n', 'utf-8'); print(f'{status}: {len(rows)} ячеек, предупреждений {len(warns)}; {out / "campaign-plan.md"}' + (('\n' + '; '.join(errs)) if errs else ''))
    sys.exit({'PLAN_ONLY': 2, 'APPROVAL_REQUIRED': 3, 'APPROVED': 0}[status])


if __name__ == '__main__': main()
