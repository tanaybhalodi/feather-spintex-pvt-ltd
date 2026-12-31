// Cotton in all its forms: tufts, single fibers, the string of the opening, and the wound cone.
import { THREE, PI, sin, cos, min, max, abs, floor, pow, exp, sqrt, hypot, atan2, TAU, clamp, mix, ss, V, rnd, rr, reseed, small, time, drawn, lay, SOFT, softy, OUT, lin3, R, bcam } from './kit.js';

/* how wide one screen pixel is at distance 1. Fibers thinner than a pixel get paler instead of flickering */
export const pixel = { value: .001 };

/* ---------- noise on the processor, for shapes ---------- */
const frac = (x) => x - floor(x), hash = (x, y, z) => frac(sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453);
export const noise = (x, y, z) => { const i = floor(x), j = floor(y), k = floor(z), s = (t) => t * t * (3 - 2 * t), u = s(x - i), v = s(y - j), w = s(z - k), c = (a, b, e) => hash(i + a, j + b, k + e); return mix(mix(mix(c(0, 0, 0), c(1, 0, 0), u), mix(c(0, 1, 0), c(1, 1, 0), u), v), mix(mix(c(0, 0, 1), c(1, 0, 1), u), mix(c(0, 1, 1), c(1, 1, 1), u), v), w); };
const puffy = (x, y, z) => { let s = 0, a = .55, f = 1; for (let i = 0; i < 4; i++) { s += a * (1 - abs(2 * noise(x * f + i * 7.3, y * f, z * f + i * 3.1) - 1)); a *= .48; f *= 2.05; } return s; };

/* ---------- surfaces ---------- */
const curl = (n, len, bend, wob, a = rr(0, TAU)) => { let x = rnd(), y = rnd(), c = rr(-1, 1) * bend; const P = [[x, y]], st = len / n; for (let i = 0; i < n; i++) { a += c * st + rr(-1, 1) * wob; c += rr(-1, 1) * bend * .35; x += cos(a) * st; y += sin(a) * st; P.push([x, y]); } return P; };
/* cotton seen from close by: thousands of thin fibers, thrown over each other, in soft clumps */
export const cottonTile = lay(1024, 1024, () => { reseed(5); const L = [], hill = (x, y) => .5 + .25 * sin(x * TAU + 1.3) * cos(y * TAU * 2 + .4) + .25 * sin(x * TAU * 3 + y * TAU * 2);
  for (let i = 0; i < 5200; i++) { const P = curl(12, rr(.12, .42), 9, .12), m = P[6]; L.push({ p: P, w: rr(.0007, .0017), z: clamp(.05 + .55 * hill(m[0], m[1]) + .40 * rnd()), t: rr(.84, 1), taper: .2 }); }
  return L; }, { ku: .012, soot: 1.5, wide: 7, bulge: .08 });
/* fibers that lie side by side: sliver, roving and yarn. u = along */
export const combedTile = lay(1024, 1024, () => { reseed(9); const L = [];
  for (let i = 0; i < 900; i++) { const y0 = rnd(), x0 = rnd(), len = rr(.4, 1.1), sl = rr(-.05, .05), ph = rr(0, 6), am = rr(0, .012), n = 14, P = []; for (let j = 0; j <= n; j++) { const u = j / n; P.push([x0 + u * len, y0 + sl * u + am * sin(u * 7 + ph)]); } L.push({ p: P, w: rr(.0022, .0062), z: clamp(.15 + .35 * (.5 + .5 * sin(y0 * TAU * 5)) + .5 * rnd()), t: rr(.76, 1), taper: .15 }); }
  return L; }, { ku: .022, soot: 2.8, wide: 8, bulge: .16 });

/* ---------- cotton as a body ---------- */
/* every piece of a flock can have its own shade of cotton */
const TINT = `vC=vec3(1.);
#ifdef USE_INSTANCING_COLOR
 vC=instanceColor;
#endif
`;
const tri = (k) => `vec3 w=pow(abs(vN),vec3(4.));w/=w.x+w.y+w.z;vec4 a=texture2D(map,vP.zy*${k}),b=texture2D(map,vP.xz*${k}+.37),c=texture2D(map,vP.xy*${k}+.71);float sh=a.a*w.x+b.a*w.y+c.a*w.z;vec3 dn=vec3(0.,a.y-.5,a.x-.5)*w.x+vec3(b.x-.5,0.,b.y-.5)*w.y+vec3(c.x-.5,c.y-.5,0.)*w.z;`;
/* tile = how often the fiber picture repeats per unit, bump = how deep the fibers look */
export const cottonMat = ({ tile = .8, bump = 1.1, light = 0xffffff, dark = 0xd9c8b2, spots = 0 } = {}) => softy({ uniforms: { map: { value: cottonTile }, uA: { value: lin3(light) }, uD: { value: lin3(dark) } },
  vertexShader: `attribute float ao;varying vec3 vP,vN,vW,vC;varying float vO;varying mat3 vM;void main(){${TINT}vP=position;vN=normal;vO=ao;mat4 mv=modelViewMatrix;
#ifdef USE_INSTANCING
 mv=mv*instanceMatrix;
#endif
 vM=mat3(mv);vec4 p=mv*vec4(position,1.);vW=-p.xyz;gl_Position=projectionMatrix*p;}`,
  fragmentShader: `uniform sampler2D map;uniform vec3 uA,uD;varying vec3 vP,vN,vW,vC;varying float vO;varying mat3 vM;${SOFT}
void main(){vec3 N=normalize(vN);${tri(tile.toFixed(3)).replaceAll('vN', 'N')}vec3 n=normalize(vM*normalize(N+dn*${(2 * bump).toFixed(2)}));vec3 v=normalize(vW);if(dot(n,v)<.02)n=normalize(n+v*(.02-dot(n,v)));
 float o=vO*mix(.55,1.,smoothstep(.15,.85,sh));vec3 A=mix(uD,uA,smoothstep(.0,.72,o*.6+.4*sh))*vC;gl_FragColor=vec4(haze(fluff(A,n,v,o),length(vW)),1.);${OUT}}` });

const spheres = new Map(), sphere = (d) => { if (spheres.has(d)) return spheres.get(d); const g = new THREE.IcosahedronGeometry(1, d), p = g.attributes.position, at = new Map(), P = [], ix = []; for (let i = 0; i < p.count; i++) { const k = `${Math.round(p.getX(i) * 1e4)},${Math.round(p.getY(i) * 1e4)},${Math.round(p.getZ(i) * 1e4)}`; if (!at.has(k)) { at.set(k, P.length / 3); P.push(p.getX(i), p.getY(i), p.getZ(i)); } ix.push(at.get(k)); } const o = { P, ix }; spheres.set(d, o); return o; };
/* a tuft: round lumps that grow into each other, with puffy skin. lumps: [x, y, z, radius] */
export const tuft = ({ detail = 14, lumps = 7, spread = .55, size = [.42, .62], squash = [1, .86, .92], rough = .16, freq = 1.7, sharp = 9, list } = {}) => {
  const S = sphere(detail), n = S.P.length / 3, L = list || Array.from({ length: lumps }, (_, i) => { const y = 1 - 2 * (i + .5) / lumps, r = sqrt(1 - y * y), a = i * 2.39996 + rr(-.5, .5), k = spread * rr(.75, 1.2); return [cos(a) * r * k, y * k, sin(a) * r * k, rr(...size)]; }), rad = new Float32Array(n), off = rr(0, 50);
  for (let i = 0; i < n; i++) { const x = S.P[i * 3], y = S.P[i * 3 + 1], z = S.P[i * 3 + 2]; let s = 0; for (const [a, b, c, r] of L) { const d = x * a + y * b + z * c, q = r * r - (a * a + b * b + c * c) + d * d; if (q > 0) s += exp(sharp * (d + sqrt(q))); } const R0 = max(.2, Math.log(max(s, 1.0001)) / sharp); rad[i] = R0 * (1 + rough * (puffy(x * freq * 1.6 + off, y * freq * 1.6, z * freq * 1.6) - .55)); }
  /* what lies deeper than its neighbors is in the shade */
  const near = Array.from({ length: n }, () => []); for (let i = 0; i < S.ix.length; i += 3) for (let j = 0; j < 3; j++) near[S.ix[i + j]].push(S.ix[i + (j + 1) % 3]); let a = Float32Array.from(rad), b = new Float32Array(n); const loops = max(3, Math.round(detail * .4)); for (let t = 0; t < loops; t++) { for (let i = 0; i < n; i++) { let s = a[i]; for (const k of near[i]) s += a[k]; b[i] = s / (near[i].length + 1); } [a, b] = [b, a]; }
  const p = new Float32Array(n * 3), ao = new Float32Array(n); for (let i = 0; i < n; i++) { for (let j = 0; j < 3; j++) p[i * 3 + j] = S.P[i * 3 + j] * rad[i] * squash[j]; ao[i] = clamp(.86 + (rad[i] - a[i]) * 4.5, .48, 1); }
  const g = new THREE.BufferGeometry(); g.setIndex(S.ix); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('ao', new THREE.BufferAttribute(ao, 1)); g.computeVertexNormals(); return g; };

/* the soft edge of cotton: a few thin veils of fibers round the body, each looser than the one below */
export const veil = (body, layers = 4) => { const p = body.attributes.position, q = body.attributes.normal, o = body.attributes.ao, n = p.count, P = [], N = [], A = [], K = [], ix = []; for (let l = 1; l <= layers; l++) { for (let i = 0; i < n; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(q.getX(i), q.getY(i), q.getZ(i)); A.push(o.getX(i)); K.push(l / layers); } for (const i of body.index.array) ix.push(i + (l - 1) * n); }
  const g = new THREE.BufferGeometry(); g.setIndex(ix); for (const [k, v, s] of [['position', P, 3], ['normal', N, 3], ['ao', A, 1], ['lay', K, 1]]) g.setAttribute(k, new THREE.Float32BufferAttribute(v, s)); return g; };
export const veilMat = ({ tile = 1.5, thick = .10, op = .8, light = 0xffffff, dark = 0xe8dccb } = {}) => softy({ transparent: true, depthWrite: false, uniforms: { map: { value: cottonTile }, uA: { value: lin3(light) }, uD: { value: lin3(dark) }, uThick: { value: thick }, uOp: { value: op } },
  vertexShader: `attribute float ao,lay;uniform float uThick;varying vec3 vP,vN,vW,vC;varying float vO,vK;varying mat3 vM;void main(){${TINT}vK=lay;vN=normal;vO=ao;vP=position;vec3 q=position+normal*uThick*lay*(.55+.9*fract(sin(dot(floor(position*5.),vec3(12.9,78.2,37.7)))*437.5)*0.+.35*sin(position.x*9.+position.y*7.)*sin(position.z*8.-position.y*5.));mat4 mv=modelViewMatrix;
#ifdef USE_INSTANCING
 mv=mv*instanceMatrix;
#endif
 vM=mat3(mv);vec4 p=mv*vec4(q,1.);vW=-p.xyz;gl_Position=projectionMatrix*p;}`,
  fragmentShader: `uniform sampler2D map;uniform vec3 uA,uD;uniform float uOp;varying vec3 vP,vN,vW,vC;varying float vO,vK;varying mat3 vM;${SOFT}
void main(){vec3 N=normalize(vN);${tri('KK').replaceAll('vN', 'N').replaceAll('KK', tile.toFixed(3) + '+vK*.06')}vec3 n=normalize(vM*normalize(N+dn*1.4)),v=normalize(vW);float f=dot(n,v);if(f<.05)n=normalize(n+v*(.05-f));
 float al=smoothstep(.34+.40*vK,.74+.34*vK,sh)*(1.-.75*vK)*uOp;gl_FragColor=vec4(haze(fluff(mix(uD,uA,.5+.5*vO)*vC,n,v,mix(vO,1.,.4)),length(vW)),al);${OUT}}` });

/* ---------- loose cotton ----------
   A tuft is not a solid thing, it is thousands of curly fibers with air between them. So eight tufts are really built out of single fibers when the page opens, and kept as small
   pictures that remember which way each fiber faces: rg = direction, b = light or shade, a = how dense. The light on them is worked out live, like on everything else. */
const CELL = 512, COLS = 4, ROWS = 2;
const tufts = new THREE.WebGLRenderTarget(CELL * COLS, CELL * ROWS, { depthBuffer: false, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true }); tufts.texture.anisotropy = 4;
export const wispTile = tufts.texture;
drawn(() => {
  reseed(404); const P = [], D = [], E = [], G = [], ix = [], quads = [], many = small ? 2300 : 3000;
  const push = (x, y, nx, ny, cx, cy, al, sh, ty, ax, ay) => { P.push(x, y, 0); D.push(nx, ny, cx, cy); E.push(al, sh, ty); G.push(ax, ay); return P.length / 3 - 1; };
  for (let cell = 0; cell < COLS * ROWS; cell++) {
    const ox = (cell % COLS + .5) / COLS * 2 - 1, oy = (floor(cell / COLS) + .5) / ROWS * 2 - 1, kx = 1 / COLS, ky = 1 / ROWS, loose = cell % 4 === 3 ? 1 : cell % 4 === 2 ? .5 : 0, far = rr(0, TAU), long = 1 + .34 * rnd() + .25 * loose, turn = rr(0, TAU), ct = cos(turn), st = sin(turn);
    const L = [[0, 0, 0, .47 - .07 * loose]]; for (let i = 0, m = 5 + floor(rnd() * 3); i < m; i++) { const a = far + i * 2.4 + rr(-.4, .4), d = rr(.26, .46) + .06 * loose, r = rr(.17, .32); L.push([cos(a) * d * long, sin(a) * d / long, rr(-.2, .26), r]); }
    const sum = L.reduce((s, l) => s + l[3] * l[3], 0), pick = () => { let u = rnd() * sum; for (const l of L) if ((u -= l[3] * l[3]) <= 0) return l; return L[0]; }, put = (x, y) => [ox + (x * ct - y * st) * kx * .98, oy + (x * st + y * ct) * ky * .98], dir = (x, y) => [x * ct - y * st, x * st + y * ct];
    const inside = (x, y, z, me) => { let m = 0; for (const l of L) if (l !== me) m = max(m, 1 - hypot(x - l[0], y - l[1], z - l[2]) / l[3]); return m; };
    const list = [];
    /* soft body */
    for (const l of L) for (let i = 0, m = Math.round(16 + 60 * l[3]); i < m; i++) { const a = rr(0, TAU), c = rr(-1, 1), q = sqrt(1 - c * c), d = l[3] * pow(rnd(), .45) * .78, x = l[0] + cos(a) * q * d, y = l[1] + sin(a) * q * d, z = l[2] + c * d, r = l[3] * rr(.26, .46) * (1 - .25 * loose), g = V(x - l[0] * .8, y - l[1] * .8, z - l[2] + l[3] * .55).normalize(); list.push({ z, f: () => { const o = clamp(.62 + .55 * (z - l[2]) / l[3] - .55 * inside(x, y, z, l), .2, 1), al = rr(.22, .46) * (1 - .4 * loose), [nx, ny] = dir(g.x, g.y), ids = [[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([u, v]) => push(...put(x + u * r * 1.6, y + v * r * 1.6), nx, ny, u, v, al, o, 1, 0, 0)); ix.push(ids[0], ids[1], ids[2], ids[1], ids[3], ids[2]); } }); }
    /* fibers */
    for (let i = 0; i < many; i++) { const l = pick(), a = rr(0, TAU), c = pow(rnd(), .7) * 2 - 1, q = sqrt(max(0, 1 - c * c)), wild = rnd() < .13 + .2 * loose, d = l[3] * (wild ? rr(.9, 1.24) : rr(.6, 1.04)), p = V(l[0] + cos(a) * q * d, l[1] + sin(a) * q * d, l[2] + c * d), o = V(...l), N = p.clone().sub(o).normalize(), T = V(rr(-1, 1), rr(-1, 1), rr(-1, 1)); T.addScaledVector(N, -T.dot(N) * rr(.6, 1)).normalize(); const B = V(rr(-1, 1), rr(-1, 1), rr(-1, 1)), len = rr(.10, .36) * (wild ? 1.05 : 1), seg = 9, pts = [], w = rr(.0013, .0032), al = wild ? rr(.18, .55) : rr(.30, .85), tone = rr(.78, 1.08);
      for (let j = 0; j <= seg; j++) { pts.push(p.clone()); p.addScaledVector(T, len / seg); T.addScaledVector(B, .26).addScaledVector(N, -.13).normalize(); if (rnd() < .3) B.set(rr(-1, 1), rr(-1, 1), rr(-1, 1)); const m = max(abs(p.x), abs(p.y)); if (m > .93) { p.x *= .93 / m; p.y *= .93 / m; } }
      list.push({ z: pts[4].z + .02, f: () => { let last; pts.forEach((s, j) => { const e = pts[min(seg, j + 1)], b = pts[max(0, j - 1)], dx = e.x - b.x, dy = e.y - b.y, k = hypot(dx, dy) || 1, ax = -dy / k, ay = dx / k, g = V(s.x - l[0] * .85, s.y - l[1] * .85, s.z - l[2] + l[3] * .3).normalize(), sh = clamp(tone * (.70 + .42 * (s.z - l[2]) / l[3] - .75 * inside(s.x, s.y, s.z, l)), .16, 1.0), [nx, ny] = dir(g.x, g.y), [bx, by] = dir(ax, ay), u = j / seg * 2 - 1, i0 = push(...put(s.x + ax * w, s.y + ay * w), nx, ny, u, 1, al, sh, 0, bx, by), i1 = push(...put(s.x - ax * w, s.y - ay * w), nx, ny, u, -1, al, sh, 0, bx, by); if (last !== undefined) ix.push(last, last + 1, i0, last + 1, i1, i0); last = i0; }); } }); }
    list.sort((a, b) => a.z - b.z).forEach((o) => o.f()); }
  const g = new THREE.BufferGeometry(); g.setIndex(ix); for (const [k, v, n] of [['position', P, 3], ['d', D, 4], ['e', E, 3], ['g', G, 2]]) g.setAttribute(k, new THREE.Float32BufferAttribute(v, n));
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, depthTest: false, depthWrite: false, toneMapped: false, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    vertexShader: 'in vec4 d;in vec3 e;in vec2 g;out vec4 D;out vec3 E;out vec2 G;void main(){D=d;E=e;G=g;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: 'precision highp float;in vec4 D;in vec3 E;in vec2 G;out vec4 o;void main(){float a;vec2 n;if(E.z>.5){float r=dot(D.zw,D.zw);a=E.x*max(0.,exp(-3.4*r)-.034);n=D.xy+D.zw*.30;}else{a=E.x*(1.-D.w*D.w*.7)*(1.-D.z*D.z*D.z*D.z);n=D.xy+G*D.w*.34;}n=clamp(n,-1.,1.);o=vec4(vec3(n*.5+.5,E.y)*a,a);}' })); m.frustumCulled = false;
  const c = new THREE.Scene(); c.add(m); const was = new THREE.Color(), wa = R.getClearAlpha(); R.getClearColor(was); R.setRenderTarget(tufts); R.setClearColor(0x000000, 0); R.clear(); R.render(c, bcam); R.setRenderTarget(null); R.setClearColor(was, wa); g.dispose(); m.material.dispose(); });
const look = (blur = 0) => `uniform sampler2D map;vec4 wisp(vec2 c,float k){float i=floor(mod(k+.5,${(COLS * ROWS).toFixed(1)}));return texture2D(map,(vec2(mod(i,${COLS.toFixed(1)}),floor(i/${COLS.toFixed(1)}))+c*.5+.5)/vec2(${COLS.toFixed(1)},${ROWS.toFixed(1)})${blur ? ',' + blur.toFixed(1) : ''});}`, WISP = look();
/* a tuft that floats free: a small sheet that always faces the eye */
export const wispGeo = new THREE.PlaneGeometry(2, 2);
export const wispMat = ({ light = 0xffffff, dark = 0xd8c6b0, size = 1.42, op = 1, blur = 0 } = {}) => softy({ transparent: true, depthWrite: false, uniforms: { map: { value: wispTile }, uA: { value: lin3(light) }, uD: { value: lin3(dark) } },
  vertexShader: `varying vec2 vU;varying vec3 vW,vC;varying float vK;varying mat2 vR;void main(){${TINT}vU=position.xy;vK=mod(float(gl_InstanceID)*5.+floor(float(gl_InstanceID)/8.),8.);
 vec4 p=modelViewMatrix*vec4(instanceMatrix[3].xyz,1.);float k=length(modelViewMatrix[0].xyz);mat2 m=mat2(instanceMatrix[0].xy,instanceMatrix[1].xy);vR=mat2(normalize(m[0]+vec2(1e-6,0.)),normalize(m[1]+vec2(0.,1e-6)));p.xy+=m*position.xy*k*${size.toFixed(2)};vW=-p.xyz;gl_Position=projectionMatrix*p;}`,
  fragmentShader: `varying vec2 vU;varying vec3 vW,vC;varying float vK;varying mat2 vR;uniform vec3 uA,uD;${look(blur)}${SOFT}
void main(){vec4 c=wisp(vU,vK);if(c.a<.012)discard;vec3 q=c.rgb/c.a;vec2 e=vR*(q.xy*2.-1.);float thin=1.-smoothstep(.05,.75,c.a);vec3 n=normalize(vec3(e*(1.-.55*thin)+vec2(-.1,.3)*thin,sqrt(max(.06,1.-dot(e,e)))));vec3 v=vec3(0.,0.,1.);float o=mix(smoothstep(.10,.95,q.z),1.,thin*.7);
 gl_FragColor=vec4(haze(fluff(mix(uD,uA,max(thin,smoothstep(.0,.8,q.z)))*vC,n,v,mix(.45,1.,o)),length(vW)),min(1.,c.a*1.15)*${op.toFixed(2)});${OUT}}` });

/* a crowd of floating tufts. Same handling as flock() in parts.js: set(number, place, three angles, size) */
export const wisps = (n, put, { tint, ...style } = {}) => { const o = new THREE.InstancedMesh(wispGeo, wispMat(style), n), M = o.instanceMatrix.array; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); o.frustumCulled = false; o.renderOrder = 1; let hue; if (tint) { hue = new THREE.InstancedBufferAttribute(new Float32Array(n * 3).fill(1), 3); o.instanceColor = hue; } for (let i = 0; i < n; i++) M[i * 16 + 15] = 1;
  return { g: o, L: Array.from({ length: n }, (_, i) => put(i)), n, set: (i, x, y, z, a, b, c, s) => { const r = a * .7 + c, q = .15 * sin(b), C = cos(r), S = sin(r), k = i * 16; M[k] = C * s * (1 + q); M[k + 1] = S * s * (1 + q); M[k + 4] = -S * s * (1 - q); M[k + 5] = C * s * (1 - q); M[k + 10] = s; M[k + 12] = x; M[k + 13] = y; M[k + 14] = z; }, hue: (i, r, g, b) => { hue.array[i * 3] = r; hue.array[i * 3 + 1] = g; hue.array[i * 3 + 2] = b; hue.needsUpdate = true; }, done: () => { o.instanceMatrix.needsUpdate = true; }, only: (k) => { o.count = k; } }; };
/* loose tufts that grow on a body of cotton. They hide its hard outline: from the side you see fibers, not an edge */
const crowd = (n, attrs) => { const g = new THREE.InstancedBufferGeometry(); g.setIndex(wispGeo.index); g.setAttribute('position', wispGeo.attributes.position); g.instanceCount = n; for (const [k, v, m] of attrs) g.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(v), m)); return g; };
const fleeceMat = ({ light = 0xffffff, dark = 0xd8c6b0, op = 1, flat = .55, push = .95 } = {}) => softy({ transparent: true, depthWrite: false, uniforms: { map: { value: wispTile }, uA: { value: lin3(light) }, uD: { value: lin3(dark) }, uOp: { value: op }, uLate: { value: 1 } },
  vertexShader: `uniform float uLate;attribute vec3 pin,nor;attribute vec4 how;varying vec2 vU;varying vec3 vW,vN;varying float vK,vO,vA;varying mat2 vR;void main(){vU=position.xy;vK=how.z;vO=how.w;vN=normalize(normalMatrix*nor);vec4 p=modelViewMatrix*vec4(pin,1.);float k=length(modelViewMatrix[0].xyz),f=dot(vN,normalize(-p.xyz));vA=smoothstep(-.55,-.05,f);float c=cos(how.y),s=sin(how.y);vR=mat2(c,s,-s,c);float z=how.x<0.?-how.x*uLate:how.x;p.xy+=vR*position.xy*z*k;p.z+=z*k*${push.toFixed(2)};vW=-p.xyz;gl_Position=vA>.01?projectionMatrix*p:vec4(2.,2.,2.,1.);}`,
  fragmentShader: `varying vec2 vU;varying vec3 vW,vN;varying float vK,vO,vA;varying mat2 vR;uniform vec3 uA,uD;uniform float uOp;${WISP}${SOFT}
void main(){vec4 c=wisp(vU,vK);if(c.a<.012)discard;vec3 q=c.rgb/c.a;vec2 e=vR*(q.xy*2.-1.);vec3 n=normalize(mix(vec3(e,sqrt(max(.06,1.-dot(e,e)))),vN,${flat.toFixed(2)})),v=normalize(vW);float f=dot(n,v);if(f<.05)n=normalize(n+v*(.05-f));float thin=1.-smoothstep(.05,.75,c.a),o=vO*mix(.5,1.,mix(smoothstep(.10,.9,q.z),1.,thin*.7));
 gl_FragColor=vec4(haze(fluff(mix(uD,uA,max(thin,smoothstep(.0,.75,q.z*vO))),n,v,o),length(vW)),min(1.,c.a*1.1)*vA*uOp);${OUT}}` });
export const fleece = (body, n, { size = [.2, .4], sink = .25, keep, ...o } = {}) => { const p = body.attributes.position, q = body.attributes.normal, w = body.attributes.ao, ix = body.index.array, F = ix.length / 3, A = [], N = [], H = [], area = []; let sum = 0; const a = V(), b = V(), c = V(), m = V(); for (let f = 0; f < F; f++) { a.fromBufferAttribute(p, ix[f * 3]); b.fromBufferAttribute(p, ix[f * 3 + 1]).sub(a); c.fromBufferAttribute(p, ix[f * 3 + 2]).sub(a); sum += b.cross(c).length(); area.push(sum); }
  for (let i = 0; i < n; i++) { const u = (i + rnd()) / n * sum; let lo = 0, hi = F - 1; while (lo < hi) { const k = (lo + hi) >> 1; area[k] < u ? lo = k + 1 : hi = k; } const j = ix[lo * 3 + floor(rnd() * 3)], s = rr(...size); a.fromBufferAttribute(p, j); m.fromBufferAttribute(q, j); const how = keep ? keep(a, m, s) : 1; if (!how) continue; a.addScaledVector(m, -s * sink); A.push(a.x, a.y, a.z); N.push(m.x, m.y, m.z); H.push(how === 2 ? -s : s, rr(0, TAU), floor(rnd() * COLS * ROWS), w ? mix(.75, 1, w.getX(j)) : 1); }
  const r = new THREE.Mesh(crowd(A.length / 3, [['pin', A, 3], ['nor', N, 3], ['how', H, 4]]), fleeceMat(o)); r.frustumCulled = false; r.renderOrder = 1; return r; };

/* ---------- single fibers that stick out ---------- */
export const hairMat = ({ light = 0xffffff, dark = 0xe6d9c6, op = .85, width = .0035 } = {}) => softy({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uA: { value: lin3(light) }, uD: { value: lin3(dark) }, pixel, uOp: { value: op }, uW: { value: width }, uLen: { value: 1 } },
  vertexShader: `attribute vec3 dir,bend;attribute vec4 st;uniform float pixel,uW,uLen,uT;varying float vA,vS,vO;varying vec3 vNo,vW,vC;
void main(){${TINT}float t=st.x,len=st.z*uLen;vec3 q=position+dir*len*t+bend*len*t*t;vec3 g=dir+2.*bend*t;mat4 mv=modelViewMatrix;
#ifdef USE_INSTANCING
 mv=mv*instanceMatrix;
#endif
 vec4 p=mv*vec4(q,1.);vec3 T=mat3(mv)*g;vec3 s=cross(normalize(T),normalize(p.xyz));float sl=length(s);s=sl>.05?s/sl:vec3(1.,0.,0.);float k=length(mat3(mv)[0]);
 float w=uW*k*(1.-.55*t),px=-p.z*pixel*.62;vA=min(1.,w/px)*(1.-smoothstep(.45,1.,t));w=max(w,px);p.xyz+=s*st.y*w;vS=st.y;vO=.6+.4*st.w;vNo=normalize(mat3(mv)*normal);vW=-p.xyz;gl_Position=projectionMatrix*p;}`,
  fragmentShader: `uniform vec3 uA,uD;uniform float uOp;varying float vA,vS,vO;varying vec3 vNo,vW,vC;${SOFT}
void main(){vec3 v=normalize(vW),n=normalize(vNo);float f=dot(n,v);if(f<.15)n=normalize(n+v*(.15-f));gl_FragColor=vec4(haze(fluff(mix(uD,uA,vO)*vC,n,v,.9)*1.06,length(vW)),vA*uOp*(1.-.5*vS*vS));${OUT}}` });
/* fibers that grow out of a body: n of them, len long, lift = how much they stand up */
export const hairs = (body, n, { len = [.10, .32], lift = .55, curlK = .9, seg = 5 } = {}) => {
  const p = body.attributes.position, q = body.attributes.normal, ix = body.index.array, F = ix.length / 3, pos = [], nor = [], dir = [], bend = [], st = [], id = [], a = V(), b = V(), c = V(), N = V(), T = V(), D = V(), B = V(); let at = 0;
  for (let i = 0; i < n; i++) { const f = floor(rnd() * F) * 3; let u = rnd(), w = rnd(); if (u + w > 1) { u = 1 - u; w = 1 - w; } a.fromBufferAttribute(p, ix[f]); b.fromBufferAttribute(p, ix[f + 1]); c.fromBufferAttribute(p, ix[f + 2]); const x = a.x + (b.x - a.x) * u + (c.x - a.x) * w, y = a.y + (b.y - a.y) * u + (c.y - a.y) * w, z = a.z + (b.z - a.z) * u + (c.z - a.z) * w; N.fromBufferAttribute(q, ix[f]);
    T.set(rr(-1, 1), rr(-1, 1), rr(-1, 1)); T.addScaledVector(N, -T.dot(N)).normalize(); const up = lift * rr(.3, 1.3); D.copy(T).addScaledVector(N, up).normalize(); B.set(rr(-1, 1), rr(-1, 1), rr(-1, 1)).multiplyScalar(curlK).addScaledVector(N, -rr(0, .5) * up); const l = rr(...len), s = rnd();
    for (let j = 0; j <= seg; j++) for (const k of [-1, 1]) { pos.push(x, y, z); nor.push(N.x, N.y, N.z); dir.push(D.x, D.y, D.z); bend.push(B.x, B.y, B.z); st.push(j / seg, k, l, s); } for (let j = 0; j < seg; j++) { const e = at + j * 2; id.push(e, e + 1, e + 2, e + 1, e + 3, e + 2); } at += (seg + 1) * 2; }
  const g = new THREE.BufferGeometry(); g.setIndex(id); for (const [k, v, s] of [['position', pos, 3], ['normal', nor, 3], ['dir', dir, 3], ['bend', bend, 3], ['st', st, 4]]) g.setAttribute(k, new THREE.Float32BufferAttribute(v, s)); return g; };

/* ---------- the thread ----------
   One line through the world. Its middle line lies in a small table that the graphics chip reads, so it can run, grow and open up into loose cotton while the page scrolls. */
const TABLE = 1024, FETCH = `uniform highp sampler2D line;uniform float uL,uFrom,uTo,uRun;vec4 row(float s,int r){float x=clamp(s,0.,1.)*${(TABLE - 1).toFixed(1)};int i=int(floor(x));return mix(texelFetch(line,ivec2(i,r),0),texelFetch(line,ivec2(min(i+1,${TABLE - 1}),r),0),fract(x));}`;
export const strand = ({ N = 900, M = 18, hair = 1400, loose = 0, light = 0xffffff, dark = 0xcdb79c, bump = 1.1, hairLen = .16, hairW = .0032 } = {}) => {
  const d = new Float32Array(TABLE * 3 * 4), line = new THREE.DataTexture(d, TABLE, 3, THREE.RGBAFormat, THREE.FloatType); line.minFilter = line.magFilter = THREE.NearestFilter;
  const U = { line: { value: line }, uL: { value: 1 }, uFrom: { value: 0 }, uTo: { value: 1 }, uRun: { value: 0 }, map: { value: combedTile }, uA: { value: lin3(light) }, uD: { value: lin3(dark) }, pixel, uHL: { value: hairLen }, uHW: { value: hairW } };
  const a = [], ix = []; for (let i = 0; i <= N; i++) for (let j = 0; j <= M; j++) a.push(i / N, j / M, 0); for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const k = i * (M + 1) + j; ix.push(k, k + 1, k + M + 1, k + 1, k + M + 2, k + M + 1); }
  const g = new THREE.BufferGeometry(); g.setIndex(ix); g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3));
  const body = new THREE.Mesh(g, softy({ uniforms: U, vertexShader: `${FETCH}varying vec3 vN,vT,vB,vW;varying vec4 vQ;
void main(){float s=mix(uFrom,uTo,position.x);vec4 p=row(s,0),n=row(s,1),t=row(s,2);float ph=position.y*6.2831853,open=n.w,q=s*uL;vec3 T=normalize(t.xyz),K=normalize(n.xyz-T*dot(n.xyz,T)),B=cross(T,K);
 float m=q-uRun,lump=1.+(.05+.10*open)*sin(m*5.3+sin(m*1.7)*2.)+(.02+.10*open)*sin(ph*2.+m*3.1)*sin(m*7.7+ph)+.05*sin(ph*3.-m*9.)*open;
 float end=min((s-uFrom)*uL,(uTo-s)*uL),r=p.w*lump*sqrt(clamp(end/(p.w*2.5),0.,1.));vec3 e=cos(ph)*K+sin(ph)*B;
 vN=normalMatrix*e;vT=normalMatrix*T;vB=normalMatrix*(cos(ph)*B-sin(ph)*K);vQ=vec4(m,position.y,t.w,open);vec4 w=modelViewMatrix*vec4(p.xyz+e*r,1.);vW=-w.xyz;gl_Position=projectionMatrix*w;}`,
    fragmentShader: `uniform sampler2D map;uniform vec3 uA,uD;varying vec3 vN,vT,vB,vW;varying vec4 vQ;${SOFT}
void main(){float o=vQ.w;vec2 u=vec2(vQ.x*.55,vQ.y*mix(1.,2.,step(.5,o))+vQ.z);vec4 c=texture2D(map,vec2(vQ.x*mix(1.6,.45,smoothstep(0.,1.,o)),vQ.y+vQ.z));
 float g=.5+.5*cos((vQ.y*2.+vQ.z*2.)*6.2831853);vec3 n=normalize(normalize(vN)+((c.x-.5)*normalize(vT)+(c.y-.5)*normalize(vB))*${(2 * bump).toFixed(2)});vec3 v=normalize(vW);float f=dot(n,v);if(f<.03)n=normalize(n+v*(.03-f));
 float sh=c.a*mix(1.,mix(.72,1.,smoothstep(0.,.5,g)),1.-o),oc=mix(.45,1.,smoothstep(.12,.85,sh));gl_FragColor=vec4(haze(fluff(mix(uD,uA,smoothstep(.1,.8,sh)),n,v,oc),length(vW)),1.);${OUT}}` }));
  body.frustumCulled = false; const group = new THREE.Group(); group.add(body); let fuzz;
  if (hair) { const seg = 5, st = [], hv = [], id = []; let at = 0; for (let i = 0; i < hair; i++) { const s = (i + rnd()) / hair, ph = rnd(), l = rr(.35, 1.25), k = rr(-1, 1); for (let j = 0; j <= seg; j++) for (const e of [-1, 1]) { st.push(s, ph, l); hv.push(j / seg, e, k, rnd()); } for (let j = 0; j < seg; j++) { const q = at + j * 2; id.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } at += (seg + 1) * 2; }
    const h = new THREE.BufferGeometry(); h.setIndex(id); h.setAttribute('position', new THREE.Float32BufferAttribute(st, 3)); h.setAttribute('hv', new THREE.Float32BufferAttribute(hv, 4));
    fuzz = new THREE.Mesh(h, softy({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: U, vertexShader: `${FETCH}attribute vec4 hv;uniform float pixel,uHL,uHW;varying float vA,vS;varying vec3 vN,vW;
vec3 at(float s,float ph,float k,float l,float t,out vec3 e){vec4 p=row(s,0),n=row(s,1),tt=row(s,2);vec3 T=normalize(tt.xyz),K=normalize(n.xyz-T*dot(n.xyz,T)),B=cross(T,K);float a=(ph+tt.w)*6.2831853+k*1.6*t;e=cos(a)*K+sin(a)*B;float o=n.w;return p.xyz+e*(p.w*.92+l*(.55+.5*o)*t*(1.15-.55*t))+T*l*t*k*.9;}
void main(){float s0=fract(position.x+uRun/uL),t=hv.x;float on=step(uFrom,s0)*step(s0,uTo)*smoothstep(0.,.25,(uTo-s0)*uL);float o=row(s0,1).w,l=uHL*position.z*(1.+3.2*o);vec3 e,e2,q=at(s0,position.y,hv.z,l,t,e),q2=at(s0,position.y,hv.z,l,t+.1,e2);
 vec4 p=modelViewMatrix*vec4(q,1.),p2=modelViewMatrix*vec4(q2,1.);vec3 sd=cross(p2.xyz-p.xyz,p.xyz);sd=normalize(sd+vec3(1e-7));float w=uHW*(1.-.5*t),px=-p.z*pixel*.6;vA=on*min(1.,w/px)*(1.-smoothstep(.4,1.,t));w=max(w,px);p.xyz+=sd*hv.y*w;vS=hv.y;vN=normalMatrix*e;vW=-p.xyz;gl_Position=on>.5?projectionMatrix*p:vec4(2.,2.,2.,1.);}`,
      fragmentShader: `uniform vec3 uA,uD;varying float vA,vS;varying vec3 vN,vW;${SOFT}void main(){vec3 v=normalize(vW),n=normalize(vN);float f=dot(n,v);if(f<.15)n=normalize(n+v*(.15-f));gl_FragColor=vec4(haze(fluff(uA,n,v,.92)*1.05,length(vW)),vA*.8*(1.-.5*vS*vS));${OUT}}` })); fuzz.frustumCulled = false; fuzz.renderOrder = 2; group.add(fuzz); }
  /* where the thread opens up into cotton, tufts lie along it */
  if (loose) { const A = [], H = []; for (let i = 0; i < loose; i++) { A.push((i + rnd()) / loose, rnd(), rr(-1, 1)); H.push(rr(.8, 1.5), rr(0, TAU), floor(rnd() * COLS * ROWS), rnd()); } U.uOpen = { value: .8 }; U.tuftMap = { value: wispTile };
    const m = new THREE.Mesh(crowd(loose, [['pin', A, 3], ['how', H, 4]]), softy({ transparent: true, depthWrite: false, uniforms: U, vertexShader: `${FETCH}uniform float uOpen;attribute vec3 pin;attribute vec4 how;varying vec2 vU;varying vec3 vW,vN;varying float vK,vA;varying mat2 vR;
void main(){vU=position.xy;vK=how.z;float s=mix(uOpen,1.,pin.x);vec4 c=row(s,0),nn=row(s,1),tt=row(s,2);vec3 T=normalize(tt.xyz),K=normalize(nn.xyz-T*dot(nn.xyz,T)),B=cross(T,K);float a=pin.y*6.2831853,o=nn.w;vec3 e=cos(a)*K+sin(a)*B;vN=normalize(normalMatrix*e);
 vA=smoothstep(.12,.75,o)*step(uFrom,s)*smoothstep(0.,.3,(uTo-s)*uL);vec4 p=modelViewMatrix*vec4(c.xyz+e*c.w*.75,1.);vec2 g=(modelViewMatrix*vec4(T,0.)).xy;g=normalize(g+vec2(1e-5));float w=how.y*.12;g=vec2(g.x*cos(w)-g.y*sin(w),g.x*sin(w)+g.y*cos(w));vR=mat2(g,vec2(-g.y,g.x));float z=(c.w*1.25+.05)*how.x;p.xy+=vR*(position.xy*vec2(mix(2.6,1.25,o),1.)*z);p.z+=z*.3;vW=-p.xyz;gl_Position=vA>.01?projectionMatrix*p:vec4(2.,2.,2.,1.);}`,
      fragmentShader: `varying vec2 vU;varying vec3 vW,vN;varying float vK,vA;varying mat2 vR;uniform vec3 uA,uD;${WISP.replace('sampler2D map', 'sampler2D tuftMap').replace('texture2D(map', 'texture2D(tuftMap')}${SOFT}
void main(){vec4 c=wisp(vU,vK);if(c.a<.012)discard;vec3 q=c.rgb/c.a;vec2 e=vR*(q.xy*2.-1.);vec3 n=normalize(mix(vec3(e,sqrt(max(.06,1.-dot(e,e)))),normalize(vN),.5)),v=normalize(vW);float f=dot(n,v);if(f<.05)n=normalize(n+v*(.05-f));float thin=1.-smoothstep(.05,.75,c.a),o=mix(.5,1.,mix(smoothstep(.10,.9,q.z),1.,thin*.7));
 gl_FragColor=vec4(haze(fluff(mix(uD,uA,max(thin,smoothstep(.0,.75,q.z))),n,v,o),length(vW)),min(1.,c.a)*vA*.85);${OUT}}` })); m.frustumCulled = false; m.renderOrder = 1; group.add(m); }
  /* pts: points of the line. rad, open and twist are functions of (share of the way, length so far, whole length). open: 0 = tight yarn, 1 = loose cotton. twist = turns per unit */
  const shape = (pts, rad, open = () => 0, twist = () => 3) => { const c = new THREE.CatmullRomCurve3(pts, false, 'centripetal'); c.arcLengthDivisions = 1600; const L = c.getLength(), p = V(), t = V(), n = V(0, 0, 1), last = V(); let tw = 0; for (let i = 0; i < TABLE; i++) { const u = i / (TABLE - 1); c.getPointAt(u, p); c.getTangentAt(u, t); if (!i) { n.set(.13, .21, 1).addScaledVector(t, -n.dot(t)).normalize(); } else n.addScaledVector(t, -n.dot(t)).normalize(); const l = u * L; tw += twist(u, l, L) * L / (TABLE - 1); d.set([p.x, p.y, p.z, rad(u, l, L)], i * 4); d.set([n.x, n.y, n.z, open(u, l, L)], (TABLE + i) * 4); d.set([t.x, t.y, t.z, tw], (TABLE * 2 + i) * 4); } line.needsUpdate = true; U.uL.value = L; group.userData.curve = c; if (U.uOpen) { let k = 0; while (k < TABLE - 1 && d[(TABLE + k) * 4 + 3] < .1) k++; U.uOpen.value = k / (TABLE - 1); } return c; };
  /* the same for a line that changes from picture to picture, so it has to be quick. P = many points close together */
  const Q = [], A = [], p1 = V(), t1 = V(), n1 = V(); const trace = (P, rad, twist) => { const m = P.length; let L = 0, k = 0; A[0] = 0; for (let i = 0; i < m; i++) { if (i) A[i] = L += P[i].distanceTo(P[i - 1]); (Q[i] = Q[i] || V()).subVectors(P[min(m - 1, i + 1)], P[max(0, i - 1)]).normalize(); }
    for (let i = 0; i < TABLE; i++) { const l = i / (TABLE - 1) * L; while (k < m - 2 && A[k + 1] < l) k++; const f = clamp((l - A[k]) / (A[k + 1] - A[k] || 1)); p1.lerpVectors(P[k], P[k + 1], f); t1.lerpVectors(Q[k], Q[k + 1], f).normalize(); if (!i) n1.set(.13, .21, 1); n1.addScaledVector(t1, -n1.dot(t1)).normalize(); const a = i * 4, b = a + TABLE * 4, c = b + TABLE * 4; d[a] = p1.x; d[a + 1] = p1.y; d[a + 2] = p1.z; d[a + 3] = rad(l, L); d[b] = n1.x; d[b + 1] = n1.y; d[b + 2] = n1.z; d[b + 3] = 0; d[c] = t1.x; d[c + 1] = t1.y; d[c + 2] = t1.z; d[c + 3] = l * twist; } line.needsUpdate = true; U.uL.value = L; return L; };
  return { group, body, fuzz, U, shape, trace, arc: A, table: d, N: TABLE }; };

/* ---------- the cone of yarn ---------- */
const WOUND = { w: 2.4, h: 1.2 };
/* thread upon thread, laid crosswise like on a winding machine */
export const woundTile = lay(2048, 1024, () => { reseed(21); const L = [], { w, h } = WOUND, N = 27, K = 14;
  /* every thread runs on into another one at the edge of the tile, so the pattern has no seam */
  for (let pass = 0; pass < 2; pass++) for (const k of [K, -K]) { const off = Array.from({ length: N }, () => rr(-.17, .17)), top = Array.from({ length: N }, () => (pass ? (rnd() < .3 ? .1 : rr(.45, 1)) : rr(.1, .5))), on = (i) => ((i % N) + N) % N;
    for (let i = 0; i < N; i++) { const e = on(i + k), ph = floor(rr(0, 6)), am = rr(.001, .004), P = [], Z = []; for (let j = 0; j <= 40; j++) { const u = j / 40; P.push([u * w, ((i + mix(off[i], off[e], u) + pass * .5) / N + k / N * u + am * sin(u * TAU * 2 + ph) * sin(u * PI)) * h]); Z.push(mix(top[i], top[e], u)); } L.push({ p: P, w: rr(.0218, .0240), z: Z, t: rr(.9, 1) }); } }
  return L; }, { sx: WOUND.w, sy: WOUND.h, ku: .040, soot: 4.2, wide: 15, bulge: .26, grain: `float a=x*30.+y*1.9;float s=no(vec2(a*3.,x*5.-y*2.),vec2(999.));float t=no(vec2(a*7.+x*3.,y*6.+x*14.),vec2(999.));return vec2(.22*(s-.5)+.16*(t-.5),-.02+.22*(s-.5)+.18*(t-.5));` });
/* cast = heights at which the shadow of the thread lies on the cone, one for each of 48 directions round it */
export const yarnMat = ({ light = 0xffffff, dark = 0xb79c7d, bump = 1.25, cast, map = woundTile } = {}) => softy({ uniforms: { map: { value: map }, uA: { value: lin3(light) }, uD: { value: lin3(dark) }, ...(cast ? { uCast: { value: cast } } : {}) },
  vertexShader: `attribute float ao;attribute vec3 tangent3;varying vec2 vU;varying vec3 vN,vT,vB,vW,vG;varying float vO;void main(){vU=uv;vO=ao;vG=(modelMatrix*vec4(position,1.)).xyz;mat4 mv=modelViewMatrix;
#ifdef USE_INSTANCING
 mv=mv*instanceMatrix;
#endif
 mat3 m=mat3(mv);vN=m*normal;vT=m*tangent3;vB=m*cross(normal,tangent3);vec4 p=mv*vec4(position,1.);vW=-p.xyz;gl_Position=projectionMatrix*p;}`,
  fragmentShader: `uniform sampler2D map;uniform vec3 uA,uD;${cast ? 'uniform float uCast[48];' : ''}varying vec2 vU;varying vec3 vN,vT,vB,vW,vG;varying float vO;${SOFT}
void main(){vec4 c=texture2D(map,vU);vec3 n=normalize(normalize(vN)+((c.x-.5)*normalize(vT)+(c.y-.5)*normalize(vB))*${(2 * bump).toFixed(2)}),v=normalize(vW);float f=dot(n,v);if(f<.02)n=normalize(n+v*(.02-f));
 float o=vO*mix(.42,1.,smoothstep(.10,.88,c.a));${cast ? 'float a=(atan(vG.x,vG.z)/6.2831853+.5)*48.-.5;int i=int(floor(a));float h0=uCast[(i+48)%48],h1=uCast[(i+49)%48];if(h0>-90.&&h1>-90.){float d=vG.y-mix(h0,h1,fract(a));o*=1.-.60*exp(-d*d/.020);}' : ''}gl_FragColor=vec4(haze(fluff(mix(uD,uA,smoothstep(.05,.8,c.a)),n,v,o),length(vW)),1.);${OUT}}` });
/* r0 = radius at the bottom, r1 = at the top, H = height of the yarn. The paper cone inside sticks out at both ends */
export const CONE = { r0: 1.22, r1: .86, H: 2.3 };
export const coneYarn = (seg = 200, { r0, r1, H } = CONE) => { const P = [], n0 = 12, core0 = r0 * .43, core1 = r1 * .36, rd = .13;
  /* outline: bottom face, round shoulder, side, round shoulder, top face */
  for (let i = 0; i <= 8; i++) P.push([mix(core0, r0 - rd, i / 8), -H / 2 - .015 * sin(i / 8 * PI)]); for (let i = 1; i <= n0; i++) { const a = -PI / 2 + i / n0 * PI / 2; P.push([r0 - rd + rd * cos(a), -H / 2 + rd + rd * sin(a)]); }
  for (let i = 1; i < 40; i++) { const u = i / 40; P.push([mix(r0, r1, u) + .035 * sin(u * PI), mix(-H / 2 + rd, H / 2 - rd, u)]); } for (let i = 0; i <= n0; i++) { const a = i / n0 * PI / 2; P.push([r1 - rd + rd * cos(a), H / 2 - rd + rd * sin(a)]); } for (let i = 1; i <= 8; i++) P.push([mix(r1 - rd, core1, i / 8), H / 2 + .015 * sin(i / 8 * PI)]);
  const pos = [], nor = [], tan = [], uv = [], ao = [], ix = [], m = P.length; let run = 0; const arc = P.map((p, i) => (i ? run += hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]) : 0));
  P.forEach(([r, y], i) => { const a = P[max(0, i - 1)], b = P[min(m - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = hypot(dx, dy) || 1, nx = dy / l, ny = -dx / l, end = min(ss(core0 * .98, core0 + .20, y < -H / 2 + .05 ? r : 9), ss(core1 * .98, core1 + .18, y > H / 2 - .05 ? r : 9)); for (let j = 0; j <= seg; j++) { const t = j / seg * TAU, c = cos(t), s = sin(t), w = 1 + .004 * sin(t * 3 + y * 2) + .003 * sin(t * 7 - y * 5); pos.push(r * w * s, y, r * w * c); nor.push(nx * s, ny, nx * c); tan.push(c, 0, -s); uv.push(j / seg * 3, arc[i] / WOUND.h); ao.push(mix(.35, 1, end)); } });
  for (let i = 0; i < m - 1; i++) for (let j = 0; j < seg; j++) { const a = i * (seg + 1) + j, b = a + seg + 1; ix.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry(); g.setIndex(ix); for (const [k, v, s] of [['position', pos, 3], ['normal', nor, 3], ['tangent3', tan, 3], ['uv', uv, 2], ['ao', ao, 1]]) g.setAttribute(k, new THREE.Float32BufferAttribute(v, s)); return g; };
