#!/usr/bin/env python3
"""Материал для рекламы: только настоящий геймплей.

  web    --project ИГРА --take NAME --size 1080x1920 [--seconds 30]   захват через game-promo-kit (свой захватчик не пишем)
  device --out FILE [--seconds 20]                                    adb screenrecord с телефона
  scan   --src FILE|DIR --out DIR                                     лист кадров + manifest.json (длина, размер, fps, sha256)
"""
import argparse, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *
PROMO = Path.home() / '.claude/skills/game-promo-kit/scripts/promo'


def web(a):
    if not PROMO.exists():
        sys.exit('BLOCKED: нет game-promo-kit')
    cmd = [PROMO, 'capture', '--project', a.project, '--take', a.take, '--size', a.size, '--seconds', str(a.seconds), *a.extra]
    sys.exit(subprocess.call([str(c) for c in cmd]))


def device(a):
    need('adb')
    on = [l for l in run(['adb', 'devices']).stdout.splitlines()[1:] if l.strip().endswith('device')]
    if not on:
        print('BLOCKED: нет подключённого Android-устройства (adb devices пуст)'); sys.exit(2)
    t = f'/sdcard/ad_{int(time.time())}.mp4'
    run(['adb', 'shell', 'screenrecord', '--time-limit', min(a.seconds, 180), '--bit-rate', '20000000', t], timeout=a.seconds + 30)
    r = run(['adb', 'pull', t, a.out]); run(['adb', 'shell', 'rm', t])
    if r.returncode:
        sys.exit(r.stderr)
    print(a.out, probe(a.out), 'звука в screenrecord нет')


def scan(a):
    from benchmark_research import grid
    src = Path(a.src); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    man = []
    for f in sorted(src.rglob('*') if src.is_dir() else [src]):
        if f.suffix.lower() not in ('.mp4', '.mov', '.webm', '.mkv'):
            continue
        try:
            p = probe(f)
        except RuntimeError as e:
            print('битый', f, e); continue
        sheet = out / (f.stem.replace(' ', '_') + '.jpg')
        grid(f, sheet, p['dur'], cell=260 if p['w'] > p['h'] else 170)
        man.append({'file': str(f.resolve()), 'sheet': str(sheet), 'ratio': ratio(p['w'], p['h']), 'sha256': sha256(f), **p})
        print(f.name, f'{p["w"]}x{p["h"]} {p["fps"]}fps {p["dur"]:.1f}s', sheet)
    (out / 'manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=1), 'utf-8')


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='cmd', required=True)
p = s.add_parser('web'); p.add_argument('--project', required=True); p.add_argument('--take', default='ads'); p.add_argument('--size', default='1080x1920'); p.add_argument('--seconds', type=int, default=30); p.add_argument('extra', nargs='*')
p = s.add_parser('device'); p.add_argument('--out', required=True); p.add_argument('--seconds', type=int, default=20)
p = s.add_parser('scan'); p.add_argument('--src', required=True); p.add_argument('--out', required=True)
if __name__ == '__main__':
    a = ap.parse_args(); globals()[a.cmd](a)
