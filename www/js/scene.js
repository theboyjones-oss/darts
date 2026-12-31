// Everything you see: the padded wall, the board, its ring light, the slates, and the darts.
import * as T from 'three';
import { RAD, ORDER } from './board.js';
import { Arena, Backs, confetti } from './crowd.js';

const EYE = 2.37, FACE = 0.0458, V = (x, y, z) => new T.Vector3(x, y, z), clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, soft = t => t * t * (3 - 2 * t);
const canvas = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
const flat = (map, o = {}) => new T.MeshBasicMaterial({ map, toneMapped: false, transparent: true, depthWrite: false, ...o });

export class Scene {
  constructor(el) {
    this.gl = new T.WebGLRenderer({ canvas: el, antialias: true, powerPreference: 'high-performance' }); this.gl.toneMapping = T.ACESFilmicToneMapping; this.gl.toneMappingExposure = 1.05;
    this.s = new T.Scene(); this.s.background = new T.Color('#020806'); this.cam = new T.PerspectiveCamera(24, 1, 0.02, 12);
    this.eye = V(0, 0, EYE); this.look = V(0, 0, 0); this.sway = { x: 0, y: 0 }; this.zoom = 0; this.aim = V(0, 0, 0); this.aimTo = { x: 0, y: 0 }; this.held = 0; this.push = 0; this.darts = []; this.bits = []; this.shake = 0; this.t = 0; this.party = 0; this.crowd = true; this.cut = 0;
  }

  async load() {
    const L = new T.TextureLoader(), get = async n => { const t = await L.loadAsync('art/' + n + '.webp'); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
    const [wall, board, wide, tall, front, behind] = await Promise.all(['wall', 'board', 'wide', 'tall', 'fans-front', 'fans-back'].map(get)); this.art = { wide, tall }; const s = this.s;
    const w = new T.Mesh(new T.PlaneGeometry(1.9, 1.9), new T.MeshBasicMaterial({ map: wall, toneMapped: false })); w.position.z = -0.03; s.add(w);
    const side = new T.Mesh(new T.CylinderGeometry(RAD.rim, RAD.rim, 0.07, 72, 1, true).rotateX(Math.PI / 2), new T.MeshBasicMaterial({ color: '#070606' })); side.position.z = FACE - 0.036; s.add(side);
    const g = new T.CircleGeometry(RAD.rim, 96), uv = g.attributes.uv, k = RAD.rim * 2 / (RAD.rim * 2 + 0.004); for (let i = 0; i < uv.count; i++) uv.setXY(i, 0.5 + (uv.getX(i) - 0.5) * k, 0.5 + (uv.getY(i) - 0.5) * k);
    this.board = new T.Mesh(g, new T.MeshBasicMaterial({ map: board, toneMapped: false })); this.board.position.z = FACE; s.add(this.board);

    // Something for the metal to reflect: a dark green room, a bright ring, a warm lamp.
    const room = new T.Scene(); room.background = new T.Color('#0a120e'); const em = (geo, c, i, x, y, z) => { const m = new T.Mesh(geo, new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(i), side: T.DoubleSide })); m.position.set(x, y, z); room.add(m); return m; };
    em(new T.TorusGeometry(3.2, 0.28, 12, 48), '#ffdcb0', 9, 0, 0, -4); em(new T.PlaneGeometry(4, 1.2), '#ffd9a8', 7, 0, 5, 2).lookAt(0, 0, 0); em(new T.PlaneGeometry(1, 5), '#bcd8cc', 1.6, -5, 0, 1).lookAt(0, 0, 0); em(new T.PlaneGeometry(1.4, 5), '#ffc98a', 2.2, 5, 1, 2).lookAt(0, 0, 0); em(new T.PlaneGeometry(12, 12), '#0f3a2b', 0.7, 0, 0, -5);
    // A phone can take the graphics away while the app is in the background, and this one picture has to be made again afterwards.
    const shine = () => { const pm = new T.PMREMGenerator(this.gl); s.environment = pm.fromScene(room, 0.03).texture; pm.dispose(); }; shine(); this.gl.domElement.addEventListener('webglcontextrestored', () => setTimeout(shine));
    const lamp = new T.DirectionalLight('#ffe2bd', 1.5); lamp.position.set(-0.6, 1.4, 2); s.add(lamp);

    const glow = canvas(256, 256, (c, a) => { const q = c.createRadialGradient(a / 2, a / 2, a * 0.27, a / 2, a / 2, a * 0.5); q.addColorStop(0, 'rgba(255,205,140,0)'); q.addColorStop(0.2, 'rgba(255,214,158,.5)'); q.addColorStop(0.42, 'rgba(255,190,115,.13)'); q.addColorStop(1, 'rgba(255,180,100,0)'); c.fillStyle = q; c.fillRect(0, 0, a, a); });
    const brass = new T.MeshStandardMaterial({ color: '#c6974a', metalness: 1, roughness: 0.24 }), R = 0.29;
    const led = new T.Mesh(new T.TorusGeometry(R, 0.0042, 10, 128), new T.MeshBasicMaterial({ color: '#fff1da', toneMapped: false })); led.position.z = 0.166; const hoop = new T.Mesh(new T.TorusGeometry(R + 0.007, 0.0085, 14, 128), brass); hoop.position.z = 0.173; s.add(led, hoop);
    const halo = new T.Mesh(new T.PlaneGeometry(R * 2 / 0.64, R * 2 / 0.64), flat(glow, { blending: T.AdditiveBlending })); halo.position.z = 0.15; s.add(halo); this.halo = halo;
    for (const a of [45, 135, 225, 315]) { const p = new T.Mesh(new T.CylinderGeometry(0.004, 0.004, 0.2, 12).rotateX(Math.PI / 2), brass), q = a * Math.PI / 180; p.position.set(Math.cos(q) * (R + 0.007), Math.sin(q) * (R + 0.007), 0.075); s.add(p); }

    this.parts(); this.pointer(); this.dust();
    this.lit = new T.Mesh(new T.BufferGeometry(), new T.MeshBasicMaterial({ color: '#fff3c8', transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false, toneMapped: false })); this.lit.position.z = FACE + 0.0006; s.add(this.lit);
    const lampOf = (c, blending = T.NormalBlending) => new T.MeshBasicMaterial({ color: c, transparent: true, opacity: 0, blending, depthWrite: false, toneMapped: false });
    this.target = { bed: new T.Mesh(new T.BufferGeometry(), lampOf('#ffe23d')), glow: new T.Mesh(new T.PlaneGeometry(0.15, 0.15), lampOf('#ffd23d', T.AdditiveBlending)), ping: new T.Mesh(new T.RingGeometry(0.027, 0.0315, 48), lampOf('#ffffff')), left: 0, until: 0, since: 0 };
    for (const [n, z] of [['glow', 0.0007], ['bed', 0.0009], ['ping', 0.0012]]) { this.target[n].position.z = FACE + z; s.add(this.target[n]); }
    const sh = canvas(64, 64, (c, a) => { const q = c.createRadialGradient(a / 2, a / 2, 0, a / 2, a / 2, a / 2); q.addColorStop(0, 'rgba(0,0,0,.85)'); q.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = q; c.fillRect(0, 0, a, a); }); this.shade = sh;
    this.slates = [0, 1].map(() => { const g = new T.Group(), back = new T.Mesh(new T.PlaneGeometry(1, 1), flat(sh, { opacity: 0.9 })), frame = new T.Mesh(new T.PlaneGeometry(1, 1), flat(wide)), chalk = new T.Mesh(new T.PlaneGeometry(1, 1), flat(null)); back.position.set(0, -0.012, -0.004); chalk.position.z = 0.002; frame.renderOrder = 1; chalk.renderOrder = 2; g.add(back, frame, chalk); g.position.z = 0.03; s.add(g); return { g, back, frame, chalk }; });
    this.backs = new Backs(behind); s.add(this.backs.g); this.arena = new Arena(front);
    this.paper = confetti(150, new T.Vector3(1.5, 0.5, 0.7), 0.017, 0.3); this.paper.position.z = 0.35; this.paper.renderOrder = 3; s.add(this.paper);
    this.spots = ['#ff2f8e', '#22b8ff', '#ffc02e'].map(c => { const m = new T.Mesh(new T.PlaneGeometry(1.1, 1.1), new T.MeshBasicMaterial({ map: this.puff, color: c, transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false, toneMapped: false })); m.position.z = 0.012; s.add(m); return m; });
    this.mine = this.dart(); this.mine.g.renderOrder = 5; s.add(this.mine.g); this.resize();
  }

  /** The dart, 16 cm long, tip at 0, 0, 0 and pointing away from you. */
  parts() {
    const P = (a, n = 28) => new T.LatheGeometry(a.map(([z, r]) => new T.Vector2(r / 1000, z / 1000)), n).rotateX(Math.PI / 2), grip = [];
    for (let z = 42; z < 78; z += 1.5) { const r = 3.25 - 0.012 * Math.abs(z - 60); grip.push([z, r], [z + 0.55, r], [z + 0.7, r - 0.42], [z + 1.35, r - 0.42]); }
    this.geo = {
      steel: P([[0, 0.05], [2, 0.5], [5, 0.9], [31, 1.1], [32, 1.15]]),
      barrel: P([[31, 1.2], [33, 2.3], [36, 2.95], [41, 3.2], ...grip, [79, 3.1], [84, 2.6], [85, 2.1]]),
      shaft: P([[84, 2.3], [88, 2.3], [89, 1.8], [104, 1.7], [110, 2.35], [124, 2.35], [126, 1.7], [127, 0.05]]),
    };
    const sh = new T.Shape(); sh.moveTo(0, 0.106); sh.lineTo(0.0195, 0.124); sh.lineTo(0.0215, 0.141); sh.quadraticCurveTo(0.0215, 0.152, 0.012, 0.1535); sh.lineTo(0, 0.1535); const one = new T.ShapeGeometry(sh, 8), uv = one.attributes.uv, po = one.attributes.position;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, po.getX(i) / 0.0215, (po.getY(i) - 0.106) / 0.0475); one.rotateX(Math.PI / 2);
    this.geo.flight = one;
    const tex = canvas(256, 512, (c, w, h) => { c.fillStyle = '#ff3d08'; c.fillRect(0, 0, w, h); c.fillStyle = '#f6ead0'; c.beginPath(); c.moveTo(0, h * 0.34); c.lineTo(w, h * 0.06); c.lineTo(w, h * 0.27); c.lineTo(0, h * 0.55); c.fill(); c.fillStyle = '#7c1f0c'; c.beginPath(); c.moveTo(0, h * 0.55); c.lineTo(w, h * 0.27); c.lineTo(w, h * 0.32); c.lineTo(0, h * 0.6); c.fill(); });
    this.mat = { steel: new T.MeshStandardMaterial({ color: '#dfe3e6', metalness: 1, roughness: 0.16 }), barrel: new T.MeshStandardMaterial({ color: '#b9bcc0', metalness: 1, roughness: 0.27 }), shaft: new T.MeshStandardMaterial({ color: '#c08d3a', metalness: 1, roughness: 0.3 }), flight: new T.MeshStandardMaterial({ map: tex, side: T.DoubleSide, roughness: 0.5, metalness: 0, emissive: '#ffffff', emissiveMap: tex, emissiveIntensity: 0.55, envMapIntensity: 0.6, toneMapped: false }) };
  }
  dart() {
    const g = new T.Group(), roll = new T.Group(); g.add(roll); for (const k of ['steel', 'barrel', 'shaft']) roll.add(new T.Mesh(this.geo[k], this.mat[k]));
    for (let i = 0; i < 4; i++) { const f = new T.Mesh(this.geo.flight, this.mat.flight); f.rotation.z = Math.PI / 4 + i * Math.PI / 2; roll.add(f); }
    return { g, roll };
  }

  pointer() {
    const t = canvas(256, 256, (c, a) => { const m = a / 2; c.lineCap = 'round'; const ring = (r, w, s) => { c.strokeStyle = s; c.lineWidth = w; c.beginPath(); c.arc(m, m, r, 0, 7); c.stroke(); }; ring(84, 22, 'rgba(0,0,0,.45)'); ring(84, 11, '#fff'); for (let i = 0; i < 4; i++) { const q = i * Math.PI / 2; for (const [w, s] of [[20, 'rgba(0,0,0,.45)'], [10, '#fff']]) { c.strokeStyle = s; c.lineWidth = w; c.beginPath(); c.moveTo(m + Math.cos(q) * 100, m + Math.sin(q) * 100); c.lineTo(m + Math.cos(q) * 116, m + Math.sin(q) * 116); c.stroke(); } } c.fillStyle = 'rgba(0,0,0,.5)'; c.beginPath(); c.arc(m, m, 15, 0, 7); c.fill(); c.fillStyle = '#ffcf4a'; c.beginPath(); c.arc(m, m, 10, 0, 7); c.fill(); });
    this.dot = new T.Mesh(new T.PlaneGeometry(0.066, 0.066), flat(t, { opacity: 0, depthTest: false })); this.dot.renderOrder = 6; this.dot.position.z = FACE + 0.002; this.s.add(this.dot);
  }
  dust() {
    const n = 90, p = new Float32Array(n * 3); this.dustV = []; for (let i = 0; i < n; i++) { p.set([(Math.random() - 0.5) * 1.8, (Math.random() - 0.5) * 2, 0.1 + Math.random() * 1.7], i * 3); this.dustV.push(Math.random() * 6.28); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); const map = canvas(32, 32, c => { const q = c.createRadialGradient(16, 16, 0, 16, 16, 16); q.addColorStop(0, 'rgba(255,230,190,1)'); q.addColorStop(1, 'rgba(255,220,170,0)'); c.fillStyle = q; c.fillRect(0, 0, 32, 32); }); this.puff = map;
    this.motes = new T.Points(g, new T.PointsMaterial({ map, size: 0.0045, transparent: true, opacity: 0.5, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false })); this.s.add(this.motes);
    const m = 60, q = new Float32Array(m * 3).fill(9); const h = new T.BufferGeometry(); h.setAttribute('position', new T.BufferAttribute(q, 3)); this.chips = new T.Points(h, new T.PointsMaterial({ map, size: 0.006, transparent: true, depthWrite: false, toneMapped: false, color: '#f0dcae' })); this.chips.frustumCulled = false; this.s.add(this.chips);
  }

  resize() {
    const w = innerWidth, h = innerHeight; if (!w || !h) return; this.gl.setPixelRatio(Math.min(devicePixelRatio || 1, w * h > 1.2e6 ? 1.25 : window.Native ? 1.55 : 1.75)   /* the app has more screen to fill, so this keeps it as quick as the web version */ ); this.gl.setSize(w, h, false); const a = w / h; this.cam.aspect = a; this.tall = a < 1;
    const see = this.tall ? Math.max(0.66 / a, 1.08) : Math.max(0.68, 1.06 / a); this.fov = 2 * Math.atan(see / 2 / EYE) * 180 / Math.PI; this.see = { h: see, w: see * a }; if (this.arena) { this.arena.size(a); this.backs.fit(this.see, EYE); }
    if (!this.slates) return; const [A, B] = this.slates, put = (o, kind, x, y, w, h) => { o.g.position.x = x; o.g.position.y = y; o.frame.material.map = this.art[kind]; o.frame.material.needsUpdate = true; o.frame.scale.set(w, h, 1); o.chalk.scale.set(w * 0.9, h * 0.88, 1); o.back.scale.set(w * 1.35, h * 1.4, 1); o.size = [w, h]; };
    if (this.tall) { const up = 0.03, room = see / 2 - 0.315 + up, H = Math.min(room - 0.05, this.see.w * 0.92 * 0.36 / 0.82, 0.3), y = 0.325 + H / 2 + Math.max(0, room - H - 0.12) * 0.3; put(A, 'wide', 0, y, H * 0.82 / 0.36, H); A.g.visible = true; B.g.visible = false; this.lift = up; }
    else { const room = see * a / 2 - 0.315, W = clamp(room * 0.86, 0.12, 0.27), x = 0.315 + Math.min(room / 2, W * 0.75), vis = room > 0.13; put(A, 'tall', -x, 0.075, W, W * 0.62 / 0.38); put(B, 'tall', x, 0.075, W, W * 0.62 / 0.38); A.g.visible = B.g.visible = vis; this.lift = 0; }
    this.narrow = !this.tall && !A.g.visible; if (this.last) this.write(this.last);
  }

  /** Chalks the score on the slates. d: { big, label, small, visit: ['T20', ...], sum }, or for two players duo: [{ name, left, wins, on }] in place of big and label. */
  write(d) {
    this.last = d; const [A, B] = this.slates;
    const chalk = (o, draw) => { const [w, h] = o.size, k = 1900, W = Math.round(w * k), H = Math.round(h * k); if (o.chalk.material.map) o.chalk.material.map.dispose(); o.chalk.material.map = canvas(W, H, c => { c.fillStyle = '#f3efe2'; c.textBaseline = 'middle'; draw(c, W, H); c.globalCompositeOperation = 'destination-out'; for (let i = 0; i < W * H / 420; i++) { c.globalAlpha = Math.random() * 0.75; c.fillRect(Math.random() * W, Math.random() * H, 1 + Math.random() * 4, 1 + Math.random() * 2.4); } }); o.chalk.material.needsUpdate = true; };
    const F = (c, s, t, x, y, al, max) => { c.font = `700 ${s}px "Cabin Sketch", sans-serif`; c.textAlign = al; const w = c.measureText(t).width; if (max && w > max) c.font = `700 ${s * max / w}px "Cabin Sketch", sans-serif`; c.fillText(t, x, y); };
    const list = (c, x, y, gap, s, al, W) => { for (let i = 0; i < 3; i++) { const v = d.visit[i]; if (v) F(c, s, v, x, y + gap * i, al, W); else { c.save(); c.globalAlpha = 0.28; F(c, s * 0.8, '–', x, y + gap * i, al); c.restore(); } } };
    // Two players: both scores, bright for whoever is throwing, with a tally mark for each game won
    const side = (c, p, x, y, w, name, score, gap) => { c.save(); c.globalAlpha = p.on ? 1 : 0.42; F(c, name, p.name, x, y, 'center', w); F(c, score, p.left, x, y + gap, 'center', w); if (p.on) c.fillRect(x - w * 0.36, y + name * 0.62, w * 0.72, 4); for (let i = 0; i < Math.min(p.wins, 7); i++) c.fillRect(x + (i - (Math.min(p.wins, 7) - 1) / 2) * name * 0.36 - 2, y + gap + score * 0.5, 5, name * 0.5); c.restore(); };
    if (d.duo && this.tall) return chalk(A, (c, W, H) => { c.fillRect(W * 0.7, H * 0.12, 3, H * 0.76); d.duo.forEach((p, i) => side(c, p, W * (0.18 + i * 0.34), H * 0.17, W * 0.3, H * 0.15, H * 0.42, H * 0.34)); F(c, H * 0.12, d.small, W * 0.35, H * 0.92, 'center', W * 0.6); list(c, W * 0.85, H * 0.22, H * 0.29, H * 0.25, 'center', W * 0.26); });
    if (this.tall) chalk(A, (c, W, H) => { c.fillRect(W * 0.62, H * 0.12, 3, H * 0.76); F(c, H * 0.15, d.label, W * 0.31, H * 0.14, 'center', W * 0.56); F(c, H * 0.62, d.big, W * 0.31, H * 0.53, 'center', W * 0.56); F(c, H * 0.13, d.small, W * 0.31, H * 0.9, 'center', W * 0.56); list(c, W * 0.81, H * 0.22, H * 0.29, H * 0.27, 'center', W * 0.32); });
    else {
      if (d.duo) chalk(A, (c, W, H) => { d.duo.forEach((p, i) => side(c, p, W / 2, H * (0.095 + i * 0.44), W * 0.92, W * 0.17, W * 0.5, H * 0.2)); F(c, W * 0.12, d.small, W / 2, H * 0.93, 'center', W * 0.94); });
      else chalk(A, (c, W, H) => { F(c, W * 0.17, d.label, W / 2, H * 0.12, 'center', W * 0.94); c.fillRect(W * 0.12, H * 0.2, W * 0.76, 3); F(c, W * 0.56, d.big, W / 2, H * 0.47, 'center', W * 0.94); F(c, W * 0.12, d.small, W / 2, H * 0.86, 'center', W * 0.94); });
      chalk(B, (c, W, H) => { F(c, W * 0.17, 'This throw', W / 2, H * 0.12, 'center', W * 0.94); c.fillRect(W * 0.12, H * 0.2, W * 0.76, 3); list(c, W / 2, H * 0.32, H * 0.175, W * 0.25, 'center', W * 0.9); c.fillRect(W * 0.12, H * 0.77, W * 0.76, 3); F(c, W * 0.24, String(d.sum), W / 2, H * 0.88, 'center', W * 0.9); });
    }
  }

  /** Where your dart floats, in front of you and below the board. */
  hold() {
    const d = 0.74, h = this.see.h / 2 * d / EYE, w = this.see.w / 2 * d / EYE, up = this.held, side = this.tall ? 0.04 : 0.17;   // clear of Dave, who stands bottom right
    return V(w * side + this.aim.x * 0.1, -h * (this.tall ? mix(1.0, 0.57, up) : mix(1.15, 0.58, up)) + this.aim.y * 0.1 + Math.sin(this.t * 1.7) * 0.0012, EYE - d + clamp(this.push, -0.22, 0.16) * 0.55 - 0.05);
  }
  point(o, from, to) { o.g.position.copy(from); o.g.up.set(0, 1, 0); o.g.lookAt(from.x * 2 - to.x, from.y * 2 - to.y, from.z * 2 - to.z); }

  /** Lets a dart go. land is where it will hit; change it with steer() while it is still in the air. from: where on the screen it starts, if it isn't your own dart. */
  throw(land, secs, done, from) { const d = this.dart(); this.s.add(d.g); d.from = from ? V(from.x, from.y, 0.5).unproject(this.cam).sub(this.cam.position).setLength(0.95).add(this.cam.position) : this.mine.g.position.clone(); d.land = { ...land }; d.t = 0; d.secs = secs; d.done = done; d.spin = this.mine.roll.rotation.z; this.fly = d; this.darts.push(d); this.mine.g.visible = false; this.held = 0; return d; }
  steer(land) { if (this.fly && this.fly.t < 0.62) this.fly.to2 = { ...land }; }

  stick(d) {
    const { x, y } = d.land, wall = Math.hypot(x, y) > RAD.rim, z = wall ? -0.022 : FACE - 0.007; d.stuck = 0; const lean = V(x + (Math.random() - 0.5) * 0.02, y + 0.018 + Math.random() * 0.012, z + 0.16); this.point(d, V(x, y, z), V(x * 2 - lean.x, y * 2 - lean.y, z * 2 - lean.z)); d.rest = d.g.quaternion.clone();
    const sh = new T.Mesh(new T.PlaneGeometry(0.03, 0.15), flat(this.shade, { opacity: 0.6 })); sh.position.set(x + 0.006, y - 0.055, z + 0.0085); sh.rotation.z = 0.08; d.sh = sh; this.s.add(sh);
    this.burst(x, y, z + 0.01); this.shake = 1; this.fly = null; d.done(d);
  }
  burst(x, y, z) { this.bits = Array.from({ length: 26 }, () => { const a = Math.random() * 6.28, v = 0.05 + Math.random() * 0.22; return { p: V(x, y, z), v: V(Math.cos(a) * v, Math.sin(a) * v + 0.08, 0.1 + Math.random() * 0.35), l: 1 }; }); }
  flash(h) { this.lit.geometry.dispose(); if (!h.value) { this.lit.material.opacity = 0; return; } const [a, b] = h.ring, bull = h.n === 25, t0 = bull ? 0 : Math.PI / 2 - (h.i * 18 + 9) * Math.PI / 180; this.lit.geometry = new T.RingGeometry(a, b, bull ? 48 : 12, 1, t0, bull ? 7 : Math.PI / 10); this.lit.material.opacity = 0.95; }
  /** Lights up a double ('D16') or the bull for a few seconds, or null to stop. */
  mark(name, secs = 5) {
    const m = this.target; if (!name) { m.until = m.left = 0; return; } const bull = name === 'Bull', i = bull ? 0 : ORDER.indexOf(+name.slice(1)), a = i * Math.PI / 10, r = bull ? 0 : (RAD.d0 + RAD.d1) / 2; m.glow.material.map = this.puff; m.glow.material.needsUpdate = true;
    if (m.name !== name) { m.bed.geometry.dispose(); m.bed.geometry = bull ? new T.CircleGeometry(RAD.bull + 0.0008, 32) : new T.RingGeometry(RAD.d0 - 0.001, RAD.d1 + 0.0025, 14, 1, Math.PI / 2 - a - Math.PI / 20, Math.PI / 10); m.name = name; } for (const n of ['glow', 'ping']) { m[n].position.x = Math.sin(a) * r; m[n].position.y = Math.cos(a) * r; }
    const now = performance.now(); if (now >= m.until) m.since = now; m.until = Math.max(m.until, now + secs * 1000); m.left = (m.until - now) / 1000;
  }
  clearDarts() { this.fly = null; for (const d of this.darts) if (d.out === undefined) d.out = 0; }   // one still in the air goes too, and never lands
  slatesOn(on) { for (const o of this.slates) o.chalk.visible = on; }
  ready(on) { this.mine.g.visible = on; }

  /** Cuts to the crowd for a few seconds. wild: 1 clapping, 2 going mad. */
  cheer(secs, wild, paper) { if (!this.crowd) return; this.cut = secs; this.arena.open(wild, paper); }
  rain() { this.paper.material.uniforms.start.value = this.t; }
  /** One picture. o: { dt, held, push, aim, near, show, zoomOut } */
  frame(o) {
    const dt = Math.min(o.dt, 0.05), k = r => 1 - Math.exp(-r * dt); this.t += dt; this.party = Math.max(o.wild || 0, this.party - dt * 0.35);
    if (this.cut > 0) { this.cut -= dt; this.arena.frame(dt); this.gl.render(this.arena.s, this.arena.cam); return; }
    this.backs.g.visible = this.crowd; if (this.crowd) this.backs.frame(this.t, dt, o.held ? 0 : this.party, o.held, this.cam.position.z); this.paper.material.uniforms.time.value = this.t;
    const glow = this.crowd ? (o.held ? 0.05 : 0.16 + this.party * 0.2) : 0; this.spots.forEach((m, i) => { const q = this.t * (0.35 + this.party * 0.45) + i * 2.1; m.position.x = Math.sin(q) * 0.85; m.position.y = Math.cos(q * 0.77 + i) * 0.6; m.material.opacity += (glow - m.material.opacity) * k(3); }); this.held += ((o.held ? 1 : o.near * 0.3) - this.held) * k(9); this.push += ((o.held ? o.push : 0) - this.push) * k(18);
    this.aim.x += (o.aim.x - this.aim.x) * k(20); this.aim.y += (o.aim.y - this.aim.y) * k(20); this.dot.position.x = this.aim.x; this.dot.position.y = this.aim.y;
    this.dot.material.opacity += ((o.held ? 1 : 0) - this.dot.material.opacity) * k(12); const sc = 1 + (1 - this.dot.material.opacity) * 1.4; this.dot.scale.setScalar(sc); this.lit.material.opacity *= Math.exp(-1.5 * dt); this.halo.material.opacity = 0.3 + 0.015 * Math.sin(this.t * 2.1);
    const m = this.target; const now = performance.now(), age = (now - m.since) / 1000; m.left = Math.max(0, (m.until - now) / 1000); const on = clamp(m.left / 0.5, 0, 1), beat = 0.5 + 0.5 * Math.cos(age * 7), q1 = (age / 1.15) % 1; m.bed.visible = m.glow.visible = m.ping.visible = on > 0;
    if (on > 0) { m.bed.material.opacity = on * (0.35 + 0.65 * beat); m.glow.material.opacity = on * (0.3 + 0.55 * beat); m.ping.scale.setScalar(mix(3.4, 1, soft(Math.min(1, q1 * 1.35)))); m.ping.material.opacity = on * Math.min(1, q1 * 5) * (1 - soft(clamp((q1 - 0.75) * 4, 0, 1))) * 0.95; }
    // The dart in your hand
    const p = this.hold(); this.point(this.mine, p, V(this.aim.x, this.aim.y + 0.12, FACE)); this.mine.roll.rotation.z += dt * (o.held ? 0.15 : 0.7);
    // The dart in the air
    const f = this.fly;
    if (f) {
      f.t += dt / f.secs; if (f.to2) { f.land.x += (f.to2.x - f.land.x) * k(16); f.land.y += (f.to2.y - f.land.y) * k(16); if (f.t > 0.93) Object.assign(f.land, f.to2); }
      const at = q => V(mix(f.from.x, f.land.x, q), mix(f.from.y, f.land.y, q) + 0.32 * q * (1 - q), mix(f.from.z, FACE - 0.007, q));
      if (f.t >= 1) this.stick(f); else { const a = at(f.t), b = at(f.t + 0.03); this.point(f, a, b); f.roll.rotation.z = f.spin + f.t * 5; f.g.rotateX(Math.sin(f.t * 26) * 0.06 * (1 - f.t)); }
    }
    for (const d of [...this.darts]) {
      if (d.stuck !== undefined && d.stuck < 1) { d.stuck = Math.min(1, d.stuck + dt * 2.2); d.g.quaternion.copy(d.rest); const a = Math.exp(-d.stuck * 6) * Math.sin(d.stuck * 60) * 0.1; d.g.rotateX(a); }
      if (d.out !== undefined) { d.out += dt * 2.4; d.g.position.z += dt * 2.2 * d.out; d.g.position.y -= dt * 0.9 * d.out; if (d.sh) d.sh.material.opacity = Math.max(0, 0.6 - d.out); if (d.out > 1.4) { this.s.remove(d.g); if (d.sh) { this.s.remove(d.sh); d.sh.geometry.dispose(); d.sh.material.dispose(); } this.darts.splice(this.darts.indexOf(d), 1); } }
    }
    // Leans in to see where it landed, then sits back
    const last = this.darts[this.darts.length - 1], near = o.close && last && last.stuck !== undefined && last.out === undefined ? last.land : null; this.zoom += ((f ? 0.32 * soft(clamp(f.t, 0, 1)) : near ? 1 : 0) - this.zoom) * k(near ? 7 : f ? 10 : 3.6);
    if (near || f) this.eyeAt = near || f.land; const e = this.eyeAt || { x: 0, y: 0 }, q = this.zoom, lift = this.lift || 0;
    this.sway.x += (this.aim.x * 0.42 - this.sway.x) * k(3); this.sway.y += (this.aim.y * 0.32 - this.sway.y) * k(3); this.shake *= Math.exp(-11 * dt); const sh = this.shake * 0.0035 * Math.sin(this.t * 95), idle = Math.sin(this.t * 0.35) * 0.018, full = this.tall ? 0.62 : 0.56;
    this.cam.position.set(mix(this.sway.x + idle, e.x * 0.8 + 0.13, q * full), mix(this.sway.y + 0.02, e.y * 0.8 + 0.07, q * full), mix(EYE, FACE + 0.62, q * full * 1.35)); this.look.set(mix(this.sway.x * 0.25, e.x * 0.85, q * full * 1.2), mix(this.sway.y * 0.25 + lift, e.y * 0.85, q * full * 1.2) + sh, 0); this.cam.up.set(sh * 1.5, 1, 0); this.cam.lookAt(this.look); this.cam.fov = this.fov * (this.tall ? mix(1, 0.72, q) : 1); this.cam.updateProjectionMatrix();
    const mp = this.motes.geometry.attributes.position; for (let i = 0; i < mp.count; i++) { const v = this.dustV[i]; mp.setX(i, mp.getX(i) + Math.sin(this.t * 0.3 + v) * dt * 0.012); let y = mp.getY(i) + dt * (0.006 + 0.004 * Math.sin(v * 5)); mp.setY(i, y > 1 ? -1 : y); } mp.needsUpdate = true;
    const cp = this.chips.geometry.attributes.position; for (let i = 0; i < cp.count; i++) { const b = this.bits[i]; if (!b || b.l <= 0) { cp.setXYZ(i, 9, 9, 9); continue; } b.l -= dt * 1.5; b.v.y -= dt * 0.9; b.v.multiplyScalar(Math.exp(-2.2 * dt)); b.p.addScaledVector(b.v, dt); cp.setXYZ(i, b.p.x, b.p.y, b.p.z); } cp.needsUpdate = true;
    this.gl.render(this.s, this.cam);
  }
}
