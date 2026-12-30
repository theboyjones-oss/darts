// The World Championship: twelve players, you and all eleven opponents, in a knockout. Works out the draw and everyone else's matches.
import { RIVALS, shoot } from './rival.js';
import { hit, Match } from './board.js';

export const ROUNDS = ['Round one', 'Quarter-final', 'Semi-final', 'Final'], ME = 'You';
export const who = n => RIVALS.find(o => o.name === n) || null;
const mixUp = l => { l = [...l]; for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; };
const pair = (a, b) => ({ p: [a, b], s: null });   // two players, and their legs once it has been played

/** A new draw. The best four go straight to the quarter-finals, and the best two can only meet in the final. need: legs to win a match. */
export function draw(need) {
  const best = [...RIVALS].sort((a, b) => b.level - a.level).map(o => o.name), rest = mixUp([ME, ...best.slice(4)]), top = [best[0], best[3], best[2], best[1]];
  return { need, round: 0, legs: [0, 0], rounds: [[0, 1, 2, 3].map(i => pair(rest[i * 2], rest[i * 2 + 1])), top.map(n => pair(n, null)), [pair(null, null), pair(null, null)], [pair(null, null)]], out: -1, champion: null };
}
/** One leg of 501 between two opponents: 0 if the first of them wins, 1 if the second does. */
function leg(a, b, first) { const m = [new Match('501'), new Match('501')], o = [a, b]; for (let i = first; ; i = 1 - i) { for (;;) { const p = shoot(o[i], m[i]), r = m[i].add(hit(p.x, p.y)); if (r.won) return i; if (r.end) break; } m[i].next(); } }
export function playOff(a, b, need) { const s = [0, 0]; for (let first = Math.random() < 0.5 ? 0 : 1; s[0] < need && s[1] < need; first = 1 - first) s[leg(who(a), who(b), first)]++; return s; }
/** Your next match, or null if you are out or it is all over. */
export const mine = c => c.champion || c.out >= 0 ? null : c.rounds[c.round].find(m => m.p.includes(ME));
export const versus = c => { const m = mine(c); return m && who(m.p.find(n => n !== ME)); };
/** Finishes the round: your legs and theirs, if you were in it, and everybody else's matches. Winners go through. */
export function finish(c, you, them) {
  const now = c.rounds[c.round], next = c.rounds[c.round + 1], my = mine(c);
  now.forEach((m, i) => {
    if (m === my) { m.s = m.p[0] === ME ? [you, them] : [them, you]; if (them > you) c.out = c.round; } else m.s = playOff(...m.p, c.need);
    const w = m.p[m.s[0] > m.s[1] ? 0 : 1]; if (!next) c.champion = w; else if (c.round === 0) next[i].p[1] = w; else next[i >> 1].p[i % 2] = w;
  });
  c.legs = [0, 0]; if (next) c.round++; return c;
}
