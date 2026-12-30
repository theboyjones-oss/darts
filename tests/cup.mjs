// Plays thousands of championships without you, and checks every draw makes sense.
import { draw, finish, mine, versus, ME, ROUNDS } from '../www/js/cup.js'; import { RIVALS } from '../www/js/rival.js';
const won = {}, N = 1500, bad = m => { console.log('BAD', m); process.exitCode = 1; };
for (let n = 0; n < N; n++) { const need = 1 + n % 3; let c = draw(need), played = 0; const all = c.rounds[0].flatMap(m => m.p).concat(c.rounds[1].map(m => m.p[0])); if (new Set(all).size !== 12 || !all.includes(ME)) bad('draw ' + all);
  const lose = n % 5; while (!c.champion) { c = JSON.parse(JSON.stringify(c)); const m = mine(c), r = c.round; if (m) { if (!versus(c)) bad('no opponent'); played++; } m ? finish(c, ...(r === lose ? [0, need] : [need, 0])) : finish(c); for (const t of c.rounds[r]) if (Math.max(...t.s) !== need || Math.min(...t.s) >= need || t.p.includes(null)) bad('score ' + JSON.stringify(t)); }
  if (lose === 4 ? c.champion !== ME || played !== 4 : c.out !== lose || c.champion === ME) bad('ending ' + lose + c.champion); if (lose === 0) won[c.champion] = (won[c.champion] || 0) + 1; }
console.log('champions when you go out early:', Object.entries(won).sort((a, b) => b[1] - a[1]).map(([n, k]) => n + ' ' + k).join(', '));
