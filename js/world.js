// The 3D world behind the page. site.js owns the scroll position and the text; this file only draws. Tools are in kit.js, cotton and thread in fiber.js, the process in stages.js.
import { THREE, site, canvas, PI, sin, cos, min, max, abs, floor, pow, exp, sqrt, hypot, TAU, clamp, mix, ss, V, rnd, rr, reseed, calm, small, touch, R, scene, cam, time, key, rim, back, bcam, DOME, hex, air, mood, AGAIN } from './kit.js';
import * as F from './fiber.js';
import * as stages from './stages.js';
import { makeCone } from './cone.js';
import { S, Y, SKY, LAND, TALL, ROOM, INLET, CARD } from './views.js';
import { std, phy, steel, enamel, CREAM, CLAY, NAVY, glow, shade, at, lathe, rod, flock, cord, crystal } from './parts.js';

const LAST = S[site.last];
/* between two entries of a list everything moves softly. The last part runs evenly, because there the page scrolls like any other */
const lane = (K, t) => { let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++; const a = K[i], b = K[i + 1]; return [a, b, a[0] < LAST ? ss(a[0], b[0], t) : clamp((t - a[0]) / (b[0] - a[0]))]; };
scene.fog = new THREE.Fog(0xffffff, 16, 60);

/* ---------- 1. the cone, and other colors of yarn behind it ---------- */
const hero = new THREE.Group(); scene.add(hero);
const main = new THREE.Group(), tilt = new THREE.Group(), cast = new Float32Array(48).fill(-99), cone = makeCone({ light: 0xffffff, dark: 0xb79c7d, core: 0x173a6c, stripe: 0xffffff, cast }); tilt.add(cone); main.add(tilt); hero.add(main);
const others = [{ light: 0x3f6fae, dark: 0x0c2145, core: 0xf4f1ea, stripe: 0xc2572f }, { light: 0xf3dfbd, dark: 0x9c7b52, core: 0xc2572f, stripe: 0xffffff }, { light: 0xf2f0ec, dark: 0xa08c78, core: 0x173a6c, stripe: 0xffffff }, { light: 0x9fb2c8, dark: 0x43546b, core: 0xc2572f, stripe: 0xffffff }].map((o, i) => { const g = makeCone({ ...o, fine: 0 }), h = new THREE.Group(); h.add(g); hero.add(h); return { h, g, i }; });

/* ---------- the thread: off the finished cone, once round it, and there it ends. Yarn is only seen where it is made: here on the cone, and from ring spinning on ---------- */
const yarn = F.strand({ N: small ? 520 : 760, M: small ? 16 : 22, hair: small ? 900 : 1500 }); scene.add(yarn.group);
const K = 1.72, TILT = [.30, 0, -.13], hx = (deg, y, r) => V(r * sin(deg / 180 * PI), y, r * cos(deg / 180 * PI));
const start = () => { const y = .55, r = (mix(F.CONE.r0, F.CONE.r1, (y + 1.15) / 2.3) + .035) * K * .985, a = 118 / 180 * PI, p = V(r * sin(a), y * K, r * cos(a)); return p.applyEuler(new THREE.Euler(...TILT)); };
const way = (tall) => (tall ? [start(), hx(150, 1.15, 2.35), hx(196, .95, 2.75), hx(244, .45, 2.75), hx(290, -.30, 2.62), hx(332, -1.12, 2.55), hx(12, -1.72, 2.62), hx(52, -2.10, 2.55), V(2.55, -3.05, .6), V(2.38, -3.75, .4)] : [start(), hx(150, 1.25, 2.5), hx(196, 1.05, 3.0), hx(244, .55, 3.1), hx(290, -.25, 3.0), hx(332, -1.10, 2.9), hx(12, -1.75, 2.9), hx(52, -2.10, 3.0), V(3.9, -2.9, .8), V(3.86, -3.5, .6)]);
/* the last bit is frayed, like every cut end of yarn */
const run = { L: 1 }, tie = () => { run.L = yarn.shape(way(tall), (u, l, L) => mix(.043, .072, ss(0, 5, l)) * mix(1, 1.25, ss(.30, .05, L - l)), (u, l, L) => .55 * ss(.40, 0, L - l), (u, l, L) => 2.6 * ss(-.1, .5, L - l)).getLength(); };

/* the thread throws a soft shadow on the cone: follow the light from the thread to the yarn */
const sunAt = V(-.5, .62, .6).normalize(), toCone = new THREE.Matrix4(), PT = V(), PL = V(); const castShadow = () => { cast.fill(-99); tilt.updateWorldMatrix(true, false); toCone.copy(tilt.matrixWorld).invert(); const { r0, r1, H } = F.CONE, n = yarn.N, end = yarn.U.uTo.value * n; let lb = -1, ly = 0;
  for (let i = 0; i < n && i < end; i += 3) { const x = yarn.table[i * 4], y = yarn.table[i * 4 + 1] + yarn.group.position.y, z = yarn.table[i * 4 + 2]; let t = 0, ok = true; for (let k = 0; k < 5 && ok; k++) { PT.set(x, y, z).addScaledVector(sunAt, -t); PL.copy(PT).applyMatrix4(toCone); const r = hypot(PL.x, PL.z), face = (PT.x * sunAt.x + PT.z * sunAt.z) / (hypot(PT.x, PT.z) || 1); if (face < .10) { ok = false; break; } t += (r - mix(r0, r1, PL.y / H + .5)) * K / face; if (t > 3 || t < -.2) ok = false; } if (!ok || abs(PL.y) > H / 2 + .8) { lb = -1; continue; }
    const b = floor((Math.atan2(PT.x, PT.z) / TAU + .5) * 48); if (lb >= 0) { const s = Math.sign(b - lb); if (abs(b - lb) < 10) for (let j = lb; j !== b; j += s) cast[j] = mix(ly, PT.y, abs(j - lb) / abs(b - lb)); } cast[b] = PT.y; lb = b; ly = PT.y; } };

/* ---------- loose cotton in the air: this carries most of the parallax. Nothing is placed where it would touch another object ---------- */
reseed(77);
const busy = (x, y, z, r) => { const k = 17 / (17 - z), X = abs(x) * k, W = y * k, q = r * k, side = x * k; if (y > -7 && ((W < -2.2 + q && W > -5.2 && X < 3.2 + q) || (side < -2.4 + q && side > -10.5 && W < 3.1 + q && W > -2.8 - q) || (z > -1.5 && X < 1.7 + q && W < 2.8 + q))) return true;
  return (hypot(x, z) < 2.6 + r && abs(y) < 3 + r) || (hypot(x, z) < 2.9 + r && abs(y - Y.boll) < 2.6 + r) || (abs(x) < 2.6 && y < Y.boll + 5 && y > Y.boll - 4 && z > -1.5) || ROOM.some(([m, w, a, b, d]) => abs(x - m) < w + r && y > a - r && y < b + r && z > d - r); };
const put = (r, ys, zs, xs = 7) => { let x, y, z, n = 0; do { x = rr(-xs, xs); y = rr(...ys); z = rr(...zs); } while (busy(x, y, z, r) && ++n < 200); return { x, y, z }; };
const drift = (i, zs, s, ys, xs) => ({ ...put(s[1], ys, zs, xs), s: mix(...s, pow(rnd(), 2.2)), a: rr(0, 6), b: rr(0, 6), c: rr(0, 6), v: rr(.05, .22) * (i % 2 ? 1 : -1), h: rr(0, 6) });
const nN = small ? 215 : 270, nF = small ? 680 : 840, REACH = [Y.quote - 22, 4.6], near1 = (i, n) => i < n * .09;
const flocks = [F.wisps(nF, (i) => drift(i, [-12, -1.6], [.16, .78], near1(i, nF) ? [-5, 6] : REACH, 9.5)), F.wisps(nN, (i) => drift(i, [.6, 6.4], [.12, .50], near1(i, nN) ? [-4.6, 4.2] : REACH, 6))];
const nC = small ? 84 : 110; flocks.push(F.wisps(nC, (i) => { const s = i % 2 ? 1 : -1, z = rr(7.6, 10.6), y = mix(-4.5, Y.quote - 16, (i + rnd() * .8) / nC); return { x: s * rr(1.02, 1.42), y, z, s: rr(.18, .32) * (Object.values(Y).some((v) => abs(y - v) < 3.6) ? 0 : 1), a: rr(0, 6), b: rr(0, 6), c: rr(0, 6), v: rr(.05, .15) * s, h: rr(0, 6), close: 1 }; }, { blur: 2.4, op: .94 }));
for (const f of flocks) scene.add(f.g); flocks[2].g.renderOrder = 9;
/* a few that sit well around the cone on the first screen */
[[2.25, 2.55, 1.2, .40], [-2.35, -1.05, 1.6, .36], [-1.55, 3.0, .9, .30], [1.95, -.6, 2.4, .26]].forEach(([x, y, z, s], i) => Object.assign(flocks[1].L[i], { x, y, z, s }));
const lint = (() => { const n = small ? 610 : 1000, g = new THREE.BufferGeometry(), pos = [], nor = [], dir = [], bend = [], st = [], id = []; for (let i = 0; i < n; i++) { const p = [rr(-6.5, 6.5), rr(6, Y.quote - 20), rr(-6, 5)], N = V(rr(-1, 1), rr(-.2, 1), rr(0, 1)).normalize(), D = V(rr(-1, 1), rr(-1, 1), rr(-1, 1)).normalize(), B = V(rr(-1, 1), rr(-1, 1), rr(-1, 1)).cross(D).normalize().multiplyScalar(rr(1.1, 2.4)), l = rr(.16, .46), s = rnd(), q = 8; for (let j = 0; j <= q; j++) for (const k of [-1, 1]) { pos.push(...p); nor.push(N.x, N.y, N.z); dir.push(D.x, D.y, D.z); bend.push(B.x, B.y, B.z); st.push(j / q, k, l, s); } for (let j = 0; j < q; j++) { const e = i * (q + 1) * 2 + j * 2; id.push(e, e + 1, e + 2, e + 1, e + 3, e + 2); } } g.setIndex(id); for (const [k, v, s] of [['position', pos, 3], ['normal', nor, 3], ['dir', dir, 3], ['bend', bend, 3], ['st', st, 4]]) g.setAttribute(k, new THREE.Float32BufferAttribute(v, s)); const m = new THREE.Mesh(g, F.hairMat({ width: .0045, op: .8 })); m.frustumCulled = false; m.renderOrder = 3; return m; })(); scene.add(lint);

/* ---------- the process. The first one is built at once, the later ones one after the other while the visitor is still at the top ---------- */
const PLAY = [], show = (o, s, a, b, f = (d) => d / .8, extra) => { scene.add(o.g); PLAY.push({ o, s, a, b, f, extra }); return o; }, stand = (o, y) => { o.g.position.y = y; return o; };
const plant = show(stand(stages.boll(), Y.boll), S.boll, -.62, 1.14, (d) => d / .8 * 1.2, (d) => ({ wide: .86, go: { d, look: aim.y - Y.boll, goal: Y.gin - Y.boll } }));
/* the builders of the later scenes are written step by step (function*). `build` runs a few steps, then lets the page draw its next picture */
let hall, hung = false, end = false; const LINKS = [], LATER = [
  { s: S.press, make: async () => { const m = await import('./harvest.js'); show(stand(await build(m.field(plant.husk)), Y.boll), S.press, -.62, .08, (d) => d, (d) => ({ d, look: aim.y - Y.boll })); await rest(); show(stand(await build(m.gin()), Y.gin), S.press, -.42, .42, (d) => d); await rest();
    /* the bale is made in this scene and opened in the next one. While the press is at work it stands on the same place as the bale and turns with it */
    const b = await build(stages.bale()), p = await build(m.press()); b.body.add(p.g); show(stand(b, Y.bale), S.open, -.94, .54, (d) => d / .8 * 1.36, (d) => (d < -.10 ? m.pressing(d + 1) : null)); PLAY.push({ o: p, s: S.press, a: .06, b: .90, f: (d) => d }); } },
  { s: S.open, make: async () => { show(stand(await build(stages.cleaner(INLET)), Y.clean), S.open, .16, 1.45); } },
  { s: S.card, make: async () => { const m = await import('./card.js'), n = await import('./draw.js'), l = await import('./links.js'); show(stand(await build(m.card()), Y.card), S.card, -.55, .74, (d) => d / CARD); await rest(); const c = await build(n.cans()), ropes = l.toCans(n, c.turns); show(stand(c, Y.cans), S.card, .45, 1.56, (d) => (d - 1) / .8, (d) => (i) => ropes.fill(i, d)); LINKS.push(ropes); } },
  { s: S.draw, make: async () => { const m = await import('./draw.js'), l = await import('./links.js'), r = show(stand(await build(m.rolls()), Y.rolls), S.draw, .12, 1.0); LINKS.push(await build(l.toRolls(r, m))); LINKS.push(l.toFlyer()); } },
  { s: S.rove, make: async () => { const m = await import('./rove.js'); show(stand(await build(m.rove()), Y.rove), S.rove, -.60, 1.0, undefined, () => hung); } },
  { s: S.spin, make: async () => { const m = await import('./spin.js'); show(stand(await build(m.spin()), Y.spin), S.spin, -.62, 1.0, undefined, (d) => (d > .735 ? 1 : 0)); hung = true; } },
  { s: S.wind, make: async () => { const m = await import('./wind.js'), l = await import('./links.js'), s = await import('./spin.js'), u = show(stand(await build(m.wind()), Y.wind), S.wind, -.62, .44, (d) => d / .8 * 2.09); LINKS.push(l.bobbin(s, m)); await rest(); show(stand(await build(m.packing()), Y.pack), S.wind, .26, 1.04, undefined, () => { const c = u.hold(1); return { y: c.y + Y.wind - Y.pack, z: c.z, turn: c.turn }; }); } },
  { s: S.mill, make: async () => { const m = await import('./mill.js'), h = await build(m.hall()); hall = h; show(stand(h, Y.hall), S.mill, -.18, .235, (d) => (d + .1) / .3, () => ({ eye: cam.position, tall })); await rest(); let ball; show(stand(await build(m.stock()), Y.stock), S.mill, .10, .50, (d) => (d - .20) / .16, (d) => ({ under: cam.position.y < Y.hall + h.floor + .1, u: (d - .355) / .10, look: aim.y, goal: ball && ball.home() })); await rest(); ball = show(stand(await build(m.globe()), Y.globe), S.mill, .30, .74, (d) => (d - .42) / .17); await rest(); show(stand(await build(m.tags()), Y.tags), S.mill, .56, 1.0, (d) => (d - .64) / .14); } },
  { s: S.test, make: async () => { const m = await import('./test.js'); show(stand(await build(m.board()), Y.test), S.test, -.52, 1.0); } },
  { s: S.green, make: async () => { const m = await import('./green.js'); show(stand(await build(m.ring()), Y.green), S.green, -.52, 1.0); } },
  ...['yarns', 'carded', 'compact', 'melange'].map((k, i) => ({ s: S[k], make: async () => { const m = await import('./yarns.js'); show(stand(await build(m[['combed', 'carded', 'compact', 'melange'][i]]()), Y[k]), S[k], -.55, 1.0, undefined, (d) => i === 3 && end && d > .8); } })),
  { s: S.quote, make: async () => { const m = await import('./end.js'); show(stand(await build(m.finish()), Y.quote), S.quote, -.55, 9, (d) => d, () => ({ tall, look: aim.y - Y.quote })); end = true; } }];
const sun = new THREE.Group(); sun.add(glow(0xfff1cf, 15, .28), glow(0xffffff, 5.5, .42, 0, 0, .1)); sun.position.set(-2.6, Y.boll + 4.2, -10); scene.add(sun);
const halo = glow(0xffd0a8, 15, .34, 0, .3, -7.5); hero.add(halo);

/* ---------- camera: what to look at, how much must fit, where on the screen it sits ---------- */
let w = 1, h = 1, asp = 1, tall = false, px = 0, py = 0, tx = 0, ty = 0;
/* tall screens: text sits under the object, so find the closest camera that keeps these points between the header and the text */
const probe = new THREE.PerspectiveCamera(30, 1, 1, 200), PV = V();
const fit = (t, low, y, lift, pts, lx = 0, from = site.head(), edge = .95, dx = 0) => { low = max(low, from + 150); let lo = 3, hi = 60, c = 0; probe.aspect = asp; probe.updateProjectionMatrix();
  for (let i = 0; i < 24; i++) { const need = (lo + hi) / 2; probe.position.set(0, y + lift, need * 1.866); probe.lookAt(0, y, 0); probe.updateMatrixWorld(); let x = 0, u = -9, d = 9; for (const [a, b, e] of pts) { PV.set(a, y + b, e).project(probe); x = max(x, abs(PV.x + 2 * dx)); u = max(u, PV.y); d = min(d, PV.y); } if ((u - d) / 2 * h <= low - from && x <= edge) { hi = need; c = (u + d) / 2; } else lo = need; }
  return [t, y, hi, 0, lift, dx, (1 - c) / 2 - (from + low) / 2 / h, lx]; };
let view, seen = -1, wide = 1;
/* the picture is drawn at the full sharpness of the screen, also while scrolling. Only a device that cannot keep up takes a step down: [sharpness, share of the loose tufts] */
const EASE = [[1, 1], [.82, 1], [.68, .6], [.58, .35], [.5, .2]]; let step = 0;
const best = () => max(1, EASE[step][0] * min(max(devicePixelRatio || 1, 1.75), 3, sqrt((small ? 4.2e6 : 8.2e6) / (w * h))));
const size = () => { w = innerWidth; h = canvas.clientHeight || innerHeight; asp = w / h; const was = tall; tall = asp < 1; if (was !== tall || run.L === 1) tie(); seen = site.stamp(); wide = max(.56, asp); view = tall ? TALL(fit, h) : LAND(); const r = best(); R.setPixelRatio(r); R.setSize(w, h, false); F.pixel.value = 2 * Math.tan(15 * PI / 180) / (h * r); hang(); };
const aim = V(); let dist = 16, slide = 0; const shot = (T) => { const [a, b, u] = lane(view, T), m = (i) => mix(a[i], b[i], u), need = max(m(2), m(3) / asp); dist = need * 1.866; cam.aspect = asp; const lx = m(7); cam.position.set(lx + px * .75, m(1) + m(4) + py * .4, dist); aim.set(lx + px * .1, m(1), 0); cam.lookAt(aim); slide = m(5); cam.setViewOffset(w, h, -slide * w, m(6) * h, w, h); DOME[12] = .5 + slide; DOME[13] = .52 + m(6); };

/* tufts float just behind the corners of every glass panel, so there is always something for the glass to frost. They stay away while the camera is on its way to another place, or they would pass in front of the machines */
const soft = F.wisps(60, () => ({})); let cushions = []; scene.add(soft.g); const hang = () => { cushions = []; reseed(301); for (const p of site.panels()) { const mid = p.at + .8 * clamp((max(p.r[1], 0) + min(p.r[2], 1)) / 2, .05, .75); shot(mid); cam.updateMatrixWorld();
  for (const [u, v, dx, dy, r, z] of [[1, 0, -26, 4, 44, -1.0], [0, 1, 24, -28, 54, .4], [1, 1, -100, 14, 26, -.4]]) { const k = small ? .85 : 1, x = p.x + u * p.w + dx * k, y = p.y + v * p.h + dy * k, q = V(x / w * 2 - 1, 1 - y / h * 2, .5).unproject(cam).sub(cam.position).normalize(), d = (z - cam.position.z) / q.z, m = V().copy(cam.position).addScaledVector(q, d); cushions.push({ x: m.x, y: m.y, z: m.z, s: r * k * d * .5359 / h * 1.15, c: rr(0, 6), h: rr(0, 6), y0: aim.y, a: p.at + .8 * p.r[0] - .35, b: p.at + .8 * min(p.r[3], 1.25) + .15 }); } } };

/* ---------- one frame ---------- */
/* until the visitor scrolls, the camera stands exactly where the page is, also when the page gets its size late, such as in a frame */
const born = performance.now(), top0 = scrollY; let T = site.where(), last = born, fresh = true;
const draw = (now) => {
  /* some browsers hand over a time from before the last picture. Counting backwards would throw the camera far away */
  const dt = clamp((now - last) / 1000, 0, .05); last = now; const t = time.value = (now - born) / 1000, k = calm ? 1 : 1 - exp(-dt * 6.5), goal = site.where(); fresh = fresh && scrollY === top0; T += (goal - T) * (fresh ? 1 : k); if (abs(goal - T) > 2.2) T = goal - Math.sign(goal - T) * 2.2; px += (tx - px) * (1 - exp(-dt * 4)); py += (ty - py) * (1 - exp(-dt * 4));
  const live = calm ? 0 : t, q = (a, b) => T > a && T < b, up = calm ? 1 : ss(0, 2.8, t);
  if (touch && !calm) { tx = .42 * sin(live * .45); ty = .3 * cos(live * .37); }
  if (seen !== site.stamp()) size();
  shot(T); { const [a, b, u] = lane(SKY, T), c = [1, 2, 3].map((n) => [0, 1, 2].map((i) => mix(a[n][i], b[n][i], u))); DOME.set([...c[0], asp, ...c[2], T, ...c[1], t]); DOME[14] = 1 / canvas.width; DOME[15] = 1 / canvas.height; air(c[0], c[2], c[1], dist); scene.fog.near = dist + 1; scene.fog.far = dist + 42;
    /* on the way down into the mill the rows come out of the dark, the nearest ones first */
    const m = T - S.mill, veil = ss(-.23, -.18, m) * (1 - ss(-.17, -.04, m)); if (veil) { mood.uFar.value.y = dist + mix(24, 5, veil); mood.uFar.value.z = mix(.62, 1, veil); scene.fog.far = dist + mix(42, 6, veil); } }
  key.position.set(aim.x - 5, cam.position.y + 6, 9); key.target.position.copy(aim); rim.position.set(aim.x + 6, aim.y + 3, -7); rim.target.position.copy(aim);

  const wound = ss(.05, .60, T);
  if (hero.visible = q(-1, 1.02)) { const p = ss(0, .8, T), out = ss(.30, 1.0, T);
    main.scale.setScalar(K); main.position.set(0, .05 * sin(live * 1.1) + (1 - ss(.0, .75, up)) * 5.4, 0); tilt.rotation.set(TILT[0] + py * .05 + .55 * p, 0, TILT[2] + .015 * sin(live * .8)); cone.rotation.y = -.6 + px * .25 - live * .22 - wound * run.L / 1.45 - p * 1.5 + (1 - up) * -5;
    others.forEach(({ h: o, g, i }) => { const P = tall ? [[-2.5, 2.75, -5.2, 1.25, .5, .35], [2.75, 1.25, -7.2, 1.35, -.4, -.5], [2.1, 4.4, -11, 1.3, .7, .3], [-3.4, -1.2, -9.5, 1.3, -.3, -.4]][i] : [[-2.35, 3.0, -4.6, 1.3, .5, .4], [3.7, 1.9, -5.0, 1.3, -.4, -.5], [3.5, -1.8, -7.5, 1.25, .7, .3], [-3.9, -2.75, -7.0, 1.3, -.3, -.4]][i], side = Math.sign(P[0]); o.position.set(P[0] + side * ((1 - up) * 4 + out * 2.2), P[1] + .10 * sin(live * .7 + i * 2) + out * 1.6, P[2]); o.scale.setScalar(P[3]); o.rotation.set(P[4] + .06 * sin(live * .5 + i) + p * .5, 0, P[5] + .05 * sin(live * .6 + i * 2)); g.rotation.y = live * .15 * (i % 2 ? 1 : -1) + i + T * 1.4; });
    halo.material.opacity = .34 * (1 - out); castShadow(); }
  /* the thread runs in when the page opens. As the page scrolls the cone turns and winds it up */
  if (yarn.group.visible = wound < 1) { yarn.U.uTo.value = max(.002, ss(.34, 1, up) * (1 - wound)); yarn.U.uRun.value = -live * .32 - wound * run.L; yarn.group.position.y = .05 * sin(live * 1.1); }

  for (const f of flocks) { f.L.forEach((n, i) => abs(n.y - aim.y) < 17 && f.set(i, n.close ? cam.position.x + (n.x * wide - 2 * slide * asp) * (dist - n.z) * .268 : n.x, n.y + .14 * sin(live * .6 + n.h), n.z, n.a + live * n.v + T * .8, n.b + live * n.v * .7, n.c, n.s)); f.done(); }
  cushions.forEach((d, i) => soft.set(i, d.x, d.y + .15 * d.s * sin(live * .9 + d.h), d.z, live * .12, live * .3 + d.h, d.c, d.s * ss(d.a, d.a + .1, T) * ss(d.b, d.b - .1, T) * ss(1.9, .9, abs(aim.y - d.y0)))); soft.done();
  lint.position.y = .3 * sin(live * .11); lint.rotation.y = px * .03; 

  if (hall) hall.above(cam.position.y - Y.hall);
  for (const { o, s, a, b, f, extra } of PLAY) { const d = T - s; if (o.g.visible = d > a && d < b) o.draw(f(d), live, px, py, extra && extra(d)); }
  for (const l of LINKS) { const on = !l.g || q(l.from, l.to); if (l.g) l.g.visible = on; if (on) l.draw(T, live, aim.y); }
  sun.visible = q(S.boll - .5, S.boll + .95);
  R.clear(); R.render(back, bcam); R.render(scene, cam);
};

/* ---------- pointer ---------- */
addEventListener('pointermove', (e) => { if (e.pointerType !== 'touch') { tx = e.clientX / w * 2 - 1; ty = -(e.clientY / h * 2 - 1); } }, { passive: true });

/* ---------- go ---------- */
addEventListener('resize', size); size();
{ const was = []; scene.traverse((o) => { was.push([o, o.frustumCulled, o.visible]); o.frustumCulled = false; o.visible = true; }); shot(0); R.render(scene, cam); was.forEach(([o, f, v]) => { o.frustumCulled = f; o.visible = v; }); }
/* a phone can take the graphics chip away while another app is open. When it gives it back, every picture is drawn again. If it does not, the page goes on with still pictures */
let on = true, gone = 0; document.addEventListener('visibilitychange', () => { on = !document.hidden && gone >= 0; if (on) { last = performance.now(); requestAnimationFrame(loop); } });
canvas.addEventListener('webglcontextlost', () => { gone = 1; }); canvas.addEventListener('webglcontextrestored', () => { if (gone < 0) return; gone = 0; for (const f of AGAIN) f(); size(); });
/* step by step down until it runs smoothly. If two steps change nothing, the device holds the page back by itself, to save its battery, and everything comes back */
let slow = 16, before = 0, bad = 0, count = 0, settled = false; const ease = (n) => { step = n; size(); for (const f of flocks) f.only(floor(f.n * EASE[n][1])); };
const pace = (gap) => { const all = canvas.dataset.all; slow = slow * .92 + min(gap, 100) * .08; if (slow < (all ? 24 : 34)) { bad = count = 0; return; }
  bad += gap; if (++count < 8 || bad < (all ? 1500 : 3000)) return; const mean = bad / count; if (!step) before = mean; const same = step === 2 && mean > before * .9; settled = same || step === 4; if (!settled) ease(step + 1); else if (same) ease(0); slow = 16; bad = count = 0; };
const loop = (now) => { if (!on) return; if (gone) { last = now; if (++gone > 240) { on = false; gone = -1; site.flat(true); return; } } else { if (!settled) pace(max(0, now - last)); draw(now); } requestAnimationFrame(loop); };
/* the later scenes: the nearest one first, in small steps, and not while the page is moving, unless a scene is needed soon */
let soon = 0, spot = 0; const pause = (ms) => new Promise((r) => setTimeout(r, ms));
const rest = async () => { await new Promise((r) => { if (on) requestAnimationFrame(() => setTimeout(r)); else setTimeout(r, 200); }); while (soon - T > 1.5 && scrollY !== spot) { spot = scrollY; await pause(160); } spot = scrollY; };
const build = async (steps) => { let t = performance.now(), r; while (!(r = steps.next()).done) if (performance.now() - t > 5) { await rest(); t = performance.now(); } await rest(); return r.value; };
/* send a new scene to the graphics chip before it is needed: draw it piece by piece where nobody sees it */
const tiny = new THREE.WebGLRenderTarget(8, 8), warm = function* (o) { const L = [], all = []; o.traverse((e) => { L.push([e, e.frustumCulled, e.visible]); if (e.isMesh || e.isSprite || e.isLine) all.push(e); });
  for (const m of all) { for (const [e] of L) { e.visible = !(e.isMesh || e.isSprite || e.isLine) || e === m; e.frustumCulled = false; } const kept = scene.children.map((e) => e.visible); for (const e of scene.children) e.visible = e === o || !!e.isLight; R.setRenderTarget(tiny); R.render(scene, cam); R.setRenderTarget(null); scene.children.forEach((e, i) => { e.visible = kept[i]; }); for (const [e, f, v] of L) { e.visible = v; e.frustumCulled = f; } yield; } };
const prepare = async () => { const todo = LATER.slice(), old = new Set(scene.children); while (todo.length) { todo.sort((a, b) => abs(a.s + .5 - T) - abs(b.s + .5 - T)); const n = todo.shift(); soon = n.s; await rest();
    try { await n.make(); for (const l of LINKS) if (l.g && !l.g.parent) scene.add(l.g); for (const o of scene.children.filter((e) => !old.has(e))) { old.add(o); await Promise.race([R.compileAsync(o, cam, scene), pause(5000)]); await build(warm(o)); } } catch (e) { console.warn(e); } canvas.dataset.built = `${canvas.dataset.built || ''} ${n.s} `; } canvas.dataset.all = 1; };
draw(performance.now()); site.ready(); canvas.dataset.tris = R.info.render.triangles; canvas.dataset.ms = Math.round(performance.now()); requestAnimationFrame(loop); prepare();
