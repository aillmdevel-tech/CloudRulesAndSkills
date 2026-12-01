/** Концепция «уворот»: веди героя пальцем, уходи от падающих бедствий 12 секунд. */
import type { Concept } from './types';
import { sprite, cover } from './sprites';
const THEME = __THEME__; declare const __THEME__: { sky: string; ground: string; hero: string; heroDark: string; danger: string; accent: string; hazard: string };
type Rock = { x: number; y: number; r: number; vy: number; warn: number };
let hx = .5, tx = .5, rocks: Rock[] = [], boom: { x: number; y: number; t: number }[] = [], time = 0, next = 0, hp = 3, started = false, hurt = 0, dodged = 0, done = false, bob = 0;
const DUR = 12;
/** Какой спрайт падает: концепция pick подставляет выбранную идею. */
export const skin = { hazard: 'hazard' };
export const concept: Concept = {
  actionsForCta: 4,
  reset() { hx = tx = .5; rocks = []; boom = []; time = 0; next = .3; hp = 3; started = false; hurt = 0; dodged = 0; done = false; },
  press(v, i, a) { if (!started) { started = true; a.sfx(440, .1); } tx = i.x / v.w; },
  release() { },
  update(dt, v, i, a) {
    if (!started || done) { bob += dt; return; }
    if (i.down) tx = i.x / v.w;
    const before = hx; hx += (Math.min(.94, Math.max(.06, tx)) - hx) * Math.min(1, dt * 9); bob += dt * (3 + Math.abs(hx - before) * 600);
    time += dt; hurt = Math.max(0, hurt - dt); next -= dt;
    if (next <= 0) { next = Math.max(.32, .85 - time * .045); const x = Math.random() < .55 ? hx + (Math.random() - .5) * .16 : Math.random(); rocks.push({ x: Math.min(.95, Math.max(.05, x)), y: -.1, r: 15 + Math.random() * 13, vy: .95 + time * .05, warn: .45 }); }
    for (const r of rocks) {
      if (r.warn > 0) { r.warn -= dt; continue; }
      r.y += r.vy * dt;
      if (r.y > .68) {
        const hit = Math.abs(r.x - hx) * v.w < (r.r + 16) * v.s; boom.push({ x: r.x, y: .7, t: 0 }); r.y = 9;
        if (hit && !hurt) { hp--; hurt = .9; a.sfx(160, .25, 'sawtooth', 50); if (hp <= 0) { done = true; a.finish(false); } }
        else { dodged++; a.action(); a.sfx(90, .1, 'square', 45, .07); }
      }
    }
    rocks = rocks.filter(r => r.y < 2); for (const b of boom) b.t += dt; boom = boom.filter(b => b.t < .4);
    if (!done && time >= DUR) { done = true; a.finish(true); }
  },
  draw(g, v, t) {
    const gy = v.h * .7, s = v.s;
    g.save(); if (hurt > .6) g.translate((Math.random() - .5) * 10, (Math.random() - .5) * 10);
    if (!cover(g, 'bg', v.w, v.h)) {
    const sky = g.createLinearGradient(0, 0, 0, gy); sky.addColorStop(0, THEME.sky); sky.addColorStop(1, '#fff3d6'); g.fillStyle = sky; g.fillRect(-20, -20, v.w + 40, v.h + 40);
    g.fillStyle = THEME.ground; g.beginPath(); g.moveTo(-20, gy); for (let x = -20; x <= v.w + 20; x += 24) g.lineTo(x, gy + Math.sin(x * .03) * 5 * s); g.lineTo(v.w + 20, v.h + 20); g.lineTo(-20, v.h + 20); g.fill();
    g.fillStyle = '#0000001c'; g.fillRect(-20, gy + 22 * s, v.w + 40, v.h);
    }
    for (const r of rocks) {
      const x = r.x * v.w;
      g.fillStyle = r.warn > 0 ? `rgba(255,60,40,${.25 + .25 * Math.sin(r.warn * 40)})` : 'rgba(255,60,40,.3)'; g.beginPath(); g.ellipse(x, gy + 12 * s, r.r * s * 1.3, r.r * s * .4, 0, 0, 7); g.fill();
      if (r.warn > 0) continue;
      const y = r.y * v.h; g.fillStyle = THEME.danger; g.globalAlpha = .5; g.beginPath(); g.moveTo(x - r.r * s * .8, y); g.lineTo(x, y - r.r * s * 4); g.lineTo(x + r.r * s * .8, y); g.fill(); g.globalAlpha = 1;
      if (!sprite(g, skin.hazard, x, y, r.r * s * 3, y * .006)) { g.fillStyle = THEME.hazard; g.beginPath(); for (let k = 0; k < 8; k++) { const q = k / 8 * 6.283 + y * .01, R = r.r * s * (k % 2 ? 1 : .82); g.lineTo(x + Math.cos(q) * R, y + Math.sin(q) * R); } g.fill(); }
    }
    for (const b of boom) { g.strokeStyle = THEME.accent; g.globalAlpha = 1 - b.t / .4; g.lineWidth = 6 * s; g.beginPath(); g.arc(b.x * v.w, gy + 8 * s, b.t * 170 * s, 0, 7); g.stroke(); g.globalAlpha = 1; }
    const x = hx * v.w, hop = Math.abs(Math.sin(bob * 2)) * 6 * s, y = gy - 6 * s - hop;
    g.fillStyle = '#0003'; g.beginPath(); g.ellipse(x, gy + 8 * s, 20 * s, 6 * s, 0, 0, 7); g.fill();
    if ((!hurt || Math.sin(v.t * 40) > 0) && !sprite(g, 'hero', x, y - 34 * s, 70 * s, Math.sin(bob * 2) * .06)) {
      g.fillStyle = THEME.heroDark; g.fillRect(x - 11 * s, y - 10 * s, 9 * s, 14 * s); g.fillRect(x + 2 * s, y - 10 * s, 9 * s, 14 * s);
      g.fillStyle = THEME.hero; g.beginPath(); g.roundRect ? g.roundRect(x - 16 * s, y - 40 * s, 32 * s, 32 * s, 9 * s) : g.rect(x - 16 * s, y - 40 * s, 32 * s, 32 * s); g.fill();
      g.fillStyle = '#ffd9b3'; g.beginPath(); g.arc(x, y - 52 * s, 16 * s, 0, 7); g.fill(); g.fillStyle = THEME.accent; g.beginPath(); g.arc(x, y - 56 * s, 16.5 * s, 3.14, 6.28); g.fill(); g.fillRect(x - 2 * s, y - 58 * s, 24 * s, 5 * s);
      g.fillStyle = '#222'; g.beginPath(); g.arc(x - 5 * s, y - 50 * s, 2.4 * s, 0, 7); g.arc(x + 6 * s, y - 50 * s, 2.4 * s, 0, 7); g.fill();
    }
    g.restore();
    const bw = Math.min(v.w * .6, 420), bx = (v.w - bw) / 2, by = v.safe; g.fillStyle = '#0005'; g.fillRect(bx - 3, by - 3, bw + 6, 18 * s + 6); g.fillStyle = THEME.accent; g.fillRect(bx, by, bw * Math.min(1, time / DUR), 18 * s);
    g.textAlign = 'center'; g.font = `800 ${20 * s}px sans-serif`; g.fillStyle = '#e02d2d'; g.fillText('♥'.repeat(Math.max(0, hp)), v.w / 2, by + 44 * s);
    if (!started) { g.fillStyle = '#fff'; g.strokeStyle = '#1b2b3a'; g.lineWidth = 6 * s; g.lineJoin = 'round'; g.font = `900 ${30 * s}px sans-serif`; const q = t('hint'); g.strokeText(q, v.w / 2, v.h * .42); g.fillText(q, v.w / 2, v.h * .42); const px = v.w / 2 + Math.sin(v.t * 3) * 70 * s; g.beginPath(); g.arc(px, v.h * .9 - v.safe * .4, 18 * s, 0, 7); g.fillStyle = '#ffffffcc'; g.fill(); g.stroke(); }
  },
};
