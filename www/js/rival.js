// The eleven people you can play against: how good each one is, what they aim at, and how they move on screen.
import { PEOPLE, person } from './players.js';
import { ORDER, hit } from './board.js';

/* off: how far a dart usually strays from where it was meant to go, in metres. most: the most darts they ever need for 501 and for 301.
   Easiest first. The first five are good, and the other six are very good. */
export const RIVALS = [['Colin Peabody', 0.0127, 29, 19], ['Kev Doyle', 0.0119, 27, 18], ['Barry Holt', 0.0111, 26, 17], ['Stan Wilkes', 0.0104, 25, 16], ['Priya Nair', 0.0096, 23, 15],
  ['Agnes McLeod', 0.006, 16, 11], ['Omar Haddad', 0.0057, 16, 11], ['Gary Stubbs', 0.0053, 16, 11], ['Yuki Tanaka', 0.0051, 16, 11], ['Margaret Bell', 0.0047, 16, 11], ['Joost Bakker', 0.0043, 16, 11]]
  .map(([name, off, a, b], i) => ({ ...PEOPLE.find(o => o.name === name), off, most: { 501: a, 301: b }, level: i + 1, first: name.split(' ')[0] }));

const LEAVE = [40, 32, 36, 24, 16, 20, 8, 12, 28, 38, 34, 30, 26, 18, 22, 14, 10, 6, 4, 2];   // the doubles people like to be left on
/** What to aim at next: the finish if there is one, a single that leaves a good double, or treble 20. */
export function target(m) {
  const o = m.out; if (o) return o[0]; if (!m.down || m.left > 61) return 'T20'; if (m.left === 61) return '20';
  for (const l of LEAVE) { const n = m.left - l; if (n >= 1 && n <= 20) return String(n); } return '1';
}
/** The middle of a bed such as T20, D16, 5, 25 or Bull. */
export function middle(s) { if (s === 'Bull') return { x: 0, y: 0 }; if (s === '25') return { x: 0, y: 0.011 }; const n = +s.replace(/\D/g, ''), r = s[0] === 'T' ? 0.103 : s[0] === 'D' ? 0.166 : 0.134, a = ORDER.indexOf(n) * Math.PI / 10; return { x: Math.sin(a) * r, y: Math.cos(a) * r }; }
const stray = () => Math.sqrt(-2 * Math.log(1 - Math.random())) * Math.cos(2 * Math.PI * Math.random());
const BEDS = ['Bull', '25']; for (let n = 20; n; n--) BEDS.push('T' + n, String(n), 'D' + n); const worth = s => s === 'Bull' ? 50 : +s.replace(/\D/g, '') * (s[0] === 'T' ? 3 : s[0] === 'D' ? 2 : 1), out = s => /^(D|B)/.test(s), few = {};
/** The fewest darts that can finish from each score. */
function fewest(dbl) { if (few[dbl]) return few[dbl]; const f = [0]; for (let l = 1; l <= 501; l++) { f[l] = 99; for (const b of BEDS) { const r = l - worth(b); if (r > 0 ? f[r] < f[l] - 1 : !r && (!dbl || out(b))) f[l] = r ? f[r] + 1 : 1; } } return few[dbl] = f; }
/** Where their next dart lands: where they aimed, give or take, but never so far out that they'd need more darts than their most. */
export function shoot(o, m) {
  const t = middle(target(m)), f = fewest(m.double), left = o.most[m.kind] - m.darts - 1, near = p => ({ x: p.x + stray() * o.off, y: p.y + stray() * o.off });
  const after = h => { const l = m.left - h.value; return !l && (!m.double || h.times === 2) ? 0 : l <= 0 || (m.double && l === 1) ? m.start : l; }, fits = (p, spare) => f[after(hit(p.x, p.y))] <= left - spare;
  for (const spare of [left > 6 ? 2 : left > 2 ? 1 : 0, 0]) for (let i = 0; i < 40; i++) { const p = near(t); if (fits(p, spare)) return p; }
  const b = BEDS.find(b => f[after(hit(middle(b).x, middle(b).y))] <= left); if (!b) return near(t); const c = middle(b); for (let i = 0; i < 200; i++) { const p = near(c); if (fits(p, 0)) return p; } return c;
}

const mix = (a, b, t) => a + (b - a) * t, soft = t => t * t * (3 - 2 * t);
/* The throw: seconds, and how far the forearm has turned by then */
const MOVE = [[0, 0], [0.34, 24], [0.46, -34], [0.56, -78], [0.86, -78], [1.2, 0]], GO = 0.46;
export class Rival {
  constructor(box) { this.box = box; this.t = 9; this.blink = 0; this.next = 2; this.hop = 0; }
  set(o) { if (this.o === o) return; this.o = o; this.box.innerHTML = person(o, 'rival'); this.box.style.setProperty('--legs', (o.h / 472).toFixed(3)); const all = n => [...this.box.querySelectorAll(`[data-d="${n}"]`)]; this.e = { svg: this.box.firstElementChild, head: all('head')[0], eyes: all('eye'), brows: all('brows')[0], mouth: all('mouth')[0], arm: all('arm'), dart: all('dart')[0], hand: all('hand')[0] }; this.smile = this.e.mouth.innerHTML; this.at = this.e.head.dataset.at; this.mood = ''; }
  /** happy, sad or normal */
  feel(m) { if (!this.o || m === this.mood) return; this.mood = m; if (m === 'happy') this.hop = 1.6; this.e.brows.setAttribute('transform', m === 'happy' ? 'translate(0 -6)' : ''); this.e.mouth.innerHTML = m === 'sad' && this.smile ? '<path d="M83 126Q100 114 117 126" fill="none" stroke="#1E1B4B" stroke-width="5" stroke-linecap="round"/>' : this.smile; }
  /** Draws the arm back and throws. go is called as the dart leaves the hand. */
  throw(go) { this.t = 0; this.go = go; }
  stop() { this.t = 9; this.go = null; this.hop = 0; this.feel('normal'); }
  /** The middle of the hand on the screen, from -1 to 1 each way. */
  get from() { const r = this.e.hand.getBoundingClientRect(); return { x: (r.left + r.width / 2) / innerWidth * 2 - 1, y: 1 - (r.top + r.height / 2) / innerHeight * 2 }; }
  frame(now, dt) {
    if (!this.o) return; const e = this.e, t = now / 1000; this.t += dt; this.hop = Math.max(0, this.hop - dt); let i = 1; while (i < MOVE.length - 1 && this.t > MOVE[i][0]) i++; const [a, p] = MOVE[i - 1], [b, q] = MOVE[i], turn = this.t >= 1.2 ? Math.sin(t * 1.7) * 1.5 : mix(p, q, soft(Math.min(1, (this.t - a) / (b - a))));
    for (const g of e.arm) g.setAttribute('transform', `rotate(${turn.toFixed(2)} ${g.dataset.at})`); e.dart.style.display = this.t > GO && this.t < 0.9 ? 'none' : ''; if (this.go && this.t >= GO) { const f = this.go; this.go = null; f(); }
    e.head.setAttribute('transform', this.at.replace('|', `rotate(${(this.mood === 'sad' ? 7 + Math.sin(t * 5) * 3 : Math.sin(t * 1.4) * 1.6).toFixed(2)})`)); e.svg.style.transform = `scaleX(-1) translateY(${(-9 * Math.abs(Math.sin(this.hop * 7.85)) * Math.min(1, this.hop)).toFixed(2)}%)`;
    this.blink += dt; let k = 1; if (this.blink > this.next) { const z = (this.blink - this.next) / 0.14; k = z < 1 ? Math.max(0.1, Math.abs(1 - 2 * z)) : 1; if (z >= 1) { this.blink = 0; this.next = 2 + Math.random() * 3; } } for (const g of e.eyes) g.setAttribute('transform', `translate(0 ${92 * (1 - k)}) scale(1 ${k})`);
  }
}
