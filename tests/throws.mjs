// Thousands of made-up throws: does each one register, once, where it was aimed?
import { DartHand, SPEED, median } from '../www/js/hand.js';
let seed = 1; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, g = () => Math.sqrt(-2 * Math.log(rnd() + 1e-9)) * Math.cos(6.283 * rnd());
const ease = t => t * t * (3 - 2 * t);
function run({ dist, fps, noise, lose, power = 1, throwIt = true, waggle = 0 }) {
  const ev = [], H = new DartHand({ grab: () => ev.push(['grab']), loose: r => ev.push(['loose', r]), settle: r => ev.push(['settle', r]), slack: w => ev.push([w]) });
  const W = 1280, Hh = 720, f = .77 * W, tx = (rnd() - .5) * .2, ty = (rnd() - .5) * .2, tOpen = .5, tGrab = tOpen + .9, tBack = 2.6 + waggle * .9, tFwd = tBack + .32, dur = .15 / power, tGo = tFwd + dur * .62, x0 = (rnd() - .5) * .6, y0 = .1;
  let want = null, shown = null;
  for (let t = 0; t < tFwd + 1.2; t += (1 + .15 * g()) / fps) {
    let z = dist, open = 1; if (t > tOpen + .3) open = 0;
    const m = ease(Math.min(1, Math.max(0, (t - tGrab) / .7))); let x = x0 + tx * m, y = y0 + ty * m;
    for (let k = 0; k < waggle; k++) { const s = (t - 2.4 - k * .9) / .8; if (s > 0 && s < 1) z += .1 * Math.sin(Math.PI * s); }
    if (t > tBack) z += .11 * ease(Math.min(1, (t - tBack) / .32)), y += .02 * ease(Math.min(1, (t - tBack) / .32));
    const s = Math.max(0, Math.min(1, (t - tFwd) / dur)); if (throwIt) z -= .36 * ease(s), y -= .06 * ease(s); if (t > tGo) open = ease(Math.min(1, (t - tGo) / .06));
    const fast = t > tFwd && t < tFwd + dur + .03, miss = rnd() < (fast ? lose : .02);
    x += .002 * g(); y += .002 * g();
    const zz = z * (1 + noise * g()), n = .0012 * dist, c = Math.min(1, Math.max(0, .92 - .85 * open + .06 * g()));
    H.feed(miss ? null : { closed: c, z: zz, x: .5 - (x + n * g()) * f / z / W, y: .5 - (y + n * g()) * f / z / Hh, hang: -.8, w: W, h: Hh }, t * 1000); if (t < tBack - .02) shown = { ...H.aim };
  }
  return { ev, tx: shown.x, ty: shown.y };
}
for (const [name, o] of Object.entries({ 'phone, 0.7 m': { dist: .7, fps: 22, noise: .015, lose: .25 }, 'tablet, 1.5 m': { dist: 1.5, fps: 28, noise: .02, lose: .3 }, 'TV, 2.5 m': { dist: 2.5, fps: 30, noise: .025, lose: .35 }, 'TV, slow 15 fps': { dist: 2.2, fps: 15, noise: .025, lose: .35 }, 'TV with practice swings': { dist: 2.3, fps: 28, noise: .02, lose: .3, waggle: 2 }, 'soft throw': { dist: 2, fps: 28, noise: .02, lose: .3, power: .6 }, 'hard throw': { dist: 2, fps: 28, noise: .02, lose: .4, power: 1.35 }, 'opens hand, no throw': { dist: 2, fps: 28, noise: .02, lose: .3, throwIt: false } })) {
  let ok = 0, off = [], sp = [], bad = {}; const N = 600;
  for (let i = 0; i < N; i++) { const r = run(o), k = r.ev.map(e => e[0]).join(','), s = r.ev.find(e => e[0] === 'settle'); if (k === 'grab,loose,settle') { ok++; off.push(Math.hypot(s[1].x - r.tx, s[1].y - r.ty) * 1000); sp.push(s[1].speed); } else bad[k] = (bad[k] || 0) + 1; }
  sp.sort((a, b) => a - b); console.log(name.padEnd(25), (ok / N * 100).toFixed(1) + '% clean', '| off aim', off.length ? median(off).toFixed(0) + ' mm, worst tenth ' + off.sort((a, b) => a - b)[off.length * .9 | 0].toFixed(0) : '-', '| speed', sp.length ? [.1, .5, .9].map(q => sp[sp.length * q | 0].toFixed(2)).join(' / ') : '-', JSON.stringify(bad).slice(0, 160));
}
