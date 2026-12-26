// Turns 21 hand points into simple numbers, then into: dart taken, aim, throw.
// No screen or camera code, so it can be tested with made-up hands.

const PALM = [0, 1, 5, 9, 13, 17];
export const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const median = a => { const s = [...a].sort((x, y) => x - y); return s.length ? s[s.length >> 1] : 0; };
export const focal = (w, h) => 0.77 * Math.max(w, h);
const step = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

/** One tracker result, with points as shares of the whole camera picture. Distances come out in rough metres. */
export function measure(hand, w, h) {
  const W = hand.w, P = hand.p;
  const d = (a, b) => Math.hypot(W[a][0] - W[b][0], W[a][1] - W[b][1], W[a][2] - W[b][2]);
  // Closed, from 0 to 1: fingers hooked or balled up...
  const s = [5, 9, 13].map(k => d(k, k + 3) / (d(k, k + 1) + d(k + 1, k + 2) + d(k + 2, k + 3) + 1e-6)).sort((a, b) => a - b);
  const curl = clamp((0.9 - (s[0] + s[1]) / 2) / 0.35, 0, 1);
  // ...or thumb and fingertip together, the way you hold a dart.
  const pinch = clamp((0.62 - Math.min(d(4, 8), d(4, 12)) / (d(0, 9) + 1e-6)) / 0.34, 0, 1);
  // Compare the palm on screen with the same palm in 3D seen from the same side, so turning the wrist hardly changes the distance.
  let a = 0, b = 0;
  for (let i = 0; i < PALM.length; i++) for (let j = i + 1; j < PALM.length; j++) {
    const p = PALM[i], q = PALM[j];
    a += ((P[p][0] - P[q][0]) * w) ** 2 + ((P[p][1] - P[q][1]) * h) ** 2;
    b += (W[p][0] - W[q][0]) ** 2 + (W[p][1] - W[q][1]) ** 2;
  }
  const z = focal(w, h) * Math.sqrt(b / (a + 1e-6));
  let x = 0, y = 0; for (const k of PALM) { x += P[k][0]; y += P[k][1]; }
  // Hanging: knuckles below the wrist. A hand resting at your side is not holding a dart.
  const hang = (P[9][1] - P[0][1]) * h / (0.09 * focal(w, h) / z);
  return { closed: Math.max(curl, pinch), z, x: x / PALM.length, y: y / PALM.length, hang, w, h };
}

/** Steady when the hand is still, quick when it moves (a "one euro" filter). */
export class Smooth {
  constructor(min = 1.6, beta = 14) { this.min = min; this.beta = beta; this.v = null; this.d = 0; this.t = 0; }
  reset() { this.v = null; this.d = 0; }
  push(x, t) {
    if (this.v === null) { this.v = x; this.t = t; return x; }
    const dt = clamp((t - this.t) / 1000, 0.004, 0.2); this.t = t;
    const k = c => 1 - Math.exp(-2 * Math.PI * c * dt);
    this.d += ((x - this.v) / dt - this.d) * k(1.5);
    this.v += (x - this.v) * k(this.min + this.beta * Math.abs(this.d));
    return this.v;
  }
}

/** How far the hand must open, as a share of how closed it was, before the dart goes. */
export const FEEL = { light: 0.64, normal: 0.5, firm: 0.34 };
/** Board metres moved for each metre the hand moves. */
export const SPEED = { slow: 0.8, normal: 1.2, quick: 1.8 };
/** How far from your usual strength still flies true. */
export const FORGIVE = { easy: 0.34, normal: 0.2, real: 0.08 };
export const PAR = 2.6;                                  // metres a second, until the warm-up has measured yours

/** How high or low a throw lands compared with the aim, in metres. ratio is strength over your usual strength. */
export function drift(ratio, forgive = 'normal', far = 0) {
  // Strength is harder to read from further away, so distance makes this more forgiving.
  ratio **= 1 / (1 + 0.4 * clamp(far - 1, 0, 2));
  const e = Math.abs(ratio - 1) - FORGIVE[forgive] - clamp((far - 1) * 0.1, 0, 0.18); if (e <= 0) return 0;
  return ratio > 1 ? Math.min(0.36, e * 0.36) : -e * 0.62;
}

/**
 * The throwing hand. Feed it every camera frame. It calls back with
 *   grab()                       fingers closed: a dart is in hand, aimed at the bull
 *   loose({x, y, speed})         fingers opened during a forward throw
 *   settle({x, y, speed})        the same throw a moment later, once the follow-through has been seen
 *   slack(why)                   'still' no throw, 'lost' hand gone, 'down' hand lowered
 */
export class DartHand {
  constructor(on, opt = {}) { this.on = on; this.feel = opt.feel || 'normal'; this.shape = opt.shape || 0; this.seenZ = []; this.speed = opt.speed || 'normal'; this.state = 'away'; this.busy = false; this.seen = -1e9; this.zf = new Smooth(2.4, 5); this.zs = new Smooth(0.7, 0.15); this.xf = new Smooth(1.3, 9); this.yf = new Smooth(1.3, 9); this.aim = { x: 0, y: 0 }; this.clear(); }
  clear() { this.hist = []; this.count = 0; this.recent = []; this.shut = 0; this.tries = 0; this.top = 0; this.rest = 0.1; this.must = false; this.near = 0; this.push = 0; this.vz = 0; this.low = 0; this.z0 = 0; }
  drop(open = false) { const v = this.state; this.clear(); this.must = open; this.state = v === 'away' ? v : 'open'; }

  /**
   * An open hand and a closed one at the same distance can measure quite differently, which would look like a lunge at the
   * very moment of letting go. Your hand hardly moves while you pick up a dart, so each pick-up shows how big that shift is.
   */
  learn(t) {
    const w = this.seenZ, a = w.filter(o => o.c < 0.35 && o.t > this.since - 800 && o.t < this.since - 30).map(o => o.z), b = w.filter(o => o.c > 0.6 && o.t >= this.since - 40 && o.t < this.since + 380).map(o => o.z); this.learnt = true;
    if (a.length < 2 || b.length < 2) return; const k = clamp(Math.log(median(b) / median(a)), -0.9, 0.9); this.shape = this.shape ? this.shape + (k - this.shape) * 0.35 : k; if (this.on.learn) this.on.learn(this.shape);
  }

  feed(m, t) {
    if (!m) {
      const gone = t - this.seen;
      if (this.state === 'after' && t >= this.until) return this.finish();
      if (this.state === 'held') {
        // A fast throw can blur the hand right out of sight. If it vanished mid-throw, that was the throw.
        if (gone > 130 && gone < 1300 && this.swing(this.seen - 500, this.seen).ok && this.vz < -0.7) return this.release(this.seen, true);
        if (gone > 1300) { this.drop(); this.state = 'away'; this.on.slack('lost'); }
      } else if (this.state === 'open' && gone > 450) { this.clear(); this.state = 'away'; }
      return;
    }
    if (t - this.seen > 400) { this.zf.reset(); this.zs.reset(); this.xf.reset(); this.yf.reset(); this.last = null; }
    this.seen = t;
    this.seenZ.push({ t, c: m.closed, z: m.z }); while (t - this.seenZ[0].t > 1600) this.seenZ.shift();
    if (this.state === 'held' && !this.learnt && t - this.since > 380) this.learn(t);
    const even = m.z * Math.exp(this.shape * (1 - step(0.2, 0.7, m.closed))), z = this.zf.push(even, t), far = this.zs.push(even, t), f = focal(m.w, m.h);
    // Selfie cameras see you unmirrored, so your right is the picture's left.
    const x = this.xf.push((0.5 - m.x) * m.w * far / f, t), y = this.yf.push((0.5 - m.y) * m.h * far / f, t);
    const was = this.last; this.last = { x, y, z, t }; this.z = z;
    if (this.state === 'after') { this.hist.push({ t, x, y, z, up: 1, ax: this.aim.x, ay: this.aim.y }); if (t >= this.until) this.finish(); return; }
    this.state === 'held' ? this.holding(m, x, y, z, t, was) : this.reaching(m, z, t);
  }

  reaching(m, z, t) {
    if (this.state === 'away') { this.state = 'open'; this.tries = t; } if (!this.tries) this.tries = t;
    const c = m.closed; this.recent.push({ t, c }); while (t - this.recent[0].t > 1100) this.recent.shift();
    const low = [...this.recent].sort((a, b) => a.c - b.c)[Math.floor(this.recent.length * 0.15)].c;
    if (this.must && (c < 0.4 || t - this.tries > 2500)) this.must = false;      // after a throw the hand has to have opened
    const help = clamp((t - this.tries - 2500) / 5000, 0, 1), need = Math.max(0.5 - 0.1 * help, Math.min(low, 0.45) + 0.24 - 0.08 * help);
    const no = this.must || this.busy || m.hang > 0.45;
    this.near = no ? 0 : clamp((c - Math.min(low, 0.3)) / Math.max(0.05, need - Math.min(low, 0.3)), 0, 1);
    if (no) { this.count = 0; this.shut = 0; return; }
    this.count = c >= need ? this.count + 1 : 0;
    this.shut = c >= 0.55 ? (this.shut || t) : 0;
    if (this.count >= 3 || (c > 0.85 && low < 0.4 && this.count >= 2) || (this.shut && t - this.shut > 260)) {
      const rest = Math.min(low, 0.4, c * 0.6); this.clear(); this.state = 'held'; this.since = t; this.learnt = false; this.zf.reset(); this.zs.reset(); this.top = c; this.rest = rest; this.near = 1; this.aim = { x: 0, y: 0 }; this.z0 = z; this.on.grab();
    }
  }

  holding(m, x, y, z, t, was) {
    const h = this.hist, c = m.closed, old = h.filter(o => t - o.t >= 70 && t - o.t < 220).pop();
    this.vz = old ? (z - old.z) / ((t - old.t) / 1000) : 0;                    // below zero: towards the screen
    if (was) {
      // Swinging back and forth must not drag the aim about, so the aim only follows while the hand isn't swinging.
      const slop = 0.12 * z, follow = 1 - step(0.28 + slop, 0.7 + slop, Math.abs(this.vz)), g = SPEED[this.speed] * follow;
      this.aim.x += (x - was.x) * g; this.aim.y += (y - was.y) * g; const r = Math.hypot(this.aim.x, this.aim.y); if (r > 0.3) { this.aim.x *= 0.3 / r; this.aim.y *= 0.3 / r; }
    }
    this.z0 += (z - this.z0) * (Math.abs(this.vz) < 0.25 ? 0.06 : 0.01); this.push = z - this.z0;
    this.top += (c - this.top) * (c > this.top ? 0.5 : 0.03);
    const up = clamp((this.top - c) / Math.max(0.15, this.top - this.rest), 0, 1.5);
    h.push({ t, x, y, z, up, vz: this.vz, ax: this.aim.x, ay: this.aim.y }); while (h.length > 2 && t - h[0].t > 1300) h.shift();
    this.low = m.hang > 0.6 ? (this.low || t) : 0;
    if (this.low && t - this.low > 600) { this.drop(); this.on.slack('down'); return; }
    const limit = 1 - (FEEL[this.feel] || FEEL.normal), settled = t - this.since > 200, quick = this.vz < -0.8;
    this.count = up > limit && settled ? this.count + 1 : 0;
    if (this.count >= (quick ? 1 : 2) || (settled && up > Math.max(0.88, limit + 0.25))) {
      let i = h.length - 1; while (i > 0 && h[i].up > 0.25) i--;               // back to just before the fingers moved
      this.release(h[i].t, false);
    }
  }

  /** The forward push between two times: how strong, how far it went and when it began. */
  swing(from, to) {
    // Distance is the shakiest thing a single camera can tell, so take the middle of each three looks first.
    const r = this.hist.filter(o => o.t >= from && o.t <= to), few = r.length < 2 || (r[r.length - 1].t - r[0].t) / (r.length - 1) > 52;
    const h = few ? r : r.map((o, i, a) => ({ ...o, z: i && i < a.length - 1 ? median([a[i - 1].z, o.z, a[i + 1].z]) : o.z })); let best = 0, start = to;
    for (let i = 0; i < h.length; i++) for (let j = i + 1; j < h.length; j++) {
      const dt = h[j].t - h[i].t, dz = h[i].z - h[j].z; if (dt < 85 || dt > (few ? 340 : 210) || dz <= 0) continue;
      // Up or down movement that goes with the push counts too, as a camera placed high sees part of the throw that way.
      const v = Math.hypot(dz, Math.min(dz, Math.hypot(h[j].x - h[i].x, h[j].y - h[i].y))) / (dt / 1000);
      if (v > best) { best = v; start = h[i].t; }
    }
    // The swing began where the hand was furthest back, shortly before its fastest part.
    const b = h.filter(o => o.t <= start && o.t >= start - 350); if (b.length) start = b.reduce((a, o) => o.z >= a.z ? o : a).t;
    const pre = h.filter(o => o.t <= start + 40 && o.t >= start - 130).map(o => o.z), post = h.filter(o => o.t > start + 60).map(o => o.z).sort((p, q) => p - q).slice(0, 4);
    const travel = pre.length && post.length ? median(pre) - median(post) : 0, z = this.z || 1;
    return { speed: clamp(0.6 * best + 0.4 * travel / 0.13, 0, 9), travel, start, few, ok: best > 0.4 + 0.2 * z && travel > 0.035 + 0.012 * z };
  }

  result(at) {
    const s = this.swing(at - 550, this.hist[this.hist.length - 1].t); let end = s.ok ? s.start : at;
    // Aim is where you were pointing before you drew your hand back.
    if (s.ok) { const calm = this.hist.filter(o => o.t <= end && o.t > end - 750 && Math.abs(o.vz || 0) < 0.22 + 0.07 * this.z).pop(); if (calm) end = calm.t; }
    let w = this.hist.filter(o => o.t <= end && o.t >= end - 170); if (!w.length) w = [this.hist[0]];
    return { x: median(w.map(o => o.ax)), y: median(w.map(o => o.ay)), speed: s.speed, travel: s.travel, ok: s.ok, far: this.z + (s.few ? 0.9 : 0) };
  }
  release(at, blind) {
    this.at = at; const r = this.result(at); this.told = r.ok;
    this.state = 'after'; this.until = blind ? 0 : this.seen + 150; if (r.ok) this.on.loose(r);
    if (blind) this.finish();
  }
  finish() {
    const r = this.result(this.at), told = this.told; this.drop(true); this.tries = this.seen;
    if (!r.ok && !told) return this.on.slack('still');
    if (!told) this.on.loose(r); this.on.settle(r);
  }
}
