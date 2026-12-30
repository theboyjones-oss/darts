// How often you'd win the World Championship, for players of different standards. Whole championships, played dart by dart.
import { shoot } from '../www/js/rival.js'; import { hit, Match } from '../www/js/board.js'; import { draw, finish, mine, versus } from '../www/js/cup.js'; import { guess, add, rise, usual } from '../www/js/form.js';
const N = +process.argv[2] || 400, edge = process.argv[3] ? process.argv[3].split(',').map(Number) : undefined, free = { 501: 9999 };
console.log('average  first cup: won, reached final, out in round one | later cups: won');
for (const off of [.05, .04, .03, .022, .017, .0135, .011, .009, .0075, .006, .005, .004]) { const me = { off, most: free }; let pts = 0, thr = 0; const won = [0, 0]; let fin = 0, one = 0;
  for (let n = 0; n < N; n++) { let form = guess(); for (const go of [0, 1]) { const c = draw(2); while (mine(c)) { const foe = versus(c), w = [0, 0]; let first = 0;
    while (w[0] < 2 && w[1] < 2) { const m = [new Match('501'), new Match('501')], pl = [me, rise(foe, form, edge)]; let end = false; for (let i = first; !end; i = 1 - i) { for (;;) { const p = shoot(pl[i], m[i]), r = m[i].add(hit(p.x, p.y)); if (r.end) { if (!i) form = add(form, r.bust ? 0 : r.sum, m[i].visit.length); if (r.won) { w[i]++; end = true; } break; } } m[i].next(); } pts += 501 - m[0].left; thr += m[0].darts; first = 1 - first; }
    if (!go) { if (c.round === 3) fin++; if (!c.round && w[1] > w[0]) one++; }
    const lost = w[1] > w[0], last = c.round === 3; if (lost) break; if (last) { won[go]++; break; } const r = c.round; c.rounds[r].find(m => m.p.includes('You')).s = null; finish(c, 2, w[1]); } } }
  const q = x => (x / N * 100).toFixed(0).padStart(3) + '%'; console.log((pts / thr * 3).toFixed(0).padStart(5), '   ', q(won[0]), q(fin), q(one), '|', q(won[1])); }
