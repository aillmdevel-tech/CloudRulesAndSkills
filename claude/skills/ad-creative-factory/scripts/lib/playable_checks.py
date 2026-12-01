"""Проверки playable: статика (вес, файлы, запреты) и запуск в Chromium с подменой MRAID/ExitApi.

Это предварительная проверка. Официальные валидаторы сетей остаются отдельным шагом (BLOCKED без аккаунта).
"""
import http.server, json, re, tempfile, threading, zipfile, functools
from pathlib import Path
from html.parser import HTMLParser
from .common import SKILL, Report

MRAID = r"""
(() => { let st='loading', view=false; const L={}; window.__opens=[]; window.__early=0;
const emit=(e,v)=>(L[e]||[]).forEach(f=>f(v));
window.mraid={getVersion:()=>'VER',getState:()=>st,isViewable:()=>{ if(st==='loading')window.__early++; return view;},
 open:u=>{window.__opens.push(u)},close(){},expand(){},useCustomClose(){window.__customClose=1},getPlacementType:()=>'interstitial',
 getMaxSize:()=>({width:innerWidth,height:innerHeight}),getScreenSize:()=>({width:innerWidth,height:innerHeight}),getCurrentPosition:()=>({x:0,y:0,width:innerWidth,height:innerHeight}),
 getExposureProperties:()=>({}),supports:()=>false,removeEventListener(e,f){L[e]=(L[e]||[]).filter(x=>x!==f)},addEventListener(e,f){(L[e]=L[e]||[]).push(f)},
 setOrientationProperties(){},getOrientationProperties:()=>({}),getAudioVolume:()=>100};
window.__mraidReady=()=>{st='default';emit('ready');emit('stateChange','default')};
window.__mraidView=v=>{view=v;emit('viewableChange',v);emit('exposureChange',v?100:0)};
})();"""
COMMON = r"""
(() => { window.__ac=0; window.__acRunning=()=>window.__acs.some(c=>c.state==='running'); window.__acs=[];
for (const n of ['AudioContext','webkitAudioContext']) { const O=window[n]; if(!O) continue; window[n]=class extends O{constructor(...a){super(...a);window.__ac++;window.__acs.push(this)}}; }
window.__media=0; const p=HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play=function(){ if(!this.muted) window.__media++; return p.call(this)};
window.__storage=0; for (const n of ['localStorage','sessionStorage']) try{const s=window[n]; Object.defineProperty(window,n,{get(){window.__storage++;return s}})}catch(e){}
window.__wopen=0; window.open=()=>{window.__wopen++;return null};
window.ExitApi={exit(){(window.__opens=window.__opens||[]).push('exit')}};
})();"""
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


class Tags(HTMLParser):
    """Порядок тегов: Google требует явные закрывающие теги."""
    def __init__(self):
        super().__init__(); self.stack, self.bad, self.seen, self.scripts_head, self.metas, self.refs, self.doctype = [], [], set(), [], {}, [], ''
    def handle_decl(self, d): self.doctype = d.lower()
    def handle_starttag(self, t, a):
        a = dict(a); self.seen.add(t)
        if t == 'meta': self.metas[a.get('name', '')] = a.get('content', '')
        if t == 'script' and 'head' in self.stack: self.scripts_head.append(a.get('src', ''))
        for k in ('src', 'href', 'poster', 'data'):
            if a.get(k): self.refs.append(a[k])
        if t not in VOID: self.stack.append(t)
    def handle_endtag(self, t):
        if t in VOID: return
        if self.stack and self.stack[-1] == t: self.stack.pop()
        else: self.bad.append(t)


def is_ext(u): return bool(re.match(r'(?:https?:)?//', u, re.I))


def load(path):
    """Путь -> (тексты по именам, байты пакета, html)."""
    p = Path(path)
    if p.suffix == '.zip':
        z = zipfile.ZipFile(p); names = [n for n in z.namelist() if not n.endswith('/')]
        return {n: z.read(n) for n in names}, p.stat().st_size
    if p.is_dir(): p = p / 'index.html'
    return {p.name: p.read_bytes()}, p.stat().st_size


def static(path, net, rep):
    spec = json.loads((SKILL / 'assets/network_specs.json').read_text('utf-8'))[net]['playable']
    files, size = load(path)
    rep.add(size <= spec['max_bytes'], 'вес', f'{size} из {spec["max_bytes"]} байт')
    html_name = next((n for n in files if n.lower() == 'index.html'), None)
    if net != 'google_ads_app' and not html_name and len(files) == 1 and next(iter(files)).endswith('.html'): html_name = next(iter(files))
    if not rep.add(bool(html_name), 'index.html в корне'): return None
    try: html = files[html_name].decode('utf-8'); rep.add(True, 'UTF-8')
    except UnicodeDecodeError: rep.add(False, 'UTF-8'); return None
    t = Tags(); t.feed(html)
    rep.add(t.doctype.startswith('doctype html'), '<!DOCTYPE html>')
    rep.add({'html', 'body'} <= t.seen, 'теги html и body')
    rep.add(not t.bad and not t.stack, 'все теги закрыты явно', (t.bad + t.stack)[:5] or '')
    code = html + '\n'.join(d.decode('utf-8', 'ignore') for n, d in files.items() if n.endswith(('.js', '.css')))
    rep.add(not re.search(r'mraid\.useCustomClose|window\.close\s*\(', code), 'нет своей кнопки закрытия')
    if net == 'google_ads_app':
        rep.add(Path(path).suffix == '.zip', 'пакет ZIP'); rep.add(len(files) <= spec['max_files'], 'число файлов', len(files))
        bad = [n for n in files if not re.fullmatch(r'[A-Za-z0-9._/\-]+', n)]; rep.add(not bad, 'имена файлов A-Za-z0-9._-', bad or '')
        junk = [n for n in files if '__MACOSX' in n or n.endswith('.DS_Store')]; rep.add(not junk, 'без мусора macOS', junk or '')
        rep.add(t.metas.get('ad.orientation') in ('portrait', 'landscape', 'portrait,landscape'), 'meta ad.orientation', t.metas.get('ad.orientation'))
        rep.add(spec['exitapi'] in t.scripts_head, 'ExitApi тегом <script> в head')
        rep.add('ExitApi.exit' in code or re.search(r'ExitApi\??\.exit', code) is not None, 'CTA вызывает ExitApi.exit()')
        ext = [r for r in t.refs if is_ext(r) and r != spec['exitapi']]; rep.add(not ext, 'нет внешних ссылок', ext or '')
        miss = [r for r in t.refs if not is_ext(r) and not r.startswith(('data:', '#', 'blob:')) and r.split('?')[0] not in files]; rep.add(not miss, 'все относительные файлы в пакете', miss or '')
        rep.add(not re.search(r'\b(?:localStorage|sessionStorage|indexedDB)\b', code), 'без localStorage')
    else:
        rep.add(Path(path).suffix != '.zip', 'один HTML-файл')
        ext = [r for r in t.refs if not r.startswith(('data:', '#', 'blob:'))]; rep.add(not ext, 'всё встроено в файл', ext or '')
        rep.add(bool(re.search(r'mraid', code)) and bool(re.search(r'\.open\(', code)), 'CTA через mraid.open')
        rep.add('ready' in code and 'viewableChange' in code, 'слушает ready и viewableChange')
        rep.add('visibilitychange' in code, 'слушает visibilitychange')
        rep.add('ExitApi' not in code, 'без чужого API (ExitApi)')
    return html


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def serve(d):
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(d))); threading.Thread(target=s.serve_forever, daemon=True).start(); return s


def varied(png):
    """Кадр не пустой: достаточно разных цветов."""
    import io
    from PIL import Image
    c = Image.open(io.BytesIO(png)).convert('RGB').resize((64, 64)).getcolors(4096)
    return len(c) > 40 and max(n for n, _ in c) < 64 * 64 * .97


def runtime(path, net, rep, shots=None, cta='#cta'):
    """Запуск: сеть ноль, старт по показу, жест, CTA после игры, пауза, обе ориентации."""
    try: from playwright.sync_api import sync_playwright
    except ImportError: rep.blocked('запуск в браузере', 'нет playwright в этом python'); return
    files, _ = load(path); mr = net != 'google_ads_app'
    with tempfile.TemporaryDirectory() as td:
        for n, d in files.items():
            f = (Path(td) / n).resolve()
            if not str(f).startswith(str(Path(td).resolve())): rep.add(False, 'путь внутри пакета', n); return
            f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(d)
        idx = next(n for n in files if n.endswith('.html'))
        (Path(td) / '_host.html').write_text(f'<body style="margin:0"><iframe sandbox="allow-scripts" src="{idx}" style="border:0;width:100vw;height:100vh"></iframe>')
        s = serve(td); base = f'http://127.0.0.1:{s.server_port}/'
        try:
            with sync_playwright() as pw:
                b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
                for name, vw, vh in (('portrait', 390, 844), ('landscape', 844, 390)):
                    cx = b.new_context(viewport={'width': vw, 'height': vh}, has_touch=True, is_mobile=True, device_scale_factor=2, user_agent='Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 Chrome/138 Mobile Safari/537.36')
                    pg = cx.new_page(); net_req, errs = [], []
                    cx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(base) else (net_req.append(r.request.url), r.abort()))
                    pg.on('request', lambda r: None); pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
                    pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' and 'ERR_FAILED' not in m.text else None)
                    pg.add_init_script(COMMON + (MRAID.replace('VER', '3.0' if net == 'unity_ads' else '2.0') if mr else ''))
                    pg.goto(base + ('_host.html' if net == 'google_ads_app' else idx)); pg.wait_for_timeout(500)
                    fr = pg.frames[-1] if net == 'google_ads_app' else pg
                    ev = fr.evaluate
                    if mr:
                        rep.add(not ev('window.__frames||0'), f'{name}: до показа игра стоит')
                        rep.add(ev('window.__early') == 0, f'{name}: до ready MRAID не опрашивается', ev('window.__early') or '')
                        ev('window.__mraidReady()'); pg.wait_for_timeout(200); ev('window.__mraidView(true)')
                    pg.wait_for_timeout(700)
                    rep.add(varied(pg.screenshot()), f'{name}: кадр не пустой')
                    rep.add(ev('window.__ac') == 0 and ev('window.__media') == 0 , f'{name}: тишина до жеста')
                    rep.add(ev('(window.__opens||[]).length') == 0, f'{name}: магазин сам не открывается')
                    pg.touchscreen.tap(vw * .5, vh * .5); pg.wait_for_timeout(250)
                    rep.add(ev('(window.__opens||[]).length') == 0, f'{name}: первый тап не ведёт в магазин')
                    # игра: зажатия и перетаскивания; ждём видимый CTA
                    vis = f"(()=>{{const e=document.querySelector('{cta}');if(!e)return 0;const s=getComputedStyle(e),r=e.getBoundingClientRect();return s.pointerEvents!=='none'&&+s.opacity>.5&&s.display!=='none'&&r.width>30&&r.height>20&&r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight}})()"
                    for i in range(40):
                        if ev(vis): break
                        pg.mouse.move(vw * (.2 + .6 * (i % 2)), vh * .6); pg.mouse.down(); pg.mouse.move(vw * (.8 - .6 * (i % 2)), vh * .6, steps=4); pg.wait_for_timeout(350); pg.mouse.up(); pg.wait_for_timeout(250)
                    if rep.add(bool(ev(vis)), f'{name}: CTA появился после игры и целиком в кадре'):
                        if shots: Path(shots).mkdir(parents=True, exist_ok=True); pg.screenshot(path=str(Path(shots) / f'{net}_{Path(path).stem if Path(path).suffix == ".zip" else Path(path).parent.name if Path(path).is_file() else Path(path).name}_{name}.png'))
                        bx = ev(f"(()=>{{const r=document.querySelector('{cta}').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}})()"); pg.touchscreen.tap(*bx); pg.wait_for_timeout(300)
                        op = ev('window.__opens||[]'); rep.add(len(op) == 1, f'{name}: CTA открывает магазин один раз', op)
                        if mr and op: rep.add(bool(re.match(r'https://play\.google\.com/store/apps/details\?id=[\w.]+$|https://apps\.apple\.com/|market://', op[0])), f'{name}: ссылка магазина', op[0]); rep.add('com.example' not in op[0], f'{name}: ссылка настоящая, не пример', op[0])
                    rep.add(ev('window.__wopen') == 0, f'{name}: без window.open')
                    if mr:
                        ev('window.__mraidView(false)'); pg.wait_for_timeout(150); f0 = ev('window.__frames||0'); pg.wait_for_timeout(400)
                        rep.add(ev('window.__frames||0') == f0, f'{name}: пауза, когда не виден'); rep.add(not ev('window.__acRunning()'), f'{name}: звук остановлен, когда не виден')
                        ev('window.__mraidView(true)'); pg.wait_for_timeout(300); rep.add(ev('window.__frames||0') > f0, f'{name}: продолжение после паузы')
                        # поворот на лету
                        pg.set_viewport_size({'width': vh, 'height': vw}); pg.wait_for_timeout(400); rep.add(varied(pg.screenshot()), f'{name}: поворот экрана не ломает кадр')
                    rep.add(ev('window.__storage') == 0, f'{name}: без localStorage')
                    allowed = [u for u in net_req if u.endswith('/exitapi.js')] if net == 'google_ads_app' else []
                    ext = [u for u in net_req if u not in allowed]; rep.add(not ext, f'{name}: нет сетевых запросов', ext[:3] or '')
                    rep.add(not errs, f'{name}: без ошибок консоли', errs[:3] or ''); cx.close()
                b.close()
        finally: s.shutdown()


def cli(net, title, official):
    import argparse, sys
    ap = argparse.ArgumentParser(description=f'{title}: проверка playable. Официальная проверка отдельно: {official}')
    ap.add_argument('path', nargs='+', help='zip (Google) или index.html / папка (Unity, AppLovin)'); ap.add_argument('--static-only', action='store_true'); ap.add_argument('--shots'); ap.add_argument('--out', help='json-отчёт'); ap.add_argument('--cta', default='#cta', help='CSS-селектор кнопки'); ap.add_argument('--official', help='ссылка или скрин результата официального валидатора')
    a = ap.parse_args(); code = 0; reports = []
    for p in a.path:
        if not Path(p).exists(): sys.exit(f'нет файла {p}')
        rep = Report(f'{title} · {p}')
        if static(p, net, rep) and not a.static_only: runtime(p, net, rep, a.shots, a.cta)
        if a.official: rep.add(True, 'официальный валидатор', a.official)
        else: rep.warn('официальный валидатор не пройден', official)
        rep.print(); reports.append({'title': rep.title, 'verdict': rep.verdict, 'rows': rep.rows}); code = max(code, rep.code)
    if a.out: Path(a.out).parent.mkdir(parents=True, exist_ok=True); Path(a.out).write_text(json.dumps(reports, ensure_ascii=False, indent=1), 'utf-8')
    sys.exit(code)
