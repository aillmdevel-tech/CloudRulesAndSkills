// Virtual game time for turn-based playtests. Off: everything is real. On: the game gets rAF callbacks, timers and
// performance.now / Date.now only while a time budget is left (__vclock.add(ms)); between turns it is frozen on its
// last rendered frame. Real browser frames keep running, so WebGL presents normally (Playwright's clock breaks that).
(() => {
  if (window.__vclock) return;
  const rRAF = window.requestAnimationFrame.bind(window), rCAF = window.cancelAnimationFrame.bind(window);
  const rNow = performance.now.bind(performance), rDateNow = Date.now;
  const rST = window.setTimeout.bind(window), rCT = window.clearTimeout.bind(window);
  const rSI = window.setInterval.bind(window), rCI = window.clearInterval.bind(window);
  const V = window.__vclock = { on: false, vt: 0, budget: 0, dateOff: 0, frames: 0 };
  const cbs = new Map(), timers = new Map();
  let nid = 1, tid = 1e9, lastReal = rNow();

  performance.now = () => (V.on ? V.vt : rNow());
  Date.now = () => (V.on ? V.vt + V.dateOff : rDateNow());
  window.requestAnimationFrame = cb => { const i = nid++; cbs.set(i, cb); return i; };
  window.cancelAnimationFrame = i => { cbs.delete(i); };
  window.setTimeout = (fn, ms = 0, ...args) => {
    if (!V.on || ms <= 4) return rST(fn, ms, ...args);   // microtask-like timers stay real so async code never stalls
    const i = tid++; timers.set(i, { due: V.vt + ms, fn, args }); return i;
  };
  window.setInterval = (fn, ms = 0, ...args) => {
    if (!V.on || ms <= 4) return rSI(fn, ms, ...args);
    const i = tid++; timers.set(i, { due: V.vt + ms, fn, args, every: ms }); return i;
  };
  window.clearTimeout = i => { if (i >= 1e9) timers.delete(i); else rCT(i); };
  window.clearInterval = i => { if (i >= 1e9) timers.delete(i); else rCI(i); };

  const flush = ts => { const run = [...cbs]; cbs.clear(); for (const [, cb] of run) { try { cb(ts); } catch (e) { console.error(e); } } };
  const fire = () => {
    for (const [i, t] of [...timers].sort((a, b) => a[1].due - b[1].due)) {
      if (t.due > V.vt) continue;
      if (t.every) t.due += Math.max(t.every, 1); else timers.delete(i);
      const f = typeof t.fn === 'function' ? t.fn : () => (0, eval)(t.fn);
      try { f(...t.args); } catch (e) { console.error(e); }
    }
  };
  const pump = () => {
    const now = rNow(), dt = Math.min(now - lastReal, 50); lastReal = now;
    if (!V.on) flush(now);
    else if (V.budget > 0) {
      const step = Math.min(Math.max(dt, 1), V.budget);
      V.vt += step; V.budget -= step; V.frames++;
      fire(); flush(V.vt);
    }
    rRAF(pump);
  };
  rRAF(pump);
  V.enable = () => { if (!V.on) { V.vt = rNow(); V.dateOff = rDateNow() - V.vt; V.on = true; } };
  V.add = ms => { V.budget += ms; };
})();
