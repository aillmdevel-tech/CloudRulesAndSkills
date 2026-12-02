"""Game player for a cold playtester agent: a background browser + short commands. Every action returns a frame.

  play.py start  -r NAME (--project DIR | --url URL) [--mobile] [--realtime] [--locale pt-BR] [--persona TEXT]
                 [--max-turns 80] [--max-game-s 300] [--headless]
  play.py -r NAME look                                   frame only, no time passes
  play.py -r NAME click X Y        [--double]           click / tap
  play.py -r NAME press X Y MS                           hold mouse / finger at a point (charge, long tap)
  play.py -r NAME drag X1 Y1 X2 Y2 [MS]                  drag / swipe
  play.py -r NAME key KEYS [MS]                          'w', 'Space', 'KeyW+Space', 'Left' … held for MS (default 150)
  play.py -r NAME move X Y                               aim the mouse
  play.py -r NAME wheel DY | type TEXT | wait MS
  play.py -r NAME quit "why I leave"                     the persona leaves the game (ends the session)
  play.py -r NAME stop                                   close; write trace.jsonl, trace.md, sheet.jpg, summary.json
Every action except look/stop takes --think "what I see, what I try and why" and --wait MS (game time after it, default 700).

Turn mode (default): vclock.js — game time runs only inside actions and waits (real frames), frozen between
commands, so a slow agent can play action games. --realtime: the game runs between commands (idle, puzzle, or when turn mode breaks the game).
Out dir: <project>/tools/out/playtest/<NAME>/ (or --out). The client part is stdlib only; the daemon needs Playwright."""
import argparse, json, os, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REG = os.path.expanduser('~/.cache/gf-playtest')
PW_PY = '/usr/local/bin/python3'   # the interpreter with Playwright on this Mac (see LESSONS/testing.md)


def reg_path(name): return os.path.join(REG, f'{name}.json')


# ---------------------------------------------------------------- client
def send(name, cmd, **kw):
    try: info = json.load(open(reg_path(name)))
    except FileNotFoundError: raise SystemExit(f'no session "{name}": run play.py start -r {name} first')
    req = urllib.request.Request(f'http://127.0.0.1:{info["port"]}/', data=json.dumps({'cmd': cmd, **kw}).encode(),
                                 headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=180) as r: return json.load(r)
    except Exception as e:
        raise SystemExit(f'session "{name}" does not answer ({e}); log: {info.get("log")}')


def show(res):
    if 'error' in res: print('ERROR:', res['error']); return
    if 'frame' in res: print(f"turn {res['turn']} · t={res['t']} s · frame: {res['frame']}")
    elif not (res.get('msg') or res.get('out')): print(json.dumps(res, ensure_ascii=False))
    for k in ('msg', 'out'):
        if res.get(k): print(res[k])


def start(a):
    os.makedirs(REG, exist_ok=True)
    if os.path.exists(reg_path(a.r)):
        try: send(a.r, 'ping'); raise SystemExit(f'session "{a.r}" is already running: stop it or take another -r')
        except SystemExit as e:
            if 'already running' in str(e): raise
    out = a.out or os.path.join(a.project or os.getcwd(), 'tools', 'out', 'playtest', a.r)
    os.makedirs(out, exist_ok=True)
    log = os.path.join(out, 'daemon.log')
    py = PW_PY if os.path.exists(PW_PY) else sys.executable
    cfg = {k: getattr(a, k) for k in ('r', 'project', 'url', 'mobile', 'realtime', 'locale', 'persona',
                                       'max_turns', 'max_game_s', 'headless')}
    cfg['out'] = out
    p = subprocess.Popen([py, os.path.abspath(__file__), '_serve', json.dumps(cfg)], stdout=open(log, 'w'),
                         stderr=subprocess.STDOUT, start_new_session=True, cwd=HERE)
    for _ in range(240):
        time.sleep(0.5)
        if p.poll() is not None: raise SystemExit('daemon died:\n' + open(log).read()[-1500:])
        if os.path.exists(reg_path(a.r)):
            try: info = json.load(open(reg_path(a.r)))
            except ValueError: continue
            if info.get('ready'): show(send(a.r, 'look', think='(start)')); return
    raise SystemExit('daemon did not get ready in 120 s; log: ' + log)


# ---------------------------------------------------------------- daemon
def serve(cfg):
    from http.server import BaseHTTPRequestHandler, HTTPServer
    from playwright.sync_api import sync_playwright
    sys.path.insert(0, HERE)
    from common import Preview, Input, launch, wait_loaded, wait_visual, free_port

    out, frames = cfg['out'], os.path.join(cfg['out'], 'frames')
    os.makedirs(frames, exist_ok=True)
    trace_f = open(os.path.join(out, 'trace.jsonl'), 'w')
    st = {'turn': 0, 'game_ms': 0.0, 't0': time.time(), 'errors': [], 'done': False, 'quit': None, 'frames': []}
    preview = Preview(cfg['project']).__enter__() if not cfg['url'] else None
    url = cfg['url'] or preview.url
    pw = sync_playwright().start()
    br, ctx = launch(pw, cfg['mobile'], cfg['locale'], cfg['headless'])
    if not cfg['realtime']: ctx.add_init_script(path=os.path.join(HERE, 'vclock.js'))
    pg = ctx.new_page()
    pg.on('console', lambda m: m.type == 'error' and st['errors'].append([gt(), m.text[:300]]))
    pg.on('pageerror', lambda e: st['errors'].append([gt(), 'pageerror: ' + str(e)[:300]]))
    turn_mode = False   # real time while loading; turn mode switches on after load

    def gt():
        return round(st['game_ms'] / 1000 if turn_mode else time.time() - st['t0'], 1)

    t_nav = time.time(); pg.goto(url, timeout=90000); wait_loaded(pg)
    if not wait_visual(pg): st['errors'].append([0, 'no stable non-flat frame in 40 s after load'])
    load_s = round(time.time() - t_nav, 1)
    st['t0'] = time.time()
    if not cfg['realtime']:
        turn_mode = True
        try: pg.evaluate('() => window.__vclock.enable()')
        except Exception as e:
            turn_mode = False; st['errors'].append([0, f'virtual clock failed, real time: {e}'])

    def advance(ms):
        ms = max(0.0, float(ms))
        if turn_mode:   # the page spends the budget on real frames, then freezes again
            pg.evaluate('ms => window.__vclock.add(ms)', ms)
            t_end = time.time() + ms * 4 / 1000 + 3   # polled from Python: in-page waits would use the frozen timers
            while pg.evaluate('() => window.__vclock.budget') > 0:
                if time.time() > t_end:
                    pg.evaluate('() => { window.__vclock.budget = 0; }')
                    st['errors'].append([gt(), f'game did not render for {ms:.0f} ms (rAF stopped?)']); break
                time.sleep(0.012)
            st['game_ms'] += ms
        else:
            time.sleep(ms / 1000)

    inp = Input(pg, ctx, cfg['mobile'], advance)

    def frame():
        p = os.path.join(frames, f"f{st['turn']:03d}_t{gt():06.1f}.jpg")
        pg.screenshot(path=p, type='jpeg', quality=72, scale='css'); st['frames'].append([gt(), p]); return p

    def act(q):
        c, n0 = q['cmd'], len(st['errors'])
        st['last_req'] = time.time()
        if c == 'ping': return {'ok': True}
        if st['done'] and c != 'stop': return {'error': 'session is over: run stop'}
        over = st['turn'] >= cfg['max_turns'] or gt() >= cfg['max_game_s']
        if over and c not in ('look', 'stop', 'quit'):
            return {'error': 'session time is up: finish with quit "<итог>" and write your report'}
        t_before = gt()
        if c == 'look': pass
        elif c == 'click': inp.click(q['x'], q['y'], q.get('double', False))
        elif c == 'press': inp.press(q['x'], q['y'], q['ms'])
        elif c == 'drag': inp.drag(q['x'], q['y'], q['x2'], q['y2'], q.get('ms', 400))
        elif c == 'key': inp.keys(q['key'], q.get('ms', 150))
        elif c == 'move': inp.move(q['x'], q['y'])
        elif c == 'wheel': inp.wheel(q['dy'])
        elif c == 'type': inp.type(q['text'])
        elif c == 'wait': advance(min(float(q['ms']), 15000))
        elif c == 'quit': st['done'] = True; st['quit'] = {'t': gt(), 'reason': q.get('reason', '')}
        elif c == 'stop': return finish()
        else: return {'error': f'unknown command {c}'}
        if c not in ('look', 'wait', 'quit'): advance(q.get('wait', 700))
        st['turn'] += 1
        f = frame()
        rec = {'turn': st['turn'], 't': t_before, 't_after': gt(), 'cmd': c, 'think': q.get('think', ''), 'frame': f,
               'errors': st['errors'][n0:]}
        rec.update({k: q[k] for k in ('x', 'y', 'x2', 'y2', 'ms', 'key', 'dy', 'text', 'double', 'reason') if k in q})
        trace_f.write(json.dumps(rec, ensure_ascii=False) + '\n'); trace_f.flush()
        res = {'turn': st['turn'], 't': gt(), 'frame': f}
        if c not in ('look', 'quit') and not q.get('think'): res['msg'] = 'note: add --think "..." to every action'
        if c == 'quit': res['msg'] = 'session over: write your report now'
        left = cfg['max_turns'] - st['turn']
        if 0 < left <= 5: res['msg'] = f'{left} turns left'
        return res

    def finish():
        trace_f.close()
        recs = [json.loads(l) for l in open(os.path.join(out, 'trace.jsonl'))]
        summ = {'url': url, 'mobile': cfg['mobile'], 'locale': cfg['locale'], 'persona': cfg['persona'],
                'mode': 'turn' if turn_mode else 'realtime', 'load_s': load_s, 'turns': st['turn'], 'game_s': gt(),
                'quit': st['quit'], 'console_errors': st['errors'][:30], 'frames': len(st['frames'])}
        json.dump(summ, open(os.path.join(out, 'summary.json'), 'w'), indent=1, ensure_ascii=False)
        with open(os.path.join(out, 'trace.md'), 'w') as md:
            md.write(f"# Playtest {cfg['r']}\n\n{cfg['persona'] or ''}\n\nload {load_s} s · {summ['mode']} · turns {st['turn']}"
                     f" · game {gt()} s · quit {st['quit']}\n\n| ход | с | действие | мысль | кадр |\n|---|---|---|---|---|\n")
            for r in recs:
                arg = ' '.join(str(r[k]) for k in ('x', 'y', 'x2', 'y2', 'key', 'ms', 'dy', 'text', 'reason') if k in r)
                md.write(f"| {r['turn']} | {r['t']} | {r['cmd']} {arg} | {r['think'].replace('|', '/')} | {os.path.basename(r['frame'])} |\n")
        sheet(recs)
        st['stopped'] = True
        return {'ok': True, 'out': f"{out}\n  trace.md · sheet.jpg · summary.json · console errors: {len(st['errors'])}"}

    def sheet(recs):
        try: from PIL import Image, ImageDraw
        except ImportError: return
        pick = recs if len(recs) <= 24 else [recs[round(i * (len(recs) - 1) / 23)] for i in range(24)]
        if not pick: return
        w, h = (220, 476) if cfg['mobile'] else (427, 240)
        cols = 6 if cfg['mobile'] else 4; rows = (len(pick) + cols - 1) // cols
        im = Image.new('RGB', (cols * w, rows * (h + 18)), (20, 20, 28)); d = ImageDraw.Draw(im)
        for i, r in enumerate(pick):
            x, y = (i % cols) * w, (i // cols) * (h + 18)
            im.paste(Image.open(r['frame']).convert('RGB').resize((w, h)), (x, y + 18))
            d.text((x + 4, y + 3), f"#{r['turn']} {r['t']}s {r['cmd']}", fill=(255, 220, 80))
        im.save(os.path.join(out, 'sheet.jpg'), quality=80)

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def do_POST(self):
            q = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            try: res = act(q)
            except Exception as e: res = {'error': f'{type(e).__name__}: {e}'}
            b = json.dumps(res, ensure_ascii=False).encode()
            self.send_response(200); self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)

    port = free_port(); srv = HTTPServer(('127.0.0.1', port), H)
    json.dump({'port': port, 'pid': os.getpid(), 'ready': True, 'out': out, 'log': os.path.join(out, 'daemon.log')},
              open(reg_path(cfg['r']), 'w'))
    print(f'ready port {port} · load {load_s} s · {"turn" if turn_mode else "realtime"} · {url}', flush=True)
    idle_limit = 1800
    srv.timeout = 5; st['last_req'] = time.time()
    try:
        while not st.get('stopped'):
            srv.handle_request()
            if time.time() - st['last_req'] > idle_limit:   # the agent vanished: close and keep what was played
                finish(); break
    finally:
        try: os.remove(reg_path(cfg['r']))
        except FileNotFoundError: pass
        try: br.close(); pw.stop()
        except Exception: pass
        if preview: preview.__exit__()


# ---------------------------------------------------------------- cli
def main():
    if len(sys.argv) > 2 and sys.argv[1] == '_serve': return serve(json.loads(sys.argv[2]))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('-r', required=True, help='session name (one per persona run)')
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('start')
    s.add_argument('--project'); s.add_argument('--url'); s.add_argument('--out')
    s.add_argument('--mobile', action='store_true'); s.add_argument('--realtime', action='store_true')
    s.add_argument('--headless', action='store_true')
    s.add_argument('--locale', default='en-US'); s.add_argument('--persona', default='')
    s.add_argument('--max-turns', type=int, default=80); s.add_argument('--max-game-s', type=float, default=300)

    def act_parser(n, *pos, wait=True):
        p = sub.add_parser(n)
        for name, typ in pos: p.add_argument(name, type=typ)
        p.add_argument('--think', default='')
        if wait: p.add_argument('--wait', type=float, default=700)
        return p
    sub.add_parser('look'); sub.add_parser('stop')
    act_parser('click', ('x', float), ('y', float)).add_argument('--double', action='store_true')
    act_parser('press', ('x', float), ('y', float), ('ms', float))
    p = act_parser('drag', ('x', float), ('y', float), ('x2', float), ('y2', float)); p.add_argument('ms', type=float, nargs='?', default=400)
    p = act_parser('key', ('key', str)); p.add_argument('ms', type=float, nargs='?', default=150)
    act_parser('move', ('x', float), ('y', float))
    act_parser('wheel', ('dy', float)); act_parser('type', ('text', str))
    act_parser('wait', ('ms', float), wait=False)
    act_parser('quit', ('reason', str), wait=False)
    a = ap.parse_args()
    if a.cmd == 'start':
        if not (a.project or a.url): raise SystemExit('start needs --project DIR or --url URL')
        if a.project: a.project = os.path.abspath(a.project)
        return start(a)
    kw = {k: v for k, v in vars(a).items() if k not in ('r', 'cmd') and v is not None}
    show(send(a.r, a.cmd, **kw))


if __name__ == '__main__':
    main()
