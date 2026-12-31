// The rules of the board. Metres, with the bull at 0, 0.
export const ORDER = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5];
export const RAD = { bull: 0.00635, outer: 0.0159, t0: 0.099, t1: 0.107, d0: 0.162, d1: 0.17, rim: 0.2255 };
const TIMES = ['', '', 'Double ', 'Treble '];
export function hit(x, y) {
  const r = Math.hypot(x, y), i = Math.floor(((Math.atan2(x, y) * 180 / Math.PI + 369) % 360) / 18), n = ORDER[i];
  const o = (value, times, name, short, a, b) => ({ value: value * times, n: value, times, name, short, ring: [a, b], i, on: r <= RAD.rim });
  if (r <= RAD.bull) return o(25, 2, 'Bullseye', 'Bull', 0, RAD.bull);
  if (r <= RAD.outer) return o(25, 1, 'Outer bull', '25', RAD.bull, RAD.outer);
  if (r > RAD.d1) return o(0, 0, r <= RAD.rim ? 'Outside the wire' : 'Off the board', 'Miss', 0, 0);
  const t = r >= RAD.t0 && r <= RAD.t1 ? 3 : r >= RAD.d0 ? 2 : 1;
  return o(n, t, TIMES[t] + n, ' DT'[t - 1].trim() + n, ...(t === 3 ? [RAD.t0, RAD.t1] : t === 2 ? [RAD.d0, RAD.d1] : r < RAD.t0 ? [RAD.outer, RAD.t0] : [RAD.t1, RAD.d0]));
}

// Every single dart, with how awkward it is: as a set-up shot, and as the last dart on a double.
const SHOTS = [], LAST = { 20: 0, 16: 0, 18: 1, 12: 1, 10: 1, 8: 1, 14: 2, 6: 2, 4: 2, 2: 3 };
for (let n = 1; n <= 20; n++) SHOTS.push({ v: n, s: String(n), c: 1 }, { v: n * 3, s: 'T' + n, c: { 20: 0, 19: 1, 18: 2, 17: 2, 16: 3 }[n] ?? 4 }, { v: n * 2, s: 'D' + n, c: 7, d: LAST[n] ?? 4 });
SHOTS.push({ v: 25, s: '25', c: 4 }, { v: 50, s: 'Bull', c: 5, d: 5 });
const known = new Map(), worth = s => SHOTS.find(o => o.s === s).v;
/** The usual way to finish from here, such as ['T20', 'T20', 'Bull'], or null if it can't be done with these darts. */
export function checkout(left, darts = 3, double = true) {
  const key = `${left}/${darts}/${double}`; if (known.has(key)) return known.get(key);
  const end = o => double ? o.d !== undefined ? o.d : null : o.c === 7 ? null : o.c; let best = null;
  const go = (rest, k, path, cost) => { for (const o of SHOTS) { if (k === 1) { const e = end(o); if (o.v === rest && e !== null && (!best || cost + e < best.cost)) best = { cost: cost + e, path: [...path].sort((p, q) => worth(q) - worth(p)).concat(o.s) }; } else if (o.v < rest) go(rest - o.v, k - 1, [...path, o.s], cost + o.c); } };
  if (left > 0 && left <= (double ? 170 : 180)) for (let k = 1; k <= darts && !best; k++) go(left, k, [], 0);
  known.set(key, best && best.path); return best && best.path;
}

/** Three darts at a time. Practice adds up what you score; 301 and 501 count down to exactly nothing. */
export class Match {
  constructor(kind, double = true) { this.kind = kind; this.down = kind !== 'free'; this.double = double; this.left = this.start = this.down ? +kind : 0; this.total = 0; this.darts = 0; this.visits = 0; this.best = 0; this.visit = []; this.over = this.ended = false; }
  get sum() { return this.visit.reduce((a, h) => a + h.value, 0); }
  /** How to finish with the darts still in hand, or null. */
  get out() { return this.down && !this.ended && this.visit.length < 3 ? checkout(this.left, 3 - this.visit.length, this.double) : null; }
  add(h) {
    this.visit.push(h); this.darts++; const r = { end: this.visit.length === 3, bust: false, won: false, sum: this.sum };
    if (this.down) {
      this.left -= h.value; const good = !this.double || h.times === 2;
      if (this.left < 0 || (this.double && this.left === 1) || (!this.left && !good)) { this.left = this.start; r.bust = r.end = true; } else if (!this.left) r.won = r.end = this.over = true;
    }
    if (r.end && !r.bust) { this.best = Math.max(this.best, r.sum); this.total += r.sum; }
    this.ended = r.end; return r;
  }
  next() { this.visit = []; this.ended = false; this.visits++; this.start = this.left; }
}
