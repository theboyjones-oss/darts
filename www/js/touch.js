// Throwing by touch or mouse. Slow movement aims. A long, quick slide up the screen throws, and the aim is
// whatever it was when that slide began. No screen code here, so it can be tested with made-up fingers.
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const REACH = 0.15;   // how far a throwing slide has to go, as a share of the screen's height

export class Slide {
  /** h: the screen's height in pixels. aim: where the last try was pointing, if there was one. k: metres on the board per pixel. */
  constructor(t, x, y, h, k, aim = { x: 0, y: 0 }) { this.h = h; this.k = k; this.aim = { ...aim }; this.p = [{ t, x, y, ax: aim.x, ay: aim.y }]; this.go = null; }
  /** Less is asked for when the finger is already near the top and has nowhere to go. */
  get need() { return this.go ? clamp(this.go.y / this.h * 0.7, 0.08, REACH) * this.h : REACH * this.h; }
  /** 0 before the slide starts, 1 when it has gone far enough. */
  get far() { return this.go ? clamp((this.go.y - this.go.top) / this.need, 0, 1) : 0; }
  move(t, x, y) {
    const p = this.p, l = p[p.length - 1], dt = Math.max(1, t - l.t), old = p.filter(o => t - o.t >= 45).pop() || p[0], rise = (old.y - y) / Math.max(16, t - old.t) / this.h * 1000, fast = Math.hypot(x - l.x, y - l.y) / dt / this.h * 1000;
    if (this.go) {
      const g = this.go; if (y < g.top) { g.top = y; } if (rise > 0.25) g.moving = t; g.peak = Math.max(g.peak, rise);
      if (y > g.top + this.h * 0.035 || t - g.moving > 380) this.go = null;                                   // came back down, or stopped: aiming again
    } else {
      const f = fast > 1.1 ? 0 : 1; this.aim.x = clamp(this.aim.x + (x - l.x) * this.k * f, -0.28, 0.28); this.aim.y = clamp(this.aim.y - (y - l.y) * this.k * f, -0.28, 0.28);
      if (rise > 0.5) { let i = p.length - 1; /* a finger at rest sends nothing, so a long gap counts as a short one */ while (i > 0 && (p[i - 1].y - p[i].y) / clamp(p[i].t - p[i - 1].t, 1, 24) / this.h * 1000 > 0.3) i--; const s = p[i]; this.go = { y: s.y, t: s.t, top: y, moving: t, peak: rise }; this.aim = { x: s.ax, y: s.ay }; }
    }
    p.push({ t, x, y, ax: this.aim.x, ay: this.aim.y }); while (p.length > 2 && t - p[0].t > 900) p.shift();
  }
  /** Letting go. { speed } in screens a second for a throw, or { why: 'short' | 'still' }. */
  end(t) { const g = this.go; return !g || t - g.moving > 380 ? { why: 'still' } : g.y - g.top < this.need ? { why: 'short' } : { speed: g.peak }; }
}
