import { Scene } from './scene.js';
import { Tracker } from './tracker.js';
import { DartHand, PAR, drift, median, clamp } from './hand.js';
import { hit, Match } from './board.js';
import { Dave } from './dave.js';
import { person, portrait } from './players.js';
import { RIVALS, Rival, shoot } from './rival.js';
import { ROUNDS, ME, who as whois, draw, versus, finish } from './cup.js';
import { guess, add, rise } from './form.js';
import { showHit, hideHit } from './smoke.js';
import { sfx, sound, wake, loadSounds, crowd, caller, sleep } from './sound.js';

const $ = s => document.querySelector(s), body = document.body, N = window.Native || null, view = $('#view');
const store = {
  get(k, d) { try { const v = N ? N.load(k) : localStorage.getItem('darts_' + k); return v ? JSON.parse(v) : d; } catch { return d; } },
  set(k, v) { try { const s = JSON.stringify(v); N ? N.save(k, s) : localStorage.setItem('darts_' + k, s); } catch { /* private mode */ } },
};
const G = { mode: 'load', finger: false, kind: store.get('kind', 'free'), side: store.get('side', store.get('two', false) ? '2' : '1'), foe: store.get('foe', 'Barry Holt'), who: 0, first: 1, wins: [0, 0], sides: [], opt: { speed: 'normal', forgive: 'normal', feel: 'normal', sound: true, crowd: 'off', caller: true, double: true, ...store.get('opt', {}) }, par: store.get('par', null), shape: store.get('shape', 0), warm: null, match: null, wait: 0, close: false, best: store.get('best', {}), miss: 0, look: 0, throws: 0 };
G.form = store.get('form', null) || guess(G.best);   // how well player one has been doing, for the World Championship
if (!store.get('nocrowd', false)) { G.opt.crowd = 'off'; store.set('opt', G.opt); store.set('nocrowd', true); }   // 0.5: the crowd is now something you switch on
const tune = () => { sound.on = G.opt.sound; sound.crowd = G.opt.crowd; sound.caller = G.opt.caller; scene.crowd = G.opt.crowd !== 'off'; };
const scene = new Scene(view); tune(); let tracker = null, hand = null;

/* ---------- the hand ---------- */
function newHand() {
  hand = new DartHand({
    grab() { if (G.mode !== 'play') { if (G.pinch && performance.now() > G.pinch) $('#next').click(); return; } if (G.match.over || G.again) return again(); sfx.grab(); buzz(0); scene.ready(true); hideCall(); tension(); spot(2.4); },
    loose(r) { if (G.mode === 'play') loose(r); },
    settle(r) { if (G.mode === 'play') settle(r); },
    slack(why) { if (G.mode === 'play') say({ still: ['No throw there', 'Swing your hand forward as you let go'], lost: ['Lost sight of your hand', 'Hold it up again'], down: ['Dart put away', 'Raise your hand for another'] }[why], 1900); },
    learn(k) { if (G.who) return void (G.guest.shape = k); G.shape = k; store.set('shape', k); },
  }, { ...G.opt, shape: G.who ? G.guest.shape : G.shape });
}
function onFrame(m, t) { if (G.finger || !hand || (G.mode !== 'play' && !G.pinch)) return; if (m) G.look = performance.now(); hand.busy = !!G.wait || theirs(); hand.feed(m, t); tracker.find.keep = hand.state === 'held' || hand.state === 'after'; }

/* ---------- one player, two, or you against an opponent ---------- */
const duo = () => !!G.cup || (G.side !== '1' && G.kind !== 'free'), foe = () => G.cup ? G.cup.foe : G.side === '3' && duo() ? RIVALS.find(o => o.name === G.foe) || RIVALS[0] : null, theirs = () => G.who === 1 && !!foe() && !G.warm && !G.match.over;
const NAMES = { get 0() { return foe() ? 'You' : 'Player one'; }, get 1() { const o = foe(); return o ? o.first : 'Player two'; } }, wins = i => foe() && !i ? 'You win' : NAMES[i] + ' wins';
const fresh = () => { G.guest = { par: null, shape: 0, first: [] }; G.wins = G.cup ? [...G.cup.c.legs] : [0, 0]; G.first = opener(); G.who = 0; G.done = false; }, opener = () => 1 - (G.wins[0] + G.wins[1]) % 2; fresh();
/** Player two's strength is learnt from their first three throws, which can't go high or low because of it. */
const learning = () => !!G.who && !G.guest.par;
const par = () => G.who ? G.guest.par || G.par || PAR : G.par || PAR;
function turn(who) { rival.stop(); if (foe()) rival.set(foe()); G.who = who; G.match = G.sides[who]; if (hand) hand.shape = who ? G.guest.shape : G.shape; }
/** Where a throw lands: where you aimed, higher if it was harder than usual and lower if softer. */
function landing(r) { const ratio = r.speed / par(); return { x: r.x, y: r.y + (G.warm || learning() ? 0 : drift(ratio, G.finger ? 'easy' : G.opt.forgive, G.finger ? 0 : r.far)), ratio }; }
function loose(r) {
  sfx.loose(); buzz(1); scene.mark(null); G.wait = 1; G.close = true; hint(); const at = landing(r); G.strength = at.ratio;
  scene.throw(at, clamp(0.44 / Math.max(0.5, at.ratio) ** 0.6, 0.3, 0.62), landed);
}
function settle(r) {
  const at = landing(r); G.strength = at.ratio; G.off = at.y - r.y; scene.steer(at);
  if (G.finger) return; if (G.warm) { G.warm.push(r.speed); } else if (learning()) { G.guest.first.push(r.speed); if (G.guest.first.length === 3) G.guest.par = clamp(median(G.guest.first), 0.9, 7); } else if (G.who) { G.guest.par = clamp(par() + (clamp(r.speed, par() * 0.6, par() * 1.5) - par()) * 0.06, 0.9, 7); } else { G.par = clamp(par() + (clamp(r.speed, par() * 0.6, par() * 1.5) - par()) * 0.06, 0.9, 7); store.set('par', G.par); }
}
/** The opponent throws: a moment to settle, longer before the first dart, and never while Dave is talking. */
let bowling = 0;
function bowl(ms) {
  clearTimeout(bowling); const run = G.run, since = performance.now(), go = () => {
    if (G.run !== run || G.mode !== 'play' || G.wait || !theirs()) return; if (performance.now() - since < ms || caller.talking) return void (bowling = setTimeout(go, 100));
    G.wait = 1; hideCall(); tension(); rival.throw(() => { if (G.run !== run) return; sfx.loose(); G.close = true; G.strength = 1; G.off = 0; scene.throw(shoot(G.cup ? G.cup.play : foe(), G.match), 0.44, landed, rival.from); });
  }; go();
}
/** The room holds its breath when the third dart could make a huge score, or this dart could win. */
function tension() { crowd.settle(0.5); const m = G.match, o = !G.warm && m.out; if (!G.warm && ((m.visit.length === 2 && m.sum >= 100) || (o && o.length === 1))) G.tense = crowd.play('ooh', 0.75, 0.25, 1); }
const party = () => G.opt.crowd !== 'off';

function landed(d) {
  const h = hit(d.land.x, d.land.y); sfx.hit(!h.on); scene.flash(h); buzz(2); G.throws++; if (G.tense) { G.tense.stop(0.12); G.tense = null; }
  if (G.warm) {
    const n = G.warm.length; call(n < 3 ? `${n} of 3` : 'Ready', n < 3 ? 'Keep them natural' : 'That’s your usual strength', n >= 3); if (n >= 3) { G.par = clamp(median(G.warm), 0.9, 7); store.set('par', G.par); } crowd.play(n < 3 ? 'clap' : ['cheer1', 'cheer2'], n < 3 ? 0.4 : 0.8); G.kick = n < 3 ? 1 : 2;
    chalk(); return later(n < 3 ? 1250 : 1800, () => { G.close = false; if (n >= 3) { G.warm = null; scene.clearDarts(); begin(); } G.wait = 0; ready(); });
  }
  const r = G.match.add(h); if (!party()) sfx.score(r.bust ? 0 : h.value); chalk(); const good = h.value >= 40 || h.times === 3 || h.n === 25;
  if (!r.end) { if (good) { crowd.play(['cheer1', 'cheer2', 'cheer3'], h.value >= 50 ? 0.85 : 0.6); G.kick = h.value >= 50 ? 2 : 1.5; } else if (!h.value) { crowd.play('aww', 0.6); } }
  const how = G.strength, note = Math.abs(G.off) > 0.02 ? (how > 1 ? 'A bit hard, so it flew high' : 'A bit soft, so it dropped') : h.value ? '' : h.name;
  showHit(h.short, note, good);   // T20, D16, 5, 25, Bull or Miss, gone in a puff of smoke after a second
  if (!r.end) return later(theirs() ? 1000 : 1250, () => { G.close = false; G.wait = 0; ready(); });
  if (theirs() || (foe() && G.who)) rival.feel(r.won ? 'happy' : r.bust || r.sum < 10 ? 'sad' : r.sum >= 60 ? 'happy' : 'normal'); later(1200, () => visit(r));
}

/** Three darts are in: the caller calls it, the crowd answers, and the next three begin. */
async function visit(r) {
  const run = G.run, live = () => G.run === run, m = G.match, k = m.kind, key = m.down ? k + (m.double ? 'd' : '') : k, b = G.best[key] || 0, s = r.sum, bot = !!foe() && G.who === 1; let lines, least = 1500; G.close = false; if (m.down && !G.who && (foe() || !duo())) { G.form = add(G.form, r.bust ? 0 : s, m.visit.length); store.set('form', G.form); }
  if (r.won) {
    if (!bot && (!b || m.darts < b)) { G.best[key] = m.darts; store.set('best', G.best); } if (!party()) sfx.win(); crowd.play('roar'); if (!bot) scene.rain(); G.kick = 2; if (duo()) G.wins[G.who]++; if (G.cup) legOver(m); else call('Game shot!', duo() ? `${wins(G.who)} in ${m.darts} darts` : `${k} in ${m.darts} darts`, true, true); chalk(); scene.cheer(5.2, 2, true); G.cheer = true; lines = [(G.cup && !G.done ? 'leg' : 'win') + (G.who + 1)]; least = 4600;
  } else if (r.bust) { if (!party()) sfx.bust(); crowd.play('aww'); call('Bust', `Back to ${m.left}`); lines = ['bust']; } else {
    if (!m.down && s > b) { G.best[key] = s; store.set('best', G.best); } if (!party()) sfx.visit(s);
    call(String(s), s === 180 ? 'One hundred and eighty!' : 'from three darts', s >= 60, s >= 100);
    if (s === 180) { crowd.play('roar', 1, 0.15); scene.rain(); G.kick = 2; G.cheer = true; scene.cheer(7, 2, true); lines = ['s180']; least = 5200; }
    else if (s >= 100) { crowd.play(['big1', 'big2'], 1, 0.35); if (s >= 140) scene.rain(); G.kick = 2; lines = ['s' + s]; later(700, () => scene.cheer(2.8, 2, s >= 140)); least = 3300; }
    else if (s >= 60) { crowd.play(['cheer1', 'cheer2', 'cheer3'], 0.85, 0.4); G.kick = 1.6; lines = ['s' + s]; }
    else if (s > 15) { crowd.play('clap', s >= 30 ? 0.55 : 0.35, 0.5); G.kick = 1; lines = ['s' + s]; }
    else { crowd.play('aww', 0.7, 0.3); lines = [s ? 's' + s : 'none']; G.sulk = s < 6; }
  }
  await Promise.all([caller.say(lines), sleep(party() ? least : Math.min(least, 1900))]); if (!live()) return; G.cheer = G.sulk = false; scene.cut = 0;
  if (r.won || s >= 100) G.tune = crowd.play('sing', 0.5, 0, 1);
  if (r.won) { G.wait = 0; return ready(); }
  hideCall(); scene.clearDarts(); m.next(); if (duo()) turn(1 - G.who); chalk(); G.wait = 0; ready(); needs();
}
/** "Player one, you require 121", but only when it can be finished with these three darts. */
function needs() { const m = G.match; if (m.down && m.out) later(350, () => { if (G.mode === 'play' && hand.state !== 'held' && !G.wait) caller.say('r' + m.left, G.who); }); }
const later = (ms, f) => { const id = G.run; setTimeout(() => { if (G.run === id) f(); }, ms); };
const buzz = k => { if (N && !G.finger) N.haptic(k); };

function chalk() {
  const m = G.match, names = m ? m.visit.map(h => h.short) : [];
  if (G.warm) return scene.write({ label: 'Warm-up', big: String(G.warm.length), small: 'of 3 throws', visit: [], sum: '' });
  if (duo()) { const o = m.out; return scene.write({ duo: G.sides.map((q, i) => ({ name: foe() ? NAMES[i] : 'Player ' + (i + 1), left: String(q.left), wins: G.wins[i], on: i === G.who })), small: o ? o.join('  ') : '', visit: names, sum: m.sum }); }
  if (m.down) { const o = m.out; return scene.write({ label: 'To go', big: String(m.left), small: o ? o.join('  ') : m.darts === 1 ? '1 dart' : `${m.darts} darts`, visit: names, sum: m.sum }); }
  scene.write({ label: 'Total', big: String(m.total + (m.visit.length < 3 ? m.sum : 0)), small: `Best three: ${G.best.free || 0}`, visit: names, sum: m.sum });
}
function ready() { scene.ready(!theirs()); G.again = G.match && G.match.over; hint(); spot(5); if (theirs()) bowl(G.match.visit.length ? 250 : 1500); }
/** One dart from winning on a double, or the bull: lights it up for a few seconds, so you can see where it is. */
function spot(secs) { const o = !G.warm && G.match && !theirs() && G.match.out; scene.mark(o && o.length === 1 && /^(D|Bull)/.test(o[0]) ? o[0] : null, secs); }
function again() { hand.drop(true); onward(); }
const onward = () => G.done ? cup() : begin();
function begin() { G.run = (G.run || 0) + 1; G.wait = 0; G.close = false; G.again = false; G.sides = [0, 1].map(() => new Match(G.cup ? '501' : G.kind, !!G.cup || G.opt.double)); G.first = duo() && !G.warm ? 1 - G.first : 0; if (G.cup) G.cup.play = rise(G.cup.foe, G.form); turn(G.first); G.cheer = G.sulk = false; scene.cut = 0; crowd.settle(1.2); caller.hush(); scene.clearDarts(); hideCall(); hideHit(); chalk(); ready(); welcome(); if (G.cup && !G.warm) announce(); }
/** He opens every game, as soon as the sounds are in. */
async function welcome() { const run = G.run; await loadSounds(); await sleep(250); if (G.run !== run || G.mode !== 'play') return; crowd.hum(1); if (hand.state !== 'held' && !G.wait) { crowd.play(['cheer1', 'cheer2', 'cheer3'], 0.7); G.kick = 2; caller.say(G.warm || !G.match.down ? 'on' : 'first' + (G.who + 1)); } }

/* ---------- words on screen ---------- */
const more = (a, b, c) => G.cup ? G.done ? c : b : a;
let sayUntil = 0;
function put(a, b) { const h = $('#hint'); if (!a) return h.classList.remove('on'); if (h.dataset.k !== a + b) { h.dataset.k = a + b; h.children[0].textContent = a; h.children[1].textContent = b; } h.classList.add('on'); }
function say(p, ms) { sayUntil = performance.now() + ms; put(...p); }
function hint() {
  const now = performance.now(); if (G.mode !== 'play') return; if (theirs()) { sayUntil = 0; return put(NAMES[1] + '’s throw', ''); } if (G.wait) { sayUntil = 0; return put(''); } if (now < sayUntil) return;
  if (G.finger) return hand.state === 'held' ? put('Flick up and let go', '') : put(duo() && !foe() && !G.again ? NAMES[G.who] + ': press and hold' : 'Press and hold', G.again ? more('to play again', 'for the next leg', 'to see the draw') : 'then slide to aim');
  if (hand.state === 'held') return G.throws < 4 || G.warm ? put('Throw!', 'Hand back, then forward, and open your fingers') : put('');
  const me = duo() && !foe() ? NAMES[G.who] + ': ' : '', low = t => me ? me + t[0].toLowerCase() + t.slice(1) : t;
  if (now - G.look > 700) return put(low('Raise your throwing hand'), now - G.look > 7000 ? 'More light helps, and so does a plain background' : 'Looking for you');
  put(G.again ? 'Pinch ' + more('to play again', 'for the next leg', 'to see the draw') : low('Pinch to pick up a dart'), G.throws < 6 ? 'Finger and thumb together, hand up' : '');
}
let callT = 0;
function call(a, b, big, stay) { const c = $('#call'); clearTimeout(callT); c.className = ''; c.children[0].textContent = a; c.children[1].textContent = b || ''; void c.offsetWidth; c.className = (stay ? 'stay' : 'on') + (big ? ' big' : ''); }
function hideCall() { $('#call').className = ''; }

const pip = $('#pip').getContext('2d'); let pipAt = 0;
const BONES = [[0, 1, 2, 3, 4], [0, 5, 6, 7, 8], [5, 9, 10, 11, 12], [9, 13, 14, 15, 16], [13, 17, 18, 19, 20], [0, 17]];
/** The little picture: you, mirrored, zooming in with the tracker, with your hand drawn on top. */
function drawPip(now) {
  if (now - pipAt < 60 || !tracker || !tracker.stream) return; pipAt = now; const v = tracker.video, W = v.videoWidth, H = v.videoHeight, c = pip.canvas; if (!W) return;
  const a = H > W ? 1 : 4 / 3; if (c.width !== Math.round(180 * a)) { c.width = Math.round(180 * a); c.height = 180; }
  const k = tracker.find.locked ? tracker.crop : null, side = k ? Math.min(Math.max(k.s * 1.5, 120), Math.min(W / a, H)) : Math.min(W / a, H), cx = k ? k.x + k.s / 2 : W / 2, cy = k ? k.y + k.s / 2 : H / 2, to = { x: clamp(cx, side * a / 2, W - side * a / 2), y: clamp(cy, side / 2, H - side / 2), s: side };
  const p = G.pip || (G.pip = to); for (const q of ['x', 'y', 's']) p[q] += (to[q] - p[q]) * 0.25; const x0 = p.x - p.s * a / 2, y0 = p.y - p.s / 2, z = c.height / p.s;
  pip.save(); pip.translate(c.width, 0); pip.scale(-1, 1); pip.drawImage(v, x0, y0, p.s * a, p.s, 0, 0, c.width, c.height);
  const m = tracker.now; if (m && m.p && now - G.look < 250) { const held = hand.state === 'held'; pip.strokeStyle = held ? '#ffcf4a' : '#f7efdc'; pip.lineWidth = 3; pip.lineJoin = pip.lineCap = 'round'; pip.shadowColor = '#000'; pip.shadowBlur = 4; for (const b of BONES) { pip.beginPath(); b.forEach((i, j) => { const x = (m.p[i][0] * W - x0) * z, y = (m.p[i][1] * H - y0) * z; j ? pip.lineTo(x, y) : pip.moveTo(x, y); }); pip.stroke(); } }
  pip.restore();
}

/* ---------- pages ---------- */
function mode(m, html) { G.mode = m; G.pinch = 0; $('#sheet').className = ''; body.className = m + (G.finger ? ' finger' : ' hand'); if (html !== undefined) $('#sheet').innerHTML = html; const b = $('#sheet .go'); if (b && m === 'page') b.focus({ preventScroll: true }); if (N) N.keepOn(m === 'play'); }
const pick = (id, title, now, list) => `<fieldset class="pick" id="${id}"><legend>${title}</legend>${list.map(([k, t, s]) => `<button data-v="${k}" aria-pressed="${k === now}">${t}${s ? `<small>${s}</small>` : ''}</button>`).join('')}</fieldset>`;
const onPick = (id, f) => { const e = $('#' + id); if (e) e.onclick = v => { const b = v.target.closest('button'); if (!b) return; for (const o of e.querySelectorAll('button')) o.setAttribute('aria-pressed', o === b); f(b.dataset.v); }; };
const I = d => `<svg viewBox="0 0 60 60" fill="none" stroke="#f7efdc" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`, A = '#e0b05a';
const STEPS = `<ol class="steps">
<li>${I(`<path d="M20 52c-2-9-8-14-8-22 0-4 4-5 6-1l3 5V14c0-4 5-4 5 0v11-15c0-4 6-4 6 0v15-12c0-4 5-4 5 0v13-8c0-4 5-4 5 0v17c0 8-4 11-4 17"/><path stroke="${A}" d="M50 16V4m-5 5 5-5 5 5"/>`)}Raise your hand</li>
<li>${I(`<path d="M16 54c-2-8-5-12-4-20 1-6 8-10 16-9l10 2c4 1 4 6 0 6l-9-1m-1-7 8-6c4-3 7 2 4 5l-5 6M27 38l9 2c4 1 3 6-1 6l-8-1m7 1c0 4-3 8-8 8"/><path stroke="${A}" d="M34 28l22-14m0 0-8 0m8 0-3 7"/>`)}Pinch: you have a dart</li>
<li>${I(`<circle cx="30" cy="30" r="21"/><circle cx="30" cy="30" r="9"/><circle cx="30" cy="30" r="1.8" fill="${A}" stroke="${A}"/><path stroke="${A}" d="M30 2v9m0 38v9M2 30h9m38 0h9"/>`)}Move to aim</li>
<li>${I(`<path stroke="${A}" d="M20 34 54 14m0 0-10-1m10 1-5 9"/><path d="M6 24c5-6 9-8 14-8M4 40c4-2 7-3 10-3M12 54c5-2 8-5 11-9"/>`)}Throw and open your fingers</li></ol>`;

/** Puts everything away, ready for a page of words. */
function leave() { G.run = (G.run || 0) + 1; clearTimeout(bowling); crowd.stop(); caller.hush(); drag = null; scene.cut = 0; scene.clearDarts(); scene.ready(false); scene.mark(null); scene.slatesOn(false); hideCall(); hideHit(); G.wait = 0; G.close = false; G.warm = null; G.done = false; }
function home() {
  leave(); if (tracker) tracker.stop(); G.finger = false; G.cup = null; const cp = store.get('cup', null);
  mode('page', `<div class="half main"><h1 class="logo">Darts <small>With Dave!</small></h1><p class="lead">Throw with your real hand. The camera does the rest.</p><button class="go" id="go">Start</button><div class="acts"><button class="alt" id="fin">Play by touch or mouse</button><button class="alt cupgo" id="cupgo">${CUP}<span>World Championship${cp && !cp.champion && cp.out < 0 ? `<small>Carry on: ${ROUNDS[cp.round].toLowerCase()}</small>` : ''}</span></button></div><p class="note">${N ? 'Version ' + N.version() + '. ' : ''}Stand the screen at about head height, 1 to 3 metres away. The camera picture never leaves this device.</p></div><div class="half set"><div class="opts">${pick('kind', 'Game', G.kind, [['free', 'Practice'], ['301', '301'], ['501', '501']])}${pick('two', 'Play', duo() ? G.side : '1', [['1', 'Alone'], ['2', 'A friend'], ['3', 'An opponent']])}${pick('dbl', 'Finish on', G.opt.double ? 'y' : 'n', [['y', 'A double'], ['n', 'Any number']])}</div>${foe() ? `<button class="foe" id="foe">${portrait(foe())}<span>${foe().name}<small>Level ${foe().level} of ${RIVALS.length}. Tap to change</small></span></button>` : STEPS}</div>`); $('#sheet').className = 'halves start';
  $('#sheet').scrollTop = 0; $('#cupgo').onclick = cup; const side = v => { G.side = v; store.set('side', v); }, kind = v => { G.kind = v; store.set('kind', v); }; $('#dbl').hidden = G.kind === 'free'; if ($('#foe')) $('#foe').onclick = foes;
  onPick('kind', v => { kind(v); if (v === 'free') side('1'); home(); }); onPick('two', v => { side(v); if (v !== '1' && G.kind === 'free') kind('301'); v === '3' ? foes() : home(); }); onPick('dbl', v => { G.opt.double = v === 'y'; store.set('opt', G.opt); }); $('#go').onclick = start; $('#fin').onclick = byFinger;
}
/* ---------- the World Championship ---------- */
const CUP = '<svg class="cup" viewBox="0 0 120 130" aria-hidden="true"><g stroke="#1E1B4B" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"><path d="M32 26H14Q10 58 40 62M88 26H106Q110 58 80 62" fill="none" stroke-width="15"/><path d="M32 26H14Q10 58 40 62M88 26H106Q110 58 80 62" fill="none" stroke="#FACC15" stroke-width="6"/><path d="M28 12H92Q94 70 60 82Q26 70 28 12Z" fill="#FACC15"/><path d="M53 80H67V98H53Z" fill="#EAB308"/><path d="M36 98H84L90 120H30Z" fill="#9F1239"/><circle cx="60" cy="42" r="17" fill="#F8FAFC"/><circle cx="60" cy="42" r="9" fill="#DC2626" stroke-width="3.500"/></g><circle cx="60" cy="42" r="3" fill="#FACC15"/><path d="M38 22Q37 44 44 58" fill="none" stroke="#FEF9C3" stroke-width="5" stroke-linecap="round"/></svg>';
const FACE = '<svg viewBox="0 0 150 150" aria-hidden="true"><circle cx="75" cy="75" r="60" fill="#0F6B4A" stroke="#1E1B4B" stroke-width="7"/><g transform="rotate(38 75 75)" stroke="#1E1B4B" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"><path d="M75 26V52"/><path d="M68 52H82V84H68Z" fill="#FACC15"/><path d="M75 84V100"/><path d="M75 98 94 112V130L75 118 56 130V112Z" fill="#E11D2E"/></g></svg>';
let faces = 0; const face = n => n === ME ? FACE : n ? portrait(whois(n), 'c' + faces++) : '<svg viewBox="0 0 150 150" aria-hidden="true"><circle cx="75" cy="75" r="50" fill="none" stroke="currentColor" stroke-width="6" stroke-dasharray="14 14" opacity=".4"/></svg>';
/** The draw, your next match, and how everyone else got on. */
function cup() {
  leave(); G.cup = null; const c = store.get('cup', null), save = v => { store.set('cup', v); cup(); };
  if (!c) {
    let need = '2'; mode('page', `<div class="half main"><div id="cup">${CUP}</div><h2>World Championship</h2><p>You and all 11 opponents in a knockout. Win four matches and the trophy is yours. Every leg is 501, finishing on a double. They match their game to yours, so you’ve always got a chance.</p></div><div class="half set">${pick('need', 'To win a match', need, [['1', 'One leg'], ['2', 'First to 2'], ['3', 'First to 3']])}<button class="go" id="make">Make the draw</button><button class="alt" id="quit">Main screen</button></div>`); $('#sheet').className = 'halves';
    onPick('need', v => { need = v; }); $('#make').onclick = () => save(draw(+need)); $('#quit').onclick = home; return;
  }
  const o = versus(c), on = o && (G.finger || (tracker && tracker.stream)), first = n => n ? n === ME ? ME : whois(n).first : 'To be decided', begun = c.legs[0] + c.legs[1] > 0;
  const row = (m, i) => `<span class="${!m.s ? '' : m.s[i] > m.s[1 - i] ? 'win' : 'lost'}">${face(m.p[i])}<b${m.p[i] ? '' : ' class="tbd"'}>${first(m.p[i])}</b><i>${m.s ? m.s[i] : ''}</i></span>`, board = c.rounds.map((l, r) => `<section class="${r === c.round && !c.champion ? 'now' : ''}"><h3>${ROUNDS[r]}${l.length > 1 && r ? 's' : ''}</h3><div>${l.map(m => `<div class="tie${m.p.includes(ME) ? ' me' : ''}">${row(m, 0)}${row(m, 1)}</div>`).join('')}</div></section>`).join('');
  const top = c.champion ? `<div class="star">${CUP}${c.champion === ME ? '' : face(c.champion)}</div><h2>${c.champion === ME ? 'You’re the World Champion!' : c.champion + ' is the World Champion'}</h2>`
    : o ? `<h2>${ROUNDS[c.round]}</h2><div class="next">${face(ME)}<span><b>You v ${o.name}</b><small>${c.need === 1 ? 'One leg' : 'First to ' + c.need + ' legs'}${begun ? `. You’re ${c.legs[0]}–${c.legs[1]} ${c.legs[0] === c.legs[1] ? 'all square' : c.legs[0] > c.legs[1] ? 'up' : 'down'}` : ''}</small></span>${face(o.name)}</div>`
      : `<h2>You’re out</h2><p>You lost in ${c.out ? 'the ' : ''}${ROUNDS[c.out].toLowerCase()}. ${ROUNDS[c.round]}${c.round < 3 ? 's are' : ' is'} next.</p>`;
  mode('page', `<div class="side"><div id="cup" class="sr">World Championship</div>${top}<div class="acts">${o ? on ? `<button class="go" id="next">${begun ? 'Carry on' : 'Play'}</button>${G.finger ? '' : '<p class="note">Or pinch your finger and thumb to start</p>'}` : `<button class="go" id="next">${begun ? 'Carry on' : 'Play'} with your hand</button><button class="alt" id="fin">Play by touch or mouse</button>` : c.champion ? '<button class="go" id="new">New championship</button>' : `<button class="go" id="on">${c.round < 3 ? 'Play the next round' : 'Play the final'}</button>`}</div><div class="acts end">${c.champion ? '' : '<button class="alt" id="new">New championship</button>'}<button class="alt" id="quit">Main screen</button></div></div><div class="draw">${board}</div>`); $('#sheet').className = 'tour';
  $('#sheet').scrollTop = 0; $('#quit').onclick = home; if (o) { G.cup = { c, foe: o, round: c.round }; $('#next').onclick = () => G.finger ? byFinger() : tracker && tracker.stream ? play() : start(); if ($('#fin')) $('#fin').onclick = byFinger; if (on && !G.finger) { G.pinch = performance.now() + 1500; if (hand) hand.drop(true); if (N) N.keepOn(true); } }
  if ($('#on')) $('#on').onclick = () => save(finish(c)); let sure = !!c.champion; $('#new').onclick = e => { if (sure) return save(null); sure = true; e.target.textContent = 'Tap again to lose this one'; };
}
/** Someone has won a leg, and perhaps the match. */
function legOver(m) {
  const { c, foe: o } = G.cup, [a, b] = G.wins, me = !G.who; c.legs = [a, b]; G.done = Math.max(a, b) >= c.need;
  if (!G.done) call('Game shot!', `${me ? 'You win' : o.first + ' wins'} the leg in ${m.darts} darts`, true, true);
  else { const last = c.round === 3, score = c.need > 1 ? `, ${Math.max(a, b)}–${Math.min(a, b)}` : ''; call(me ? last ? 'Champion!' : 'You win!' : 'Knocked out', me ? last ? `You beat ${o.name} in the final${score}` : `Through to the ${ROUNDS[c.round + 1].toLowerCase()}${score}` : `${o.name} wins${score}`, me, true); finish(c, a, b); }
  store.set('cup', c);
}
/** Which leg this is, at the start of each one. */
function announce() { const [a, b] = G.wins, c = G.cup.c; call(ROUNDS[c.round], a + b ? `Leg ${a + b + 1}: you ${a}, ${G.cup.foe.first} ${b}` : `You v ${G.cup.foe.name}`, false, true); later(2300, hideCall); }

/** Choose who to play against, easiest first. */
function foes() {
  mode('page', `<h2>Who do you want to play?</h2><p>Level 1 is the easiest and level ${RIVALS.length} is the hardest.</p><div id="foes">${RIVALS.map(o => `<button data-v="${o.name}" aria-pressed="${o.name === G.foe}">${person(o, 'f' + o.level)}<b>${o.name}</b><small>Level ${o.level}</small></button>`).join('')}</div>`); $('#sheet').scrollTop = 0;
  $('#sheet').className = 'who'; $('#foes').onclick = e => { const b = e.target.closest('button'); if (b) { G.foe = b.dataset.v; store.set('foe', G.foe); home(); } };
}
function play() { G.look = 0; fresh(); scene.cut = 0; scene.slatesOn(true); newHand(); mode('play'); if (!G.finger && !G.par) { begin(); hideCall(); G.warm = []; G.first = opener(); turn(0); chalk(); say(['Three warm-up throws', 'Throw naturally so the game learns your strength'], 4200); } else begin(); }
function byFinger() { wake(); loadSounds(); if (tracker) tracker.stop(); G.finger = true; play(); }

async function start(id) {
  wake(); full(); if (loadSounds()) loadSounds().then(() => { if (G.mode === 'load') { crowd.hum(1.4); crowd.play('sing', 0.6, 0, 1); } }); scene.cheer(90, 1.4, true); G.finger = false; const run = G.run = (G.run || 0) + 1, dev = typeof id === 'string' ? id : store.get('cam', null);
  mode('load', '<h2>Finding your hand</h2><p>Allow the camera if you’re asked.</p><div class="meter"><b id="ld"></b></div>'); const b = $('#ld'); b.style.transition = 'transform 7s cubic-bezier(.1,.7,.3,1)'; requestAnimationFrame(() => { b.style.transform = 'scaleX(.94)'; });
  let at = 'camera';
  try {
    if (!tracker) tracker = new Tracker({ frame: onFrame, slow: () => store.set('slow', true), ended: () => { if (G.mode === 'play') return trouble({ name: 'ended' }, 'camera'); tracker.stop(); if (G.pinch) cup(); }, broke: e => { if (tracker) { tracker.stop(); tracker.worker.terminate(); tracker = null; } if (!G.finger && G.mode === 'play') trouble(e, 'tracker'); else if (G.pinch) cup(); } });
    try { await tracker.start(dev); } catch (e) { if (!dev || e.name === 'NotAllowedError' || G.run !== run) throw e; store.set('cam', null); await tracker.start(); }
    if (G.run !== run) return; at = 'tracker'; await tracker.load(store.get('slow', false)); if (G.run !== run) return; play();
  } catch (e) { console.warn(e); if (at === 'tracker' && tracker) { tracker.stop(); if (tracker.worker) tracker.worker.terminate(); tracker = null; } if (G.run === run) trouble(e, at); }
}
function trouble(e, at) {
  G.run++; scene.cut = 0; crowd.stop(); const t = at === 'tracker' ? ['The hand tracker didn’t start', 'Reload the page and try again. An up-to-date Chrome works best.'] : e.name === 'NotAllowedError' ? ['The camera isn’t available yet', N ? 'Turn on Camera for Darts in your phone’s settings, then try again.' : 'If you’ve just allowed it, press Try again. If you’re inside the Claude app, open this page in Chrome instead, because the app can’t share your camera.'] : e.name === 'NotFoundError' ? ['No camera found', 'Plug in a webcam, or open this on a phone, tablet or laptop.'] : ['The camera stopped', 'Another app may be using it. Close it and try again.'];
  mode('page', `<h2>${t[0]}</h2><p>${t[1]}</p><p class="note" id="err"></p><button class="go" id="re">Try again</button>${N && e.name === 'NotAllowedError' ? '<button class="alt" id="set">Open settings</button>' : ''}<button class="alt" id="fin">Play by touch or mouse</button>`);
  if (at === 'tracker') $('#err').textContent = 'Details: ' + String(e.message || e).slice(0, 160); $('#re').onclick = () => start(); $('#fin').onclick = byFinger; if ($('#set')) $('#set').onclick = () => N.settings();
}
async function menu() {
  if (G.mode !== 'play') return; drag = null; hand.drop(); const run = G.run, cams = !G.finger && tracker ? await tracker.cameras() : [], tr = tracker && !G.finger; if (G.mode !== 'play' || G.run !== run) return;   // the game may have moved on while the cameras were counted
  mode('page', `<div class="half main"><h2>Menu</h2><button class="go" id="back">Carry on</button><button class="alt" id="new">${G.cup ? 'See the draw' : 'New game'}</button>${G.finger ? '' : '<button class="alt" id="warm">Redo the warm-up</button>'}<button class="alt" id="quit">Main screen</button><p class="note" id="info"></p></div><div class="half set${G.finger ? '' : ' many'}">${G.finger ? '' : pick('speed', 'Aim moves', G.opt.speed, [['slow', 'Slow'], ['normal', 'Normal'], ['quick', 'Quick']]) + pick('forgive', 'Throw strength matters', G.opt.forgive, [['easy', 'A little'], ['normal', 'Normal'], ['real', 'A lot']]) + pick('feel', 'Letting go', G.opt.feel, [['light', 'Light'], ['normal', 'Normal'], ['firm', 'Firm']])}${pick('crd', 'Crowd', G.opt.crowd, [['on', 'Party'], ['quiet', 'Quiet'], ['off', 'Off']])}${pick('clr', 'Caller', G.opt.caller ? 'on' : 'off', [['on', 'On'], ['off', 'Off']])}${pick('snd', 'All sound', G.opt.sound ? 'on' : 'off', [['on', 'On'], ['off', 'Off']])}${cams.length > 1 ? '<label class="row"><span>Camera</span><br><select id="cams"></select></label>' : ''}</div>`); $('#sheet').className = 'halves menu' + (G.finger ? '' : ' busy');
  for (const k of ['speed', 'forgive', 'feel']) onPick(k, v => { G.opt[k] = v; store.set('opt', G.opt); }); const set = (k, v) => { G.opt[k] = v; store.set('opt', G.opt); tune(); crowd.hum(0.6, 0.3); if (!G.opt.sound || !G.opt.caller) caller.hush(); }; onPick('snd', v => set('sound', v === 'on')); onPick('crd', v => set('crowd', v)); onPick('clr', v => { set('caller', v === 'on'); if (v === 'on') caller.say('on'); });
  if (cams.length > 1) { const s = $('#cams'); cams.forEach((c, i) => { const o = new Option(c.label || 'Camera ' + (i + 1), c.deviceId); o.selected = c.deviceId === tracker.id; s.add(o); }); s.onchange = () => { store.set('cam', s.value); start(s.value); }; }
  if (tr) $('#info').textContent = `Checking your hand ${Math.round(tracker.fps)} times a second with the ${tracker.model === 'full' ? 'precise' : 'quick'} tracker, from a ${tracker.video.videoWidth} × ${tracker.video.videoHeight} picture.`;
  $('#back').onclick = resume; $('#new').onclick = () => { if (G.cup) return cup(); resume(); G.warm = null; begin(); }; $('#quit').onclick = home; if ($('#warm')) $('#warm').onclick = () => { G.par = null; store.set('par', null); play(); };
}
function resume() { const o = hand; newHand(); hand.state = o.state === 'away' ? 'away' : 'open'; mode('play'); chalk(); hint(); if (theirs()) bowl(500); }
function full() { try { if (!N && document.fullscreenEnabled && !document.fullscreenElement) document.documentElement.requestFullscreen().catch(() => {}); } catch { /* not allowed here */ } }
$('#gear').onclick = menu;
addEventListener('keydown', e => { if (e.key === 'Escape') DT.back(); });

/* ---------- touch and mouse ---------- */
/* In the app the game fills the whole phone, where a browser's own bars leave it about four fifths of the height, and drawing
   that much can hold up the finger's readings. So the app measures a flick against the browser's height, and takes every reading
   the phone made, not just one a frame. That makes a flick feel the same in both. */
const tall = () => innerHeight * (N ? 0.8 : 1), readings = e => { const l = N && e.getCoalescedEvents ? e.getCoalescedEvents() : []; return l.length ? l : [e]; };
const START = { x: 0.0124, y: 0.038 };   // a touch starts aiming in the 1, just above the 25 ring
let drag = null;
view.addEventListener('pointerdown', e => { if (e.button || (drag && !e.isPrimary) || G.mode !== 'play' || !G.finger || G.wait || theirs()) return; if (G.again) return onward(); wake(); drag = { id: e.pointerId, x: e.clientX, y: e.clientY, h: [{ t: e.timeStamp, y: e.clientY, ax: START.x, ay: START.y }] }; try { view.setPointerCapture(e.pointerId); } catch { /* fine */ } hand.state = 'held'; hand.aim = { ...START }; Object.assign(scene.aim, START); hand.push = 0; sfx.grab(); hideCall(); hint(); spot(2.4); });
view.addEventListener('pointermove', m => {
  if (drag && m.pointerId === drag.id) for (const e of readings(m)) {
    const k = scene.see.h / innerHeight * 1.1, h = drag.h, l = h[h.length - 1], dt = Math.max(1, e.timeStamp - l.t), v = Math.hypot(e.clientX - drag.x, e.clientY - drag.y) / dt / tall() * 1000, f = v > 1.1 ? 0 : 1;
    hand.aim.x = clamp(hand.aim.x + (e.clientX - drag.x) * k * f, -0.28, 0.28); hand.aim.y = clamp(hand.aim.y - (e.clientY - drag.y) * k * f, -0.28, 0.28); drag.x = e.clientX; drag.y = e.clientY; h.push({ t: e.timeStamp, y: e.clientY, ax: hand.aim.x, ay: hand.aim.y }); while (h.length > 2 && e.timeStamp - h[0].t > 400) h.shift();
  }
});
const lift = e => {
  if (!drag || e.pointerId !== drag.id) return; const h = drag.h, up = o => (o.y - e.clientY) / Math.max(16, e.timeStamp - o.t) / tall() * 1000, a = h.filter(o => e.timeStamp - o.t < 260).reduce((p, o) => up(o) > up(p) ? o : p, h[h.length - 1]), v = up(a), w = h.filter((o, i) => o.t <= a.t && (!i || (h[i - 1].y - o.y) / Math.max(1, o.t - h[i - 1].t) / tall() * 1000 < 0.35)).pop() || h[0]; drag = null; hand.state = 'open';
  if (e.type === 'pointercancel' || v < 0.35) return say(['No throw there', 'Flick upwards as you let go'], 1500); const r = { x: w.ax, y: w.ay, speed: par() * clamp(v / 2.2, 0.65, 1.5) }; loose(r); settle(r);
};
view.addEventListener('pointerup', lift); view.addEventListener('pointercancel', lift);

/* ---------- Dave, the compère ---------- */
const mc = $('#mc'), dave = new Dave(mc); let mood = '';
/** He stands in the bottom right corner the whole time, and his mouth moves with his voice. */
function emcee(now, dt) {
  const on = caller.talking, f = G.sulk ? 'wince' : G.cheer || on ? 'happy' : 'normal'; mc.classList.toggle('on', on); if (f !== mood) dave.feel(mood = f); dave.frame(now, Math.min(dt, 0.05), on ? caller.level() : 0, on);
}

/* ---------- the opponent, who steps in bottom left to throw ---------- */
const rival = new Rival($('#rival'));

/* ---------- every picture ---------- */
let was = 0;
function tick(now) {
  requestAnimationFrame(tick); if (G.hold) return; const dt = (now - was) / 1000; was = now; const held = !!hand && hand.state === 'held' && G.mode === 'play';
  if (held !== G.was) { G.was = held; if (G.mode === 'play') crowd.hum(held ? 0.28 : 1, held ? 0.6 : 0.25); }
  const them = G.mode === 'play' && G.who === 1 && !!foe(); body.classList.toggle('theirs', them); if (them) rival.frame(now, Math.min(dt, 0.05)); body.classList.toggle('held', held); emcee(now, dt); scene.frame({ dt, held, push: held ? hand.push : 0, near: hand && !G.wait ? hand.near : 0, aim: held ? hand.aim : hand && hand.state === 'after' ? hand.aim : { x: 0, y: 0 }, close: G.close, wild: G.kick || (held || G.mode !== 'play' ? 0 : 0.42) }); G.kick = 0;
  if (G.mode === 'play') { hint(); if (!G.finger) drawPip(now); }
}
addEventListener('resize', () => scene.resize());
const DT = window.DT = {
  G, scene, sound, caller, crowd, rival, theirs, spot, throwAt(x, y) { const r = { x, y, speed: par(), far: 0 }; tension(); loose(r); settle(r); }, get hand() { return hand; }, get tracker() { return tracker; }, tick,
  insets(t, b) { document.documentElement.style.setProperty('--top', t + 'px'); document.documentElement.style.setProperty('--bot', b + 'px'); },
  onPause() { sound.pause(true); if (tracker && tracker.stream) { const p = G.pinch; tracker.stop(); if (G.mode === 'play' || G.mode === 'load') home(); else if (p) cup(); } }, onResume() { sound.pause(false); }, back() { if (G.mode === 'play') { menu(); return true; } if ($('#back')) { resume(); return true; } if ($('#foes') || $('#cup')) { home(); return true; } if (G.mode === 'load' || $('#re')) { home(); return true; } return false; },
};
document.addEventListener('visibilitychange', () => { sound.pause(document.hidden); if (document.hidden && !N) DT.onPause(); });
(async () => {
  try { await Promise.all([scene.load(), document.fonts.load('700 40px "Cabin Sketch"'), document.fonts.load('700 40px "Barlow Condensed"')]); scene.write({ label: 'Darts With Dave!', big: '180', small: 'is the target', visit: ['T20', 'T20', 'T20'], sum: 180 }); requestAnimationFrame(tick); home(); if (N) N.ready(); }
  catch (e) { $('#sheet').innerHTML = '<h1 class="logo">Darts <small>With Dave!</small></h1><p>The board didn’t load. Check your connection and reload.</p>'; console.error(e); }
})();
