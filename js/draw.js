// Stage 3, drawing and combing. First the cans with their coils of sliver, then the draw frame: six ropes run between rollers, each pair faster than the last, and become one.
import { THREE, PI, sin, cos, min, max, abs, floor, TAU, clamp, mix, ss, V, rnd, rr, reseed, small } from './kit.js';
import * as F from './fiber.js';
import { web, ring } from './yarn.js';
import { std, phy, steel, satin, CREAM, CLAY, NAVY, INK, enamel, crystal, glow, shade, at, round, block, plate, rod, hoop, lathe, washer, setAt, bar, cast, flute } from './parts.js';

const frac = (x) => x - floor(x);
/* where the cans stand: [x, z]. The rope from the card falls into the first one. TILT leans the floor toward the eye, so that one looks into the cans */
export const SPOTS = [[0, 1.02], [-1.86, 1.02], [1.86, 1.02], [-1.86, -.98], [0, -.98], [1.86, -.98]], TILT = .62, CAN = { r: .82, h: 1.95, top: .85 };
/* the point where the sliver leaves can i, in the space of the scene */
export const out = (i, up = .20, dx = 0, dz = 0) => V(SPOTS[i][0] + dx, CAN.top + up, SPOTS[i][1] + dz).applyEuler(new THREE.Euler(TILT, 0, 0));

export const cans = function* () {
  const g = new THREE.Group(), floorG = new THREE.Group(); g.add(floorG); floorG.rotation.x = TILT; const { r, h, top } = CAN, RUST = enamel(0xc2572f), ECRU = enamel(0xf1e9da); yield;
  const wall = (m) => lathe([[0, -h / 2 + .02], [r - .05, -h / 2 + .02], [r - .01, -h / 2 + .06], [r, -h / 2 + .12], [r, h / 2 - .02], [r - .04, h / 2 - .02], [r - .045, -h / 2 + .2]], m, small ? 72 : 110); yield;
  SPOTS.forEach(([x, z], i) => { const o = new THREE.Group(), pale = [0, 1, 1, 0, 1, 0][i], m = pale ? ECRU : RUST, n = pale ? RUST : ECRU; o.position.set(x, top - h / 2, z); floorG.add(o); o.add(wall(m), at(hoop(r - .015, .034, steel, 100), 0, h / 2, 0, PI / 2), at(hoop(r - .01, .03, steel, 100), 0, -h / 2 + .06, 0, PI / 2), lathe([[r + .004, .60], [r + .010, .61], [r + .010, .82], [r + .004, .83]], n, small ? 72 : 110)); }); yield;
  /* the coils. Every ring leans a little, so its front edge lies on the next one and its back edge under the one before */
  const K = 17, rc = .415, off = .275, lean = .46, geo = ring(rc, .112, .088), mat = F.yarnMat({ map: F.combedTile, bump: 1.0, dark: 0xb59c80 }), coils = new THREE.InstancedMesh(geo, mat, K * 6), under = new THREE.InstancedMesh(geo, mat, 9 * 6), Q = new THREE.Quaternion(), M = new THREE.Matrix4(), A = V(); coils.frustumCulled = under.frustumCulled = false; yield;
  const lay = (im, k0, x, y, z, n, turn, tilt, s) => { for (let k = 0; k < n; k++) { const a = k / n * TAU + turn; A.set(sin(a), 0, cos(a)); Q.setFromAxisAngle(A, tilt); M.compose(V(x + off * s * sin(a), y, z + off * s * cos(a)), Q, V(s, 1, s)); im.setMatrixAt(k0 + k, M); } }; yield;
  reseed(720); const turns = SPOTS.map(() => rr(0, 6)); SPOTS.forEach(([x, z], i) => { lay(coils, i * K, x, top + .10, z, K, turns[i], lean, 1); lay(under, i * 9, x, top - .12, z, 9, turns[i] + .1, .1, .98); }); floorG.add(coils, under); yield;
  const fuzz = new THREE.InstancedMesh(F.hairs(geo, small ? 60 : 110, { len: [.05, .16], lift: .7, curlK: 1.5 }), F.hairMat({ width: .0022, op: .6 }), K * 6); fuzz.instanceMatrix = coils.instanceMatrix; fuzz.frustumCulled = false; fuzz.renderOrder = 2; floorG.add(fuzz); yield;
  const dark = new THREE.InstancedMesh(new THREE.CircleGeometry(r - .05, 48).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ color: 0x8d7a66 }), 6); SPOTS.forEach(([x, z], i) => setAt(dark, i, x, top - .20, z, 0, 0, 0, 1)); floorG.add(dark); yield;
  /* the floor they stand on */
  floorG.add(at(block(6.1, .22, 4.3, .10, CREAM), 0, top - h - .10, 0), at(block(6.12, .05, 4.32, .02, CLAY), 0, top - h - .055, 0)); SPOTS.forEach(([x, z]) => { const s = shade(2.3, 2.3, .42); s.position.set(x, top - h + .015, z); floorG.add(s); }); yield;
  /* a steel rail with six guide eyes. The slivers go up, over it and down to the rollers */
  const rail = new THREE.Group(); rail.position.set(0, 2.85, 2.1); g.add(rail); rail.add(at(rod(.055, 3.9, steel, 32), 0, 0, 0, 0, 0, PI / 2)); for (const s of [1, -1]) rail.add(at(washer(0, .11, .16, CLAY), s * 1.95, 0, 0, 0, 0, PI / 2)); for (let i = 0; i < 6; i++) rail.add(at(washer(.09, .15, .10, CREAM, .035), mix(-1.45, 1.45, i / 5), 0, 0, 0, 0, PI / 2), at(washer(.05, .10, .12, CLAY, .03), mix(-1.45, 1.45, i / 5) - .13, 0, 0, 0, 0, PI / 2), at(washer(.05, .10, .12, CLAY, .03), mix(-1.45, 1.45, i / 5) + .13, 0, 0, 0, 0, PI / 2)); yield;
  g.add(glow(0xe2f6ff, 11, .26, 0, .4, -3.4)); yield;
  return { g, rail, draw: (t, live, px, py) => { floorG.rotation.set(TILT + py * .04, 0, 0); /* the rail comes down just before the ropes go up to it. Before that it is out of sight */ rail.visible = t > .03; rail.position.y = 2.85 + 4.8 * (1 - ss(.03, .17, t)); } };
};
/* the six ropes: from the cans up over the rail, down to the first pair of rollers. `drop` = how far the rollers lie below the cans */
export const ORDER = [3, 1, 4, 0, 2, 5].map((i, k) => [i, mix(-1.45, 1.45, k / 5), mix(-1.32, 1.32, k / 5)]);

/* ================= the draw frame ================= */
export const LINES = [1.55, .30, -.95], NIP = 2.55;
export const rolls = function* () {
  const g = new THREE.Group(), body = new THREE.Group(); g.add(body); const W = 1.68, L = 3.62, RUB = std({ color: 0x1c3450, roughness: .55, envMapIntensity: .9 }); yield;
  /* two side frames */
  const frame = (k) => [[0, .30, .40 + k, 1.62 + k, .30 + k], ...LINES.map((y) => [0, y, .50 + k]), [0, -1.72, .30 + k]], shape = (k, hole) => { const s = new THREE.Shape(cast([0, .2], frame(k), .34, small ? 120 : 180)); if (hole) for (const y of [(LINES[0] + LINES[1]) / 2, (LINES[1] + LINES[2]) / 2]) { const h = new THREE.Path(); h.absarc(0, y, .19, 0, TAU, true); s.holes.push(h); } return s; }; yield;
  for (const s of [1, -1]) { const x = s * (L / 2 + .14); body.add(at(plate(shape(0, 1), .24, CREAM, .05, 20), x, 0, 0, 0, PI / 2), at(plate(shape(.035, 1), .06, CLAY, .014, 20), x - s * .05, 0, 0, 0, PI / 2)); for (const y of LINES) for (const z of [-.262, .262]) body.add(at(washer(0, .125, .07, z > 0 ? CLAY : steel), x + s * .14, y, z, 0, 0, PI / 2), at(washer(0, .05, .10, steel), x + s * .15, y, z, 0, 0, PI / 2)); } yield;
  /* three pairs: a fluted steel roller behind, a rubber covered one in front */
  const back = LINES.map((y) => { const o = new THREE.Group(); o.position.set(0, y, -.262); o.add(flute(.235, L - .2, 40, steel, .022), at(rod(.07, L + .3, steel, 24), 0, 0, 0, 0, 0, PI / 2)); body.add(o); return o; }), front = LINES.map((y) => { const o = new THREE.Group(); o.position.set(0, y, .262); o.add(at(rod(.236, L - .5, RUB, 72), 0, 0, 0, 0, 0, PI / 2), at(rod(.075, L + .3, steel, 24), 0, 0, 0, 0, 0, PI / 2)); for (const s of [1, -1]) o.add(at(washer(.07, .235, .05, steel, .02), s * (L / 2 - .235), 0, 0, 0, 0, PI / 2), at(washer(.07, .16, .05, CREAM, .02), s * (L / 2 - .185), 0, 0, 0, 0, PI / 2)); for (let i = 0; i < 6; i++) for (const s of [1, -1]) o.add(at(washer(0, .020, .012, INK, .004), s * (L / 2 - .155), .118 * cos(i / 6 * TAU), .118 * sin(i / 6 * TAU), 0, 0, PI / 2)); body.add(o); return o; }); yield;
  /* the fibers between the pairs. The sheets are built with their width along z, so they are turned a quarter */
  const turn = new THREE.Group(); turn.rotation.y = PI / 2; body.add(turn); const z1 = web({ path: [[0, LINES[0] + .05], [0, .92], [0, LINES[1] - .05]], wide: [1.45, 1.36], dens: 5.5, fold: .02, split: [6, 1.42, 1.04], seg: small ? [20, 72] : [28, 108] }), z2 = web({ path: [[0, LINES[1] + .05], [0, -.32], [0, LINES[2] - .05]], wide: [1.36, 1.30], dens: 1.15, fold: .02, split: [6, 1.0, .55], seg: small ? [20, 72] : [28, 108] }), z3 = web({ path: [[0, LINES[2] - .02], [.02, -1.45], [0, -2.36]], wide: [1.30, .055], dens: .62, fold: .20 }); turn.add(z1, z2, z3); yield;
  /* the comb swings in, its needles hold back what is too short */
  const comb = new THREE.Group(), tines = new THREE.InstancedMesh(new THREE.CylinderGeometry(.0045, .012, .30, 8).rotateX(PI / 2), steel, small ? 84 : 110); tines.frustumCulled = false; for (let i = 0; i < tines.count; i++) setAt(tines, i, mix(-1.44, 1.44, i / (tines.count - 1)), 0, -.50, 0, 0, 0, 1); comb.add(at(block(3.06, .13, .12, .04, CLAY, .02), 0, 0, -.30), at(block(3.10, .05, .15, .015, steel, .01), 0, .07, -.30), tines); for (const s of [1, -1]) comb.add(at(block(.12, .12, .56, .05, CREAM, .025), s * 1.62, 0, -.10), at(washer(0, .09, .15, steel), s * 1.62, 0, .16, 0, 0, PI / 2)); comb.position.set(0, -.31, .62); body.add(comb); yield;
  /* funnel, two small wheels and the bar that holds them */
  body.add(at(lathe([[.075, -.26], [.115, -.26], [.13, -.10], [.20, .04], [.315, .15], [.325, .185], [.30, .19], [.19, .08], [.085, -.06], [.075, -.26]], steel, 80), 0, -2.42, 0), at(hoop(.315, .022, CLAY, 100), 0, -2.24, 0, PI / 2)); yield;
  for (const s of [1, -1]) body.add(at(block(1.52, .13, .13, .05, CREAM, .025), s * 1.06, -2.48, 0), at(block(.13, .72, .13, .05, CREAM, .025), s * 1.78, -2.16, 0), at(washer(0, .05, .16, steel, .015), s * .30, -2.48, 0, 0, 0, PI / 2), at(block(.12, .50, .12, .05, CREAM, .025), s * .44, -2.72, -.16)); yield;
  const press = [1, -1].map((s) => { const w = new THREE.Group(); w.position.set(s * .255, -2.92, 0); w.add(at(washer(.05, .215, .17, steel, .02), 0, 0, 0, PI / 2), at(washer(0, .10, .20, CLAY, .02), 0, 0, 0, PI / 2)); for (let i = 0; i < 5; i++) w.add(at(washer(0, .022, .19, INK, .006), .15 * cos(i / 5 * TAU), .15 * sin(i / 5 * TAU), 0, PI / 2)); body.add(w, at(block(.34, .10, .10, .04, CREAM, .02), s * .30, -2.92, -.15)); return w; }); yield;
  /* the bar on top that leads the six ropes in */
  body.add(at(block(3.9, .16, .16, .06, CREAM, .03), 0, NIP + .02, -.17)); for (let i = 0; i < 6; i++) body.add(at(washer(.155, .215, .12, CLAY, .03), mix(-1.32, 1.32, i / 5), NIP + .02, 0)); for (const s of [1, -1]) body.add(at(block(.16, 1.0, .16, .06, CREAM, .03), s * 1.93, 2.12, -.17)); yield;
  const bits = F.wisps(small ? 18 : 28, () => ({ h: rnd(), x: rr(-1.4, 1.4), s: rr(.035, .085), a: rr(0, 6), v: rr(-1, 1), z: rr(.12, .5), d: rr(-.3, .3) })); body.add(bits.g); bits.g.renderOrder = 5; body.add(glow(0xe2f6ff, 9, .26, 0, 0, -2.6)); yield;
  return { g, body, draw: (t, live, px, py) => { body.rotation.set(.10 + py * .05, mix(.52, -.42, ss(.36, 1.0, t)) + px * .14, 0); const s = live * 1.0 + t * 7; [.9, 1.7, 4.4].forEach((v, i) => { back[i].rotation.x = -s * v; front[i].rotation.x = s * v; }); press.forEach((w, i) => { w.rotation.z = s * 3 * (i ? 1 : -1); });
    z1.material.uniforms.uRun.value = s * .24; z2.material.uniforms.uRun.value = s * .50; z3.material.uniforms.uRun.value = s * 1.0; [z1, z2, z3].forEach((z, i) => { const from = [.49, .55, .61][i]; z.visible = t > from; z.material.uniforms.uTo.value = 1.2 * ss(from, from + .09, t); }); const c = ss(.60, .72, t); comb.rotation.x = -1.5 * (1 - c); comb.position.z = .62 + 1.5 * (1 - ss(.56, .68, t)); comb.visible = t > .55;
    bits.L.forEach((d, i) => { const u = frac(d.h + live * .32), on = c * ss(0, .08, u) * ss(1, .75, u); bits.set(i, d.x + d.d * u, -.40 - 2.6 * u * u, .2 + d.z * (.4 + u), d.a + live * d.v, d.a, 0, d.s * on); }); bits.done(); } };
};
