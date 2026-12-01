#!/usr/bin/env python3
"""Сборка playable: один исходник -> три раздельных пакета.

build_playable.py --config playable.json --out publish-output/<slug>/playables [--src папка] [--concept dodge] [--bundler путь/к/node_modules/.bin/rolldown]

  google-ads/<концепция>.zip       index.html + game.js (относительные пути), ExitApi, ad.orientation
  unity-ads/<концепция>/index.html один файл, MRAID (скрипт внедряет Unity)
  applovin/<концепция>/index.html  один файл, MRAID 2.0
  preview/<концепция>/index.html   браузерный просмотр

Исходник: assets/playable-starter (или копия в проекте игры). Сборка детерминированная: повтор даёт тот же SHA-256.
"""
import argparse, json, os, re, shutil, sys, tempfile, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *


def bundler(explicit):
    """rolldown/esbuild: из аргумента, PATH или node_modules соседних игр (входит в Vite 8)."""
    c = [explicit, shutil.which('rolldown'), shutil.which('esbuild')]
    try:
        for g in sorted(gamefactory().parents[1].iterdir()):
            c += [g / 'node_modules/.bin/rolldown', g / 'node_modules/.bin/esbuild']
    except OSError:
        pass
    for p in c:
        if p and Path(p).exists(): return Path(p)
    sys.exit('BLOCKED: нет rolldown/esbuild. Укажи --bundler <игра с Vite>/node_modules/.bin/rolldown')


def bundle(b, src, concept, net, cfg):
    defs = {'__NETWORK__': net, '__STORE_ANDROID__': cfg['store_android'], '__STORE_IOS__': cfg.get('store_ios', ''), '__TITLE__': cfg['title'], '__TEXTS__': cfg['texts'], '__THEME__': cfg['theme']}
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); shutil.copytree(src / 'src', td / 'src')
        (td / 'src/concept.ts').write_text(f"export {{ concept }} from './concept_{concept}';\nexport type * from './types';\n", 'utf-8')
        # константы подставляем в исходник: одинаково для любого сборщика
        for f in (td / 'src').glob('*.ts'):
            t = re.sub(r'declare const __[A-Z_]+__:[^\n]*', '', f.read_text('utf-8'))
            for k, v in defs.items(): t = t.replace(k, json.dumps(v, ensure_ascii=False))
            f.write_text(t, 'utf-8')
        out = td / 'out.js'
        cmd = [b, td / 'src/main.ts', '--file', out, '--format', 'iife', '--minify'] if b.name == 'rolldown' else [b, td / 'src/main.ts', '--bundle', '--minify', '--format=iife', '--target=es2018', f'--outfile={out}']
        r = run(cmd, cwd=td)
        if r.returncode or not out.exists(): sys.exit(f'сборка {concept}/{net}: {(r.stderr or r.stdout)[-800:]}')
        return out.read_text('utf-8')


def data_uri_assets(cfg, root):
    """Картинки и звуки игры -> base64 (window.__A), если заданы в config.assets."""
    import base64, mimetypes
    a = {}
    for k, p in (cfg.get('assets') or {}).items():
        f = Path(root) / p; a[k] = f'data:{mimetypes.guess_type(f.name)[0]};base64,' + base64.b64encode(f.read_bytes()).decode()
    return f'window.__A={json.dumps(a)};' if a else ''


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--config', required=True); ap.add_argument('--out', required=True); ap.add_argument('--src'); ap.add_argument('--concept', nargs='*'); ap.add_argument('--bundler')
    a = ap.parse_args(); cfg = json.loads(Path(a.config).read_text('utf-8')); src = Path(a.src) if a.src else SKILL / 'assets/playable-starter'; out = Path(a.out); b = bundler(a.bundler)
    specs = json.loads((SKILL / 'assets/network_specs.json').read_text('utf-8')); man = []
    tpl = (src / 'index.html').read_text('utf-8').replace('__TITLE__', cfg['title']).replace('__CTA__', cfg.get('cta_color', '#22b455'))
    pre = data_uri_assets(cfg, Path(a.config).parent)
    for c in a.concept or cfg['concepts']:
        for net in ('google', 'unity', 'applovin', 'preview'):
            js = pre + bundle(b, src, c, net, cfg).strip()
            js = js.replace('</script', '<\\/script')
            if net == 'google':
                head = f'<meta name="ad.orientation" content="{cfg.get("orientation", "portrait,landscape")}">\n<script type="text/javascript" src="{specs["google_ads_app"]["playable"]["exitapi"]}"></script>'
                html = tpl.replace('<!--HEAD-->', head).replace('<!--SCRIPT-->', '<script src="game.js"></script>')
                f = out / 'google-ads' / f'{c}.zip'; f.parent.mkdir(parents=True, exist_ok=True)
                with zipfile.ZipFile(f, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                    for n, d in (('index.html', html), ('game.js', js)):
                        i = zipfile.ZipInfo(n, (2020, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, d)
            else:
                html = tpl.replace('<!--HEAD-->', '').replace('<!--SCRIPT-->', f'<script>{js}</script>'); html = re.sub(r'\n\s*', '\n', html)
                f = out / {'unity': 'unity-ads', 'applovin': 'applovin', 'preview': 'preview'}[net] / c / 'index.html'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(html, 'utf-8')
            man.append({'concept': c, 'network': net, 'file': str(f.relative_to(out)), 'bytes': f.stat().st_size, 'sha256': sha256(f)})
            print(f'OK {net:9} {c:8} {f.stat().st_size / 1024:.1f} КБ {f}')
    (out / 'manifest.json').write_text(json.dumps(man, indent=1), 'utf-8')


if __name__ == '__main__':
    main()
