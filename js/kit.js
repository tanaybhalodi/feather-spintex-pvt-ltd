// Tools for the 3D world: engine, light, materials and shapes. stages.js and world.js build the scenes with them.
// Nothing here is a photo or a video. Every surface is drawn by the graphics chip when the page opens, so it is sharp at any size and light to download.
import * as THREE from './three.module.min.js';

const site = window.MILL, canvas = document.getElementById('gl');
const { PI, sin, cos, min, max, abs, floor, pow, exp, sqrt, hypot, atan2 } = Math, TAU = PI * 2;
const clamp = (x, a = 0, b = 1) => min(b, max(a, x)), mix = (a, b, t) => a + (b - a) * t;
const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
/* the same "random" numbers on every visit, so the page always looks the same */
let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, rr = (a, b) => a + (b - a) * rnd(), reseed = (n) => { seed = n; };
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, small = min(innerWidth, innerHeight) < 560, touch = matchMedia('(hover:none)').matches;

/* ---------- renderer ---------- */
const R = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1; R.autoClear = false;
const ANISO = R.capabilities.getMaxAnisotropy();
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 1, .6, 120), time = { value: 0 };

/* A phone may take the graphics chip away while another app is open, and what was drawn on it is gone. So every picture that is made here keeps the way to make it again; world.js asks for it */
const AGAIN = [], drawn = (f) => { AGAIN.push(f); f(); };

/* studio light, painted by hand: two tall softboxes, a bright ceiling, dark flags beside the lamps so that steel gets black edges */
let env; drawn(() => {
  const w = 1024, h = 512, d = new Float32Array(w * h * 4), sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
  const soft = (P, T, a, b, c, e, f) => sm(a - f, a + f, P) * sm(-b - f, -b + f, -P) * sm(c - f, c + f, T) * sm(-e - f, -e + f, -T);
  const streak = [[-10.6, 1.5, .75], [-7.4, 1.1, -.4], [-4.3, 1.2, .62], [-1.7, 1, -.36], [.9, 1.2, .7], [3.5, 1, -.38], [6, 1.2, .66], [8.7, 1.1, -.42], [11.2, 1.3, .6]];
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const T = -90 + (j + .5) / h * 180, P = ((((.75 - (i + .5) / w) * 360) + 180) % 360 + 360) % 360 - 180;
    let e = .46 + .24 * T / 90;
    e *= (1 - .88 * soft(P, T, -38, -15, -40, 70, 5)) * (1 - .86 * soft(P, T, 16, 40, -40, 70, 5)) * (1 - .7 * soft(P, T, -140, -88, -60, 60, 8)) * (1 - .7 * soft(P, T, 92, 140, -60, 60, 8));
    e += 5.2 * soft(P, T, -76, -46, -14, 62, 4) + 3.6 * soft(P, T, 48, 72, -14, 62, 4) + 2 * soft(P, T, -180, 180, 62, 95, 8);
    const q = P + .22 * T; let c = .74; for (const [m, s, k] of streak) c += k * exp(-(((q - m) / s) ** 2));
    const m = soft(P, T, -13.5, 13.5, -34, 14, 2.5); e = e * (1 - m) + m * c;
    const k = (j * w + i) * 4; d[k] = e * 1.01; d[k + 1] = e; d[k + 2] = e * .985; d[k + 3] = 1;
  }
  const t = new THREE.DataTexture(d, w, h, THREE.RGBAFormat, THREE.FloatType); t.mapping = THREE.EquirectangularReflectionMapping; t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true;
  const pm = new THREE.PMREMGenerator(R), out = pm.fromEquirectangular(t); if (env) { pm.fromEquirectangular(t, env); out.dispose(); } else env = out; t.dispose(); pm.dispose();
});
const ENV = scene.environment = env.texture;
const key = new THREE.DirectionalLight(0xfff2dc, 1.25); key.position.set(-5, 8, 9); scene.add(key, key.target);
const rim = new THREE.DirectionalLight(0xffffff, 1.4); rim.position.set(6, 3, -7); scene.add(rim, rim.target);

/* ---------- background: three colors in a soft circle of light, mixed from scene to scene ---------- */
const back = new THREE.Scene(), bcam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
/* the same colors are asked for by everything that stands far away, so it fades into exactly what is behind it. DOME = middle, zoom | between, place in the scroll | edge, time | center x y, size of one point x y */
const DOME = new Float32Array(16), BACKDROP = `uniform mat4 uDome;
vec3 backdrop(vec2 q){vec2 v=q*uDome[3].zw,p=(v-uDome[3].xy)*vec2(max(uDome[0].w,1.),max(1./uDome[0].w,1.)*.92);float d=length(p),g=smoothstep(.0,.98,d),k=uDome[1].w,t=uDome[2].w;vec3 o=mix(mix(uDome[0].rgb,uDome[1].rgb,g),mix(uDome[1].rgb,uDome[2].rgb,g),g);
 float n=sin(v.x*3.3+k*1.7+t*.13)*sin(v.y*2.6-k*2.3-t*.1)+.5*sin(v.x*6.1-v.y*4.3+k*3.1+t*.17);return o*(1.+.05*n);}`;
const bg = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { uDome: { value: DOME } }, vertexShader: 'void main(){gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader: `${BACKDROP}
  void main(){vec3 o=backdrop(gl_FragCoord.xy);o+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/200.;gl_FragColor=vec4(o,1.);}` });
for (const l of Object.values(THREE.ShaderLib)) if (l.uniforms.fogColor) l.uniforms.uDome = { value: DOME };
THREE.ShaderChunk.fog_pars_fragment = THREE.ShaderChunk.fog_pars_fragment.replace('uniform vec3 fogColor;', `uniform vec3 fogColor;${BACKDROP}`); THREE.ShaderChunk.fog_fragment = THREE.ShaderChunk.fog_fragment.replace('gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );', 'if (fogFactor > 0.) gl_FragColor.rgb = mix(gl_FragColor.rgb, backdrop(gl_FragCoord.xy), fogFactor);');
back.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), bg));
const hex = (h) => [h >> 16 & 255, h >> 8 & 255, h & 255].map((x) => x / 255), lin3 = (h) => { const c = new THREE.Color(h); return V(c.r, c.g, c.b); };

/* ---------- surfaces drawn on the graphics chip ----------
   rgb = which way each point faces, a = light or dark */
const TEXN = `#define TAU 6.2831853
uint hu(uvec2 p){p*=uvec2(1597334677u,3812015801u);uint n=(p.x^p.y)*1597334677u;n^=n>>15;n*=2246822519u;n^=n>>13;n*=3266489917u;return n^(n>>16);}
float hs(vec2 p,vec2 w){p=mod(p,w);return float(hu(uvec2(p)+uvec2(7u,13u))>>8)/16777215.;}
float no(vec2 p,vec2 w){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(hs(i,w),hs(i+vec2(1,0),w),f.x),mix(hs(i+vec2(0,1),w),hs(i+vec2(1,1),w),f.x),f.y);}
float fbm(vec2 p,vec2 w){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*no(p,w);p=p*2.;w*=2.;a*=.5;}return s/.96875;}
float vein(float n,float k){return pow(1.-abs(2.*n-1.),k);}
vec2 cell(vec2 p,vec2 w){vec2 i=floor(p),f=fract(p);float a=9.,b=9.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),o=g+.5+.42*(2.*vec2(hs(i+g,w),hs(i+g+vec2(31,17),w))-1.)-f;float d=dot(o,o);if(d<a){b=a;a=d;}else if(d<b)b=d;}return sqrt(vec2(a,b));}`;
const HEAD = 'precision highp float;precision highp int;in vec2 v;out vec4 o;\n';
const target = (w, h, o) => new THREE.WebGLRenderTarget(w, h, { depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, ...o });
const rough = (w, h, o) => target(w, h, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, ...o }), fine = (w, h) => { const t = target(w, h, { minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true }); t.texture.anisotropy = ANISO; return t; };
const paint = (to, frag, uniforms = {}) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, toneMapped: false, uniforms, vertexShader: 'out vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: HEAD + frag })), c = new THREE.Scene(); c.add(q); R.setRenderTarget(to); R.render(c, bcam); q.geometry.dispose(); q.material.dispose(); };
/* height (16 bit in two channels) to direction. `soot` darkens what lies deeper than its surroundings */
const relief = (B, A, w, h, ku, kv, soot = 0, wide = 6) => {
  paint(B, `uniform sampler2D m;const ivec2 W=ivec2(${w},${h});vec2 g(ivec2 p){vec4 t=texelFetch(m,((p%W)+W)%W,0);return vec2((floor(t.r*255.+.5)*256.+floor(t.g*255.+.5))/65535.,t.b);}
  void main(){ivec2 p=ivec2(gl_FragCoord.xy);float a=g(p+ivec2(1,1)).x,b=g(p+ivec2(1,-1)).x,c=g(p+ivec2(-1,1)).x,d=g(p+ivec2(-1,-1)).x,x=(2.*(g(p+ivec2(1,0)).x-g(p-ivec2(1,0)).x)+a+b-c-d)/8.,y=(2.*(g(p+ivec2(0,1)).x-g(p-ivec2(0,1)).x)+a+c-b-d)/8.;
  vec2 me=g(p);float dark=0.;${soot ? `for(int i=0;i<24;i++){float an=float(i)*2.39996,r=${wide.toFixed(1)}*sqrt((float(i)+.5)/24.);float q=g(p+ivec2(round(cos(an)*r),round(sin(an)*r))).x-me.x;dark+=clamp(q*${soot.toFixed(2)},0.,1.);}dark/=24.;` : ''}
  vec3 q=normalize(vec3(-x*${(w * ku).toFixed(4)},-y*${(h * kv).toFixed(4)},1.));o=vec4(q*.5+.5,me.y*(1.-dark));}`, { m: { value: A.texture } }); R.setRenderTarget(null); };
const made = (w, h, heights, ...rest) => { const B = fine(w, h); drawn(() => { const A = heights(); relief(B, A, w, h, ...rest); A.dispose(); }); return B.texture; };
/* a surface described by a formula: surf(place) = (height, light or dark) */
const bake = (n, body, ...rest) => made(n, n, () => { const A = rough(n, n); paint(A, `${TEXN} vec2 surf(vec2 u){${body}} void main(){vec2 s=clamp(surf(v),0.,1.);float h=s.x*65535.,a=floor(h/256.);o=vec4(a/255.,floor(h-a*256.)/255.,s.y,1.);}`); return A; }, ...rest);
/* a surface laid out of thousands of single fibers or threads. strips() gives the list of them. Each one is a strip { p: points, w: half width, z: height 0..1, t: light or dark }.
   They lie on top of each other the way real fibers do. `grain` is a formula for the skin of one strip: x = along (in tiles), y = across (-1..1), k = its own number */
const lay = (w, h, strips, { sx = 1, sy = 1, ku = .05, soot = 3, wide = 6, bulge = .12, grain = 'return vec2(0.);', base = .0 } = {}) => made(w, h, () => {
  const pos = [], dat = [], ix = []; let n = 0;
  strips().forEach((s, si) => { const P = s.p, N = P.length, own = (si * .61803) % 1; let along = 0; for (let i = 0; i < N; i++) { const a = P[max(0, i - 1)], b = P[min(N - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = hypot(dx, dy) || 1, e = s.taper ? sqrt(clamp(min(i, N - 1 - i) / (N * s.taper))) : 1, W = s.w * max(.15, e); if (i) along += hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); for (const k of [-1, 1]) { pos.push(P[i][0] - dy / l * W * k, P[i][1] + dx / l * W * k, 0); dat.push(k, s.z.length ? s.z[i] : s.z, s.t ?? 1, along + own * 7); } if (i < N - 1) { ix.push(n, n + 1, n + 2, n + 1, n + 3, n + 2); } n += 2; } });
  const g = new THREE.InstancedBufferGeometry(); g.instanceCount = 9; g.setIndex(ix); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('dat', new THREE.Float32BufferAttribute(dat, 4));
  const A = rough(w, h, { depthBuffer: true }), m = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, toneMapped: false,
    vertexShader: `in vec4 dat;out vec4 d;void main(){d=dat;vec2 q=position.xy/vec2(${sx.toFixed(4)},${sy.toFixed(4)})+vec2(gl_InstanceID%3-1,gl_InstanceID/3-1);gl_Position=vec4(q*2.-1.,0.,1.);}`,
    fragmentShader: `precision highp float;precision highp int;in vec4 d;out vec4 o;
${TEXN}
vec2 grain(float x,float y){${grain}} void main(){vec2 e=grain(d.w,d.x);float h=clamp(d.y*${(1 - bulge).toFixed(3)}+${bulge.toFixed(3)}*(sqrt(max(0.,1.-d.x*d.x))+e.x),0.,1.);gl_FragDepth=1.-h;h=floor(h*65535.);float a=floor(h/256.);o=vec4(a/255.,(h-a*256.)/255.,clamp(d.z+e.y,0.,1.),1.);}` }));
  m.frustumCulled = false; const c = new THREE.Scene(); c.add(m); const was = new THREE.Color(), wa = R.getClearAlpha(); R.getClearColor(was); R.setRenderTarget(A); R.setClearColor(new THREE.Color().setRGB(base, 0, .35), 1); R.clear(); R.render(c, bcam); R.setClearColor(was, wa); g.dispose(); m.material.dispose();
  return A; }, ku / sx, ku / sy, soot, wide);

/* ---------- cotton and yarn ----------
   Cotton is not a hard surface: light goes into it, comes out again beside it, and the color around it shows in its shadows. That is what this light does. */
const mood = { uLow: { value: V(.5, .4, .35) }, uHigh: { value: V(.9, .9, .9) }, uSun: { value: V(1, .975, .94) }, uSunAt: { value: V(-.5, .62, .6).normalize() }, uRim: { value: V(1, 1, 1) }, uDome: { value: DOME }, uFar: { value: new THREE.Vector3(16, 40, .5) } };
const SOFT = `uniform vec3 uLow,uHigh,uSun,uSunAt,uRim,uFar;float far=0.;${BACKDROP}
vec3 fluff(vec3 A,vec3 n,vec3 v,float o){vec3 L=normalize((viewMatrix*vec4(uSunAt,0.)).xyz);float up=dot(n,normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz));
 float d=dot(n,L),k=clamp((d+.42)/1.42,0.,1.);k=k*k*(3.-2.*k);float nv=clamp(dot(n,v),0.,1.),edge=pow(1.-nv,3.);
 vec3 amb=mix(uLow,uHigh,smoothstep(-1.,.9,up)),oc=pow(vec3(o),vec3(.82,1.,1.12));
 return A*(amb*oc*.66+uSun*k*mix(.35,1.,o)*.74+uRim*edge*(.25+.35*smoothstep(-.6,.6,up))*.5);}
/* how much of the background lies over it. It is laid on last, see softy */
vec3 haze(vec3 c,float d){far=smoothstep(uFar.x,uFar.y,d)*uFar.z+(1.-uFar.z)*smoothstep(uFar.y,uFar.y+34.,d);return c;}`;
const OUT = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';
const softy = (o) => new THREE.ShaderMaterial({ ...o, fragmentShader: o.fragmentShader.replace(OUT, (x) => `${x}if(far>0.)gl_FragColor.rgb=mix(gl_FragColor.rgb,backdrop(gl_FragCoord.xy),far);\n`), uniforms: { ...mood, uT: time, ...(o.uniforms || {}) } });
/* the light on cotton and yarn follows the colors of the background: a, m, b = middle, between, edge (0..1, as on the screen) */
const T1 = new THREE.Color(), WHITE1 = V(1, 1, 1), air = (a, m, b, dist) => { const f = (v, c) => { T1.setRGB(c[0], c[1], c[2], THREE.SRGBColorSpace); return v.set(T1.r, T1.g, T1.b); }; f(mood.uLow.value, m).lerp(P1.set(.66, .65, .64), .68); f(mood.uHigh.value, a).lerp(WHITE1, .90); f(mood.uRim.value, a).lerp(WHITE1, .7); if (dist) mood.uFar.value.set(dist + 1.5, dist + 24, .62); }, P1 = V();

export { THREE, site, canvas, PI, sin, cos, min, max, abs, floor, pow, exp, sqrt, hypot, atan2, TAU, clamp, mix, ss, V, rnd, rr, reseed, calm, small, touch, R, ANISO, scene, cam, time, ENV, key, rim, back, bcam, DOME, hex, lin3, TEXN, AGAIN, drawn, bake, lay, mood, air, SOFT, softy, OUT };
