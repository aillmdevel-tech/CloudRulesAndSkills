"""Phone performance profile (GameFactory/DESIGN/PERFORMANCE.md, gate G3/G5). Measures, never guesses.
Usage (project): python3 tools/perf_phone.py [--url URL] [--no-build] [--cpu 4] [--secs 8] [--start "JS"] [--label match]
  --start: JS run once the game is ready to reach the scene to measure (e.g. "window.__game.start()"); several runs
  with different --start/--label profile lobby, match, the heaviest event. Project budget override: tools/perf.budget.json.
Contract: window.__game.renderer (THREE.WebGLRenderer) and window.__game.ready (or funnel first_frame).
Output: tools/out/perf/<label>.json + a verdict table; exit 1 when a budget line fails.
Emulation (844x390 @DPR 3, touch, CDP CPU throttle) is a proxy: the real phone (LAN link / adb + chrome://inspect) is still
required for G3 and G5 — write both results into docs/GAME_DESIGN.md «Бюджет»."""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib'))
from harness import ROOT, Server, build, sync_playwright

BUDGET = {  # DESIGN/PERFORMANCE.md «Бюджет телефона по умолчанию»
    'fps_p50_min': 50, 'frame_p95_ms_max': 33.3, 'long_frames_max': 2,      # long frame = > 100 ms
    'calls_max': 150, 'tris_max': 300_000, 'textures_max': 120, 'programs_max': 60,
    'heap_mb_max': 300, 'render_scale_min': 1.25,                           # drawing buffer px / CSS px
    'first_load_mb_max': 10, 'requests_before_play_max': 150,
}
ap = argparse.ArgumentParser()
ap.add_argument('--url'); ap.add_argument('--no-build', action='store_true'); ap.add_argument('--dev', action='store_true')
ap.add_argument('--cpu', type=float, default=4); ap.add_argument('--secs', type=float, default=8)
ap.add_argument('--start', default=''); ap.add_argument('--label', default='scene')
ap.add_argument('--w', type=int, default=844); ap.add_argument('--h', type=int, default=390); ap.add_argument('--dpr', type=float, default=3)
a = ap.parse_args()
bp = os.path.join(ROOT, 'tools', 'perf.budget.json')
if os.path.exists(bp): BUDGET.update(json.load(open(bp)))
out = os.path.join(ROOT, 'tools', 'out', 'perf'); os.makedirs(out, exist_ok=True)
if not a.url and not a.dev and not a.no_build: build()

MEASURE = r"""async (secs) => {
  const g = window.__game, R = g && g.renderer;
  const loaf = []; let po;
  try { po = new PerformanceObserver((l) => { for (const e of l.getEntries()) if (e.duration > 100) loaf.push({ t: +(e.startTime / 1000).toFixed(2), ms: Math.round(e.duration),
    scripts: (e.scripts || []).slice(0, 3).map((x) => `${x.sourceFunctionName || x.invoker} ${(x.sourceURL || '').split('/').pop()} ${Math.round(x.duration)}ms`) }); });
    po.observe({ type: 'long-animation-frame' }); } catch (e) {}
  const fr = []; let last = performance.now(); const t0 = last;
  await new Promise((d) => { const f = () => { const n = performance.now(); fr.push(n - last); last = n; n - t0 < secs * 1000 ? requestAnimationFrame(f) : d(); }; requestAnimationFrame(f); });
  po && po.disconnect();
  let info = null;
  if (R) { const ar = R.info.autoReset; R.info.autoReset = false; R.info.reset();
    await new Promise((d) => requestAnimationFrame(() => requestAnimationFrame(() => d())));
    info = { calls: R.info.render.calls, tris: R.info.render.triangles, geometries: R.info.memory.geometries, textures: R.info.memory.textures,
      programs: (R.info.programs || []).length }; R.info.autoReset = ar; }
  const s = [...fr].sort((x, y) => x - y), q = (p) => +s[Math.min(s.length - 1, Math.floor(s.length * p))].toFixed(1);
  const cv = R ? R.domElement : document.querySelector('canvas');
  const css = cv ? cv.getBoundingClientRect() : { width: 1, height: 1 };
  const res = performance.getEntriesByType('resource'), nav = performance.getEntriesByType('navigation')[0];
  const bytes = res.reduce((n, r) => n + (r.transferSize || r.encodedBodySize || 0), nav ? nav.transferSize || 0 : 0);
  return { fps: +(fr.length / secs).toFixed(1), p50: q(0.5), p95: q(0.95), p99: q(0.99), max: +s[s.length - 1].toFixed(1),
    long: fr.filter((x) => x > 100).length, loaf: loaf.slice(0, 8), info,
    heapMB: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null,
    canvas: cv ? `${cv.width}x${cv.height}` : null, renderScale: cv ? +(cv.width / css.width).toFixed(2) : null, dpr: devicePixelRatio,
    loadMB: +(bytes / 1048576).toFixed(1), requests: res.length };
}"""


def go(url):
    with sync_playwright() as pw:
        br = pw.chromium.launch(headless=True, args=['--enable-gpu', '--ignore-gpu-blocklist', '--enable-precise-memory-info', '--mute-audio'])
        ctx = br.new_context(viewport={'width': a.w, 'height': a.h}, device_scale_factor=a.dpr, is_mobile=True, has_touch=True)
        pg = ctx.new_page(); errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        t0 = time.time(); pg.goto(url)
        pg.wait_for_function('(window.__GAME__ && window.__GAME__.ready) || (window.__game && (window.__game.ready || (window.__game.funnel && window.__game.funnel.has("first_frame"))))', timeout=180000)
        ready_s = round(time.time() - t0, 1)
        cdp = ctx.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate', {'rate': a.cpu})
        if a.start: pg.evaluate(f'() => {{ {a.start} }}'); time.sleep(2)
        r = pg.evaluate(MEASURE, a.secs); r['ready_s'] = ready_s; r['errors'] = errors[:5]
        br.close(); return r


r = go(a.url) if a.url else None
if r is None:
    with Server(dev=a.dev) as srv: r = go(srv.url)
B, i = BUDGET, r.get('info') or {}
rows = [('fps p50', r['fps'], B['fps_p50_min'], r['fps'] >= B['fps_p50_min']),
        ('frame p95 ms', r['p95'], B['frame_p95_ms_max'], r['p95'] <= B['frame_p95_ms_max']),
        ('frames >100 ms', r['long'], B['long_frames_max'], r['long'] <= B['long_frames_max']),
        ('draw calls', i.get('calls'), B['calls_max'], i.get('calls') is not None and i['calls'] <= B['calls_max']),
        ('triangles', i.get('tris'), B['tris_max'], i.get('tris') is not None and i['tris'] <= B['tris_max']),
        ('textures', i.get('textures'), B['textures_max'], i.get('textures') is None or i['textures'] <= B['textures_max']),
        ('shader programs', i.get('programs'), B['programs_max'], i.get('programs') is None or i['programs'] <= B['programs_max']),
        ('JS heap MB', r['heapMB'], B['heap_mb_max'], r['heapMB'] is None or r['heapMB'] <= B['heap_mb_max']),
        ('render scale', r['renderScale'], B['render_scale_min'], r['renderScale'] is not None and r['renderScale'] >= B['render_scale_min']),
        ('loaded MB', r['loadMB'], B['first_load_mb_max'], r['loadMB'] <= B['first_load_mb_max']),
        ('requests', r['requests'], B['requests_before_play_max'], r['requests'] <= B['requests_before_play_max'])]
r['verdict'] = [{'line': n, 'value': v, 'limit': l, 'ok': ok} for n, v, l, ok in rows]
r.update(label=a.label, cpu=a.cpu, viewport=f'{a.w}x{a.h}@{a.dpr}', date=time.strftime('%Y-%m-%d %H:%M'))
json.dump(r, open(os.path.join(out, f'{a.label}.json'), 'w'), indent=1, ensure_ascii=False)
print(f"perf [{a.label}] {r['viewport']} CPU×{a.cpu} · ready {r['ready_s']} s · canvas {r['canvas']} · errors {len(r['errors'])}")
for n, v, l, ok in rows: print(f"  {'PASS' if ok else 'FAIL'} {n:16s} {v} (limit {l})")
for x in r['loaf'][:5]: print('  long frame', x)
fail = not all(ok for *_, ok in rows)
print('VERDICT:', 'FAIL — find the cause with a profile (PERFORMANCE.md «Алгоритм»), not by lowering resolution' if fail else 'PASS (emulation) — confirm on the real phone')
sys.exit(1 if fail else 0)
