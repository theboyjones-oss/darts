// Every sound is made on the spot, so there is nothing to download.
let ac = null, out = null, noise = null; export const sound = { on: true, crowd: 'on', caller: true };
export function wake() { try { if (!ac) { ac = new (window.AudioContext || window.webkitAudioContext)(); out = ac.createDynamicsCompressor(); out.connect(ac.destination); noise = ac.createBuffer(1, ac.sampleRate, ac.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; } if (ac.state !== 'running') ac.resume(); } catch { /* silent is fine */ } }
const ok = () => sound.on && ac && ac.state === 'running';
function hiss(f, q, vol, len, type = 'bandpass', to = f, at = 0) { const s = ac.createBufferSource(), b = ac.createBiquadFilter(), g = ac.createGain(), t = ac.currentTime + at; s.buffer = noise; b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f, t); b.frequency.exponentialRampToValueAtTime(to, t + len); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + len); s.connect(b).connect(g).connect(out); s.start(t, Math.random() * 0.4); s.stop(t + len); }
function tone(f, to, vol, len, type = 'sine', at = 0) { const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime + at; o.type = type; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(to, t + len); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + len); o.connect(g).connect(out); o.start(t); o.stop(t + len); }
const bell = (n, at, vol = 0.12, len = 0.7) => { const f = 392 * 2 ** (n / 12); tone(f, f, vol, len, 'triangle', at); tone(f * 3, f * 3, vol * 0.18, len * 0.4, 'sine', at); };
export const sfx = {
  grab() { if (ok()) { tone(1500, 1900, 0.07, 0.07, 'triangle'); hiss(4200, 5, 0.1, 0.04); } },
  loose() { if (ok()) hiss(900, 1.1, 0.4, 0.3, 'bandpass', 3000); },
  hit(wall) { if (!ok()) return; if (wall) { tone(110, 45, 0.6, 0.16); hiss(420, 0.7, 0.5, 0.12, 'lowpass'); } else { tone(210, 62, 0.85, 0.12); hiss(1100, 0.8, 0.85, 0.07, 'lowpass'); hiss(3400, 2, 0.22, 0.03); tone(1240, 1180, 0.05, 0.18, 'triangle', 0.01); } },
  score(v) { if (!ok()) return; const n = v >= 50 ? [0, 4, 7, 12, 16] : v >= 38 ? [0, 4, 7, 12] : v >= 20 ? [0, 7] : v ? [0] : []; n.forEach((s, i) => bell(s, 0.12 + i * 0.07)); if (!v) tone(190, 130, 0.12, 0.3, 'triangle', 0.1); },
  visit(v) { if (ok() && v >= 60) [0, 4, 7, 12, 16, 19, 24].slice(0, v >= 140 ? 7 : v >= 100 ? 6 : 4).forEach((s, i) => bell(s, 0.1 + i * 0.09, 0.13, 1.1)); },
  bust() { if (ok()) [5, 2, -3].forEach((s, i) => bell(s - 12, i * 0.16, 0.14, 0.5)); },
  win() { if (ok()) [0, 4, 7, 12, 7, 12, 16, 19, 24].forEach((s, i) => bell(s, i * 0.12, 0.15, 1.3)); },
};

/* ---------- the crowd and the caller, from recordings ---------- */
const got = {}, NAMES = ['murmur', 'cheer1', 'cheer2', 'cheer3', 'big1', 'big2', 'roar', 'clap', 'aww', 'ooh', 'sing']; let room = null, desk = null, meter = null, wave = null, clips = null, loading = null;
const fetched = async u => { const r = await fetch(u); if (!r.ok) throw new Error(u); return r; };
/** Fetches everything once, after the first tap. The game plays on without them if they don't arrive. */
export function loadSounds() {
  if (!ac || loading) return loading || Promise.resolve(); room = ac.createGain(); room.gain.value = ROOM; room.connect(out); desk = ac.createGain(); desk.gain.value = 1.15; meter = ac.createAnalyser(); meter.fftSize = 512; wave = new Uint8Array(512); desk.connect(meter); meter.connect(ac.destination);
  loading = Promise.all([(async () => { const [ix, all] = await Promise.all([fetched('sound/caller.json').then(r => r.json()), fetched('sound/caller.mp3').then(r => r.arrayBuffer())]); clips = { ix, all }; })().catch(e => console.warn(e)), ...NAMES.map(async n => { try { got[n] = await ac.decodeAudioData(await (await fetched(`sound/${n}.mp3`)).arrayBuffer()); } catch (e) { console.warn(e); } })]); return loading;
}
const ROOM = 0.35, UNDER = 0.14;   // the crowd's volume, and how far it drops while Dave is talking
const LOUD = { off: 0, quiet: 0.4, on: 1 }, last = {};
export const crowd = {
  bed: null, level: 0, live: new Set(),
  /** The hubbub: 0 silent, 0.25 hushed while you aim, 1 normal, 1.6 buzzing. */
  hum(v, secs = 0.8) {
    if (!ac || !room) return; this.level = v; if (!this.bed) { if (!got.murmur) { loading.then(() => { if (this.level && got.murmur && !this.bed) this.hum(this.level); }); return; } this.bed = ac.createGain(); this.bed.gain.value = 0; this.bed.connect(room); this.loop(); }
    const g = this.bed.gain, t = ac.currentTime; g.cancelScheduledValues(t); g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(v * 0.34 * (sound.on ? LOUD[sound.crowd] : 0), t + secs);
  },
  loop() { const early = (this.due || 0) - ac.currentTime; if (early > 0.2) return void setTimeout(() => this.loop(), Math.max(250, early * 1000));   // the clock stops while the app is away, and nothing may pile up
    const b = got.murmur, len = b.duration - 1.6, s = ac.createBufferSource(), g = ac.createGain(), t = ac.currentTime + 0.05; s.buffer = b; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(1, t + 1.4); g.gain.setValueAtTime(1, t + len); g.gain.linearRampToValueAtTime(0, t + len + 1.4); s.connect(g).connect(this.bed); s.start(t); this.due = t + len - 0.05; setTimeout(() => this.loop(), len * 1000); },
  /** Plays a reaction. Give several names and it picks one it didn't use last time. */
  play(names, vol = 1, wait = 0, rate = 0.97 + Math.random() * 0.07) {
    if (!ok() || sound.crowd === 'off') return null; const l = [].concat(names).filter(n => got[n]); if (!l.length) return null; const n = l.length > 1 ? l.filter(x => x !== last.crowd)[Math.floor(Math.random() * (l.length - 1))] : l[0]; if (l.length > 1) last.crowd = n;
    const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = got[n]; s.playbackRate.value = rate; g.gain.value = vol * LOUD[sound.crowd]; s.connect(g).connect(room); s.start(ac.currentTime + wait); const h = { stop: (f = 0.6) => { const t = ac.currentTime; g.gain.cancelScheduledValues(t); g.gain.setValueAtTime(g.gain.value, t); g.gain.linearRampToValueAtTime(0, t + f); try { s.stop(t + f + 0.02); } catch { /* over */ } } }; this.live.add(h); s.onended = () => this.live.delete(h); return h;
  },
  settle(f = 0.7) { for (const h of this.live) h.stop(f); },
  stop() { this.settle(0.4); this.hum(0, 0.4); },
};
export const caller = {
  now: null, run: 0,
  get talking() { return !!this.now; },
  /** How loud he is at this instant, 0 to 1: it moves his mouth. */
  level() { if (!this.now || !meter) return 0; meter.getByteTimeDomainData(wave); let s = 0; for (const v of wave) s += (v - 128) ** 2; return Math.min(1, Math.sqrt(s / wave.length) / 42); },
  has(k) { return !!(clips && clips.ix[k] && sound.on && sound.caller && ok()); },
  pick(...l) { l = l.filter(k => clips && clips.ix[k] && k !== last.call); const k = l[Math.floor(Math.random() * l.length)]; last.call = k; return k; },
  /** Says one line after another. Resolves when he has finished, or straight away if he can't speak.
   *  who = 1 swaps the "Player one," at the front of a line for a "Player two,": each line's index says where that ends. */
  async say(keys, who = 0, gap = 0.12, vol = 1) {
    this.hush(); const run = this.run; for (const k of [].concat(keys)) {
      if (!k || !this.has(k)) continue; try { const [a, n, cut] = clips.ix[k], get = (a, n) => ac.decodeAudioData(clips.all.slice(a, a + n)), swap = who && cut ? this.pick(...Object.keys(clips.ix).filter(q => /^two\d/.test(q))) : null, b = await get(a, n), h = swap ? await get(...clips.ix[swap]) : null; if (this.run !== run) return; const lead = h ? clips.ix[swap][2] : 0, skip = h ? cut : 0, len = lead + b.duration - skip; await new Promise(done => { const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = b; g.gain.value = vol; s.connect(g).connect(desk); const over = () => { clearTimeout(late); if (this.run === run) this.now = null; done(); }, late = setTimeout(over, (len + 2) * 1000); s.onended = over;   /* the game waits for him, so never for ever */ let f = null; if (h) { f = ac.createBufferSource(); f.buffer = h; f.connect(g); } this.now = { s, f, k, who }; const r = room.gain, t = ac.currentTime; r.cancelScheduledValues(t); r.setTargetAtTime(UNDER, t, 0.08); r.setTargetAtTime(ROOM, t + len * 0.85, 0.35); if (f) f.start(t); s.start(t + lead, skip); }); } catch (e) { console.warn(e); }
      if (this.run !== run) return; await new Promise(r => setTimeout(r, gap * 1000));
    }
  },
  hush() { this.run++; if (this.now) { try { if (this.now.f) this.now.f.stop(); this.now.s.stop(); } catch { /* over */ } this.now = null; } },
};
export const sleep = ms => new Promise(r => setTimeout(r, ms));
sound.pause = off => { if (ac) off ? ac.suspend() : ac.resume(); };
