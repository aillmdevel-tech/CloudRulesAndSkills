/** Каркас: canvas, ориентации, цикл с паузой, сцены start → play → end, CTA. Механика — в concepts/*. */
import { start, onVisible, markInteraction, markPlayed, cta } from './ad';
import { unlock, beep } from './audio';
import { t } from './i18n';
import { concept, type Input, type View } from './concept';

const cv = document.getElementById('c') as HTMLCanvasElement;
const btn = document.getElementById('cta') as HTMLButtonElement;
const end = document.getElementById('end') as HTMLDivElement;
const again = document.getElementById('again') as HTMLButtonElement;
const fallback = document.getElementById('fb') as HTMLDivElement;
const g = cv.getContext('2d');
btn.textContent = t('cta'); again.textContent = t('again');
document.getElementById('title')!.textContent = __TITLE__;
declare const __TITLE__: string;

const v: View = { w: 0, h: 0, s: 1, t: 0, safe: 0 };
const inp: Input = { down: false, x: 0, y: 0, dx: 0, dy: 0 };
let on = false, last = 0, over = false, actions = 0, dead = !g;

function size() {
  const d = Math.min(window.devicePixelRatio || 1, 2);
  v.w = innerWidth; v.h = innerHeight; v.s = Math.min(v.w, v.h) / 400; v.safe = v.h * .12; // верх и низ заняты кнопками сети
  cv.width = v.w * d; cv.height = v.h * d; g?.setTransform(d, 0, 0, d, 0, 0);
}
addEventListener('resize', size); addEventListener('orientationchange', size); size();

const api = {
  sfx: beep,
  action() { actions++; if (actions >= concept.actionsForCta) { markPlayed(); btn.classList.add('on'); } },
  finish(win: boolean) {
    if (over) return; over = true; markPlayed();
    document.getElementById('res')!.textContent = t(win ? 'win' : 'lose');
    end.classList.add('on'); btn.classList.add('on', 'big');
    beep(win ? 520 : 220, .5, 'triangle', win ? 1040 : 90);
  },
};
concept.reset(v, api);

const pos = (e: PointerEvent) => { inp.x = e.clientX; inp.y = e.clientY; };
cv.addEventListener('pointerdown', e => { markInteraction(); unlock(); pos(e); inp.down = true; inp.dx = inp.dy = 0; if (!over) concept.press(v, inp, api); });
cv.addEventListener('pointermove', e => { if (!inp.down) return; inp.dx += e.clientX - inp.x; inp.dy += e.clientY - inp.y; pos(e); });
const up = (e: PointerEvent) => { if (!inp.down) return; inp.down = false; if (!over) concept.release(v, inp, api); };
cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
btn.addEventListener('click', () => { markInteraction(); cta(); });
again.addEventListener('click', () => { markInteraction(); unlock(); over = false; end.classList.remove('on'); btn.classList.remove('big'); concept.reset(v, api); });

function frame(now: number) {
  if (!on || dead) return;
  const dt = Math.min((now - last) / 1000, .05); last = now; v.t += dt;
  try { concept.update(dt, v, inp, api); concept.draw(g!, v, t); } catch (e) { fail(); return; }
  (window as any).__frames = ((window as any).__frames || 0) + 1;
  requestAnimationFrame(frame);
}
/** Нет canvas или сбой отрисовки: статичная карточка с CTA вместо пустого экрана. */
function fail() { dead = true; fallback.classList.add('on'); btn.classList.add('on', 'big'); markPlayed(); }
cv.addEventListener('contextlost', fail);
if (dead) fail();
onVisible(x => { if (x && !on) { on = true; last = performance.now(); requestAnimationFrame(frame); } else if (!x) { on = false; inp.down = false; } });
(window as any).__pl = { get on() { return on; }, get over() { return over; }, get actions() { return actions; } };
start();
