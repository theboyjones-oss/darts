// The camera, and where to look in its picture. Across a room your hand is only a few dots wide, too small for the
// hand tracker, so this first finds your body, zooms in on the raised hand, then keeps the zoom on it as it moves.
import { measure, median, focal, clamp } from './hand.js';

const get = async (u, how) => { const r = await fetch(u); if (!r.ok) throw new Error('missing ' + u); return how === 'url' ? URL.createObjectURL(await r.blob()) : r.arrayBuffer(); };

/** Which part of the picture to look at next. No camera code, so it can be tested. */
export class Finder {
  constructor() { this.crop = null; this.locked = false; this.miss = 0; this.turn = 0; this.tip = null; this.tries = 0; this.low = 0; }
  next() {
    if (this.locked) return { kind: 'hand', crop: this.crop };
    if (this.tip && this.tries < 3) { this.tries++; return { kind: 'hand', crop: this.tip }; }
    this.tip = null; return this.turn++ % 2 ? { kind: 'body', crop: null } : { kind: 'hand', crop: null };
  }
  /** Picks the higher of the two hands, if it is lifted. b: body points in pixels, [x, y, how sure]. */
  body(b) {
    this.tip = null; if (!b) return;
    const d = (i, j) => Math.hypot(b[i][0] - b[j][0], b[i][1] - b[j][1]), torso = Math.max(d(11, 23), d(12, 24), d(11, 12) * 1.3), hip = (b[23][1] + b[24][1]) / 2;
    const c = [[15, 13, 19, 17], [16, 14, 20, 18]].map(([w, e, f, l]) => ({ w: b[w], x: b[w][0] + ((b[f][0] + b[l][0]) / 2 - b[w][0]) * 0.8, y: b[w][1] + ((b[f][1] + b[l][1]) / 2 - b[w][1]) * 0.8, up: (hip - b[w][1]) / torso }))
      .filter(o => o.up > 0.3 && (o.w[2] === undefined || o.w[2] > 0.3)).sort((p, q) => q.up - p.up)[0];
    if (!c) return; const s = torso * 0.95; this.tip = { x: c.x - s / 2, y: c.y - s / 2, s }; this.tries = 0;
  }
  /** m: this look's hand, as measure() gives it, or null. W, H: the picture's size. */
  hand(m, W, H, t) {
    if (!m) { if (this.locked && ++this.miss > 9) { this.locked = false; this.crop = null; this.v = null; } else if (this.locked && this.crop && this.miss > 2) { const g = this.crop.s * 0.06; this.crop = { x: this.crop.x - g, y: this.crop.y - g, s: this.crop.s + 2 * g }; } return; }
    const x = m.x * W, y = m.y * H, size = 0.19 * focal(W, H) / m.z, want = clamp(size * 3.3, 90, 4000), small = Math.min(W, H);
    const old = this.at; this.at = { x, y, t }; this.miss = 0; this.tries = 0; this.tip = null;
    // A hand that isn't raised is probably the wrong one, so look at the whole body again and pick the higher.
    this.low = m.hang > 0.3 && !this.keep ? (this.low || t) : 0; if ((this.low && t - this.low > 500) || (m.hang > 0.5 && !this.locked)) { this.locked = false; this.crop = null; this.low = 0; this.turn = 1; return; }
    const v = old && t - old.t < 150 ? [(x - old.x), (y - old.y)] : [0, 0];
    if (want > small * (this.locked && !this.crop ? 0.62 : 0.85)) { this.locked = true; this.crop = null; return; }        // close enough to see without zooming
    const s = this.crop && this.locked ? this.crop.s + clamp(want - this.crop.s, -0.1 * this.crop.s, 0.1 * this.crop.s) : want;
    this.locked = true; this.crop = { x: x + v[0] * 0.8 - s / 2, y: y + v[1] * 0.8 - s / 2, s };
  }
}

export class Tracker {
  constructor(on) { this.on = on; this.video = document.createElement('video'); this.video.playsInline = true; this.video.muted = true; this.idle = false; this.ms = []; this.ticks = []; this.fps = 0; this.now = null; this.model = 'full'; this.find = new Finder(); }

  /** Loads once, however many times it is asked. */
  load(slow) { return this.loading || (this.loading = this.open(slow).catch(e => { this.loading = null; throw e; })); }
  async open(slow) {
    const v = 'vision/';
    const [code, loader, wasm, full, lite, body] = await Promise.all([get('worker.js', 'url'), get(v + 'vision_wasm_internal.js', 'url'), get(v + 'vision_wasm_internal.wasm', 'url'), get(v + 'hand_full.task'), get(v + 'hand_lite.task'), get(v + 'pose_lite.task')]);
    this.worker = new Worker(code); this.worker.onmessage = e => this.reply(e.data);
    this.worker.onerror = e => { if (this.wait) { this.wait.no(new Error(e.message || 'worker')); this.wait = null; } else this.on.broke(new Error(e.message || 'worker')); };
    this.model = slow ? 'lite' : 'full'; await this.ask({ files: { loader, wasm, full, lite, body }, setup: this.model });
  }
  ask(m) { this.idle = false; return new Promise((yes, no) => { this.wait = { yes, no }; this.worker.postMessage(m); }); }
  async cameras() { try { return (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === 'videoinput'); } catch { return []; } }

  async start(id) {
    this.stop(); this.stopped = false; const run = this.run;
    const big = Math.min(screen.width, screen.height) >= 700;                  // a TV, computer or tablet: you'll be further away
    const video = { width: { ideal: big ? 1920 : 1280 }, height: { ideal: big ? 1080 : 720 }, frameRate: { ideal: 30 } }; if (id) video.deviceId = { exact: id }; else video.facingMode = 'user';
    if (!navigator.mediaDevices) throw Object.assign(new Error('no camera here'), { name: 'NotFoundError' });
    const s = await navigator.mediaDevices.getUserMedia({ audio: false, video });
    if (this.stopped || this.run !== run) { s.getTracks().forEach(t => t.stop()); return; }
    this.stream = s; this.video.srcObject = s; const tr = s.getVideoTracks()[0]; this.id = tr.getSettings().deviceId; tr.onended = () => { if (!this.stopped) this.on.ended(); };
    await this.video.play();
    const step = (now, meta) => { if (this.run !== run) return; this.video.requestVideoFrameCallback(step); this.send(meta && meta.captureTime ? Math.min(now, meta.captureTime) : now); };
    this.video.requestVideoFrameCallback(step);
  }
  stop() { this.stopped = true; this.run = (this.run || 0) + 1; this.find = new Finder(); if (this.stream) { this.stream.getTracks().forEach(t => t.stop()); this.stream = null; } }

  async send(t) {
    if (!this.idle) return; this.idle = false;
    try {
      const v = this.video, W = v.videoWidth, H = v.videoHeight, look = this.find.next(), c = look.crop;
      let f; if (c) { const n = Math.round(Math.min(c.s, 320)); f = await createImageBitmap(v, Math.round(c.x), Math.round(c.y), Math.round(c.s), Math.round(c.s), { resizeWidth: n, resizeHeight: n }); }
      else { const k = Math.min(1, 640 / Math.max(W, H)); f = await createImageBitmap(v, { resizeWidth: Math.round(W * k), resizeHeight: Math.round(H * k) }); }
      this.sent = { c, W, H }; this.worker.postMessage({ frame: f, t, kind: look.kind }, [f]);
    } catch { this.idle = !this.wait; }
  }

  reply(m) {
    if (m.ready || m.failed) { const w = this.wait; this.wait = null; this.idle = true; if (w) m.ready ? w.yes() : w.no(new Error(m.why)); return; }
    if (this.wait) return; this.idle = true; if (m.why) this.why = m.why;
    const n = performance.now(), { c, W, H } = this.sent; this.ticks.push(n); while (n - this.ticks[0] > 1500) this.ticks.shift();
    this.fps = this.ticks.length > 1 ? (this.ticks.length - 1) * 1000 / (n - this.ticks[0]) : 0;
    if (m.kind === 'body') { this.find.body(m.body && m.body.map(p => [p[0] * W, p[1] * H, p[2]])); this.on.frame(null, m.t); return; }
    let r = null;
    if (m.hand) {
      if (c) m.hand.p = m.hand.p.map(p => [(c.x + p[0] * c.s) / W, (c.y + p[1] * c.s) / H]);
      r = measure(m.hand, W, H); r.p = m.hand.p; this.ms.push(m.ms); if (this.ms.length > 40) this.ms.shift();
      // A slower device gets the lighter hand model, once, by itself.
      if (this.model === 'full' && this.ms.length === 40 && median(this.ms) > 42) { this.model = 'lite'; this.ms = []; this.on.slow(); this.ask({ setup: 'lite' }).catch(e => this.on.broke(e)); }
    }
    this.find.hand(r, W, H, m.t); this.now = r; this.crop = c; this.on.frame(r, m.t);
  }
}
