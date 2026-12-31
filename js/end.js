// The last scene: finished cones stand together, more of them float further down behind the form.
import { THREE, sin, clamp, mix, ss } from './kit.js';
import { makeCone } from './cone.js';
import { glow } from './parts.js';

const RANGE = [{ light: 0xffffff, dark: 0xb79c7d, core: 0x173a6c, stripe: 0xffffff }, { light: 0x3f6fae, dark: 0x0c2145, core: 0xf4f1ea, stripe: 0xc2572f }, { light: 0xf3dfbd, dark: 0x9c7b52, core: 0xc2572f, stripe: 0xffffff }, { light: 0xffffff, dark: 0x8f8b86, core: 0xf4f1ea, stripe: 0xc2572f, heather: [0x39404d, 0xd8d7d4] }, { light: 0x46505f, dark: 0x12161d, core: 0xf4f1ea, stripe: 0xc2572f }];
/* [x, y, z, size, lean] */
const PLACE = [[0, -1.15, 1.6, .80, 0], [-1.42, .10, .2, .80, .10], [1.42, .10, .2, .80, -.10], [-.74, 1.62, -1.5, .84, .05], [.78, 1.66, -1.7, .84, -.05]];
const BELOW = [[-1.7, -5.0, -3.4, 1.05, .5, 0], [1.9, -7.2, -4.6, 1.15, -.5, 1], [-2.1, -9.6, -4.0, 1.1, .4, 3], [1.6, -12.2, -3.2, 1.0, -.6, 2], [4.6, -4.2, -5.5, 1.2, -.3, 2], [-5.2, -7.4, -6, 1.3, .5, 4]];
export const finish = function* () {
  const g = new THREE.Group(), all = []; for (const [i, c] of RANGE.entries()) { const s = makeCone({ ...c, fine: i ? 0 : 1 }), h = new THREE.Group(); h.add(s); g.add(h); all.push({ h, s, i }); yield; }
  const low = BELOW.map(([x, y, z, k, a, c], i) => { const s = makeCone({ ...RANGE[c], fine: 0 }), h = new THREE.Group(); h.add(s); h.position.set(x, y, z); h.scale.setScalar(k); g.add(h); return { h, s, a, y, i }; }); yield;
  g.add(glow(0xffe0c4, 15, .34, 0, .3, -7.5)); yield;
  return { g, draw: (d, live, px, py, big = 1) => { const near = ss(-.30, .10, d); for (const { h, s, i } of all) { const P = PLACE[i], side = Math.sign(P[0]), late = clamp(near * 1.5 - i * .10); h.position.set(P[0] * big * mix(1.9, 1, late), P[1] * big - (1 - late) * (1.2 + i * .5) + .07 * sin(live * .9 + i * 1.7), P[2]); h.scale.setScalar(P[3] * big); h.rotation.set(.34 + .05 * sin(live * .5 + i) + .30 * (1 - late), 0, P[4] + side * -.5 * (1 - late) + .03 * sin(live * .6 + i * 2)); s.rotation.y = live * .22 * (i % 2 ? -1 : 1) + i * 1.3 + d * 2.2 + px * .2; }
    for (const { h, s, a, y, i } of low) { h.position.y = y + .12 * sin(live * .7 + i * 2); h.rotation.set(.4 + .06 * sin(live * .5 + i), 0, a + .05 * sin(live * .6 + i)); s.rotation.y = live * .16 * (i % 2 ? 1 : -1) + i + d * 2; } } };
};
