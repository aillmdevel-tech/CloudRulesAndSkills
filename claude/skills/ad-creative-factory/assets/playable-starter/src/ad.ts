/** Слой рекламной сети: показ, пауза, звук, CTA. Игра ничего не знает о MRAID. */
declare const __NETWORK__: 'google' | 'unity' | 'applovin' | 'preview';
declare const __STORE_ANDROID__: string;
declare const __STORE_IOS__: string;
type Mraid = { getState(): string; isViewable(): boolean; open(u: string): void; addEventListener(e: string, f: (v?: any) => void): void };
type W = Window & { mraid?: Mraid; ExitApi?: { exit(): void } };
const w = window as W;

const subs: ((on: boolean) => void)[] = [];
let visible = false, interacted = false, played = false, leaving = false;

export const onVisible = (f: (on: boolean) => void) => { subs.push(f); f(visible); };
const set = (on: boolean) => { if (on === visible) return; visible = on; subs.forEach(f => f(on)); };

/** Первое осознанное касание: только после него звук и таймеры. */
export const markInteraction = () => { interacted = true; };
export const hasInteracted = () => interacted;
/** Игрок совершил игровое действие: CTA может открывать магазин. */
export const markPlayed = () => { played = true; };

export function start() {
  const doc = () => !document.hidden;
  const m = w.mraid;
  if (m && (__NETWORK__ === 'unity' || __NETWORK__ === 'applovin')) {
    const ready = () => {
      m.addEventListener('viewableChange', (v: boolean) => set(!!v && doc()));
      set(m.isViewable() && doc());
      document.addEventListener('visibilitychange', () => set(m.isViewable() && doc()));
    };
    if (m.getState() === 'loading') m.addEventListener('ready', ready); else ready();
  } else {
    set(doc());
    document.addEventListener('visibilitychange', () => set(doc()));
  }
}

/** Переход в магазин: только из нажатия игрока на CTA и только после игрового действия. */
export function cta() {
  if (!interacted || !played || leaving) return;
  leaving = true; setTimeout(() => { leaving = false; }, 1500);
  const url = /android/i.test(navigator.userAgent) || !__STORE_IOS__ ? __STORE_ANDROID__ : __STORE_IOS__;
  if (__NETWORK__ === 'google') { w.ExitApi?.exit(); return; }
  if (w.mraid && w.mraid.getState() !== 'loading') { w.mraid.open(url); return; }
  if (__NETWORK__ === 'preview') document.dispatchEvent(new CustomEvent('preview-cta', { detail: url }));
}
