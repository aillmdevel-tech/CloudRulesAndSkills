/** Короткие синтезированные звуки на WebAudio (уважает mute-переключатель iOS), без файлов. */
import { hasInteracted, onVisible } from './ad';
let ctx: AudioContext | null = null;
const C = () => (window.AudioContext || (window as any).webkitAudioContext) as typeof AudioContext | undefined;
export function unlock() { const K = C(); if (!ctx && K && hasInteracted()) ctx = new K(); ctx?.resume?.(); }
onVisible(on => { if (ctx) on ? ctx.resume() : ctx.suspend(); });
export function beep(f: number, t = .12, type: OscillatorType = 'triangle', to = f, vol = .18) {
  if (!ctx || ctx.state !== 'running') return;
  const o = ctx.createOscillator(), g = ctx.createGain(), n = ctx.currentTime;
  o.type = type; o.frequency.setValueAtTime(f, n); o.frequency.exponentialRampToValueAtTime(Math.max(30, to), n + t);
  g.gain.setValueAtTime(vol, n); g.gain.exponentialRampToValueAtTime(.001, n + t);
  o.connect(g).connect(ctx.destination); o.start(n); o.stop(n + t);
}
