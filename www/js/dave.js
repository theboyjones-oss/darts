// Dave, exactly as he is in SpeedQuiz: the same drawing, and the same way of talking, blinking and nodding.
const INK = '#1E1B4B';
export const DAVE = `<svg class="dave" viewBox="0 0 200 220" aria-label="Dave, the compère" role="img">
  <path d="M18 222Q20 160 100 155Q180 160 182 222Z" fill="#9F1239" stroke="#1E1B4B" stroke-width="5"/>
  <path d="M86 156 100 176 114 156" fill="none" stroke="#E5E7EB" stroke-width="5"/><path d="M100 176V222" stroke="#E5E7EB" stroke-width="3"/>
  <rect x="88" y="128" width="24" height="32" fill="#F6CBA8" stroke="#1E1B4B" stroke-width="5"/>
  <g data-d="head">
    <circle cx="49" cy="100" r="11" fill="#F6CBA8" stroke="#1E1B4B" stroke-width="5"/><circle cx="151" cy="100" r="11" fill="#F6CBA8" stroke="#1E1B4B" stroke-width="5"/>
    <ellipse cx="100" cy="95" rx="52" ry="55" fill="#F6CBA8" stroke="#1E1B4B" stroke-width="5"/>
    <path d="M46 88Q36 34 92 24Q152 16 158 72Q158 82 152 90Q148 60 118 52Q86 62 60 58Q50 68 46 88Z" fill="#57534E" stroke="#1E1B4B" stroke-width="5" stroke-linejoin="round"/>
    <path d="M72 40Q96 30 120 34M60 50Q70 42 80 40M126 40Q140 44 148 56" stroke="#9CA3AF" stroke-width="4" fill="none" stroke-linecap="round"/>
    <ellipse data-d="eyeL" cx="80" cy="92" rx="11" ry="13" fill="#fff" stroke="#1E1B4B" stroke-width="4"/><ellipse data-d="eyeR" cx="120" cy="92" rx="11" ry="13" fill="#fff" stroke="#1E1B4B" stroke-width="4"/>
    <circle data-d="pupL" cx="82" cy="95" r="5" fill="#1E1B4B"/><circle data-d="pupR" cx="118" cy="95" r="5" fill="#1E1B4B"/>
    <path data-d="brows" d="M66 74Q80 64 92 72M108 72Q120 64 134 74" stroke="#57534E" stroke-width="6" fill="none" stroke-linecap="round"/>
    <circle cx="64" cy="112" r="7" fill="#FF7A90" opacity=".35"/><circle cx="136" cy="112" r="7" fill="#FF7A90" opacity=".35"/>
    <g fill="#1E1B4B" opacity=".45"><circle cx="70" cy="132" r="1.6"/><circle cx="80" cy="138" r="1.6"/><circle cx="120" cy="138" r="1.6"/><circle cx="130" cy="132" r="1.6"/><circle cx="68" cy="124" r="1.6"/><circle cx="132" cy="124" r="1.6"/></g>
    <g data-d="mouth"></g>
  </g>
  <g><rect x="150" y="150" width="13" height="42" rx="5" fill="#1E1B4B" transform="rotate(-18 156 170)"/><circle cx="150" cy="146" r="13" fill="#CBD5E1" stroke="#1E1B4B" stroke-width="4"/></g>
</svg>`;
const BROWS = { normal: 'M66 74Q80 64 92 72M108 72Q120 64 134 74', happy: 'M66 66Q80 56 92 64M108 64Q120 56 134 66', shout: 'M66 72 92 80M134 72 108 80', wince: 'M66 70 92 64M134 70 108 64' };

export class Dave {
  constructor(box) { box.innerHTML = DAVE; this.e = {}; for (const n of box.querySelectorAll('[data-d]')) this.e[n.dataset.d] = n; this.open = 0; this.mood = 'normal'; this.blink = 0; this.next = 2; this.lips = ''; }
  feel(m) { this.mood = m; this.e.brows.setAttribute('d', BROWS[m] || BROWS.normal); }
  mouth(o) {
    if (o > 0.06) {
      const w = 22, y = o * 24; let s = `<path d="M${100 - w} 115Q100 110 ${100 + w} 115Q${100 + w * 0.85} ${115 + y} 100 ${117 + y}Q${100 - w * 0.85} ${115 + y} ${100 - w} 115Z" fill="#8B1A2B" stroke="${INK}" stroke-width="4.5" stroke-linejoin="round"/>`;
      if (y > 6) s += `<path d="M${105 - w} 115.5L${95 + w} 115.5 ${93 + w} 120 ${107 - w} 120Z" fill="#fff"/>`; if (y > 13) s += `<ellipse cx="100" cy="${112 + y}" rx="${w * 0.45}" ry="4" fill="#F87171"/>`; return s;
    }
    if (this.mood === 'wince') return `<rect x="78" y="116" width="44" height="16" rx="6" fill="#fff" stroke="${INK}" stroke-width="4"/><path d="M89 116V132M100 116V132M111 116V132" stroke="${INK}" stroke-width="2"/>`;
    return `<path d="M76 115Q100 134 124 115Z" fill="#8B1A2B" stroke="${INK}" stroke-width="4.5" stroke-linejoin="round"/><path d="M81 117H119L116 122H84Z" fill="#fff"/>`;
  }
  /** loud: 0 to 1, how loud his voice is right now. talking: whether he is in the middle of a line. */
  frame(now, dt, loud, talking) {
    const e = this.e, t = now / 1000; this.open += (loud - this.open) * Math.min(1, dt * 22); const lips = this.mouth(this.open); if (lips !== this.lips) e.mouth.innerHTML = this.lips = lips;
    e.head.setAttribute('transform', `translate(0 ${(-4 * this.open).toFixed(2)}) rotate(${(talking ? 2.2 * Math.sin(t * 8) : Math.sin(t * 1.3)).toFixed(2)} 100 140)`);
    this.blink += dt; let ry = 13; if (this.blink > this.next) { const p = (this.blink - this.next) / 0.14; ry = p < 1 ? Math.max(1.2, 13 * Math.abs(1 - 2 * p)) : 13; if (p >= 1) { this.blink = 0; this.next = 2 + Math.random() * 3; } }
    e.eyeL.setAttribute('ry', ry); e.eyeR.setAttribute('ry', ry); const x = 2 * Math.sin(t * 0.7); e.pupL.setAttribute('cx', 82 + x); e.pupR.setAttribute('cx', 118 + x); e.pupL.style.display = e.pupR.style.display = ry < 5 ? 'none' : '';
  }
}
