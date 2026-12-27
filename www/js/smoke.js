// The name of the bed you hit, on screen for a second, then gone in a puff of smoke.
const $ = s => document.querySelector(s), R = Math.random; let run = 0, blob = null;
/** One billow: a few round lumps, white on top and grey underneath, drawn once and reused at every size. */
function cloud() {
  const c = document.createElement('canvas'); c.width = c.height = 160; const g = c.getContext('2d'), lumps = [[80, 84, 46], [48, 88, 30], [112, 90, 31], [62, 58, 31], [98, 55, 33], [80, 112, 30], [120, 68, 22], [40, 66, 21]];
  const ball = (x, y, r, stops) => { const q = g.createRadialGradient(x, y, 0, x, y, r); for (const [k, v] of stops) q.addColorStop(k, v); g.fillStyle = q; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); };
  for (const [x, y, r] of lumps) ball(x, y, r, [[0, 'rgba(196,204,212,1)'], [0.72, 'rgba(188,197,206,.96)'], [1, 'rgba(180,190,200,0)']]);
  for (const [x, y, r] of lumps) ball(x - r * 0.12, y - r * 0.24, r * 0.82, [[0, 'rgba(255,255,255,1)'], [0.45, 'rgba(250,252,253,.85)'], [1, 'rgba(236,241,245,0)']]);
  return c;
}
/** text: 'T20', 'D16', '5', 'Bull' or 'Miss'. note: a few smaller words, or ''. */
export function showHit(text, note, good, ms = 1000) {
  const id = ++run, e = $('#hit'), b = e.children[0]; b.textContent = text; e.children[1].textContent = note || ''; e.className = ''; void e.offsetWidth; e.className = 'on' + (good ? ' good' : '');
  setTimeout(() => { if (run === id) puff(id, e, b.getBoundingClientRect()); }, ms);
}
export function hideHit() { run++; $('#hit').className = ''; const c = $('#smoke'); c.getContext('2d').clearRect(0, 0, c.width, c.height); }
function puff(id, e, r) {
  blob = blob || cloud(); const c = $('#smoke'), g = c.getContext('2d'), W = c.width = innerWidth, H = c.height = innerHeight, u = r.height, tw = Math.min(W, Math.max(u, u * 0.52 * e.children[0].textContent.length)), cx = r.left + r.width / 2, cy = r.top + r.height / 2; e.className += ' gone';
  const n = 12 + Math.round(tw / u * 6), bits = Array.from({ length: n }, (_, i) => { const x = ((i + 0.5) / n - 0.5) * tw + (R() - 0.5) * u * 0.25, y = (R() - 0.5) * u * 0.62, wisp = i % 3 === 0; return { x: cx + x, y: cy + y, vx: x * 0.75 + (R() - 0.5) * u * 0.7, vy: y * 0.9 - u * (0.12 + R() * 0.55), s: u * (wisp ? 0.4 + R() * 0.2 : 0.68 + R() * 0.3), a: (R() - 0.5) * 0.9, w: (R() - 0.5) * 1.1, life: 0.5 + R() * 0.42 }; }), t0 = performance.now();
  const draw = now => {
    if (run !== id) return; const t = (now - t0) / 1000; let left = false; g.clearRect(0, 0, W, H);
    // Each billow swells fast, drifts up and outwards, then shrinks away to nothing
    for (const p of bits) { const q = t / p.life; if (q >= 1) continue; left = true; const out = 1 - (1 - q) ** 3, s = p.s * (0.45 + 0.85 * Math.min(1, q * 5) ** 0.6) * (1 - Math.max(0, (q - 0.3) / 0.7) ** 1.7 * 0.8); g.globalAlpha = Math.min(1, q * 14) * (1 - Math.max(0, (q - 0.4) / 0.6) ** 1.5) * 0.93; g.setTransform(1, 0, 0, 1, p.x + p.vx * out, p.y + p.vy * out); g.rotate(p.a + p.w * out); g.drawImage(blob, -s / 2, -s / 2, s, s); }
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; if (left) requestAnimationFrame(draw); else { e.className = ''; g.clearRect(0, 0, W, H); }
  }; requestAnimationFrame(draw);
}
