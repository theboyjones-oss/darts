// Made-up fingers for the touch throw: long slides throw where they were aimed, short ones and slow ones don't.
import { Slide, REACH } from '../www/js/touch.js';
const H = 850; let bad = 0; const ok = (n, c, x = '') => { console.log(c ? 'ok ' : 'BAD', n, x); if (!c) bad++; };
/** legs: [dx, dy, ms] in shares of the screen height, eased like a finger. */
function finger(y0, legs, { hz = 60, shake = 0.8, hold = 0, aim } = {}) {
  let t = 0, x = 200, y = y0 * H; const s = new Slide(t, x, y, H, 1.08 / H * 1.1, aim), far = []; let before = null;
  for (const [dx, dy, ms, thrown] of legs) { if (thrown) before = { ...s.aim }; const X = x, Y = y, n = Math.max(1, Math.round(ms / 1000 * hz)); for (let i = 1; i <= n; i++) { const q = i / n, e = thrown ? q * q * (3 - 2 * q) * 0.5 + q * 0.5 : q; t += 1000 / hz; x = X + dx * H * e; y = Y + dy * H * e; if (dx || dy) s.move(t, x + (Math.random() - 0.5) * shake, y + (Math.random() - 0.5) * shake); far.push(s.far); } }
  const r = s.end(t + 8 + hold); return { ...r, off: before ? Math.hypot(s.aim.x - before.x, s.aim.y - before.y) : 0, far: Math.max(...far), aim: { ...s.aim } };
}
const many = (n, f) => { let k = 0, w = 0; for (let i = 0; i < n; i++) { const r = f(); if (!r.why) k++; w = Math.max(w, r.off); } return [k / n, w]; };
for (const hz of [60, 120]) {
  let [k, w] = many(200, () => finger(0.75, [[0.03, -0.06, 700], [0, 0, 200], [0, -0.35, 220, 1]], { hz })); ok(`${hz}: a long quick slide throws`, k === 1, k); ok(`${hz}: and goes where it was aimed`, w < 0.012, w.toFixed(4) + ' m off at worst');
  [k, w] = many(200, () => finger(0.75, [[0.03, -0.06, 700], [0.05, -0.32, 260, 1]], { hz })); ok(`${hz}: straight from aiming, a bit crooked`, k === 1 && w < 0.014, `${k} ${w.toFixed(4)}`);
  [k] = many(200, () => finger(0.75, [[0, 0, 200], [0, -0.09, 80, 1]], { hz })); ok(`${hz}: the old short flick no longer throws`, k === 0, k);
  [k, w] = many(200, () => finger(0.75, [[0.03, -0.06, 700], [0, 0, 200], [0, -0.19, 150, 1]], { hz })); ok(`${hz}: a medium slide throws where it was aimed`, k === 1 && w < 0.012, `${k} ${w.toFixed(4)}`);
  [k] = many(200, () => finger(0.75, [[0.02, -0.25, 1600]], { hz })); ok(`${hz}: slow aiming a long way doesn't throw`, k === 0, k);
  [k] = many(200, () => finger(0.8, [[0, -0.3, 230, 1], [0, 0.12, 200]], { hz })); ok(`${hz}: sliding back down calls it off`, k === 0, k);
  [k] = many(200, () => finger(0.8, [[0, -0.35, 240, 1]], { hz, hold: 200 })); ok(`${hz}: lifting a moment late still counts`, k === 1, k);
  [k] = many(200, () => finger(0.8, [[0, -0.35, 240, 1]], { hz, hold: 900 })); ok(`${hz}: stopping and waiting doesn't`, k === 0, k);
  [k] = many(200, () => finger(0.2, [[0, 0, 200], [0, -0.17, 170, 1]], { hz })); ok(`${hz}: near the top, a shorter slide is enough`, k === 1, k);
}
const a = finger(0.75, [[0.05, -0.05, 500], [0, -0.09, 80, 1]]), b = finger(0.75, [[0, 0, 100], [0, -0.35, 220, 1]], { aim: a.aim }); ok('a slide that is too short keeps your aim for the next try', a.why === 'short' && Math.hypot(b.aim.x - a.aim.x, b.aim.y - a.aim.y) < 0.012);
const sp = [150, 220, 320].map(ms => finger(0.8, [[0, 0, 100], [0, -0.35, ms, 1]]).speed.toFixed(2)); console.log('speeds', sp.join(' '), 'reach', REACH); process.exit(bad ? 1 : 0);
