// Checks scoring, every finish, and busts.
import { checkout, Match, hit, RAD } from '../www/js/board.js';
let bad = 0; const ok = (n, c) => { if (!c) { bad++; console.log('BAD', n); } }, val = s => s === 'Bull' ? 50 : s[0] === 'T' ? 3 * s.slice(1) : s[0] === 'D' ? 2 * s.slice(1) : +s;
const no = []; for (let n = 2; n <= 180; n++) { const p = checkout(n); if (!p) { no.push(n); continue; } ok('sum ' + n, p.reduce((a, s) => a + val(s), 0) === n); ok('double ' + n, /^D|Bull/.test(p[p.length - 1])); }
ok('can’t finish list ' + no.slice(0, 7), no.slice(0, 7).join() === '159,162,163,165,166,168,169'); console.log([170, 167, 121, 100, 81, 60, 40, 32, 3, 2].map(n => n + ': ' + checkout(n).join(' ')).join(' | '));
const D20 = hit(0, .166), T20 = hit(0, .103), S20 = hit(0, .13); ok('d20', D20.value === 40 && T20.value === 60 && S20.value === 20);
let m = new Match('301'); m.left = m.start = 40; ok('double wins', m.add(D20).won); m = new Match('301'); m.left = m.start = 20; ok('single does not', m.add(S20).bust && m.left === 20); m = new Match('301', false); m.left = m.start = 20; ok('any finish', m.add(S20).won);
m = new Match('301'); m.left = m.start = 41; ok('leaving one busts', m.add(D20).bust); m = new Match('501'); [T20, T20, T20].forEach(h => m.add(h)); ok('180', m.sum === 180 && m.left === 321); console.log(bad ? bad + ' bad' : 'board ok');
