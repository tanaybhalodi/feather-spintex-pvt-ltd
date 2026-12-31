// The last scene: finished cones stand together, more of them float further down behind the form.
import { THREE, sin, clamp, mix, ss } from './kit.js';
import { makeCone } from './cone.js';
import { HANG, MELANGE } from './yarns.js';
import { glow } from './parts.js';

const RANGE = [{ light: 0xffffff, dark: 0xb79c7d, core: 0x173a6c, stripe: 0xffffff }, { light: 0x3f6fae, dark: 0x0c2145, core: 0xf4f1ea, stripe: 0xc2572f }, { light: 0xf3dfbd, dark: 0x9c7b52, core: 0xc2572f, stripe: 0xffffff }, MELANGE, { light: 0x46505f, dark: 0x12161d, core: 0xf4f1ea, stripe: 0xc2572f }];
/* [x, y, z, size, lean]. Like the five on a dice: every cone has clear space round it, also while it moves */
const PLACE = [[0, 0, .3, .72, 0], [-1.96, -1.34, 0, .70, .03], [1.96, -1.34, 0, .70, -.03], [-1.96, 1.34, 0, .70, .03], [1.96, 1.34, 0, .70, -.03]];
/* further down, behind the glass of the form: [x, y, z, size, lean, color]. The last two are for wide screens only */
const BELOW = [[-1.7, -6.2, -3.4, 1.05, .5, 0], [1.9, -8.6, -4.6, 1.15, -.5, 1], [-2.1, -11.2, -4.0, 1.1, .4, 3], [1.6, -14.0, -3.2, 1.0, -.6, 2], [8.6, -3.4, -5.5, 1.2, -.3, 2], [-5.2, -9.4, -6, 1.3, .5, 4]];
export const finish = function* () {
  const g = new THREE.Group(), all = []; for (const [i, c] of RANGE.entries()) { const s = makeCone({ ...c, fine: i && i !== 3 ? 0 : 1 }), h = new THREE.Group(); h.add(s); g.add(h); all.push({ h, s, i }); yield; }
  const low = BELOW.map(([x, y, z, k, a, c], i) => { const s = makeCone({ ...RANGE[c], fine: 0 }), h = new THREE.Group(); h.add(s); h.scale.setScalar(k); g.add(h); return { h, s, a, x, y, z, i }; }); yield;
  g.add(glow(0xffe0c4, 15, .34, 0, .3, -7.5)); yield;
  /* look = height of the eye over this scene */
  return { g, draw: (d, live, px, py, { tall, look }) => { const near = ss(-.36, -.02, d), big = tall ? 1 : 1.12, left = tall ? 0 : -.55;
    /* they come in from the outside, each on its own line from the middle, so no two ever cross */
    for (const { h, s, i } of all) { const P = PLACE[i], late = clamp(near * 1.4 - i * .08), far = big * mix(2.1, 1, late), low = i ? 0 : -3.4 * (1 - late); h.position.set(left + P[0] * far, P[1] * far + low + .05 * sin(live * .9 + i * 1.7), P[2]); h.scale.setScalar(P[3] * big); h.rotation.set(.34 + .04 * sin(live * .5 + i) + .30 * (1 - late), 0, P[4] - Math.sign(P[0]) * .5 * (1 - late) + .025 * sin(live * .6 + i * 2)); s.rotation.y = live * .22 * (i % 2 ? -1 : 1) + i * 1.3 + d * 2.2 + px * .2;
      /* the melange cone is the one from the scene before. It comes down with the eye and joins the others */
      if (i === 3) { const k = ss(-.20, -.015, d), t = (d + 1) / .8; h.visible = d > -.20; if (k < 1) { h.position.set(mix(0, left + P[0] * big, k), look + mix((tall ? .1 : .2) + HANG.y + .05 * sin(live * 1.1), P[1] * big + .05 * sin(live * .9 + i * 1.7), k), mix(HANG.z, P[2], k) + 1.1 * sin(Math.PI * k)); h.scale.setScalar(mix(HANG.K, P[3] * big, k)); h.rotation.set(mix(HANG.x + HANG.tip * t + py * .05, .34 + .04 * sin(live * .5 + i), k), 0, mix(-HANG.lean + .015 * sin(live * .8), P[4] + .025 * sin(live * .6 + i * 2), k)); s.rotation.y = mix(-(live * .20 + t * HANG.turn) + px * .25, s.rotation.y, k); } } }
    for (const { h, s, a, x, y, z, i } of low) { h.visible = !tall || i < 4; h.position.set(tall ? x * .55 : x, (tall ? y * 1.25 : y) + .12 * sin(live * .7 + i * 2), z); h.rotation.set(.4 + .06 * sin(live * .5 + i), 0, a + .05 * sin(live * .6 + i)); s.rotation.y = live * .16 * (i % 2 ? 1 : -1) + i + d * 2; } } };
};
