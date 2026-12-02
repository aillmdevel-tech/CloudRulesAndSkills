"""Shared parts of the playtest tools: local prod server for a project, browser launch, input actions.
Only play.py's daemon and replay.py import this (they need Playwright: /usr/local/bin/python3)."""
import os, signal, socket, subprocess, time, urllib.request

ARGS = ['--use-angle=metal', '--window-size=1300,900', '--mute-audio',
        '--autoplay-policy=no-user-gesture-required']
DESKTOP = {'viewport': {'width': 1280, 'height': 720}}
MOBILE = {'viewport': {'width': 390, 'height': 844}, 'is_mobile': True, 'has_touch': True, 'device_scale_factor': 2,
          'user_agent': 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) '
                        'Chrome/131.0 Mobile Safari/537.36'}


def free_port():
    with socket.socket() as so:
        so.bind(('127.0.0.1', 0)); return so.getsockname()[1]


class Preview:
    """`vite preview` of <project>/dist on a free port (the last `npm run build`); killed on exit."""
    def __init__(self, project):
        self.project, self.port, self.p = project, free_port(), None
        self.url = f'http://127.0.0.1:{self.port}/'

    def __enter__(self):
        if not os.path.isdir(os.path.join(self.project, 'dist')):
            raise SystemExit(f'no dist/ in {self.project}: run npm run build first')
        self.p = subprocess.Popen(['npx', 'vite', 'preview', '--host', '127.0.0.1', '--port', str(self.port), '--strictPort'],
                                  cwd=self.project, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        for _ in range(120):
            if self.p.poll() is not None: raise SystemExit('vite preview exited')
            try: urllib.request.urlopen(self.url, timeout=1); return self
            except Exception: time.sleep(0.5)
        self.__exit__(); raise SystemExit('vite preview did not start')

    def __exit__(self, *a):
        if self.p:
            try: os.killpg(self.p.pid, signal.SIGTERM)
            except Exception: pass


def launch(pw, mobile=False, locale='en-US', headless=False):
    br = pw.chromium.launch(headless=headless, args=ARGS)
    ctx = br.new_context(locale=locale, **(MOBILE if mobile else DESKTOP))   # fresh profile = no save, like a new player
    return br, ctx


def wait_loaded(pg, timeout=60):
    """Real-time wait until the page has settled: load event, network quiet, then 2 s. Returns seconds spent."""
    t0 = time.time()
    try: pg.wait_for_load_state('load', timeout=timeout * 1000)
    except Exception: pass
    try: pg.wait_for_load_state('networkidle', timeout=15000)
    except Exception: pass
    time.sleep(2)
    return round(time.time() - t0, 1)


def wait_visual(pg, cap=40):
    """Real-time wait for the first meaningful frame: not a flat screen and stable for ~1 s. Returns True if reached."""
    import io
    from PIL import Image, ImageChops, ImageStat
    prev, t0 = None, time.time()
    while time.time() - t0 < cap:
        im = Image.open(io.BytesIO(pg.screenshot(type='jpeg', quality=50, scale='css'))).convert('L').resize((160, 90))
        flat = ImageStat.Stat(im).stddev[0] < 12
        if prev is not None and not flat and ImageStat.Stat(ImageChops.difference(im, prev)).mean[0] < 6: return True
        prev = im; time.sleep(1)
    return False


def split_keys(k):
    """'w' / 'KeyW' / 'Space' / 'KeyW+Space' → Playwright key names."""
    out = []
    for part in k.split('+'):
        p = part.strip()
        if len(p) == 1 and p.isalpha(): p = 'Key' + p.upper()
        elif p.lower() in ('space', 'spacebar', ' '): p = 'Space'
        elif p.lower() in ('enter', 'return'): p = 'Enter'
        elif p.lower() in ('esc', 'escape'): p = 'Escape'
        elif p.lower() in ('shift', 'control', 'ctrl', 'alt', 'tab'): p = {'ctrl': 'Control'}.get(p.lower(), p.capitalize())
        elif p.lower() in ('up', 'down', 'left', 'right'): p = 'Arrow' + p.capitalize()
        out.append(p)
    return out


class Input:
    """Player input; `advance(ms)` moves game time (clock.run_for in turn mode, sleep in real time)."""
    def __init__(self, pg, ctx, mobile, advance):
        self.pg, self.mobile, self.advance = pg, mobile, advance
        self.cdp = ctx.new_cdp_session(pg) if mobile else None

    def _touch(self, kind, x=None, y=None):
        pts = [] if kind == 'touchEnd' else [{'x': x, 'y': y}]
        self.cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': pts})

    def click(self, x, y, double=False):
        if self.mobile:
            for _ in range(2 if double else 1):
                self._touch('touchStart', x, y); self.advance(60); self._touch('touchEnd')
        else:
            self.pg.mouse.click(x, y, click_count=2 if double else 1)

    def press(self, x, y, ms):
        """Hold the pointer at (x, y) for ms (charge, aim-and-release, long tap)."""
        if self.mobile:
            self._touch('touchStart', x, y); self.advance(ms); self._touch('touchEnd')
        else:
            self.pg.mouse.move(x, y); self.pg.mouse.down(); self.advance(ms); self.pg.mouse.up()

    def drag(self, x1, y1, x2, y2, ms):
        steps = max(6, int(ms / 33))
        if self.mobile: self._touch('touchStart', x1, y1)
        else: self.pg.mouse.move(x1, y1); self.pg.mouse.down()
        for i in range(1, steps + 1):
            x, y = x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps
            if self.mobile: self._touch('touchMove', x, y)
            else: self.pg.mouse.move(x, y)
            self.advance(ms / steps)
        if self.mobile: self._touch('touchEnd')
        else: self.pg.mouse.up()

    def keys(self, combo, ms):
        ks = split_keys(combo)
        for k in ks: self.pg.keyboard.down(k)
        self.advance(ms)
        for k in reversed(ks): self.pg.keyboard.up(k)

    def move(self, x, y):
        if not self.mobile: self.pg.mouse.move(x, y, steps=8)

    def wheel(self, dy):
        self.pg.mouse.wheel(0, dy)

    def type(self, text):
        self.pg.keyboard.type(text)

    def do(self, a):
        """One action in the replay format of first_minute.actions.json (superset)."""
        k = a['do']
        if k == 'click': self.click(a['x'], a['y'], a.get('double', False))
        elif k == 'press': self.press(a['x'], a['y'], a.get('ms', 400))
        elif k == 'drag': self.drag(a['x'], a['y'], a['x2'], a['y2'], a.get('ms', 400))
        elif k in ('key', 'hold'): self.keys(a['key'], a.get('ms', 120))
        elif k == 'move': self.move(a['x'], a['y'])
        elif k == 'wheel': self.wheel(a.get('dy', 300))
        elif k == 'type': self.type(a['text'])
