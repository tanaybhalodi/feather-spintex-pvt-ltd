// Cloth: every thread of the weave or the knit is drawn. It hangs in soft folds and grows downwards while the page scrolls.
import { THREE, PI, sin, cos, max, abs, floor, TAU, clamp, mix, ss, V, rnd, rr, reseed, small, bake, lay, SOFT, softy, OUT, lin3 } from './kit.js';

/* a weave: which of the two threads is on top at every crossing. N = threads in one tile, up(c) = 1 where the lengthwise thread is on top */
const weave = (N, up) => bake(small ? 512 : 1024, `vec2 p=u*${N.toFixed(1)};vec2 c=floor(p);float fx=fract(p.x)-.5,fy=fract(p.y)-.5;
#define UP(a,b) (${up})
float j=floor(p.y-.5),f=smoothstep(.12,.88,fract(p.y-.5)),zw=mix(UP(c.x,j),UP(c.x,j+1.),f)*2.-1.,i=floor(p.x-.5),g=smoothstep(.12,.88,fract(p.x-.5)),zf=1.-mix(UP(i,c.y),UP(i+1.,c.y),g)*2.;
float rw=1.-pow(abs(fx)/.49,2.),rf=1.-pow(abs(fy)/.49,2.),hw=.46+.20*zw+.26*sqrt(max(rw,0.))-(rw<0.?.6:0.),hf=.46+.20*zf+.26*sqrt(max(rf,0.))-(rf<0.?.6:0.);float top=step(hf,hw),al=mix(p.x,p.y,top),ac=mix(fy,fx,top),id=mix(c.y+31.,c.x,top);
float tw=.5+.5*sin((al*3.+ac*1.7)*TAU),n=no(vec2(al*7.+ac*3.,ac*9.+id*13.),vec2(${(N * 7).toFixed(1)},999.));float h=max(hw,hf)+.035*tw+.05*(n-.5);return vec2(clamp(h,0.,1.),.42+.36*clamp((h-.35)/.45,0.,1.)+.12*tw+.16*(n-.5));`, .055, .055, 2.2, 7);
/* a jersey knit: columns of little V shapes */
const knit = () => lay(1024, 1024, () => { reseed(88); const N = 12, L = []; for (let c = 0; c < N; c++) for (let r = 0; r < N; r++) for (const s of [-1, 1]) for (const k of [0, 1, 2]) { const P = [], Z = [], o = (k - 1) * .085; for (let i = 0; i <= 12; i++) { const u = i / 12, a = u * 1.62 - .30; P.push([(c + .5 + s * (.05 + .30 * ss(-.02, .62, u) - .10 * ss(.62, 1, u) + o * (1 - .3 * abs(u - .5)))) / N, (r + a) / N]); Z.push(clamp(.18 + .62 * sin(PI * clamp(u * .92 + .02)) - .10 * abs(k - 1) - .20 * u)); } L.push({ p: P, w: .066 / N, z: Z, t: rr(.86, 1), taper: .10 }); }
  return L; }, { ku: .040, soot: 3.2, wide: 10, bulge: .20, grain: 'float a=x*70.+y*1.5;float s=no(vec2(a*2.,x*9.-y*2.),vec2(999.));return vec2(.30*(s-.5),.22*(s-.5));' });
const KIND = { plain: [16, () => weave(16, 'mod(a+b,2.)')], twill: [16, () => weave(16, 'step(.5,mod(a+b,4.))')], sateen: [20, () => weave(20, 'step(.5,mod(a*2.+b,5.))')], knit: [12, knit] }, made = {};

/* w by h units, hanging from its upper edge. per = threads per unit. stripe = [color, every, how many]: a pattern of colored threads. mel = [dark, light]: fibers of several shades */
export const cloth = ({ kind = 'plain', w = 3, h = 8, per = 15, light = 0xffffff, dark = 0xb0a08c, stripe, mel, folds = 2.1, deep = .30, bump = 1.2, shine = 0 }) => { const [N, f] = KIND[kind], map = made[kind] || (made[kind] = f()), nx = small ? 64 : 90, ny = small ? 60 : 84, p = [], ix = []; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) p.push(i / nx - .5, j / ny, 0); for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i, b = a + nx + 1; ix.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry(); g.setIndex(ix); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  const m = softy({ side: THREE.DoubleSide, uniforms: { map: { value: map }, uA: { value: lin3(light) }, uD: { value: lin3(dark) }, uB: { value: lin3(stripe ? stripe[0] : light) }, uH: { value: lin3(mel ? mel[0] : 0xffffff) }, uI: { value: lin3(mel ? mel[1] : 0xffffff) }, uGrow: { value: 1 }, uSway: { value: 0 } },
    vertexShader: `uniform float uT,uSway;varying vec2 vU,vQ;varying vec3 vN,vT,vB,vW;varying float vF;
float fold(float x,float d){float a=x*${folds.toFixed(3)}+.55*sin(d*.42+uT*.33)+uSway,k=.34+.66*smoothstep(0.,5.,d);return k*(sin(a)+.42*sin(a*2.17+1.3-uT*.42+d*.30)+.16*sin(a*4.6+d*.9+uT*.6));}
vec3 P(vec2 q){float d=q.y*${h.toFixed(3)},x=q.x*${w.toFixed(3)};return vec3(x*(1.-.05*smoothstep(0.,6.,d))+.05*sin(d*.8+uT*.4),-d,${deep.toFixed(3)}*fold(x,d)+.10*sin(d*.55-uT*.5));}
void main(){vec2 q=position.xy;float e=.006;vec3 p=P(q),a=P(q+vec2(e,0.))-P(q-vec2(e,0.)),b=P(q-vec2(0.,e))-P(q+vec2(0.,e));vN=normalMatrix*normalize(cross(a,b));vT=normalMatrix*normalize(a);vB=normalMatrix*normalize(b);vQ=q*vec2(${w.toFixed(3)},${h.toFixed(3)});vU=vec2(vQ.x,-vQ.y)*${(per / N).toFixed(4)};vF=fold(vQ.x,vQ.y);vec4 w=modelViewMatrix*vec4(p,1.);vW=-w.xyz;gl_Position=projectionMatrix*w;}`,
    fragmentShader: `uniform sampler2D map;uniform vec3 uA,uD,uB,uH,uI;uniform float uGrow;varying vec2 vU,vQ;varying vec3 vN,vT,vB,vW;varying float vF;${SOFT}
float h1(float n){return fract(sin(n*127.1)*43758.5453);}
void main(){float th=vU.x*${N.toFixed(1)},id=floor(th),fx=fract(th)-.5,d=vQ.y-uGrow*${h.toFixed(3)};vec3 v=normalize(vW),N=normalize(vN);if(dot(N,v)<0.)N=-N;vec4 c=texture2D(map,vU);vec2 b=(c.xy-.5)*${(2 * bump).toFixed(2)};
 /* below the last row only the lengthwise threads hang down, each one as long as it likes */
 float o=1.;if(d>0.){float own=.22+.75*h1(id)*h1(id+7.);if(d>own||abs(fx)>.36)discard;b=vec2(fx*2.4,.25*sin((vU.y*${N.toFixed(1)}*3.+fx*2.)*6.283));c.a=.72+.2*sin((vU.y*${N.toFixed(1)}*3.+fx*2.)*6.283);o=.9;}else{o=1.-.25*smoothstep(-.10,0.,d);}
 vec3 n=normalize(N+b.x*normalize(vT)+b.y*normalize(vB));float f=dot(n,v);if(f<.03)n=normalize(n+v*(.03-f));vec3 A=mix(uD,uA,smoothstep(.12,.85,c.a));${stripe ? `float s=mod(id,${stripe[1].toFixed(1)});A*=mix(vec3(1.),uB/max(uA,vec3(.02)),step(s,${(stripe[2] - .5).toFixed(1)}));` : ''}${mel ? 'float q=texture2D(map,vU*vec2(1.7,.23)+.41).a*.5+h1(floor(vU.x*36.)+floor(vU.y*19.)*57.)*.5;A*=mix(uH,uI,smoothstep(.30,.80,q));' : ''}
 o*=mix(.50,1.,smoothstep(-1.35,.65,vF))*mix(.55,1.,smoothstep(.15,.75,c.a));vec3 L=normalize((viewMatrix*vec4(uSunAt,0.)).xyz);float sp=pow(max(dot(reflect(-L,normalize(N+.35*(n-N))),v),0.),14.)*${shine.toFixed(2)};gl_FragColor=vec4(haze(fluff(A,n,v,o)+sp*mix(vec3(1.),A,.5),length(vW)),1.);${OUT}}` });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.userData = { grow: m.uniforms.uGrow, sway: m.uniforms.uSway }; return o; };
