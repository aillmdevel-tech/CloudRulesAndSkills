"""Acceptance gate: what a human reviewer sees (first screen, controls, goal, cover, originality, rules freshness).
Game-agnostic. Standard and evidence: playgama-crazy-publisher/references/acceptance.md.
Game contract: [data-hint=controls] = visible controls hint, [data-goal] = visible current goal,
window.__game.hero (or player.avatar.root) = hero Object3D. Project data: tools/moderator/game.json."""
import os, re, json, time, glob, subprocess
from lib.harness import ROOT, Session, sync_playwright
from checks import CHECKS, PASS, FAIL, MANUAL

OUT = os.path.join(ROOT, 'tools', 'out', 'moderator', 'first')
GAME = os.path.join(ROOT, 'tools', 'moderator', 'game.json')
WATCH = os.path.expanduser('~/.claude/skills/playgama-crazy-publisher/scripts/rules_watch.py')


def game(): return json.load(open(GAME, encoding='utf-8')) if os.path.exists(GAME) else {}
def check(fn): CHECKS[fn.__name__] = fn; return fn


def src_mtime():
    fs = [os.path.join(r, f) for d in ('src', 'public') for r, _, n in os.walk(os.path.join(ROOT, d)) for f in n if not f.startswith('.')]
    return max([os.path.getmtime(f) for f in fs] + [os.path.getmtime(os.path.join(ROOT, 'index.html'))])


TEXT_JS = """() => { const vis = e => { if (!e) return false; const r = e.getBoundingClientRect(); if (r.width < 4 || r.height < 4 || r.right < 0 || r.bottom < 0 || r.left > innerWidth || r.top > innerHeight) return false;
    let o = 1; for (let n = e; n && n.nodeType === 1; n = n.parentElement) { const c = getComputedStyle(n); if (c.display === 'none' || c.visibility === 'hidden') return false; o *= +c.opacity; } return o > .3; };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), t = []; while (w.nextNode()) { const s = w.currentNode.textContent.trim(); if (s && vis(w.currentNode.parentElement)) t.push(s); }
  return { text: t.join(' | '), hint: [...document.querySelectorAll('[data-hint=controls]')].some(vis), goal: [...document.querySelectorAll('[data-goal]')].filter(vis).map(e => e.textContent.trim()).join(' | ') }; }"""
SPRITE_JS = """() => { const g = window.__game, cam = g.camera, hero = g.hero || g.player?.avatar?.root; let root = g.scene || hero; if (!cam || !root) return null; while (root.parent) root = root.parent;
  const P = cam.projectionMatrix.elements, v = cam.position.clone(), c = cam.position.clone(); cam.getWorldPosition(c); let best = { frac: 0 };
  const walk = o => { if (!o.visible) return; if (o.isSprite && o.material.sizeAttenuation !== false && o.material.blending === 1 && o.material.opacity > .4) {
      o.getWorldPosition(v); const d = v.distanceTo(c), n = v.clone().project(cam); if (n.z < 1 && n.z > -1 && Math.abs(n.x) < 1.6 && Math.abs(n.y) < 1.6 && d > .05) {
        const f = Math.min(1, o.scale.x * P[0] / d / 2) * Math.min(1, o.scale.y * P[5] / d / 2); if (f > best.frac) best = { frac: f, name: o.name || o.parent?.name || 'sprite', dist: +d.toFixed(1) }; } }
    o.children.forEach(walk); }; walk(root); return best; }"""
HERO_JS = """(mode) => { const g = window.__game, h = g.hero || g.player?.avatar?.root; if (!h) return false; h.traverse(o => { if (o.__m === undefined && o.layers) { o.__m = o.layers.mask; o.__r = o.renderOrder; o.__s = o.castShadow; }
    o.castShadow = mode === 'restore' ? o.__s : false;
    if (o.layers) o.layers.mask = mode === 'hide' ? 0 : o.__m; if (o.material) for (const m of [].concat(o.material)) { if (m.__d === undefined) { m.__d = m.depthTest; m.__t = m.transparent; } m.depthTest = mode === 'top' ? false : m.__d; m.transparent = mode === 'top' ? true : m.__t; m.needsUpdate = true; }
    if (o.renderOrder !== undefined) o.renderOrder = mode === 'top' ? 9999 : o.__r; }); return true; }"""


BOX_JS = """() => { const g = window.__game, cam = g.camera, h = g.hero || g.player?.avatar?.root; if (!h || !cam) return null; let x0 = 9, y0 = 9, x1 = -9, y1 = -9; const v = cam.position.clone();
  const add = () => { v.project(cam); x0 = Math.min(x0, v.x); x1 = Math.max(x1, v.x); y0 = Math.min(y0, v.y); y1 = Math.max(y1, v.y); };
  let bones = 0; h.traverse(o => { if (o.isBone) bones++; });
  h.traverse(o => { if (bones ? o.isBone : o.isMesh) { const bb = !bones && (o.geometry.boundingBox || (o.geometry.computeBoundingBox(), o.geometry.boundingBox));
    if (!bb) { v.setFromMatrixPosition(o.matrixWorld); add(); } else for (let i = 0; i < 8; i++) { v.set(i & 1 ? bb.max.x : bb.min.x, i & 2 ? bb.max.y : bb.min.y, i & 4 ? bb.max.z : bb.min.z).applyMatrix4(o.matrixWorld); add(); } } });
  const k = bones ? .45 : .1, px = (x1 - x0) * k + .02, py = (y1 - y0) * k + .02; return [x0 - px, -(y1 + py), x1 + px, -(y0 - py)].map(n => (n + 1) / 2); }"""


def _px(pg):
    from PIL import Image
    import io, numpy as np
    return np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB').resize((640, 360))).astype(int)


def _hero(pg):
    """share of the hero silhouette not covered by scenery: hero hidden vs shown vs drawn on top (hero shadow off: it is not the silhouette)"""
    import numpy as np
    if not pg.evaluate(HERO_JS, 'show'): return None
    box = pg.evaluate(BOX_JS)
    time.sleep(.4); a = _px(pg); time.sleep(.3); a2 = _px(pg)
    pg.evaluate(HERO_JS, 'hide'); time.sleep(.5); b = _px(pg); time.sleep(.3); b2 = _px(pg)
    pg.evaluate(HERO_JS, 'top'); time.sleep(.8); c = _px(pg)
    pg.evaluate(HERO_JS, 'restore')
    # only the hero's own screen box, only pixels that do not move by themselves (grass, animals, late-loaded scenery)
    m = np.zeros(a.shape[:2], bool)
    if box: x0, y0, x1, y1 = box; m[max(0, int(y0 * 360)):max(0, int(y1 * 360) + 1), max(0, int(x0 * 640)):max(0, int(x1 * 640) + 1)] = True
    else: m[:] = True
    still = m & (np.abs(a - a2).max(2) < 14) & (np.abs(b - b2).max(2) < 14)
    shown = (np.abs(a2 - b).max(2) > 26) & still; full = (np.abs(c - b).max(2) > 26) & still
    n = int(full.sum())
    return {'ratio': round(float((shown & full).sum()) / n, 2) if n > 60 else None, 'frame_pct': round(100 * float(n) / (640 * 360), 2)}


def first(url):
    """fresh save, no dev commands: what a newcomer sees in the first seconds, desktop + phone"""
    os.makedirs(OUT, exist_ok=True); d = {'texts': [], 'sprites': []}
    with sync_playwright() as pw:
        s = Session(pw, url)
        try:
            t0 = time.time(); s.load(); d['load_s'] = round(time.time() - t0 - 3, 1)
            s.shot(os.path.join(OUT, 'desktop_start.png')); d['texts'].append(s.pg.evaluate(TEXT_JS)); d['hero'] = _hero(s.pg)
            s.pg.mouse.click(640, 400); s.pg.mouse.move(640, 400); s.pg.keyboard.down('KeyW')
            for i in range(16):
                time.sleep(.3); x = s.pg.evaluate(SPRITE_JS)
                if x: d['sprites'].append(x)
                if x and x['frac'] == max(y['frac'] for y in d['sprites']): s.shot(os.path.join(OUT, 'sprite_max.png'))
                if i == 5: s.pg.keyboard.up('KeyW'); s.pg.keyboard.down('KeyS')
                if i in (3, 10): d['texts'].append(s.pg.evaluate(TEXT_JS))
            s.pg.keyboard.up('KeyS'); s.shot(os.path.join(OUT, 'desktop_10s.png'))
            c = s.browser.new_context(viewport={'width': 844, 'height': 390}, has_touch=True, is_mobile=True, device_scale_factor=2, locale='en-US',
                                      user_agent='Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36')
            from lib.harness import SPY_JS
            c.add_init_script(SPY_JS); m = c.new_page(); m.goto(url)
            m.wait_for_function('window.__game && window.__game.ready', timeout=90000); time.sleep(3)
            m.screenshot(path=os.path.join(OUT, 'mobile_start.png')); d['mobile'] = m.evaluate(TEXT_JS)
        finally:
            s.close()
    return d


KEYS = re.compile(r'\bWASD\b|\bW\W+A\W+S\W+D\b|arrow keys|press (space|e|f)\b|\bspace(bar)?\b', re.I)
HINT = re.compile(KEYS.pattern + r'|\bdrag\b|\bswipe\b|\bmouse\b|left click|click and hold|tap (and|to) ', re.I)
def _all(P): return ' | '.join(t['text'] for t in P['first']['texts'])


@check
def controls_hint(P, r):
    ok = any(t['hint'] for t in P['first']['texts']) or HINT.search(_all(P))
    mob = P['first']['mobile']; mok = mob['hint'] or re.search(r'drag|swipe|tap|joystick|hold', mob['text'], re.I)
    if ok and mok: return PASS, 'подсказка управления видна на старте (ПК и телефон)'
    return FAIL, f"на старте новичок не видит управление: ПК {'есть' if ok else 'нет'}, телефон {'есть' if mok else 'нет'} (кадры tools/out/moderator/first/); метка для проверки — [data-hint=controls]"


@check
def mobile_no_keys(P, r):
    m = KEYS.search(P['first']['mobile']['text'])
    return (FAIL, f'на телефоне видна клавиатурная подсказка «{m.group(0)}»') if m else (PASS, 'клавиатурных подсказок на телефоне нет')


@check
def goal_visible(P, r):
    g = [t['goal'] for t in P['first']['texts'] if t['goal']]
    return (PASS, f'цель на экране: «{g[0][:80]}»') if g else (FAIL, 'нет постоянной цели на экране ([data-goal]): новичок видит шаг, но не видит, ради чего играть')


@check
def hero_visible(P, r):
    h = P['first']['hero']; k = 'tools/out/moderator/first/desktop_start.png'
    if not h or h['ratio'] is None: return MANUAL, f'герой не измерен (нет __game.hero или он вне кадра) — смотри {k}'
    return (PASS if h['ratio'] >= .8 else FAIL), f"на старте видно {h['ratio']:.0%} силуэта героя (нужно ≥ 80%), силуэт {h['frame_pct']}% кадра — {k}"


@check
def no_giant_sprites(P, r):
    x = max(P['first']['sprites'], key=lambda y: y['frac'], default=None)
    if not x: return MANUAL, 'спрайты не измерены (нет __game.camera/scene)'
    return (PASS if x['frac'] <= .12 else FAIL), f"самая большая табличка-спрайт закрывает {x['frac']:.0%} экрана («{x.get('name', '—')}», {x.get('dist', '—')} м), порог 12% — tools/out/moderator/first/sprite_max.png"


def _doc(name, good, hint):
    p = os.path.join(ROOT, 'docs', name)
    if not os.path.exists(p): return FAIL, f'нет docs/{name}: {hint}'
    t = open(p, encoding='utf-8').read()
    if re.search(r'\bFAIL\b', t): return FAIL, f'в docs/{name} остались строки FAIL'
    if not re.search(r'\bPASS\b', t): return FAIL, f'в docs/{name} нет строк PASS'
    if os.path.getmtime(p) < src_mtime() and good: return FAIL, f'docs/{name} старше кода игры: {hint}'
    return PASS, f'docs/{name}: все строки PASS'


@check
def first_minute_doc(P, r): return _doc('FIRST_MINUTE.md', True, 'прогони npm run first-minute и холодный взгляд (GameFactory/DESIGN/FIRST_MINUTE.md)')
@check
def distinct_doc(P, r): return _doc('DISTINCT.md', False, 'заполни таблицу непохожести (GameFactory/DESIGN/DISTINCT.md)')


@check
def title_own(P, r):
    g = game(); t = P['boot']['info']['title']
    if not g.get('title') or 'originals' not in g: return FAIL, 'заполни tools/moderator/game.json: title и originals (названия оригиналов)'
    n = lambda x: re.sub(r'[^a-z0-9]', '', x.lower())
    bad = [o for o in g['originals'] if n(o) in n(t) or n(o) in n(g['title'])]
    if bad: return FAIL, f'название «{t}» содержит имя оригинала: {bad}'
    if n(t) != n(g['title']): return FAIL, f'<title> «{t}» ≠ название заявки «{g["title"]}»'
    return PASS, f'название «{t}» своё, совпадает с заявкой'


@check
def catalog_twin(P, r):
    p = os.path.join(os.path.dirname(WATCH), 'catalog.py')
    if not os.path.exists(p): return MANUAL, 'нет catalog.py — поищи двойников в каталоге вручную'
    x = subprocess.run(['/usr/local/bin/python3', p, 'twins', '--words', ','.join(game().get('twinWords', [])), '--skip', ','.join(game().get('ownSlugs', []))], capture_output=True, text=True, timeout=600)
    if x.returncode not in (0, 1): return MANUAL, 'каталог не прочитан: ' + (x.stderr or x.stdout)[-160:]
    return (PASS, 'двойников в каталогах CG и Playgama не найдено') if x.returncode == 0 else (FAIL, 'двойник в каталоге: ' + x.stdout.strip().replace('\n', '; ')[:400])


@check
def rules_fresh(P, r):
    if not os.path.exists(WATCH): return MANUAL, 'нет rules_watch.py — сверь правила площадки вручную'
    x = subprocess.run(['/usr/local/bin/python3', WATCH, 'check', '--platform', r['params']['platform'], '--rules', os.path.join(ROOT, 'tools', 'moderator', 'rules', r['params']['platform'] + '.json')], capture_output=True, text=True, timeout=240)
    return ({0: PASS, 1: FAIL}.get(x.returncode, MANUAL)), x.stdout.strip().replace('\n', '; ')[:500] or x.stderr[-200:]


@check
def covers_ok(P, r):
    from PIL import Image
    g = game(); d = os.path.join(ROOT, g.get('covers', {}).get(r['params']['platform'], ''))
    fs = sorted(glob.glob(os.path.join(d, '*.*'))) if g.get('covers', {}).get(r['params']['platform']) else []
    if not fs: return FAIL, 'нет обложек: укажи covers.<площадка> в tools/moderator/game.json'
    bad, soft, sizes = [], [], set()
    for f in fs:
        im = Image.open(f).convert('RGB'); sizes.add(im.size); b = os.path.basename(f)
        L = im.convert('L'); w, h = im.size; s = L.resize((w // 2, h // 2)).resize((w, h)); n = sum(abs(a - c) for a, c in zip(L.tobytes()[::7], s.tobytes()[::7])) / len(L.tobytes()[::7])
        if w >= 1900 and n < 1.0: soft.append(f'{b} {n:.2f}')   # accepted CG covers 2026-11: 1.4–2.0
        try:
            o = subprocess.run(['tesseract', f, '-', '--psm', '6'], capture_output=True, text=True, timeout=60).stdout + subprocess.run(['tesseract', f, '-', '--psm', '11'], capture_output=True, text=True, timeout=60).stdout
            m = re.findall(r'\S*\d{3,}\S*|\b1\s?[iI]n\s?\S+', o)
            if m and r['params'].get('noText'): bad.append(f'{b}: текст кроме названия {sorted(set(m))[:3]}')
        except FileNotFoundError: pass
    miss = [x for x in r['params']['sizes'] if tuple(x) not in sizes]
    if miss: bad.append(f'нет размеров {miss}')
    if bad: return FAIL, '; '.join(bad) + (f'; мягкая резкость {soft}' if soft else '')
    return MANUAL, ('подозрение на апскейл: ' + ', '.join(soft) + '; ' if soft else 'размеры верны, чисел не найдено; ') + 'глазами: название на месте, герой и сцена как в игре'


@check
def kids_wording(P, r):
    fs = [f for x in ('publish/**/*.md', 'publish/**/*.txt', 'docs/*STORE*.md') for f in glob.glob(os.path.join(ROOT, x), recursive=True) if '/moderation/' not in f]
    hit = [os.path.relpath(f, ROOT) for f in fs if re.search(r'for (kids|children|toddlers)|kids? game|для детей|детская игра', open(f, encoding='utf-8', errors='ignore').read(), re.I)]
    return (FAIL, f'позиционирование «для детей» в {hit[:4]} (CG 13+)') if hit else (PASS, 'детского позиционирования в текстах нет')
