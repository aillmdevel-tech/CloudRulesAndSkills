export type View = { w: number; h: number; s: number; t: number; safe: number };
export type Input = { down: boolean; x: number; y: number; dx: number; dy: number };
export type Api = { sfx(f: number, t?: number, type?: OscillatorType, to?: number, vol?: number): void; action(): void; finish(win: boolean): void };
export type Concept = {
  /** сколько игровых действий до появления CTA */
  actionsForCta: number;
  reset(v: View, a: Api): void;
  press(v: View, i: Input, a: Api): void;
  release(v: View, i: Input, a: Api): void;
  update(dt: number, v: View, i: Input, a: Api): void;
  draw(g: CanvasRenderingContext2D, v: View, t: (k: string) => string): void;
};
