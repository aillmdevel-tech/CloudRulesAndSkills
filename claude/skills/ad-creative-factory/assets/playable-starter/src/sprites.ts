/** Спрайты игры из config.assets (data URI в window.__A). Нет спрайта — рисуется заглушка. */
const A: Record<string, string> = (window as any).__A || {};
const im: Record<string, HTMLImageElement> = {};
for (const k in A) { im[k] = new Image(); im[k].src = A[k]; }
/** Спрайт по центру (x,y) шириной w; false, если его нет или он ещё не загрузился. */
export function sprite(g: CanvasRenderingContext2D, k: string, x: number, y: number, w: number, rot = 0): boolean {
  const i = im[k]; if (!i || !i.complete || !i.naturalWidth) return false;
  const h = w * i.naturalHeight / i.naturalWidth; g.save(); g.translate(x, y); if (rot) g.rotate(rot); g.drawImage(i, -w / 2, -h / 2, w, h); g.restore(); return true;
}
/** Фон на весь экран с кадрированием. */
export function cover(g: CanvasRenderingContext2D, k: string, w: number, h: number): boolean {
  const i = im[k]; if (!i || !i.complete || !i.naturalWidth) return false;
  const s = Math.max(w / i.naturalWidth, h / i.naturalHeight), a = i.naturalWidth * s, b = i.naturalHeight * s; g.drawImage(i, (w - a) / 2, h - b, a, b); return true;
}
