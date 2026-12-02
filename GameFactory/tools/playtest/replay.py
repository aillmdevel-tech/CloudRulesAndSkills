"""Replay a newbie script N times with human-like jitter: does the game survive the same first session every time?
  replay.py (--project DIR | --url URL) [--actions FILE] [--runs 5] [--jitter 0.15] [--mobile] [--locale en-US]
            [--tail 8] [--out DIR] [--headless]
Default actions: <project>/tools/playtest.actions.json (from trace2actions.py), else tools/first_minute.actions.json.
Per run: load time, console errors, frozen picture, funnel events (window.__game.funnel if the game has it), last frame.
Local builds only: this is a stability check, not traffic. Exit 1 if any run has errors, a crash or a frozen picture."""
import argparse, io, json, os, random, sys, time
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Preview, Input, launch, wait_loaded, wait_visual

ap = argparse.ArgumentParser()
ap.add_argument('--project'); ap.add_argument('--url'); ap.add_argument('--actions'); ap.add_argument('--out')
ap.add_argument('--runs', type=int, default=5); ap.add_argument('--jitter', type=float, default=0.15)
ap.add_argument('--mobile', action='store_true'); ap.add_argument('--locale', default='en-US')
ap.add_argument('--tail', type=float, default=8, help='seconds to watch after the last action')
ap.add_argument('--headless', action='store_true')
a = ap.parse_args()
if not (a.project or a.url): raise SystemExit('need --project or --url')
proj = os.path.abspath(a.project) if a.project else os.getcwd()
acts_p = a.actions or next((p for p in (os.path.join(proj, 'tools', 'playtest.actions.json'),
                                         os.path.join(proj, 'tools', 'first_minute.actions.json')) if os.path.exists(p)), None)
if not acts_p: raise SystemExit('no actions file: run trace2actions.py first')
acts = sorted(json.load(open(acts_p)), key=lambda x: x['t'])
out = a.out or os.path.join(proj, 'tools', 'out', 'playtest', 'replay'); os.makedirs(out, exist_ok=True)


def jittered(rng):
    res, prev = [], 0.0
    for x in acts:
        y = dict(x); y['t'] = max(prev, x['t'] * (1 + rng.uniform(-a.jitter, a.jitter))); prev = y['t']
        for k in ('x', 'y', 'x2', 'y2'):
            if k in y: y[k] = y[k] + rng.uniform(-6, 6)
        if 'ms' in y: y['ms'] = y['ms'] * (1 + rng.uniform(-a.jitter, a.jitter))
        res.append(y)
    return res


def one(pw, url, i):
    from PIL import Image, ImageChops, ImageStat
    rng = random.Random(1000 + i)
    br, ctx = launch(pw, a.mobile, a.locale, a.headless); pg = ctx.new_page()
    errs, crash = [], []
    pg.on('console', lambda m: m.type == 'error' and errs.append(m.text[:200]))
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
    pg.on('crash', lambda *_: crash.append(1))
    r = {'run': i + 1}
    try:
        t0 = time.time(); pg.goto(url, timeout=90000); wait_loaded(pg); wait_visual(pg); r['load_s'] = round(time.time() - t0, 1)
        inp = Input(pg, ctx, a.mobile, lambda ms: time.sleep(ms / 1000))
        todo, t0 = jittered(rng), time.time()
        end = (todo[-1]['t'] if todo else 0) + a.tail
        prev, same_since, frozen, nxt, acted = None, None, 0.0, 0.0, -1.0
        while time.time() - t0 < end and not crash:
            now = time.time() - t0
            if todo and todo[0]['t'] <= now:
                acted = now
                try: inp.do(todo.pop(0))
                except Exception as e: errs.append(f'input: {e}'[:200])
                continue
            if now >= nxt:   # a picture every 2 s; frozen = unchanged while the player keeps acting
                im = Image.open(io.BytesIO(pg.screenshot(type='jpeg', quality=50, scale='css'))).convert('L').resize((160, 90))
                if prev is not None and ImageStat.Stat(ImageChops.difference(im, prev)).mean[0] < 0.8:
                    same_since = same_since if same_since is not None else now
                    if acted > same_since: frozen = max(frozen, now - same_since)   # input had no visible effect
                else: same_since = None
                prev, nxt = im, now + 2
            time.sleep(0.02)
        r['frozen_s'] = round(frozen, 1)
        r['funnel'] = pg.evaluate('() => { const f = window.__game && window.__game.funnel; return f && f.events ? f.events.map(e => e.name) : null; }')
        p = os.path.join(out, f'run{i + 1:02d}_last.jpg'); pg.screenshot(path=p, type='jpeg', quality=75, scale='css'); r['last'] = p
    except Exception as e:
        errs.append(f'run failed: {type(e).__name__}: {e}'[:300])
    finally:
        r['errors'], r['crash'] = errs[:10], bool(crash)
        try: br.close()
        except Exception: pass
    r['ok'] = not r['errors'] and not r['crash'] and r.get('frozen_s', 0) < 6
    return r


def main():
    with sync_playwright() as pw:
        if a.url: res = [one(pw, a.url, i) for i in range(a.runs)]
        else:
            with Preview(proj) as pv: res = [one(pw, pv.url, i) for i in range(a.runs)]
    json.dump({'actions': acts_p, 'runs': res}, open(os.path.join(out, 'report.json'), 'w'), indent=1, ensure_ascii=False)
    print(f'replay {acts_p} · {a.runs} runs · jitter {a.jitter}')
    print('run | ok | load s | errors | frozen s | funnel')
    for r in res:
        fun = ','.join(r['funnel']) if r.get('funnel') else '—'
        print(f"{r['run']:3d} | {'✓' if r['ok'] else '✗'} | {r.get('load_s', '—')} | {len(r['errors'])} | {r.get('frozen_s', '—')} | {fun[:80]}")
        for e in r['errors'][:2]: print('      ', e)
    print('report:', os.path.join(out, 'report.json'))
    sys.exit(0 if all(r['ok'] for r in res) else 1)


main()
