/* The film: shows each room of the mill as a photograph with depth.
   A room is a handful of pictures from far to near (hall, machines, foreground), each with a small picture of how far away everything is. The pictures are unfolded
   back into space and a camera moves through them, so near things pass in front of far ones, exactly as in the room itself.
   On top: light shafts, floating lint, the change from room to room, and the frosted glass behind the text. No library is used. */
import { VIEW } from './shots.js';
const wide = () => matchMedia('(min-aspect-ratio: 4/5) and (min-width: 560px)').matches;       // the same condition as in css/site.css. Asked anew each time: while a phone is being turned, Safari still gives the old answer to an older question

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t), smooth = (a, b, x) => ease(clamp((x - a) / (b - a)));
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], unit = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); };
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const turn = (v, k, a) => { const c = Math.cos(a), s = Math.sin(a), q = cross(k, v), d = dot(k, v) * (1 - c); return [0, 1, 2].map(i => v[i] * c + q[i] * s + k[i] * d); };   // turn v round axis k

const HEAD = '#version 300 es\nprecision highp float; precision highp int; precision highp sampler2D;\nfloat ss(float a, float b, float x){ float t = clamp((x - a) / (b - a), 0., 1.); return t * t * (3. - 2. * t); }\n';
const SCREEN = HEAD + 'out vec2 uv; void main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); uv = p; gl_Position = vec4(p * 2. - 1., 0., 1.); }';

const PLATE = [HEAD + `
layout(location=0) in vec2 ij; uniform sampler2D far; uniform vec2 grid, disp; uniform vec4 crop, over; uniform mat4 vp; uniform vec3 P, R, U, B; uniform float lead, fine; out vec2 uv;
void main(){
  vec2 g = ij / (grid - 1.), t = texelFetch(far, ivec2(ij), 0).rg * 255.; float z = 1. / mix(disp.x, disp.y, (t.x * fine + (fine > 1. ? t.y : 0.)) / (256. * fine - 1.));      // fine: how many smaller steps the green channel adds to each step of the red one
  g += vec2(ij.x < .5 ? -over.x : ij.x > grid.x - 1.5 ? over.z : 0., ij.y < .5 ? -over.w : ij.y > grid.y - 1.5 ? over.y : 0.);     // a mirrored margin where the picture itself ends
  uv = g; gl_Position = vp * vec4(P + (R * mix(crop.x, crop.z, g.x) + U * mix(crop.w, crop.y, g.y) - B) * z, 1.); gl_Position.z -= lead * gl_Position.w;
}`, HEAD + `
in vec2 uv; uniform sampler2D pic; uniform float solid; out vec4 o;
void main(){ o = texture(pic, uv, -.6); if (solid > .5) o.a = 1.; if (o.a < .012) discard; }`];

const BEAM = [HEAD + `
uniform mat4 vp; uniform vec3 a, b, c, d; out vec2 q; void main(){ q = vec2(gl_VertexID & 1, gl_VertexID >> 1); gl_Position = vp * vec4(mix(mix(a, b, q.x), mix(d, c, q.x), q.y), 1.); }`, HEAD + `
in vec2 q; uniform vec3 col; uniform float t, k; out vec4 o; float n(float x){ float i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(fract(sin(i * 91.7) * 437.5), fract(sin((i + 1.) * 91.7) * 437.5), f); }
void main(){ float e = ss(0., .22, q.x) * ss(1., .78, q.x), l = pow(max(1. - q.y, 0.), 1.5) * ss(0., .05, q.y), s = .55 + .45 * n(q.x * 9. + t * .06 + q.y * .8); o = vec4(col * e * l * s * k, 0.); }`];

const DUST = [HEAD + `
layout(location=0) in vec4 s; uniform mat4 vp; uniform vec3 eye, ahead, box; uniform float t, px; out float a;
void main(){
  vec3 m = eye + ahead * box.z * .5, p = s.xyz * box + vec3(sin(t * .13 + s.w * 40.) * .12 + t * .018, t * (-.012 - .02 * s.w), cos(t * .11 + s.w * 70.) * .12); p = mod(p - m, box) - box * .5 + m; vec4 c = vp * vec4(p, 1.); float z = c.w;
  gl_Position = c; float r = mix(.0011, .0032, s.w * s.w); gl_PointSize = clamp(r * px / max(z, .05), 1.4, 26.); float soft = gl_PointSize > 7. ? 7. / gl_PointSize : 1.;
  a = ss(.18, .6, z) * ss(box.z * .5, box.z * .2, z) * soft * soft * (.35 + .65 * pow(max(.5 + .5 * sin(t * (.4 + s.w) + s.w * 90.), 0.), 2.)); }`, HEAD + `
in float a; uniform vec3 col; out vec4 o; void main(){ float d = length(gl_PointCoord - .5) * 2.; o = vec4(col * a * ss(1., .25, d), 0.); }`];

/* joins the room on screen with the next one, seen through a round opening, and grades the picture */
const JOIN = [SCREEN, HEAD + `
in vec2 uv; uniform sampler2D now, next, soft; uniform vec2 res, mid; uniform float two, r, edge, crisp, bloom, dim, veil, asp; uniform vec3 e1, e2; uniform vec4 frame; out vec4 o;
vec3 look(sampler2D s, vec2 p){ vec3 c = texture(s, p).rgb; if (crisp > 0.) { vec2 d = 1. / res; vec3 m = texture(s, p + vec2(d.x, 0.)).rgb + texture(s, p - vec2(d.x, 0.)).rgb + texture(s, p + vec2(0., d.y)).rgb + texture(s, p - vec2(0., d.y)).rgb; c = max(c + (c - m * .25) * crisp, 0.); } return c; }
vec3 expo(vec3 c, vec3 e){ float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(vec3(l), c, e.y); return pow(max(c * e.x, 0.), vec3(e.z)); }      // never the power of a negative number: real graphics chips answer with a hole in the picture
void main(){
  vec3 c = expo(look(now, uv), e1);
  if (two > .5) { vec2 p = (uv - mid) * vec2(asp, 1.); float d = length(p), m = ss(r + edge, r - edge, d), rim = ss(r + edge * 5., r, d); c *= 1. - .75 * rim * dim; vec3 n = expo(look(next, uv), e2); n *= 1. - .55 * dim * ss(r - edge * 5., r, d); c = mix(c, n, m); }
  if (bloom > 0.) { vec3 b = texture(soft, uv).rgb; c = mix(c, b * .82, veil); float l = dot(b, vec3(.2126, .7152, .0722)); c += b * max(l - .74, 0.) * bloom; }
  vec2 v = (uv - .5) * vec2(1., .92); c *= 1. - .34 * ss(.36, .82, length(v));
  c *= ss(frame.x, frame.x + .0015, uv.y) * ss(1. - frame.x, 1. - frame.x - .0015, uv.y) * frame.y;
  c += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - .5) / 255.; o = vec4(c, 1.);
}`];

const DOWN = [SCREEN, HEAD + 'in vec2 uv; uniform sampler2D pic; uniform vec2 px; out vec4 o; void main(){ o = (texture(pic, uv) * 4. + texture(pic, uv + px) + texture(pic, uv - px) + texture(pic, uv + vec2(px.x, -px.y)) + texture(pic, uv - vec2(px.x, -px.y))) / 8.; }'];
const UP = [SCREEN, HEAD + 'in vec2 uv; uniform sampler2D pic; uniform vec2 px; out vec4 o; void main(){ o = (texture(pic, uv + vec2(-px.x * 2., 0.)) + texture(pic, uv + vec2(px.x * 2., 0.)) + texture(pic, uv + vec2(0., px.y * 2.)) + texture(pic, uv - vec2(0., px.y * 2.)) + (texture(pic, uv + px) + texture(pic, uv - px) + texture(pic, uv + vec2(px.x, -px.y)) + texture(pic, uv + vec2(-px.x, px.y))) * 2.) / 12.; }'];

/* one sheet of frosted glass: blurred room behind, bent at the rim, a line of light along the edge */
const GLASS = [HEAD + `
uniform vec4 k[4]; uniform vec2 hs; uniform float pad; out vec2 q; void main(){ int i = gl_VertexID; vec2 s = vec2((i & 1) == 0 ? -1. : 1., i < 2 ? -1. : 1.); q = s * (hs + pad); gl_Position = k[i]; }`, HEAD + `
in vec2 q; uniform sampler2D soft, clear; uniform vec2 hs, res, L; uniform float rad, show, dpr, tone, shine; uniform vec3 tint; out vec4 o;
float sd(vec2 p){ vec2 d = abs(p) - hs + rad; return min(max(d.x, d.y), 0.) + length(max(d, 0.)) - rad; }
void main(){
  float d = sd(q), aa = max(fwidth(d), .001), in_ = clamp(.5 - d / aa, 0., 1.), e = .75; vec2 n = normalize(vec2(sd(q + vec2(e, 0.)) - sd(q - vec2(e, 0.)), sd(q + vec2(0., e)) - sd(q - vec2(0., e))) + 1e-5);
  float bevel = min(18., min(hs.x, hs.y) * .7), k = clamp(1. + d / bevel, 0., 1.), bend = k * k * k; vec2 uv = gl_FragCoord.xy / res, off = vec2(n.x, n.y) * bend * 30. * dpr / res;
  vec3 g = mix(texture(soft, uv - off).rgb, texture(clear, uv - off * 1.5).rgb, .45 * bend); float l = dot(g, vec3(.2126, .7152, .0722));
  g = mix(vec3(l), g, 1.4) * mix(.96, .42, ss(.08, .82, l)); g = mix(g, tint, tone); g += .055 * ss(-.6, 1., dot(q / hs, vec2(-.45, .55)));
  float up = dot(n, L); g += (.10 + .55 * pow(max(up, 0.), 2.) + .22 * pow(max(-up, 0.), 3.)) * ss(2.1, .3, abs(d + 1.05)) * vec3(1., .985, .96);       // the line of light
  g += bend * .055 + .05 * ss(.55, 0., abs(dot(q / hs, normalize(vec2(.8, .6))) - shine)) * ss(1.4, -.6, -q.y / hs.y);                              // thickness, and a sheen that wanders
  float shade = exp(-max(d, 0.) * .075) * .34 * (1. - in_) * ss(34., 12., d); o = vec4(g * in_, max(in_, shade)) * show;
}`];

const nextFrame = () => new Promise(r => requestAnimationFrame(r));

export class Film {
  constructor(canvas, shots, { small = false, ratio = 2 } = {}) {
    const gl = this.gl = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: !!window.keepFilm });
    if (!gl) throw new Error('no webgl2');
    Object.assign(this, { canvas, shots, veil: 0, small, ratio, maxRatio: ratio, rooms: [], glass: [], t: 0, sway: [0, 0], frameBars: 0, light: 1 });
    this.boot(); this.resize();
    // a phone may take the graphics card away while another app is open: build everything again when it comes back
    canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); this.lost = true; this.onlost?.(); }); canvas.addEventListener('webglcontextrestored', () => { this.lost = false; this.rooms = []; this.a = this.b = this.soft = null; this.w = 0; this.boot(); this.resize(); this.onback?.(); });
  }
  boot() { this.p = Object.fromEntries(Object.entries({ PLATE, BEAM, DUST, JOIN, DOWN, UP, GLASS }).map(([k, v]) => [k, this.program(...v)])); this.none = this.gl.createVertexArray(); this.grids = new Map(); this.dust(this.small ? 70 : 170); }

  /* ---- small helpers for the graphics card ---- */
  program(vs, fs) {
    const gl = this.gl, p = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(s)); gl.attachShader(p, s); }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error(gl.getProgramInfoLog(p));
    const u = {}; for (let i = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) - 1; i >= 0; i--) { const a = gl.getActiveUniform(p, i), n = a.name.replace('[0]', ''), at = gl.getUniformLocation(p, a.name); u[n] = { [gl.FLOAT]: v => gl.uniform1f(at, v), [gl.FLOAT_VEC2]: v => gl.uniform2fv(at, v), [gl.FLOAT_VEC3]: v => gl.uniform3fv(at, v), [gl.FLOAT_VEC4]: v => gl.uniform4fv(at, v), [gl.FLOAT_MAT4]: v => gl.uniformMatrix4fv(at, false, v), [gl.SAMPLER_2D]: v => gl.uniform1i(at, v) }[a.type]; }
    return { p, u };
  }
  use(name, set, pics = {}) { const gl = this.gl, { p, u } = this.p[name]; gl.useProgram(p); let i = 0; for (const [k, t] of Object.entries(pics)) { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); u[k]?.(i++); } for (const k in set) u[k]?.(set[k]); }
  target(w, h, depth) {
    const gl = this.gl, tex = gl.createTexture(), fb = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h); for (const k of ['TEXTURE_MIN_FILTER', 'TEXTURE_MAG_FILTER']) gl.texParameteri(gl.TEXTURE_2D, gl[k], gl.LINEAR); for (const k of ['TEXTURE_WRAP_S', 'TEXTURE_WRAP_T']) gl.texParameteri(gl.TEXTURE_2D, gl[k], gl.CLAMP_TO_EDGE);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0); let rb = null; if (depth) { rb = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, rb); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb); }
    return { fb, tex, rb, w, h };
  }
  drop(t) { if (!t) return; const gl = this.gl; gl.deleteFramebuffer(t.fb); gl.deleteTexture(t.tex); if (t.rb) gl.deleteRenderbuffer(t.rb); }
  resize() {
    const c = this.canvas, w = Math.max(1, Math.round(c.clientWidth * this.ratio)), h = Math.max(1, Math.round(c.clientHeight * this.ratio)); this.cssW = c.clientWidth; this.cssH = c.clientHeight; this.aspect = w / h;
    const shape = wide() ? 'wide' : 'tall'; if (this.shape !== shape) { this.shape = shape; this.rooms.forEach(r => this.unload(r)); this.rooms = []; this.onback?.(); }
    if (this.w === w && this.h === h) return; this.w = c.width = w; this.h = c.height = h; [this.a, this.b, ...(this.soft || [])].forEach(t => this.drop(t)); this.a = this.target(w, h, true); this.b = null; const q = n => [Math.max(2, Math.round(w / n)), Math.max(2, Math.round(h / n))], base = Math.max(1, this.ratio) * 2; this.soft = [this.target(...q(base)), this.target(...q(base * 2)), this.target(...q(base * 4)), this.target(...q(base * 8)), this.target(...q(base * 4)), this.target(...q(base * 2))];
  }
  grid(w, h) {
    const key = w + 'x' + h; if (this.grids.has(key)) return this.grids.get(key); const gl = this.gl, v = new Uint16Array(w * h * 2), f = new (w * h > 65535 ? Uint32Array : Uint16Array)((w - 1) * (h - 1) * 6); let k = 0;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { v[k++] = i; v[k++] = j; } k = 0; for (let j = 0; j < h - 1; j++) for (let i = 0; i < w - 1; i++) { const a = j * w + i; f[k++] = a; f[k++] = a + w; f[k++] = a + 1; f[k++] = a + 1; f[k++] = a + w; f[k++] = a + w + 1; }
    const vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.UNSIGNED_SHORT, false, 0, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, f, gl.STATIC_DRAW); gl.bindVertexArray(null);
    const g = { vao, n: f.length, type: f instanceof Uint32Array ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT }; this.grids.set(key, g); return g;
  }
  dust(n) { const gl = this.gl, v = new Float32Array(n * 4).map(() => Math.random()); this.motes = { n, vao: gl.createVertexArray() }; gl.bindVertexArray(this.motes.vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null); }

  /* ---- rooms: fetched one after the other, unpacked off the main thread, handed to the graphics card in slices ---- */
  /* the colours are already multiplied by their opacity (premultiplied), so cut-out edges stay clean in every browser */
  async picture(url) { const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); const b = await r.blob(); try { return await createImageBitmap(b, { colorSpaceConversion: 'none' }); } catch { const i = new Image(); i.src = URL.createObjectURL(b); await i.decode(); return i; } }
  async texture(pic, { mips = true, mirror = false } = {}) {
    const gl = this.gl, w = pic.width, h = pic.height, tex = gl.createTexture(), bind = () => { gl.bindTexture(gl.TEXTURE_2D, tex); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); }; gl.activeTexture(gl.TEXTURE7); bind(); gl.texStorage2D(gl.TEXTURE_2D, mips ? Math.floor(Math.log2(Math.max(w, h))) + 1 : 1, gl.RGBA8, w, h);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mips ? gl.LINEAR_MIPMAP_LINEAR : gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, mips ? gl.LINEAR : gl.NEAREST); for (const k of ['TEXTURE_WRAP_S', 'TEXTURE_WRAP_T']) gl.texParameteri(gl.TEXTURE_2D, gl[k], mirror ? gl.MIRRORED_REPEAT : gl.CLAMP_TO_EDGE);
    const step = this.hurry ? h : 512; for (let y = 0; y < h; y += step) { if (h > step) { await nextFrame(); gl.activeTexture(gl.TEXTURE7); bind(); } gl.pixelStorei(gl.UNPACK_SKIP_ROWS, y); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, w, Math.min(step, h - y), gl.RGBA, gl.UNSIGNED_BYTE, pic); gl.pixelStorei(gl.UNPACK_SKIP_ROWS, 0); }      // not cut up with createImageBitmap: Safari would darken every soft edge
    if (mips) { await nextFrame(); gl.activeTexture(gl.TEXTURE7); bind(); gl.generateMipmap(gl.TEXTURE_2D); } pic.close?.(); return tex;
  }
  load(i) {
    if (i < 0 || i >= this.shots.length) return null; if (this.rooms[i]) return this.rooms[i].ready; const shot = this.shots[i], shape = this.shape, room = this.rooms[i] = { shot, plates: null };
    return room.ready = (async () => {
      this.index ??= fetch('film/film.json').then(r => r.json()).catch(e => { this.index = null; throw e; }); const name = `${shot.id}-${shape}`, info = (await this.index)[name], z = this.small ? '-s' : '', at = l => `film/${name}-${l.id}`; if (!info) throw new Error('no room ' + name);
      const pics = await Promise.all(info.layers.map(l => Promise.all([this.picture(at(l) + z + '.webp'), this.picture(at(l) + '-z.webp')]))), plates = [];
      for (const [k, l] of info.layers.entries()) { const [tx, ty] = info.tan, e = (a, b) => Math.abs(Math.abs(a) - b) < .01 ? .16 : 0; plates.push({ ...l, solid: l.id === 'bg', pic: await this.texture(pics[k][0], { mirror: true }), far: await this.texture(pics[k][1], { mips: false }), over: l.id === 'bg' ? [.16, .16, .16, .16] : [e(l.crop[0], tx), e(l.crop[1], ty), e(l.crop[2], tx), e(l.crop[3], ty)] }); }
      if (this.rooms[i] !== room) { room.plates = plates; this.unload(room); return; } room.info = info; room.plates = plates; room.born = this.t; this.lapses = 0;
    })().catch(e => { console.warn(e.message); this.lapses = (this.lapses || 0) + 1; setTimeout(() => { if (this.rooms[i] !== room) return; this.rooms[i] = undefined; this.onback?.(); }, Math.min(30000, 1000 * 2 ** this.lapses)); });       // a picture did not arrive (weak signal): ask again, waiting longer each time
  }
  unload(room) { const gl = this.gl; room?.plates?.forEach(p => { gl.deleteTexture(p.pic); gl.deleteTexture(p.far); }); if (room) room.plates = null; }
  keep(i, n = 1) { this.rooms.forEach((r, k) => { if (r?.plates && Math.abs(k - i) > n) { this.unload(r); this.rooms[k] = undefined; } }); }

  /* ---- camera ---- */
  /* keys: [progress, right, up, forward (metres from where the picture was taken), turn, tilt (degrees), zoom] */
  move(keys, u) {
    let i = 0; while (i < keys.length - 2 && u > keys[i + 1][0]) i++; const a = keys[i], b = keys[i + 1] || a, d = b[0] - a[0] || 1, t = clamp((u - a[0]) / d), p = keys[i - 1] || a, q = keys[i + 2] || b, t2 = t * t, t3 = t2 * t;
    return a.slice(1).map((v, k) => { k++; const m0 = i ? (b[k] - p[k]) / (b[0] - p[0]) * d : 0, m1 = keys[i + 2] ? (q[k] - v) / (q[0] - a[0]) * d : 0; return v * (2 * t3 - 3 * t2 + 1) + m0 * (t3 - 2 * t2 + t) + b[k] * (3 * t2 - 2 * t3) + m1 * (t3 - t2); });
  }
  camera(room, u, calm) {
    const { info, shot } = room, tall = this.shape === 'tall', c = shot[this.shape], k = calm ? this.move(c.keys, clamp(u, .3, .6)) : this.move(c.keys, u), focus = c.focus || 4, t = this.t, s = calm ? 0 : 1;
    const hx = s * (Math.sin(t * .37) * .5 + Math.sin(t * .83 + 1.3) * .3) * .008, hy = s * (Math.sin(t * .43 + 2.) * .5 + Math.sin(t * .97) * .3) * .006, sx = this.sway[0] * .07 * s + hx, sy = this.sway[1] * .045 * s + hy;      // a hand-held breath, and the pointer or the tilt of the phone
    const yaw = -k[3] * Math.PI / 180 + sx / focus, pitch = k[4] * Math.PI / 180 - sy / focus; let R = info.right, B = info.back, U = info.up; B = turn(B, [0, 1, 0], yaw); R = turn(R, [0, 1, 0], yaw); B = turn(B, R, pitch); U = cross(B, R);
    const eye = add(add(add(info.pos, info.right, k[0] + sx), info.up, k[1] + sy), info.back, -k[2]), [w0, h0] = c.view || VIEW[this.shape]; let H = Math.min(h0, w0 / this.aspect) / k[5], W = H * this.aspect; const n = .04, f = 400;
    const v = [R[0], U[0], B[0], 0, R[1], U[1], B[1], 0, R[2], U[2], B[2], 0, -dot(R, eye), -dot(U, eye), -dot(B, eye), 1], P = [1 / W, 0, 0, 0, 0, 1 / H, 0, 0, 0, 0, -(f + n) / (f - n), -1, 0, 0, -2 * f * n / (f - n), 0], vp = new Float32Array(16);
    for (let x = 0; x < 4; x++) for (let y = 0; y < 4; y++) { let q = 0; for (let z = 0; z < 4; z++) q += P[z * 4 + y] * v[x * 4 + z]; vp[x * 4 + y] = q; } return { vp, eye, R, U, B, W, H, tall };
  }
  project(cam, p) { const m = cam.vp, q = i => m[i] * p[0] + m[4 + i] * p[1] + m[8 + i] * p[2] + m[12 + i], w = q(3); return [q(0) / w, q(1) / w, w]; }

  /* ---- drawing ---- */
  room(room, u, out, calm) {
    const gl = this.gl, cam = this.camera(room, u, calm), { shot, info } = room; gl.bindFramebuffer(gl.FRAMEBUFFER, out.fb); gl.viewport(0, 0, out.w, out.h); gl.depthMask(true); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    room.plates.forEach((p, i) => { const g = this.grid(...p.grid); if (p.id === 'b1') gl.clear(gl.DEPTH_BUFFER_BIT); if (p.solid) gl.disable(gl.BLEND); else gl.enable(gl.BLEND); this.use('PLATE', { grid: p.grid, disp: p.disp, crop: p.crop, over: p.over, vp: cam.vp, P: info.pos, R: p.right || info.right, U: p.up || info.up, B: p.back || info.back, lead: (p.lead ?? i) * .0009, fine: p.fine || 1, solid: p.solid ? 1 : 0 }, { far: p.far, pic: p.pic }); gl.bindVertexArray(g.vao); gl.drawElements(gl.TRIANGLES, g.n, g.type, 0); });
    gl.enable(gl.BLEND); gl.depthMask(false); gl.bindVertexArray(this.none);
    for (const b of shot[this.shape].beams || shot.beams || []) { const d = b.dir.map(v => v * b.len); for (let j = 0; j < b.n; j++) { const f = (j + .5) / b.n, a = b.a.map((v, i) => mix(v, b.b[i], f)), top = add(a, [0, b.h, 0]); this.use('BEAM', { vp: cam.vp, a, b: top, c: add(top, d), d: add(a, d), col: b.col, k: b.k, t: this.t + j * 7 }); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } }
    if (!calm && shot.dust) { gl.bindVertexArray(this.motes.vao); this.use('DUST', { vp: cam.vp, eye: cam.eye, ahead: cam.B.map(v => -v), box: [3.2, 2.6, 4.2], t: this.t, px: out.h / cam.H, col: shot.dust }); gl.drawArrays(gl.POINTS, 0, this.motes.n); }
    gl.bindVertexArray(this.none); gl.disable(gl.DEPTH_TEST); gl.invalidateFramebuffer(gl.FRAMEBUFFER, [gl.DEPTH_ATTACHMENT]); return cam;
  }
  pass(name, out, set, pics) { const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, out ? out.fb : null); gl.viewport(0, 0, out ? out.w : this.w, out ? out.h : this.h); this.use(name, set, pics); gl.drawArrays(gl.TRIANGLES, 0, 3); }

  /* s: position in the film, 2.4 = room 2, 40% through. Returns false while the room is not there yet */
  draw(s, dt, calm = false) {
    const gl = this.gl, i = clamp(Math.floor(s), 0, this.shots.length - 1), u = s - i, A = this.rooms[i], shot = this.shots[i], from = shot.leave ?? .84, B = u > from && this.rooms[i + 1]; this.t += dt; if (this.lost || !A?.plates) return false;
    const cam = this.room(A, u, this.a, calm), g = clamp((u - from) / (1 - from)), two = !!B?.plates; let mid = [.5, .5], r = 0; if (two) { this.b ??= this.target(this.w, this.h, true); const door = shot[this.shape].door || shot.door; this.room(B, u - 1, this.b, calm); if (door) { const p = this.project(cam, door.at); mid = [mix(p[0] * .5 + .5, .5, g * g), mix(p[1] * .5 + .5, .5, g * g)]; r = door.r / p[2] / cam.H * .5; } r = calm ? 3 : mix(r, 1.35 * Math.max(this.aspect, 1), Math.pow(ease(g), 1.6)); }
    const born = smooth(0, 1.6, this.t - A.born), up = (room, w) => { const e = room.shot.expo || [1, 1, 1], q = room.shot.arrive ?? .10, k = w < 0 ? smooth(-.2, q, w) : 1; return [e[0] * mix(.55, 1, k) * this.light, e[1], e[2]]; }, set = { res: [this.w, this.h], mid, two: two ? 1 : 0, r, edge: mix(.012, .09, g), dim: calm ? 0 : 1 - g * .4, asp: this.aspect, e1: up(A, u), e2: two ? up(B, u - 1) : [1, 1, 1], frame: [this.frameBars, born, 0, 0] };
    gl.disable(gl.BLEND); gl.bindVertexArray(this.none); const S = this.soft, pics = { now: this.a.tex, next: two ? this.b.tex : this.a.tex, soft: this.a.tex };
    this.pass('JOIN', S[0], { ...set, crisp: 0, bloom: 0, veil: 0 }, pics); let last = S[0]; for (const [n, k] of [['DOWN', 1], ['DOWN', 2], ['DOWN', 3], ['UP', 4], ['UP', 5]]) { this.pass(n, S[k], { px: [(n === 'UP' ? .5 : 1) / last.w, (n === 'UP' ? .5 : 1) / last.h] }, { pic: last.tex }); last = S[k]; }
    this.pass('JOIN', null, { ...set, crisp: .22, bloom: .30, veil: this.veil }, { ...pics, soft: S[5].tex });
    if (this.glass.length) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); for (const q of this.glass) if (q.show > .004) { this.use('GLASS', { k: q.k, hs: [q.w / 2, q.h / 2], pad: q.pad ?? 34, res: [this.w, this.h], L: q.L || [-.5, .87], rad: q.rad, show: q.show, dpr: this.ratio, tone: q.tone ?? .20, shine: q.shine ?? 0, tint: q.tint || [.075, .088, .108] }, { soft: S[5].tex, clear: S[0].tex }); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } gl.disable(gl.BLEND); }
    this.last = cam; return true;
  }

  /* An HTML element standing in space. box: its size and middle at rest, in CSS pixels. The answer holds the CSS transform and the same four corners for the glass behind it */
  pane({ w, h, cx, cy }, { x = 0, y = 0, z = 0, rx = 0, ry = 0, s = 1 } = {}, pad = 34) {
    const D = 1100, a = Math.cos(rx), b = Math.sin(rx), c = Math.cos(ry), d = Math.sin(ry), q1 = d * a * s / D, q2 = -b * s / D, q0 = 1 - z / D, k = new Float32Array(16);
    [[-1, 1], [1, 1], [-1, -1], [1, -1]].forEach(([i, j], n) => { const u = i * (w / 2 + pad), v = j * (h / 2 + pad), q = q0 + u * q1 + v * q2; k.set([((cx + x) * q + u * c * s) / this.cssW * 2 - q, q - ((cy + y) * q + (v * a + u * d * b) * s) / this.cssH * 2, 0, q], n * 4); });
    const still = !x && !y && !z && !rx && !ry && s === 1; return { k, css: still ? 'none' : `matrix3d(${[c * s + x * q1, d * b * s + y * q1, 0, q1, x * q2, a * s + y * q2, 0, q2, 0, 0, 1, 0, x * q0, y * q0, 0, q0].map(n => +n.toFixed(6)).join()})` };
  }
}
