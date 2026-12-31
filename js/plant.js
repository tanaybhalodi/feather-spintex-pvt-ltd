// Parts of the cotton plant that more than one scene uses: bark, leaves, twigs.
import { THREE, PI, sin, cos, min, max, abs, floor, pow, bake } from './kit.js';
import { std, skin } from './parts.js';

const once = (f) => { let v; return () => v || (v = f()); };
export const barkMap = once(() => bake(1024, `float f=no(vec2(u.x*70.,u.y*7.),vec2(70.,7.)),g=no(vec2(u.x*190.,u.y*16.),vec2(190.,16.)),b=fbm(vec2(u.x*3.,u.y*5.),vec2(3.,5.)),q=fbm(vec2(u.x*7.,u.y*3.)+b,vec2(7.,3.)),v1=vein(q,14.),pit=smoothstep(.16,.05,cell(u*vec2(16.,34.),vec2(16.,34.)).x);return vec2(.45+.22*(f-.5)+.12*(g-.5)+.16*v1+.35*(b-.5)-.22*pit,.42+.75*(b-.5)+.30*(f-.5)+.22*(g-.5)+.16*v1-.25*pit);`, .020, .026, 1.4, 6));
export const twig = once(() => skin(std({ normalMap: barkMap(), roughness: .7 }), 0x4a3a1c, 0x9a8a4a));
/* one leaf with five lobes, one unit long, and its surface with the veins */
export const leaf = once(() => {
  const leafSkin = bake(1024, `vec2 q0=vec2((u.x-.5)/.5,(u.y-.25)/.70);float v=0.,side=0.;for(int i=0;i<5;i++){float a=(float(i)-2.)*.70;vec2 d=vec2(sin(a),cos(a));float s=q0.x*d.y-q0.y*d.x,l=dot(q0,d);if(l>0.){float w=.012*(1.-.75*min(l,1.));v=max(v,exp(-s*s/(w*w)));float k=l*9.-abs(s)*7.;float e=abs(fract(k)-.5)*2.;side=max(side,smoothstep(.86,1.,e)*exp(-s*s/.02)*step(abs(s),l*.38));}}float q=fbm(u*8.,vec2(8.)),n=no(u*90.,vec2(90.))-.5,z=vein(fbm(u*14.,vec2(14.)),16.);return vec2(.55-.32*v-.14*side-.08*z+.10*n+.3*(q-.5),.42+.44*v+.20*side+.08*z+.55*(q-.5)+.12*n);`, .020, .020);
  const shape = (n, m) => { const step = 3.64 / n, p = [0, 0, 0], uv = [.5, .02], ix = [], half = n / 2, R = (a) => { let r = 0; for (const [c, w, l] of [[0, .40, 1], [.70, .38, .86], [-.70, .38, .86], [1.40, .38, .60], [-1.40, .38, .60]]) { const d = abs(a - c) / w; r = max(r, l * (1 - .50 * pow(min(1, d), .82)) * (d > 1 ? max(0, 1.5 - .5 * d) : 1)); } return r * (1 + .012 * sin(a * 31)); };
    for (let k = 1; k <= m; k++) for (let i = 0; i <= n; i++) { const a = (i - half) * step, r = R(a) * k / m, x = r * sin(a), y = r * cos(a), z = .10 * sin(r * 2.8) - .16 * r * r + .035 * cos(a * 9) * r + .02 * sin(x * 9 + y * 5) * r; p.push(x, y, z); uv.push(.5 + x * .5, .25 + y * .70); }
    for (let i = 0; i < n; i++) ix.push(0, 1 + i + 1, 1 + i); for (let k = 0; k < m - 1; k++) for (let i = 0; i < n; i++) { const a = 1 + k * (n + 1) + i, b = a + n + 1; ix.push(a, a + 1, b, b, a + 1, b + 1); } uv[1] = .25; const o = new THREE.BufferGeometry(); o.setIndex(ix); o.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); o.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); o.computeVertexNormals(); return o; };
  /* `low` is the same leaf with fewer points, for leaves in the air */
  return { geo: shape(104, 14), low: shape(44, 5), mat: skin(std({ normalMap: leafSkin, roughness: .5, side: THREE.DoubleSide, envMapIntensity: .95 }), 0x2c5a1e, 0x8dbb48) };
});
