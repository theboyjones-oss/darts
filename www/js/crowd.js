// The fancy-dress crowd. Each person is a picture on a card with eight poses, and the graphics chip makes them bounce, clap and cheer.
import * as T from 'three';

const PEOPLE = 36, POSES = 8, SIGN = 11, rnd = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const VERT = `
attribute vec3 at; attribute vec4 who; uniform float time, wild, size, bounce; uniform vec2 sheet; varying vec2 u; varying float far; varying vec3 lamp;
void main() {
  float r = who.y, s = who.z, e = wild, row, beat = time * (1. + r * .25) + r * 6.;
  if (e > 1.25 + r * .7) row = 4. + floor(mod(beat * 3.4, 2.)) + (fract(r * 7.) > .55 ? 2. : 0.);
  else if (e > .35 + r * .5) row = 2. + floor(mod(beat * 7., 2.));
  else row = floor(mod(beat * .8, 2.));
  float hop = abs(sin(beat * (e > 1.25 ? 7.4 : 2.6))) * bounce * (.12 + e * .62);
  vec3 p = at; p.xy += vec2(position.x + sin(beat * 1.9) * .025 * (1. + e), position.y + hop) * size * s;
  vec2 q = clamp(uv, .012, .988); float n = who.x * ${POSES}. + row + .5, r2 = floor(n / sheet.x); u = vec2((floor(n - r2 * sheet.x) + (who.w < 0. ? 1. - q.x : q.x)) / sheet.x, 1. - (r2 + 1. - q.y) / sheet.y);
  far = abs(who.w) - 1.; lamp = .5 + .5 * sin(vec3(0., 2.1, 4.2) + at.x * .9 + at.y * .6 - time * 2.1);
  gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.);
}`;
const FRAG = `
uniform sampler2D map; uniform vec3 haze, tint; uniform float shade, disco, show; varying vec2 u; varying float far; varying vec3 lamp;
void main() {
  vec4 c = texture2D(map, u); if (c.a < .04) discard; vec3 q = c.rgb * shade * tint; q *= mix(vec3(1.), .55 + lamp * .95, disco); q = mix(q, haze, far * .8);
  gl_FragColor = vec4(q, c.a * show); 
  #include <colorspace_fragment>
}`;
function people(map, spots, o) {
  const g = new T.InstancedBufferGeometry(), q = new T.PlaneGeometry(1.62, 2.43).translate(0, 1.215, 0); g.index = q.index; g.setAttribute('position', q.attributes.position); g.setAttribute('uv', q.attributes.uv);
  g.setAttribute('at', new T.InstancedBufferAttribute(new Float32Array(spots.flatMap(s => [s.x, s.y, s.z])), 3)); g.setAttribute('who', new T.InstancedBufferAttribute(new Float32Array(spots.flatMap(s => [s.k, s.r, s.s ?? 1, (1 + (s.far || 0)) * (s.flip ? -1 : 1)])), 4)); g.instanceCount = spots.length;
  const m = new T.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthWrite: false, depthTest: false, uniforms: { map: { value: map }, sheet: { value: new T.Vector2(21, 14) }, time: { value: 0 }, wild: { value: 0 }, size: { value: 1 }, bounce: { value: 1 }, shade: { value: 1 }, disco: { value: 0 }, show: { value: 1 }, haze: { value: new T.Color('#2a1040') }, tint: { value: new T.Color('#ffffff') }, ...Object.fromEntries(Object.entries(o || {}).map(([k, v]) => [k, { value: v }])) } });
  const e = new T.Mesh(g, m); e.frustumCulled = false; return e;
}
/** Deals people out like a shuffled pack: everyone appears once before anyone appears twice, and never close together. */
function mixed(seed = 0) { let pack = [], n = seed; const last = []; return () => { if (!pack.length) { pack = Array.from({ length: PEOPLE }, (_, i) => i); for (let i = PEOPLE - 1; i > 0; i--) { const j = Math.floor(rnd(n++, 3) * (i + 1)); [pack[i], pack[j]] = [pack[j], pack[i]]; } } const i = Math.max(0, pack.findIndex(k => !last.includes(k))), k = pack.splice(i, 1)[0]; last.push(k); if (last.length > 14) last.shift(); return k; }; }

const CONF_V = `
attribute vec4 a; attribute vec3 b; uniform float time, start, span; uniform vec3 box; varying vec3 col; varying float glow;
void main() { float t = max(0., time - start - a.w * .5), y = box.y * (1. + a.y * .5) - t * (.55 + a.w * .5) * span; vec3 c = vec3((a.x - .5) * box.x + sin(t * 2. + a.w * 9.) * .06 * box.x * .4, y, a.z * box.z);
  float s = t * (4. + a.w * 7.), k = a.w * 6.; vec3 p = vec3(position.x * cos(k) - position.y * cos(s) * sin(k), position.x * sin(k) + position.y * cos(s) * cos(k), position.y * sin(s)); glow = .65 + .5 * abs(cos(s)); col = b; gl_Position = projectionMatrix * modelViewMatrix * vec4(c + p * (t > 0. ? 1. : 0.), 1.); }`;
const CONF_F = `varying vec3 col; varying float glow; void main() { gl_FragColor = vec4(col * glow, 1.); 
#include <colorspace_fragment>
}`;
export function confetti(n, box, size, span) {
  const g = new T.InstancedBufferGeometry(), q = new T.PlaneGeometry(size, size * 0.6), C = ['#ffd23c', '#ff3f7f', '#35c4ff', '#ffffff', '#4be08a', '#ff7a1f'].map(c => new T.Color(c)); g.index = q.index; g.setAttribute('position', q.attributes.position);
  g.setAttribute('a', new T.InstancedBufferAttribute(Float32Array.from({ length: n * 4 }, () => Math.random()), 4)); g.setAttribute('b', new T.InstancedBufferAttribute(new Float32Array(Array.from({ length: n }, (_, i) => C[i % 6].toArray()).flat()), 3)); g.instanceCount = n;
  const e = new T.Mesh(g, new T.ShaderMaterial({ vertexShader: CONF_V, fragmentShader: CONF_F, side: T.DoubleSide, uniforms: { time: { value: 0 }, start: { value: 1e9 }, span: { value: span }, box: { value: box } } })); e.frustumCulled = false; return e;
}

/** The people in front of you, seen from behind while you throw. They keep to the bottom edge and never cover the board. */
export class Backs {
  constructor(map) { this.map = map; this.g = new T.Group(); this.wild = 0; }
  fit(see, eye) {
    if (this.g.children.length) { const o = this.g.children[0]; o.geometry.dispose(); o.material.dispose(); this.g.remove(o); } const Z = 1.34, k = (eye - Z) / eye, h = see.h * k, w = see.w * k, tall = see.w < see.h, size = h * (tall ? 0.092 : 0.12), pick = mixed(), spots = []; let n = 50;
    for (const row of [0, 1]) { const gap = size * (row ? 1.02 : 0.9), m = Math.ceil(w * 1.35 / gap / 2); for (let i = -m; i <= m; i++) { const x = (i + (row ? 0.5 : 0) + (rnd(n, 1) - 0.5) * 0.3) * gap, edge = Math.min(1, Math.abs(x) / (w / 2)); spots.push({ x, y: -h / 2 - size * (row ? 1.42 : 1.12) + size * (tall ? 0.14 : 0.62) * edge ** 2 + size * rnd(n, 2) * 0.12, z: Z + row * 0.03, k: pick(), r: rnd(n++, 5), s: 0.94 + rnd(n, 4) * 0.14, far: row ? 0 : 0.18, flip: rnd(n, 7) > 0.5 }); } } for (const o of spots) if (o.k === SIGN) o.flip = false;   // his sign has writing on it
    this.mesh = people(this.map, spots, { size, sheet: new T.Vector2(24, 12), shade: 0.34, haze: new T.Color('#05130d'), tint: new T.Color('#ffe9cf') }); this.mesh.renderOrder = 4; this.g.add(this.mesh);
  }
  /** wild: 0 calm, 1 clapping, 2 going mad */
  frame(t, dt, wild, dim, camZ) { if (!this.mesh) return; const u = this.mesh.material.uniforms; this.wild += (wild - this.wild) * (1 - Math.exp(-(wild > this.wild ? 9 : 1.6) * dt)); u.time.value = t; u.wild.value = this.wild; u.shade.value += ((dim ? 0.2 : 0.34 + this.wild * 0.16) - u.shade.value) * (1 - Math.exp(-4 * dt)); u.show.value = Math.min(1, Math.max(0, (camZ - 1.42) / 0.3)); this.mesh.visible = u.show.value > 0.01; }
}

/** The big cutaway: hundreds of them facing you, with stage lights and confetti. */
export class Arena {
  constructor(map) {
    const s = this.s = new T.Scene(); this.cam = new T.PerspectiveCamera(42, 1, 0.1, 80); this.t = 0; this.wild = 1; s.background = new T.Color('#12061f');
    const spots = [], rows = 15, WRITING = [1, SIGN]; let n = 0; const seats = []; for (let r = 0, pick = mixed(7); r < rows; r++) seats.push(Array.from({ length: 2 * (10 + Math.round(r * 1.1)) + 1 }, (_, i, a) => i)), seats[r] = seats[r].map(i => [Math.abs(i - (seats[r].length - 1) / 2), i]).sort((a, b) => a[0] - b[0]).reduce((o, [, i]) => (o[i] = pick(), o), []);
    for (let r = rows - 1; r >= 0; r--) { const m = 10 + Math.round(r * 1.1), gap = 0.84; for (let i = -m; i <= m; i++) spots.push({ x: (i + (r % 2) * 0.5 + (rnd(n, 1) - 0.5) * 0.26) * gap, y: r * 0.45 - 0.35 + (rnd(n, 2) - 0.5) * 0.1, z: -r * 0.8, k: seats[r][i + m], r: rnd(n++, 5), s: 0.95 + rnd(n, 4) * 0.12, far: (r / rows) ** 1.25, flip: !WRITING.includes(seats[r][i + m]) && rnd(n, 7) > 0.5 }); }
    this.fans = people(map, spots, { size: 0.86, disco: 0.62, haze: new T.Color('#3a1160') }); this.fans.renderOrder = 2; s.add(this.fans);
    // Glow behind the back row, camera flashes, and beams from the roof
    const c = document.createElement('canvas'); c.width = 64; c.height = 256; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, '#0a0416'); g.addColorStop(0.55, '#3a1160'); g.addColorStop(0.8, '#a0246f'); g.addColorStop(1, '#ff7a3c'); x.fillStyle = g; x.fillRect(0, 0, 64, 256); const bt = new T.CanvasTexture(c); bt.colorSpace = T.SRGBColorSpace; const back = new T.Mesh(new T.PlaneGeometry(70, 16), new T.MeshBasicMaterial({ map: bt, toneMapped: false, depthTest: false, depthWrite: false })); back.position.set(0, 13.4, -13); s.add(back);
    const b = document.createElement('canvas'); b.width = 128; b.height = 256; const y = b.getContext('2d'), im = y.createImageData(128, 256); for (let j = 0; j < 256; j++) for (let i = 0; i < 128; i++) { const v = j / 255, w = 0.06 + v * 0.44, d = Math.abs(i / 127 - 0.5) / w, a = Math.max(0, 1 - d) ** 1.5 * (1 - v) ** 1.1 * 255; im.data.set([255, 255, 255, a], (j * 128 + i) * 4); } y.putImageData(im, 0, 0); const beam = new T.CanvasTexture(b);
    this.beams = ['#ff3fa0', '#36c8ff', '#ffd23c', '#7a5cff', '#36c8ff', '#ff3fa0'].map((col, i) => { const m = new T.Mesh(new T.PlaneGeometry(5.5, 18).translate(0, -9, 0), new T.MeshBasicMaterial({ map: beam, color: col, transparent: true, blending: T.AdditiveBlending, depthWrite: false, depthTest: false, opacity: 0.55, toneMapped: false })); m.position.set((i - 2.5) * 3.6, 14.5, i % 2 ? -5 : -1.5); m.renderOrder = i % 2 ? 1 : 3; s.add(m); return m; });
    this.paper = confetti(320, new T.Vector3(13, 5.6, -5), 0.17, 2.1); this.paper.position.set(0, 0.5, 3.5); this.paper.renderOrder = 5; this.paper.material.depthTest = false; s.add(this.paper);
  }
  size(a) { this.cam.aspect = a; this.cam.fov = a < 1 ? 58 : 42; this.cam.updateProjectionMatrix(); this.tall = a < 1; }
  open(wild, paper) { this.t = 0; this.wild = wild; this.dir = Math.random() < 0.5 ? -1 : 1; this.paper.material.uniforms.start.value = paper ? 0.1 : 1e9; }
  frame(dt) {
    const t = this.t += dt, u = this.fans.material.uniforms; u.time.value = t + 20; u.wild.value = this.wild; this.paper.material.uniforms.time.value = t; const k = 1 - Math.exp(-t * 0.8), z = (this.tall ? 7.4 : 6.6) - k * 1.3; this.cam.position.set(this.dir * (1.5 - k * 2.2), 2.5 + k * 0.35, z); this.cam.up.set(Math.sin(t * 0.9) * 0.025, 1, 0); this.cam.lookAt(this.dir * -0.3 * k, this.tall ? 4 : 2.75, -3);
    this.beams.forEach((b, i) => { b.rotation.z = Math.sin(t * (1.1 + i * 0.13) + i * 1.7) * 0.5; b.material.opacity = 0.42 + 0.22 * Math.sin(t * 3 + i * 2); });
  }
}
