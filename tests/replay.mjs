// Feeds real tracked points from the films into the throw engine, at different camera speeds.
import fs from 'fs'; import { DartHand, measure, drift, median, SPEED } from '../www/js/hand.js';
const AIM = [[0, 0], [.05, .085], [-.09, -.04]].map(a => a.map(v => v * SPEED.normal));
for (const k of ['near_full', 'near_lite', 'far_full', 'far_lite']) for (const [skip, name] of [[1, '30'], [2, '15'], [3, '10'], [0, 'jerky']]) {
  let ev = [], sp = [], fa = [], off = [], last = -1; const d = JSON.parse(fs.readFileSync(`/tmp/t/${k}.json`));
  for (let start = 0; start < (skip || 6); start++) { const H = new DartHand({ grab: () => ev.push('grab'), loose: () => ev.push('loose'), slack: w => ev.push(w), settle: r => { ev.push('settle'); sp.push(+r.speed.toFixed(1)); fa.push(r.far); const n = Math.floor(H.seen / 3800) % 3; off.push(Math.hypot(r.x - AIM[n][0], r.y - AIM[n][1]) * 1000); } });
    let g = start * 77 + 5; const rnd = () => (g = g * 16807 % 2147483647) / 2147483647; for (let r = 0; r < 2; r++) for (let i = start; i < d.length; i += skip || 1 + (rnd() * 5 | 0)) { const h = d[i].hand; H.feed(h && measure(h, 1280, 720), d[i].t + r * 22800); } }
  const c = w => ev.filter(e => e === w).length, m = median(sp); console.log(k.padEnd(10), name.padStart(2), 'fps: picked up', c('grab'), 'thrown', c('settle'), 'none', c('still'), 'lost', c('lost') + c('down'), '| aim off mm', Math.round(median(off)), '| speeds', [...sp].sort((a, b) => a - b).filter((_, i) => !(i % Math.ceil(sp.length / 9))).join(' '), '| flew true', sp.filter((s, i) => !drift(s / m, 'normal', fa[i])).length + '/' + sp.length);
}
