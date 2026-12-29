// How good each opponent really is: average for three darts, and how many darts they need for 301 finishing on a double.
import { RIVALS, shoot, target, middle } from '../www/js/rival.js'; import { hit, Match } from '../www/js/board.js';
for (const s of ['T20', 'D16', '5', '25', 'Bull', 'T7', 'D1', '11']) { const p = middle(s); if (hit(p.x, p.y).short !== s) console.log('BAD', s, hit(p.x, p.y).short); }
let was = 0; for (const o of RIVALS) for (const dbl of [true, false]) { const n = 400, d = []; let pts = 0, thr = 0, bust = 0;
  for (let i = 0; i < n; i++) { const m = new Match('301', dbl); while (!m.over && m.darts < 3000) { const p = shoot(o, m), r = m.add(hit(p.x, p.y)); if (r.bust) bust++; if (r.end && !m.over) m.next(); } d.push(m.darts); pts += m.total; thr += m.darts; }
  d.sort((a, b) => a - b); console.log(String(o.level).padStart(2), o.name.padEnd(15), dbl ? 'double' : 'any   ', 'average', (pts / thr * 3).toFixed(0).padStart(3), ' darts: usual', d[n / 2], 'best', d[0], 'worst', d[n - 1]); }
for (let l = 2; l <= 501; l++) for (let k = 0; k < 3; k++) { const m = new Match('501', true); m.left = m.start = l; m.visit = Array(k).fill({ value: 0 }); const t = target(m), v = (t === 'Bull' ? 50 : +t.replace(/\D/g, '') * (t[0] === 'T' ? 3 : t[0] === 'D' ? 2 : 1)); if (l - v < 0 || l - v === 1 || (l === v && !/^(D|Bull)/.test(t))) console.log('BAD aims to bust', l, k, t); }
