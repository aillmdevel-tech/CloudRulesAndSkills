#!/usr/bin/env python3
"""Разбор настоящей выгрузки кампаний: CPI, IPM, CTR, CVR, удержание, ARPDAU, LTV, ROAS с интервалами.

evaluate_campaigns.py --csv report.csv --plan campaign_plan.json --out publish-output/<slug>/analytics [--by network country creative]
Колонки: spend, installs (обязательны); date, network, country, campaign, creative, impressions, clicks;
  d1_cohort,d1_retained, d3_cohort,d3_retained, d7_cohort,d7_retained, d30_*; revenue_d7, revenue_total, dau_days (сумма DAU).
  Заголовки Google Ads / Unity / AppLovin на английском распознаются (Cost, Installs, Impr., Campaign…).
Предлагает, ничего не меняет в кабинетах. Меньше min_installs или min_spend — ответ INSUFFICIENT_DATA.
"""
import argparse, csv, io, re, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *
from lib import stats
ALIAS = {'cost': 'spend', 'amount spent': 'spend', 'total spend': 'spend', 'installs': 'installs', 'conversions': 'installs', 'impr.': 'impressions', 'impressions': 'impressions', 'views': 'impressions', 'starts': 'impressions', 'clicks': 'clicks', 'campaign': 'campaign', 'campaign name': 'campaign', 'country': 'country', 'country/territory': 'country', 'geo': 'country', 'ad': 'creative', 'asset': 'creative', 'creative pack': 'creative', 'creative set': 'creative', 'creative': 'creative', 'day': 'date', 'date': 'date', 'network': 'network'}
NUM = {'spend', 'installs', 'impressions', 'clicks', 'revenue_d7', 'revenue_total', 'dau_days', *[f'd{d}_{k}' for d in (1, 3, 7, 30) for k in ('cohort', 'retained')]}


def num(s):
    s = re.sub(r'[^\d.,\-]', '', str(s or ''))
    if not s: return 0.0
    if ',' in s and '.' in s: s = s.replace('.', '').replace(',', '.') if s.rfind(',') > s.rfind('.') else s.replace(',', '')
    elif ',' in s: s = s.replace(',', '.') if re.search(r',\d{1,2}$', s) else s.replace(',', '')
    return float(s)


def load(path):
    t = Path(path).read_text('utf-8-sig'); lines = t.splitlines()
    st = next((i for i, l in enumerate(lines) if re.search(r'(?i)\b(cost|spend|amount spent)\b', l) and re.search(r'(?i)install|conversion', l)), None)
    if st is None: sys.exit('FAIL: нет заголовка с расходом и установками')
    body = '\n'.join(lines[st:]); d = '\t' if lines[st].count('\t') > lines[st].count(',') else ';' if lines[st].count(';') > lines[st].count(',') else ','
    out = []
    for r in csv.DictReader(io.StringIO(body), delimiter=d):
        x = {}
        for k, v in r.items():
            if k is None: continue
            n = ALIAS.get(k.strip().lower(), k.strip().lower()); x[n] = num(v) if n in NUM else (v or '').strip()
        if any(str(v).lower().startswith('total') for v in r.values() if v): continue
        if x.get('spend') or x.get('installs') or x.get('impressions'): out.append(x)
    if not out: sys.exit('BLOCKED: в выгрузке нет строк')
    return out


def agg(rows):
    s = defaultdict(float)
    for r in rows:
        for k in NUM: s[k] += r.get(k, 0) or 0
    return s


def pct(x): return f'{x * 100:.1f}%'
def ci(t): return f'[{pct(t[0])}–{pct(t[1])}]'


def judge(s, ec):
    mi, ms, mx = ec.get('min_installs', 50), ec.get('min_spend', 20), ec.get('max_cpi'); sp, n = s['spend'], s['installs']
    lo, hi = stats.cpi_ci(sp, n)
    if n == 0 and ec.get('cpi_high') and sp >= 3 * ec['cpi_high']: return 'STOP_SUGGESTED', f'0 установок при расходе {sp:.2f}'
    if n < mi or sp < ms: return 'INSUFFICIENT_DATA', f'{n:.0f} установок из {mi}, расход {sp:.2f} из {ms}'
    if mx is None: return 'NO_TARGET', 'не задан economics.max_cpi'
    if lo > mx: return 'STOP_SUGGESTED', f'CPI не ниже {lo:.2f} при пределе {mx}'
    t = ec.get('min_d1')
    if t and s['d1_cohort'] >= 100:
        r = stats.wilson(s['d1_retained'], s['d1_cohort'])
        if r[1] < t: return 'STOP_SUGGESTED', f'D1 не выше {pct(r[1])} при пороге {pct(t)}'
    if hi < mx: return 'SCALE_SUGGESTED (нужно согласие)', f'CPI не выше {hi:.2f} при пределе {mx}'
    return 'CONTINUE', 'интервал CPI накрывает предел'


def ltv(s, days=30):
    """Модельный LTV = ARPDAU × Σ удержания. Только при ≥3 точках удержания."""
    if not s['dau_days'] or not s['revenue_total']: return None
    arp = s['revenue_total'] / s['dau_days']; pts = {d: (s[f'd{d}_retained'], s[f'd{d}_cohort']) for d in (1, 3, 7, 30) if s[f'd{d}_cohort']}
    def est(f):
        m = stats.power_fit([(d, f(k, n)) for d, (k, n) in pts.items()])
        return None if not m else arp * (1 + sum(min(1, m[0] * t ** m[1]) for t in range(1, days)))
    mid = est(lambda k, n: k / n)
    return None if mid is None else (est(lambda k, n: stats.wilson(k, n)[0]), mid, est(lambda k, n: stats.wilson(k, n)[1]), arp)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--csv', required=True); ap.add_argument('--plan'); ap.add_argument('--out', required=True); ap.add_argument('--by', nargs='*', default=['network', 'country'])
    a = ap.parse_args(); rows = load(a.csv); plan = jread(a.plan, {}) if a.plan else {}; ec = plan.get('economics', {}); cur = (plan.get('budget') or {}).get('currency', '')
    by = [k for k in a.by if any(r.get(k) for r in rows)]; g = defaultdict(list)
    for r in rows: g[tuple(r.get(k, '') for k in by)].append(r)
    res = []; L = ['# Разбор кампаний', '', f'{TODAY} · строк {len(rows)} · расход {agg(rows)["spend"]:.2f} {cur} · интервалы 95%', '', '| ячейка | расход | уст. | CPI [интервал] | IPM | CTR | CVR | D1 | D7 | ROAS D7 | решение | почему |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for key, rs in [(('ВСЕГО',), rows), *sorted(g.items(), key=lambda x: -agg(x[1])['spend'])]:
        s = agg(rs); n = s['installs']; lo, hi = stats.cpi_ci(s['spend'], n); v, why = judge(s, ec)
        im = s['impressions']; ipm = f'{n / im * 1000:.2f} [{stats.wilson(n, im)[0] * 1000:.2f}–{stats.wilson(n, im)[1] * 1000:.2f}]' if im else '—'
        r = lambda d: f'{pct(s[f"d{d}_retained"] / s[f"d{d}_cohort"])} {ci(stats.wilson(s[f"d{d}_retained"], s[f"d{d}_cohort"]))} n={s[f"d{d}_cohort"]:.0f}' if s[f'd{d}_cohort'] else '—'
        L.append(f'| {" / ".join(key)} | {s["spend"]:.2f} | {n:.0f} | {(s["spend"] / n if n else 0):.2f} [{lo:.2f}–{hi:.2f}] | {ipm} | {pct(s["clicks"] / im) if im and s["clicks"] else "—"} | {pct(n / s["clicks"]) if s["clicks"] else "—"} | {r(1)} | {r(7)} | {pct(s["revenue_d7"] / s["spend"]) if s["spend"] and s["revenue_d7"] else "—"} | **{v}** | {why} |')
        res.append({'cell': key, 'spend': s['spend'], 'installs': n, 'cpi': s['spend'] / n if n else None, 'cpi_ci': [lo, hi if hi != float('inf') else None], 'decision': v, 'why': why})
    t = ltv(agg(rows)); L += ['', '## LTV', '']
    L.append(f'Модельный LTV30: **{t[1]:.3f}** [{t[0]:.3f}–{t[2]:.3f}] {cur} (ARPDAU {t[3]:.3f} × степенная кривая удержания). Это экстраполяция, а не выручка.' if t else 'BLOCKED: нужны dau_days, revenue_total и три точки удержания (D1, D3, D7).')
    b = (plan.get('budget') or {}).get('total'); sp = agg(rows)['spend']
    if b and sp > b: L.append(f'\n**Расход {sp:.2f} выше согласованного {b}: остановить и сообщить Alex.**')
    if len(g) > 5: L.append(f'\nЯчеек {len(g)}: при множестве сравнений часть «побед» случайна. Победителя подтверди повторной волной.')
    L.append('\nСети считают установки по-разному (окно атрибуции, view-through). Сверяй с Play Console или MMP.')
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); (out / 'campaign-evaluation.md').write_text('\n'.join(L) + '\n', 'utf-8'); jwrite(out / 'campaign-evaluation.json', res)
    for x in res: print(' / '.join(x['cell']), f'расход {x["spend"]:.2f} уст. {x["installs"]:.0f}', x['decision'], '—', x['why'])
    print(out / 'campaign-evaluation.md')


if __name__ == '__main__': main()
