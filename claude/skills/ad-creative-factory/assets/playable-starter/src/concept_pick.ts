/** Концепция «выбор»: 1 тап — выбери идею из трёх, потом выживи в ней (уворот с предметом выбранной идеи). */
import type { Concept } from './types';
import { sprite, cover } from './sprites';
import { concept as dodge, skin } from './concept_dodge';
const THEME = __THEME__; declare const __THEME__: { accent: string };
const N = 3, COL = ['#ff8a3d', '#3d6bff', '#a04dff'];
let picked = -1, flash = 0;
/** Ряд карточек в любой ориентации: тап в любой точке экрана выбирает ближайшую по X. */
const box = (v: { w: number; h: number; s: number }) => { const g = 12 * v.s, w = Math.min((v.w - g * (N + 1)) / N, 150 * v.s), x0 = (v.w - (w * N + g * (N - 1))) / 2; return { g, w, h: w * 1.3, x0, y: v.h * .5 - w * .65 }; };
export const concept: Concept = {
  actionsForCta: 4,
  reset(v, a) { picked = -1; flash = 0; dodge.reset(v, a); },
  press(v, i, a) {
    if (picked >= 0) { if (flash <= 0) dodge.press(v, i, a); return; }
    const b = box(v); picked = Math.max(0, Math.min(N - 1, Math.floor((i.x - b.x0 + b.g / 2) / (b.w + b.g))));
    const fall = 'fall' + (picked + 1); skin.hazard = ((window as any).__A || {})[fall] ? fall : 'idea' + (picked + 1); // fallN — падающий предмет, если он не совпадает с картинкой идеи flash = .9; a.action(); a.sfx(330, .35, 'triangle', 880);
  },
  release(v, i, a) { if (picked >= 0 && flash <= 0) dodge.release(v, i, a); },
  update(dt, v, i, a) {
    if (picked < 0) return;
    if (flash > 0) { flash -= dt; if (flash <= 0) dodge.press(v, { ...i, x: v.w / 2 }, a); return; }
    dodge.update(dt, v, i, a);
  },
  draw(g, v, t) {
    if (picked >= 0 && flash <= 0) { dodge.draw(g, v, t); return; }
    const s = v.s; if (!cover(g, 'bg', v.w, v.h)) { g.fillStyle = '#6cc6ee'; g.fillRect(0, 0, v.w, v.h); }
    g.fillStyle = '#0b1b2e66'; g.fillRect(0, 0, v.w, v.h); g.textAlign = 'center'; g.lineJoin = 'round';
    const text = (q: string, x: number, y: number, z: number, m: number) => { do { g.font = `900 ${z}px sans-serif`; } while (g.measureText(q).width > m && (z -= 1) > 9); g.strokeStyle = '#1b2b3a'; g.lineWidth = z * .22; g.strokeText(q, x, y); g.fillStyle = '#fff'; g.fillText(q, x, y); };
    if (picked >= 0) { const k = 1 + .35 * Math.sin((.9 - flash) * 9) * flash; sprite(g, 'idea' + (picked + 1), v.w / 2, v.h * .5, 190 * s * k, Math.sin(v.t * 30) * .05); text(t('idea' + (picked + 1)) + '!', v.w / 2, v.h * .5 - 120 * s, 46 * s, v.w * .9); return; }
    const b = box(v); text(t('pick'), v.w / 2, b.y - 34 * s, 32 * s, v.w * .92);
    for (let n = 0; n < N; n++) {
      const x = b.x0 + n * (b.w + b.g), y = b.y + Math.sin(v.t * 3 + n) * 5 * s;
      g.fillStyle = '#0005'; g.fillRect(x, y + 6 * s, b.w, b.h); g.fillStyle = COL[n]; g.fillRect(x, y, b.w, b.h); g.strokeStyle = '#fff'; g.lineWidth = 4 * s; g.strokeRect(x, y, b.w, b.h);
      sprite(g, 'idea' + (n + 1), x + b.w / 2, y + b.h * .42, b.w * .72); text(t('idea' + (n + 1)), x + b.w / 2, y + b.h * .9, 20 * s, b.w * .9);
    }
    const cyc = v.t * .9 % N, px = b.x0 + Math.floor(cyc) * (b.w + b.g) + b.w / 2, py = b.y + b.h + 34 * s - Math.abs(Math.sin(v.t * 5)) * 10 * s;
    g.fillStyle = THEME.accent; g.beginPath(); g.moveTo(px, py - 18 * s); g.lineTo(px + 14 * s, py + 8 * s); g.lineTo(px - 14 * s, py + 8 * s); g.fill();
  },
};
