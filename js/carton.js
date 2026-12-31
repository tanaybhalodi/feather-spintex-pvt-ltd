// Corrugated board and what is printed on it.
import { THREE, bake, small } from './kit.js';
import { std, skin } from './parts.js';

let kraft; const paper = () => kraft || (kraft = bake(1024, 'float f=fbm(u*vec2(7.,5.),vec2(7.,5.)),n=no(u*vec2(210.,60.),vec2(210.,60.)),m=no(u*vec2(90.,300.),vec2(90.,300.)),s=smoothstep(.80,.93,no(u*vec2(150.,90.),vec2(150.,90.))),w=.5+.5*sin(u.x*TAU*26.);return vec2(.5+.10*(n-.5)+.10*(m-.5)+.06*w,.50+.24*(f-.5)+.26*(n-.5)+.18*(m-.5)+.05*w-.16*s);', .012, .012));
/* outside and inside of a carton */
export const cardboard = () => ({ card: skin(std({ normalMap: paper(), roughness: .82, envMapIntensity: .8, side: THREE.DoubleSide }), 0x9a6636, 0xe0b07a), inner: skin(std({ normalMap: paper(), roughness: .9, envMapIntensity: .55, side: THREE.DoubleSide }), 0x7f5229, 0xc2905c) });
/* a thin print of w by h that lies on a surface. draw() paints it on a canvas in the same units */
export const print = (w, h, draw) => { const c = document.createElement('canvas'), k = small ? 256 : 320; c.width = w * k; c.height = h * k; const x = c.getContext('2d'); x.scale(k, k); draw(x); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), std({ map: t, transparent: true, roughness: .8, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 })); m.renderOrder = 1; return m; };
/* the feather, and a line of text */
export const mark = (x, cx, cy, s, ink) => { x.save(); x.translate(cx, cy); x.scale(s / 36, s / 36); x.translate(-18, -18); x.strokeStyle = ink; x.lineWidth = 2.4; x.lineCap = 'round'; for (const d of ['M6 32C10 21 17 11 29 5', 'M10.5 23C6.5 17.5 8.5 10 14 6.5M15.5 16.5C13 11 16 6.5 21.5 4M11 22.5c5.500 2.500 12.500 .5 15.500-5M16.500 15.500c4.500 1.500 9.500-.5 12-5']) x.stroke(new Path2D(d)); x.restore(); };
/* some browsers round the width of every letter to whole pixels, so the letters are set in a size of many pixels and then made smaller */
export const words = (x, t, cx, cy, s, w = 800, ink = '#5b2a12') => { const k = 100; x.save(); x.translate(cx, cy); x.scale(1 / k, 1 / k); x.font = `${w} ${s * k}px Montserrat,Arial,sans-serif`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = ink; x.fillText(t, 0, 0); x.restore(); };
/* the front of a carton, and the white label on its lid */
export const front = (x) => { mark(x, 1.5, .52, .86, '#a8451f'); words(x, 'Feather Spintex', 1.5, 1.16, .30, 800); words(x, 'Cotton yarn', 1.5, 1.47, .17, 600); };
export const label = (x) => { x.fillStyle = '#fbf8f1'; x.beginPath(); x.roundRect(.04, .04, 2.42, 1.02, .10); x.fill(); x.fillStyle = '#c2572f'; x.fillRect(.04, .82, 2.42, .10); mark(x, .46, .43, .58, '#a8451f'); words(x, 'Feather Spintex', 1.55, .36, .20, 800, '#1e2229'); words(x, 'Cotton yarn on cones', 1.55, .61, .125, 600, '#4a5568'); };
