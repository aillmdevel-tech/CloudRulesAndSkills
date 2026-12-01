#!/usr/bin/env python3
"""QA рекламных файлов.

validate_creatives.py --dir publish-output/<slug>/videos --network google_ads_app unity_ads applovin [--brief brief.json] [--sheets DIR] [--out report.json]

Проверяет: контейнер, кодек, соотношение, длину, вес, fps, громкость, чёрный первый кадр, застывшие куски,
наличие пар форматов, число разных смыслов (не меньше 3). Оценку 0–5 ставит человек или ведущий агент в creative-scores.json.
"""
import argparse, json, re, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *

CRIT = ['hook_3s', 'mechanic_clarity', 'emotion', 'visual_clarity', 'truthfulness', 'cta_ending', 'localization', 'technical']


def loud(f):
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], timeout=300).stderr)
    return float(m[-1]) if m else None


def luma0(f):
    """Средняя яркость первых кадров: чёрный старт теряет хук."""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '0.2', '-i', str(f), '-frames:v', '1', '-vf', 'scale=32:32,format=gray', '-f', 'rawvideo', '-'], capture_output=True, timeout=60).stdout
    return sum(r) / len(r) if r else 0


def frozen(f):
    r = run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-vf', 'freezedetect=n=-60dB:d=1.5', '-an', '-f', 'null', '-'], timeout=300).stderr
    return [float(x) for x in re.findall(r'freeze_start: ([\d.]+)', r)]


def check_video(f, nets, specs, rep):
    try:
        p = probe(f)
    except RuntimeError as e:
        rep.add(False, f'{f.name}: читается', e); return None
    rt = ratio(p['w'], p['h']); n = f.name
    rep.add(p['vcodec'] == 'h264' and p['pix'] == 'yuv420p', f'{n}: H.264 yuv420p', f'{p["vcodec"]} {p["pix"]}')
    rep.add(p['acodec'] == 'aac', f'{n}: звук AAC', p['acodec'] or 'нет звука')
    rep.add(p['fps'] >= 24, f'{n}: fps', p['fps']); rep.add(min(p['w'], p['h']) >= 720, f'{n}: короткая сторона ≥720', f'{p["w"]}x{p["h"]}')
    rep.add(p['kbps'] >= 1500, f'{n}: битрейт ≥1500 кбит/с', p['kbps'])
    for net in nets:
        v = specs[net]['video']
        if rt not in v['ratios']:
            rep.add(True, f'{n}: {net} — формат {rt} не для этой сети'); continue
        rep.add(v.get('min_s', 0) - .05 <= p['dur'] <= v.get('max_s', 1e9) + .05, f'{n}: {net} длина', f'{p["dur"]:.1f}')
        rep.add(p['mb'] <= v.get('max_mb', 1e9), f'{n}: {net} вес', f'{p["mb"]:.1f} МБ')
        if v.get('recommended_mb') and p['mb'] > v['recommended_mb']: rep.warn(f'{n}: {net} рекомендует ≤{v["recommended_mb"]} МБ', f'{p["mb"]:.1f}')
    rep.add(luma0(f) > 20, f'{n}: первый кадр не чёрный')
    fr = [x for x in frozen(f) if x < p['dur'] - 2.6]
    rep.add(not fr, f'{n}: нет застывших кусков до финала', fr)
    l = loud(f)
    if l is None or l < -60: rep.warn(f'{n}: тишина')
    else: rep.add(-19 <= l <= -13, f'{n}: громкость −16±3 LUFS', l)
    return rt


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--dir', required=True); ap.add_argument('--network', nargs='+', default=['google_ads_app', 'unity_ads', 'applovin']); ap.add_argument('--brief'); ap.add_argument('--sheets'); ap.add_argument('--out'); ap.add_argument('--scores')
    a = ap.parse_args(); specs = json.loads((SKILL / 'assets/network_specs.json').read_text('utf-8')); rep = Report('QA роликов')
    files = [f for f in sorted(Path(a.dir).glob('*.mp4')) if '_draft' not in f.name]
    if not files: rep.add(False, 'ролики', f'в {a.dir} нет mp4')
    seen = defaultdict(set)
    for f in files:
        rt = check_video(f, a.network, specs, rep); seen[re.split(r'_\d+x\d+_', f.stem)[0]].add(rt)
        if a.sheets and rt:
            from benchmark_research import grid
            Path(a.sheets).mkdir(parents=True, exist_ok=True); grid(f, Path(a.sheets) / (f.stem + '.jpg'), probe(f)['dur'])
    for k, v in seen.items(): rep.add({'16:9', '9:16', '1:1'} <= v, f'{k}: форматы 16:9, 9:16, 1:1', sorted(x for x in v if x))
    if a.brief:
        b = json.loads(Path(a.brief).read_text('utf-8')); cs = b['concepts']
        rep.add(len({c['meaning'].strip().lower() for c in cs}) >= 3, 'не меньше 3 разных смыслов', len(cs))
        hooks = [(c['segments'][0]['file'], round(float(c['segments'][0]['in']))) for c in cs]
        rep.add(len(set(hooks)) == len(hooks), 'у концепций разные первые кадры')
        lib = {e['creative_id'] for e in read_jsonl(intel_dir() / 'creative-library.jsonl')}
        for c in cs:
            rep.add(bool(c.get('mechanic_in_game')), f'{c["id"]}: указано, где механика есть в игре')
            rep.add(bool(set(c.get('evidence', [])) & lib), f'{c["id"]}: гипотеза опирается на просмотренный референс', c.get('evidence'))
    sc = json.loads(Path(a.scores).read_text('utf-8')) if a.scores and Path(a.scores).exists() else {}
    for k in seen:
        s = sc.get(k)
        if not s: rep.warn(f'{k}: нет визуальной оценки 0–5 ({", ".join(CRIT)})'); continue
        miss = [c for c in CRIT if not isinstance(s.get(c), (int, float)) or not 0 <= s[c] <= 5]
        rep.add(not miss, f'{k}: оценка заполнена', miss); rep.add(s.get('truthfulness', 0) >= 4, f'{k}: правдивость ≥4')
    rep.print()
    if a.out: rep.save(a.out)
    sys.exit(rep.code)


if __name__ == '__main__':
    main()
