/** Концепция «бросок»: держи — шкала растёт, отпусти в зелёной зоне. Три броска, цель — вся башня. */
import type { Concept } from './types';
import { sprite, cover } from './sprites';
const THEME = __THEME__; declare const __THEME__: { sky: string; ground: string; hero: string; heroDark: string; danger: string; accent: string; hazard: string };
type Box = { x: number; y: number; vx: number; vy: number; a: number; va: number; fly: boolean };
let power = 0, dir = 1, hold = false, ball = { x: 0, y: 0, vx: 0, vy: 0, on: false }, boxes: Box[] = [], shots = 3, wait = 0, done = false, shake = 0;
const build = () => { boxes = []; for (let r = 0; r < 4; r++) for (let c = 0; c < 4 - (r > 2 ? 1 : 0); c++) boxes.push({ x: c - 1.5 + (r > 2 ? .5 : 0), y: r, vx: 0, vy: 0, a: 0, va: 0, fly: false }); };
export const concept: Concept = {
  actionsForCta: 1,
  reset() { power = 0; hold = false; ball.on = false; shots = 3; wait = 0; done = false; shake = 0; build(); },
  press(_v, _i, a) { if (!ball.on && shots > 0 && !done) { hold = true; power = 0; dir = 1; a.sfx(260, .08); } },
  release(v, _i, a) { if (!hold) return; hold = false; shots--; ball = { x: v.w * .16, y: v.h * .66, vx: v.w * (.5 + power * .95), vy: -v.h * (.28 + power * .5), on: true }; a.action(); a.sfx(200 + power * 500, .2, 'triangle', 700); },
  update(dt, v, _i, a) {
    if (hold) { power += dir * dt * 1.25; if (power > 1) { power = 1; dir = -1; } if (power < 0) { power = 0; dir = 1; } }
    shake = Math.max(0, shake - dt); const gy = v.h * .78, u = Math.min(v.w, v.h) * .085, cx = v.w * .74;
    if (ball.on) {
      ball.vy += v.h * 1.5 * dt; ball.x += ball.vx * dt; ball.y += ball.vy * dt;
      for (const b of boxes) { if (b.fly) continue; const bx = cx + b.x * u, by = gy - (b.y + .5) * u; if (Math.hypot(bx - ball.x, by - ball.y) < u * .95) { for (const o of boxes) { const d = Math.hypot(o.x - b.x, o.y - b.y); if (!o.fly && d < 1.2 + power) { o.fly = true; o.vx = (3 + Math.random() * 5) * u; o.vy = -(4 + Math.random() * 6) * u; o.va = (Math.random() - .5) * 14; } } shake = .25; ball.vx *= .55; a.sfx(120, .3, 'sawtooth', 40); } }
      if (ball.y > gy || ball.x > v.w * 1.1) { ball.on = false; wait = .7; }
    }
    for (const b of boxes) if (b.fly) { b.vy += 22 * u * dt; b.x += b.vx * dt / u; b.y -= b.vy * dt / u; b.a += b.va * dt; }
    for (const b of boxes) if (!b.fly && b.y > 0 && !boxes.some(o => !o.fly && Math.abs(o.x - b.x) < .7 && Math.abs(o.y - (b.y - 1)) < .2)) { b.fly = true; b.vx = (Math.random() - .3) * 2 * u; b.vy = 0; b.va = 3; }
    if (wait > 0 && (wait -= dt) <= 0) { const left = boxes.filter(b => !b.fly).length; if (!left || shots <= 0) { done = true; a.finish(left <= 4); } }
  },
  draw(g, v, t) {
    const gy = v.h * .78, s = v.s, u = Math.min(v.w, v.h) * .085, cx = v.w * .74;
    g.save(); if (shake) g.translate((Math.random() - .5) * 14, (Math.random() - .5) * 14);
    if (!cover(g, 'bg', v.w, v.h)) {
    const sky = g.createLinearGradient(0, 0, 0, gy); sky.addColorStop(0, THEME.sky); sky.addColorStop(1, '#fff3d6'); g.fillStyle = sky; g.fillRect(-20, -20, v.w + 40, v.h + 40); g.fillStyle = THEME.ground; g.fillRect(-20, gy, v.w + 40, v.h);
    }
    for (const b of boxes) { g.save(); g.translate(cx + b.x * u, gy - (b.y + .5) * u); g.rotate(b.a); if (sprite(g, 'target', 0, 0, u)) { g.restore(); continue; } g.fillStyle = THEME.hazard; g.fillRect(-u / 2, -u / 2, u, u); g.strokeStyle = '#0004'; g.lineWidth = 2 * s; g.strokeRect(-u / 2 + 2, -u / 2 + 2, u - 4, u - 4); g.restore(); }
    const x = v.w * .13, y = gy; if (!sprite(g, 'hero', x, y - 36 * s, 76 * s)) { g.fillStyle = THEME.heroDark; g.fillRect(x - 11 * s, y - 14 * s, 9 * s, 14 * s); g.fillRect(x + 2 * s, y - 14 * s, 9 * s, 14 * s); g.fillStyle = THEME.hero; g.fillRect(x - 16 * s, y - 44 * s, 32 * s, 32 * s); g.fillStyle = '#ffd9b3'; g.beginPath(); g.arc(x, y - 56 * s, 16 * s, 0, 7); g.fill(); g.fillStyle = THEME.accent; g.beginPath(); g.arc(x, y - 60 * s, 16.5 * s, 3.14, 6.28); g.fill(); }
    if (!sprite(g, 'ball', ball.on ? ball.x : x + 20 * s, ball.on ? ball.y : y - (hold ? 62 : 40) * s, 34 * s, ball.on ? v.t * 9 : 0)) { g.fillStyle = THEME.danger; g.beginPath(); ball.on ? g.arc(ball.x, ball.y, 13 * s, 0, 7) : g.arc(x + 20 * s, y - (hold ? 62 : 40) * s, 13 * s, 0, 7); g.fill(); } g.restore();
    const bw = Math.min(v.w * .7, 420), bx = (v.w - bw) / 2, by = v.safe; g.fillStyle = '#0006'; g.fillRect(bx - 3, by - 3, bw + 6, 22 * s + 6); const gr = g.createLinearGradient(bx, 0, bx + bw, 0); gr.addColorStop(0, '#e9c54a'); gr.addColorStop(.62, '#39c25a'); gr.addColorStop(.8, '#39c25a'); gr.addColorStop(1, '#e23b3b'); g.fillStyle = gr; g.fillRect(bx, by, bw, 22 * s); g.fillStyle = '#fff'; g.fillRect(bx + bw * power - 3, by - 6, 6, 22 * s + 12);
    g.textAlign = 'center'; g.font = `800 ${18 * s}px sans-serif`; g.fillStyle = THEME.danger; g.fillText('●'.repeat(shots), v.w / 2, by + 48 * s);
    if (!hold && !ball.on && shots === 3) { g.fillStyle = '#fff'; g.strokeStyle = '#1b2b3a'; g.lineWidth = 6 * s; g.lineJoin = 'round'; g.font = `900 ${30 * s}px sans-serif`; const q = t('hint2'); g.strokeText(q, v.w / 2, v.h * .4); g.fillText(q, v.w / 2, v.h * .4); }
  },
};
