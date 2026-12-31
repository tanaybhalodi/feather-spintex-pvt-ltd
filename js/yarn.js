// Cotton on its way to yarn: the thin web behind the card, films of fiber on rollers, coils of sliver in a can, and wound packages that grow while the page scrolls.
import { THREE, PI, sin, cos, min, max, abs, floor, pow, sqrt, hypot, TAU, clamp, mix, ss, V, rnd, rr, reseed, small, time, lay, SOFT, softy, OUT, lin3 } from './kit.js';
import { cottonTile, combedTile } from './fiber.js';

/* ---------- a thin layer of fibers. The more fibers the light has to pass, the whiter it gets ---------- */
/* cut: the layer ends somewhere on its way, with a ragged edge */
const THIN = (split, cut) => `uniform sampler2D map;uniform vec3 uA,uD;varying vec3 vN,vT,vB,vW;varying vec3 vQ;${cut ? 'varying float vCut;' : ''}${split ? 'varying vec2 vS;' : ''}${SOFT}
void main(){${split ? 'float d=(fract(vS.x)*2.-1.)*vS.y,round=1.-d*d;if(round<0.)discard;round=sqrt(round);float lone=smoothstep(.92,1.1,vS.y);' : ''}vec4 c=texture2D(map,vQ.xy),e=texture2D(map,vQ.xy*vec2(.41,2.3)+vec2(.13,.31));float s=smoothstep(.25,.95,.5*(c.a+e.a));vec3 v=normalize(vW),n=normalize(vN);if(dot(n,v)<0.)n=-n;float f=dot(n,v);${split ? 'n=normalize(n+normalize(vB)*d*mix(.35,1.3,lone));' : ''}
 n=normalize(n+((c.x-.5)*normalize(vT)+(c.y-.5)*normalize(vB))*1.3);if(dot(n,v)<.05)n=normalize(n+v*(.05-dot(n,v)));
 float a=1.-exp(-vQ.z${split ? '*mix(.75+.25*round,2.6*round,lone)' : ''}*(.10+1.9*s*s)/(.28+.72*f));${cut ? 'a*=smoothstep(0.,.10,vCut+(s-.6)*.16);if(a<.004)discard;' : ''}gl_FragColor=vec4(haze(fluff(mix(uD,uA,.35+.65*s),n,v,.72+.28*s)*1.04,length(vW)),a);${OUT}}`;

/* a web of fibers that hangs between a wide line and a narrow point and gathers into folds on the way.
   path: three points [x, y]. wide: half its width at both ends (along z). dens: how many fibers. fold: how deep the folds are.
   split: [number of strands, gap between them at the start, at the end] (1 = they just touch, above 1 = gaps). uTo: how far it has come, 0 to 1.2 */
export const web = ({ path, wide, dens = 1, fold = .16, tile = .55, split, narrow = 1.15, seg = small ? [46, 60] : [64, 90], light = 0xffffff, dark = 0xd9c9b4 }) => {
  const [n, m] = seg, p = [], ix = []; for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) p.push(i / n, j / m * 2 - 1, 0); for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = i * (m + 1) + j, b = a + m + 1; ix.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry(); g.setIndex(ix); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); const L = hypot(path[1][0] - path[0][0], path[1][1] - path[0][1]) + hypot(path[2][0] - path[1][0], path[2][1] - path[1][1]), v2 = (a) => ({ value: new THREE.Vector2(...a) });
  const o = new THREE.Mesh(g, softy({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { map: { value: combedTile }, uA: { value: lin3(light) }, uD: { value: lin3(dark) }, pa: v2(path[0]), pb: v2(path[1]), pc: v2(path[2]), uWide: v2(wide), uRun: { value: 0 }, uTo: { value: 1.2 }, uDens: { value: dens } },
    vertexShader: `uniform vec2 pa,pb,pc,uWide;uniform float uT,uRun,uTo,uDens;varying vec3 vN,vT,vB,vW,vQ;varying float vCut;${split ? 'varying vec2 vS;' : ''}
float W(float u){return mix(uWide.x,uWide.y,smoothstep(0.,1.,pow(u,${narrow.toFixed(2)})));}
vec3 P(float u,float v){float k=1.-u;vec2 p=k*k*pa+2.*k*u*pb+u*u*pc,t=normalize(2.*k*(pb-pa)+2.*u*(pc-pb)+1e-5),n=vec2(-t.y,t.x);float w=W(u),A=${fold.toFixed(3)}*smoothstep(.02,.45,u)*(1.-smoothstep(.55,1.,u))+min(uWide.y,.06)*.7*smoothstep(.55,1.,u);
 float f=sin(v*7.6+sin(uT*.55+v*2.)*.5+u*2.4)+.55*sin(v*16.7-uT*.43+u*4.+1.)+.25*sin(v*31.+u*7.);return vec3(p+n*A*f*.62,v*w);}
void main(){float u=position.x,v=position.y,e=.012;vCut=uTo-u;${split ? `vS=vec2((v*.5+.5)*${split[0].toFixed(1)},mix(${split[1].toFixed(3)},${split[2].toFixed(3)},smoothstep(0.,1.,u)));` : ''}vec3 p=P(u,v),a=P(min(1.,u+e),v)-P(max(0.,u-e),v),b=P(u,v+e*2.)-P(u,v-e*2.);vec3 n=normalize(cross(a,b));vN=normalMatrix*n;vT=normalMatrix*normalize(a);vB=normalMatrix*normalize(b);
 float thick=uWide.x/W(u);vQ=vec3((u*${L.toFixed(3)}-uRun)*${tile.toFixed(3)},v*uWide.x*${tile.toFixed(3)}+.17,uDens*thick);vec4 q=modelViewMatrix*vec4(p,1.);vW=-q.xyz;gl_Position=projectionMatrix*q;}`, fragmentShader: THIN(split, 1) })); o.frustumCulled = false; o.renderOrder = 3; return o; };

/* fibers that ride on a roller: r = radius, l = length. It turns with the roller it is put on. a0..a1 = the part of the roller that carries them */
export const film = (r, l, { dens = .7, tile = .6, seg = 120, light = 0xffffff, dark = 0xd9c9b4, a0 = 0, a1 = TAU } = {}) => { const g = new THREE.CylinderGeometry(r, r, l, seg, 1, true, a0, a1 - a0), n = g.attributes.normal, T = []; for (let i = 0; i < n.count; i++) T.push(n.getZ(i), 0, -n.getX(i)); g.setAttribute('tan', new THREE.Float32BufferAttribute(T, 3));
  const o = new THREE.Mesh(g, softy({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { map: { value: combedTile }, uA: { value: lin3(light) }, uD: { value: lin3(dark) }, uDens: { value: dens } },
    vertexShader: `attribute vec3 tan;uniform float uDens;varying vec3 vN,vT,vB,vW,vQ;void main(){vN=normalMatrix*normal;vT=normalMatrix*tan;vB=normalMatrix*vec3(0.,1.,0.);vQ=vec3(uv.x*${(Math.max(1, Math.round((a1 - a0) * r * tile))).toFixed(1)},position.y*${tile.toFixed(3)},uDens);vec4 q=modelViewMatrix*vec4(position,1.);vW=-q.xyz;gl_Position=projectionMatrix*q;}`, fragmentShader: THIN() })); o.renderOrder = 2; return o; };

/* ---------- surfaces of wound material ---------- */
/* roving: soft strands that lie side by side, each with a slight twist. Four of them in one tile of 1.6 by .8 */
export const ROVE = { w: 1.6, h: .8, n: 4 };
let rovingTile, copTile; export const rovingMap = () => rovingTile || (rovingTile = lay(1024, 512, () => { reseed(33); const L = [], { w, h, n } = ROVE, R = h / n / 2; for (let k = 0; k < n; k++) for (let i = 0; i < 230; i++) { const x0 = rnd() * w, len = rr(.34, .52), rho = rr(.90, 1.04), a0 = rr(.02, .5), a1 = PI - rr(.02, .5), P = [], Z = []; for (let j = 0; j <= 11; j++) { const u = j / 11, a = mix(a0, a1, u); P.push([x0 + (u - .5) * len, (k + .5) * h / n - cos(a) * rho * R]); Z.push(clamp(.06 + .74 * sin(a) * rho + .12 * rnd() * sin(a))); } L.push({ p: P, w: rr(.0026, .0066), z: Z, t: rr(.80, 1), taper: .12 }); }
  return L; }, { sx: ROVE.w, sy: ROVE.h, ku: .030, soot: 3.2, wide: 10, bulge: .10 }));
/* fine yarn on a bobbin: threads almost side by side, crossing a little. 13 of them in one tile of 1.2 by .6 */
export const COP = { w: 1.2, h: .6, n: 13 };
export const copMap = () => copTile || (copTile = lay(1024, 512, () => { reseed(57); const L = [], { w, h, n } = COP, on = (i) => ((i % n) + n) % n;
  for (let pass = 0; pass < 2; pass++) for (const k of [2, -2]) { const off = Array.from({ length: n }, () => rr(-.2, .2)), top = Array.from({ length: n }, () => (pass ? (rnd() < .3 ? .1 : rr(.5, 1)) : rr(.1, .5))); for (let i = 0; i < n; i++) { const e = on(i + k), ph = floor(rr(0, 6)), P = [], Z = []; for (let j = 0; j <= 24; j++) { const u = j / 24; P.push([u * w, ((i + mix(off[i], off[e], u) + pass * .5) / n + k / n * u + .003 * sin(u * TAU * 2 + ph) * sin(u * PI)) * h]); Z.push(mix(top[i], top[e], u)); } L.push({ p: P, w: rr(.0225, .0250), z: Z, t: rr(.9, 1) }); } }
  return L; }, { sx: COP.w, sy: COP.h, ku: .036, soot: 3.6, wide: 9, bulge: .30, grain: 'float a=x*30.+y*1.9;float s=no(vec2(a*3.,x*5.-y*2.),vec2(999.));return vec2(.24*(s-.5),-.02+.24*(s-.5));' }));

/* ---------- a package: yarn or roving on a tube. `form` is a formula (GLSL) for its radius at height y when the share g of it is wound ----------
   opt.rep = [turns of the tile round the package, tiles per unit of height] */
export const pack = ({ H, form, ridge = 'return 0.;', rows = 60, seg = 64, map, rep, light = 0xffffff, dark = 0xb79c7d, bump = 1.2, n = 0 }) => { const p = [], ix = [], M = seg; for (let i = 0; i <= rows; i++) for (let j = 0; j <= M; j++) p.push(j / M, i / rows - .5, 0); for (let i = 0; i < rows; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; ix.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry(); g.setIndex(ix); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  const m = softy({ uniforms: { map: { value: map }, uA: { value: lin3(light) }, uD: { value: lin3(dark) }, uG: { value: 1 }, uTurn: { value: 0 } },
    vertexShader: `uniform float uG,uTurn;varying vec2 vU;varying vec3 vN,vT,vB,vW,vC;varying float vO;float form(float y,float g){${form}}float ridge(float y){${ridge}}
void main(){vC=vec3(1.);
#ifdef USE_INSTANCING_COLOR
 vC=instanceColor;
#endif
 float a=position.x*6.2831853,y=position.y*${H.toFixed(4)},r=form(y,uG),e=.004,d=(form(y+e,uG)-form(y-e,uG))/(2.*e);r+=ridge(y);vec3 p=vec3(r*sin(a),y,r*cos(a)),n=normalize(vec3(sin(a),-d,cos(a))),t=vec3(cos(a),0.,-sin(a));vU=vec2(position.x*${rep[0].toFixed(3)}+uTurn,y*${rep[1].toFixed(4)});vO=1.;mat4 mv=modelViewMatrix;
#ifdef USE_INSTANCING
 mv=mv*instanceMatrix;
#endif
 mat3 k=mat3(mv);vN=k*n;vT=k*t;vB=k*cross(n,t);vec4 q=mv*vec4(p,1.);vW=-q.xyz;gl_Position=projectionMatrix*q;}`,
    fragmentShader: `uniform sampler2D map;uniform vec3 uA,uD;varying vec2 vU;varying vec3 vN,vT,vB,vW,vC;varying float vO;${SOFT}
void main(){vec4 c=texture2D(map,vU);vec3 n=normalize(normalize(vN)+((c.x-.5)*normalize(vT)+(c.y-.5)*normalize(vB))*${(2 * bump).toFixed(2)}),v=normalize(vW);float f=dot(n,v);if(f<.02)n=normalize(n+v*(.02-f));
 float o=vO*mix(.42,1.,smoothstep(.10,.88,c.a));gl_FragColor=vec4(haze(fluff(mix(uD,uA,smoothstep(.05,.8,c.a))*vC,n,v,o),length(vW)),1.);${OUT}}` });
  const o = n ? new THREE.InstancedMesh(g, m, n) : new THREE.Mesh(g, m); o.frustumCulled = false; o.userData.grow = m.uniforms.uG; o.userData.turn = m.uniforms.uTurn; return o; };

/* ---------- sliver laid in a can: rings that lie on each other like roof tiles, all the way round ---------- */
export const ring = (rc, a, b, N = small ? 44 : 60, M = small ? 6 : 8) => { const pos = [], nor = [], tan = [], uv = [], ao = [], ix = []; for (let i = 0; i <= N; i++) { const t = i / N * TAU, c = cos(t), s = sin(t); for (let j = 0; j <= M; j++) { const f = mix(-.42, PI + .42, j / M), x = cos(f) * a, y = sin(f) * b, l = hypot(cos(f) / a, sin(f) / b), nx = cos(f) / a / l, ny = sin(f) / b / l; pos.push((rc + x) * s, y, (rc + x) * c); nor.push(nx * s, ny, nx * c); tan.push(c, 0, -s); uv.push(i / N * floor(rc * TAU * .9 + 1), j / M * .5); ao.push(mix(.42, 1, ss(-.6, .75, sin(f)))); } } for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const k = i * (M + 1) + j, e = k + M + 1; ix.push(k, e, k + 1, k + 1, e, e + 1); }
  const g = new THREE.BufferGeometry(); g.setIndex(ix); for (const [k, v, n] of [['position', pos, 3], ['normal', nor, 3], ['tangent3', tan, 3], ['uv', uv, 2], ['ao', ao, 1]]) g.setAttribute(k, new THREE.Float32BufferAttribute(v, n)); return g; };

/* a piece of roving or yarn that keeps its shape: for the parts of a machine it runs round. twist = turns per unit */
export const rope = (pts, r, { N = 90, M = 10, twist = 1.2, tile = 1.1 } = {}) => { const c = new THREE.CatmullRomCurve3(pts, false, 'centripetal'), L = c.getLength(), fr = c.computeFrenetFrames(N, false), pos = [], nor = [], tan = [], uv = [], ao = [], ix = [], o = V(); for (let i = 0; i <= N; i++) { c.getPointAt(i / N, o); const T = fr.tangents[i], K = fr.normals[i], B = fr.binormals[i]; for (let j = 0; j <= M; j++) { const a = j / M * TAU, x = cos(a) * K.x + sin(a) * B.x, y = cos(a) * K.y + sin(a) * B.y, z = cos(a) * K.z + sin(a) * B.z; pos.push(o.x + x * r, o.y + y * r, o.z + z * r); nor.push(x, y, z); tan.push(T.x, T.y, T.z); uv.push(i / N * L * tile, j / M + i / N * L * twist); ao.push(1); } } for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; ix.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry(); g.setIndex(ix); for (const [k, v, n] of [['position', pos, 3], ['normal', nor, 3], ['tangent3', tan, 3], ['uv', uv, 2], ['ao', ao, 1]]) g.setAttribute(k, new THREE.Float32BufferAttribute(v, n)); g.userData.curve = c; g.parameters = { N, M }; return g; };
