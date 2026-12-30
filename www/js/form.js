// How well you have been playing, so that a World Championship is a real contest whatever your standard.
// Only championship opponents use this. In ordinary games they always play to their own standard.

/* How far darts stray, in metres, and how many darts of 501 that usually takes */
const USUAL = [[0.0035, 11.5], [0.0045, 12.6], [0.006, 14.5], [0.0075, 16.4], [0.009, 18.1], [0.011, 20.9], [0.0135, 24.8], [0.017, 30.5], [0.021, 37], [0.026, 44.4], [0.032, 52.1], [0.04, 62.5], [0.05, 76.2]];
function strayFor(darts) { let i = 1; while (i < USUAL.length - 1 && darts > USUAL[i][1]) i++; const [a, p] = USUAL[i - 1], [b, q] = USUAL[i]; return Math.max(a, Math.min(0.08, a + (b - a) * (darts - p) / (q - p))); }

/** A first guess before you have thrown much: from your quickest game so far, or else fairly gentle. */
export function guess(best = {}) { const d = best['501d'] || best['501'] || (best['301d'] || best['301'] || 0) * 1.55; return { points: 9 * (d ? 501 / (d * 1.3) : 9), darts: 9 }; }
/** Adds one throw of up to three darts. Older ones count for less and less. */
export function add(form, points, darts) { return { points: form.points * 0.95 + points, darts: form.darts * 0.95 + darts }; }
/** How many darts of 501 you usually need. */
export const usual = form => 501 / Math.max(3, form.points / form.darts);
/** The opponent as they play you in the championship: somewhat below you, less so the better they are, and never above their own standard.
    A strong player's legs are all much alike, so a small edge is plenty; a beginner's vary a lot, and need a bigger one. */
export function rise(o, form, edge = [1.24, 1.1, 1.75, 1.4]) { const u = usual(form), k = Math.min(1, Math.max(0, (u - 12) / 40)), a = edge[0] + (edge[2] - edge[0]) * k, b = edge[1] + (edge[3] - edge[1]) * k, d = u * (a + (b - a) * (o.level - 1) / 10), off = strayFor(d); return off <= o.off ? o : { ...o, off, most: { 501: Math.max(o.most[501], Math.round(d * 1.3)) } }; }
