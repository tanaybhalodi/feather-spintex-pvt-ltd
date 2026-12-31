// Where every scene stands, which colors it has and how the camera looks at it. To move a scene, change its number here.
import { THREE, site, V, max, abs, hex } from './kit.js';

/* S = place in the scroll (whole numbers), Y = height in the world. The page travels down */
export const S = site.at, Y = { hero: 0, boll: -17, gin: -33.5, bale: -44.5, clean: -58, card: -74.5, cans: -90, rolls: -102.5, rove: -117, spin: -134.5, wind: -150, pack: -162.5, hall: -182.5, stock: -197, globe: -207.5, tags: -218, test: -232.5, green: -247.5, yarns: -263.5, carded: -276.5, compact: -289.5, melange: -302.5, quote: -318.5 };

/* the card works in the first part of its scene, up to this place. Then the eye follows the rope down to the cans */
export const CARD = .52;

/* where the glass pipe from the blow room meets the chute of the card */
export const INLET = V(-5.29, 2.80, 0).applyEuler(new THREE.Euler(.05, .40, 0)).add(V(0, Y.card - Y.clean, 0));

/* background: [scroll, middle of the light, edges, color between them] */
export const SKY = [[0, 0xffb691, 0x7a2716, 0xd96f49], [.78, 0xffb691, 0x7a2716, 0xd96f49], [.90, 0xffd9b8, 0x6a5a78, 0xd9a08a],
  [S.boll - .06, 0xe9f6ff, 0x2566a6, 0x86c0ea], [S.boll + .80, 0xe2f2ff, 0x1f5c9c, 0x78b6e6], [S.press + .16, 0xd3eafb, 0x1b569a, 0x6caee3], [S.press + .62, 0xb9dcf8, 0x174c8a, 0x5a9cd9], [S.press + .80, 0x9ccaf2, 0x133f78, 0x4688ca],
  [S.open - .08, 0x5b9bdc, 0x0c2247, 0x265a9c], [S.open + .80, 0x4c8ad0, 0x091a38, 0x1f4c88],
  [S.card - .07, 0xffebc0, 0xbc6413, 0xf6b45c], [S.card + .78, 0xffe6b0, 0xb0590f, 0xf0a748], [S.card + .87, 0xfff8e6, 0xa8946a, 0xeaddb8],
  [S.draw - .06, 0xc9ecec, 0x0f4350, 0x4f9aa6], [S.draw + .80, 0xb9e2e6, 0x0b3744, 0x418a98],
  [S.rove - .06, 0xffc0a0, 0x7c2513, 0xdb6a43], [S.rove + .80, 0xffb08c, 0x6c1f10, 0xcf5d38],
  [S.spin - .06, 0x6aa6f0, 0x0a1f4c, 0x275fb4], [S.spin + .80, 0x5a96e6, 0x08183c, 0x2052a2],
  [S.wind - .06, 0xeaf7ff, 0x2a6cae, 0x8cc6ee], [S.wind + .80, 0xe2f3ff, 0x235f9e, 0x7dbbe8],
  [S.mill - .11, 0x5d6a80, 0x0b0e16, 0x28303f], [S.mill - .05, 0x9d959a, 0x0b0e14, 0x363a44], [S.mill + .17, 0x9d959a, 0x0b0e14, 0x363a44], [S.mill + .25, 0x6d6a6e, 0x0b0e14, 0x2d313b], [S.mill + .46, 0x55709c, 0x090e19, 0x24314a], [S.mill + .80, 0x6b6a72, 0x0b0e14, 0x2b303b],
  [S.test - .06, 0xffffff, 0xc4ab86, 0xf1e7d7], [S.test + .80, 0xfffdf8, 0xbca27b, 0xecdfcb],
  [S.green - .06, 0xd6ec9e, 0x0e3d26, 0x56a05a], [S.green + .80, 0xc9e48f, 0x0b3520, 0x4a9350],
  [S.yarns - .06, 0x6f9cf6, 0x0a1a52, 0x2752b8], [S.yarns + .80, 0x6592f0, 0x08164a, 0x214aa8],
  [S.carded - .06, 0xffffff, 0xcfae80, 0xf8ecd8], [S.carded + .80, 0xfffdf8, 0xc9a676, 0xf5e6ce],
  [S.compact - .06, 0xaeeaea, 0x06303a, 0x258592], [S.compact + .80, 0xa2e2e4, 0x052a34, 0x1f7885],
  [S.melange - .06, 0xffeeb2, 0xb0690a, 0xf4bb42], [S.melange + .80, 0xffe9a4, 0xa86108, 0xeeb038],
  [S.quote - .04, 0xffb691, 0x7a2716, 0xd96f49], [S.quote + 1, 0xffab85, 0x6e2010, 0xcf6540]].map(([t, a, b, m]) => [t, hex(a), hex(b), hex(m)]);

/* wide screens, the text stands beside the object:
   [scroll, look at this height, height to fit, width to fit, camera above it by, shift right, shift up, look at this x] */
export const LAND = () => [
  [0, 0, 8.2, 13.6, .9, .20, .0, 0], [.8, -1.2, 7.4, 12, 1.2, .16, 0, 0],
  [S.boll - .1, Y.boll + .3, 7.6, 12.6, 1.6, .20, 0, 0], [S.boll + .36, Y.boll - .1, 7.0, 11.8, 1.3, .20, 0, 0], [S.boll + .72, Y.boll + .3, 7.8, 13.0, 1.1, .20, 0, 0],
  [S.press - .04, Y.gin + 1.3, 8.8, 14.6, 1.9, -.20, 0, 0], [S.press + .06, Y.gin + .3, 7.8, 13.2, 1.5, -.20, 0, 0], [S.press + .15, Y.gin + .1, 7.6, 13.0, 1.3, -.20, 0, 0], [S.press + .275, Y.bale + 1.0, 8.4, 14.2, 2.0, -.20, 0, 0], [S.press + .62, Y.bale + 1.0, 8.2, 14.0, 1.9, -.20, 0, 0], [S.press + .70, Y.bale + .4, 7.2, 12.4, 2.2, -.20, 0, 0],
  [S.open - .06, Y.bale + .6, 7.6, 12.8, 2.6, -.20, 0, 0], [S.open + .365, Y.bale + .7, 8.2, 13.6, 2.2, -.20, 0, 0], [S.open + .50, Y.clean + .2, 9.2, 15, 1.6, -.20, 0, 0], [S.open + .80, Y.clean - .2, 8.8, 14.4, 1.1, -.20, 0, 0],
  [S.card - .07, Y.card + .15, 7.4, 13.2, 1.7, .20, 0, -2.5], [S.card + .16, Y.card, 7.0, 12.6, 1.4, .20, 0, -2.4], [S.card + .36, Y.card - .8, 6.0, 10.8, 1.1, .20, 0, -.35], [S.card + CARD, Y.card - 1.0, 5.6, 10.2, 1.0, .20, 0, -.30], [S.card + .645, Y.cans + .3, 7.4, 13.2, 1.6, .20, 0, 0], [S.card + .80, Y.cans + .2, 7.2, 12.8, 1.6, .20, 0, 0],
  [S.draw - .06, Y.cans + .2, 7.4, 13.2, 1.6, -.20, 0, 0], [S.draw + .26, Y.cans + .3, 7.4, 13.2, 1.4, -.20, 0, 0], [S.draw + .42, Y.rolls + .1, 7.6, 12.6, 1.2, -.20, 0, 0], [S.draw + .80, Y.rolls - .2, 7.2, 12, .8, -.20, 0, 0],
  [S.rove - .06, Y.rove + .5, 7.0, 12.6, 1.2, .20, 0, 0], [S.rove + .5, Y.rove + .3, 6.4, 11.6, .9, .20, 0, 0], [S.rove + .80, Y.rove - .4, 6.8, 12.2, .8, .20, 0, 0],
  [S.spin - .06, Y.spin + 5.4, 7.6, 13, .9, -.18, 0, 0], [S.spin + .12, Y.spin + 4.2, 6.4, 11.4, .9, -.18, 0, 0], [S.spin + .34, Y.spin - .1, 6.8, 12, .8, -.18, 0, 0], [S.spin + .80, Y.spin - .3, 6.6, 11.8, .9, -.18, 0, 0],
  [S.wind - .06, Y.wind - .6, 6.6, 11.8, .9, .20, 0, 0], [S.wind + .07, Y.wind - .4, 5.0, 9.0, .8, .20, 0, 0], [S.wind + .20, Y.wind + .2, 7.4, 13, .9, .20, 0, 0], [S.wind + .28, Y.wind + .3, 7.4, 13, .9, .20, 0, 0], [S.wind + .42, Y.pack + 1.0, 8.0, 13.8, 1.2, .20, 0, 0], [S.wind + .54, Y.pack + .8, 8.0, 13.8, 1.2, .20, 0, 0], [S.wind + .68, Y.pack - .5, 7.8, 13.6, 1.2, .20, 0, 0], [S.wind + .80, Y.pack - .8, 7.0, 12.6, 1.2, .20, 0, 0],
  [S.mill - .06, Y.hall + 1.6, 7.6, 0, 2.6, .18, 0, 0], [S.mill + .02, Y.hall - .1, 7.6, 0, 1.0, .18, 0, 0], [S.mill + .17, Y.hall - .15, 7.4, 0, .7, .18, 0, 0], [S.mill + .27, Y.stock, 7.6, 13, 1.6, .20, 0, 0], [S.mill + .36, Y.stock + .1, 7.4, 12.6, 1.4, .20, 0, 0], [S.mill + .46, Y.globe, 7.0, 12.4, .8, .20, 0, 0], [S.mill + .57, Y.globe, 6.6, 11.8, .6, .20, 0, 0], [S.mill + .67, Y.tags + .1, 6.4, 11.6, .8, .20, 0, 0], [S.mill + .80, Y.tags + .1, 6.0, 11.0, .8, .20, 0, 0],
  [S.test - .06, Y.test + .2, 7.4, 12.8, 1.0, -.20, 0, 0], [S.test + .38, Y.test + .1, 7.0, 12.2, .8, -.20, 0, 0], [S.test + .80, Y.test + .1, 6.6, 11.6, .7, -.20, 0, 0],
  [S.green - .06, Y.green + .2, 7.4, 12.8, 1.8, .20, 0, 0], [S.green + .80, Y.green + .1, 7.2, 12.4, 1.6, .20, 0, 0],
  ...[['yarns', -1], ['carded', 1], ['compact', -1], ['melange', 1]].flatMap(([k, d]) => [[S[k] - .06, Y[k] + .2, 7.4, 12.8, 1.0, .20 * d, 0, 0], [S[k] + .80, Y[k] - .2, 6.8, 11.8, .8, .20 * d, 0, 0]]),
  [S.quote, Y.quote, 8.2, 14.4, 1, -.20, .02, 0], [S.quote + 1, Y.quote - 5 * site.free(), 8.2, 14.4, 1, -.20, .02, 0]];

/* tall screens, the text stands under the object: fit() finds the closest camera that keeps the given points [x, y, z] between the header and the text.
   fit(scroll, top of the text, look at this height, camera above it by, points, look at this x) */
export const TALL = (fit, h) => { const L = (id, i = 0) => site.low(id, i) - 10, at = (id, d, y, lift, pts, x = 0) => fit(S[id] + d, L(id), y, lift, pts, x);
  const open = [[2.45, .2, .6], [-2.45, .2, .6], [0, 2.1, 0], [0, -1.5, .8]], shut = [[2.0, .2, .6], [-2.0, .2, .6], [0, 1.9, 0], [0, -1.7, .8]], picked = [[2.45, .2, .6], [-2.45, .2, .6], [0, 2.95, 0], [0, -1.2, .8]], mouth = [[2.2, 0, .8], [-2.2, 0, .8], [0, 4.5, 0], [0, -1.6, .8]], rolled = [[2.2, 0, .8], [-2.2, 0, .8], [0, 2.95, 0], [0, -2.45, .7]], stack = [[2.15, 0, 1.4], [-2.15, 0, 1.4], [0, 2.85, 0], [0, -1.7, 1.2]], block = [[2.05, 0, 1.4], [-2.05, 0, 1.4], [0, 1.9, 0], [0, -1.75, 1.2]], torn = [[2.25, 0, 1.4], [-2.25, 0, 1.4], [0, 2.9, 0], [0, -1.9, 1.2]], mill = [[2.55, -2.6, 1.2], [-2.55, -2.6, 1.2], [0, 3.15, 0], [0, -3.25, 1.2]], stand = [[2.92, 0, 0], [-2.92, 0, 0], [0, 2.62, 0], [0, -2.62, .3]];
  const side = [[2.55, -2.2, 0], [-2.75, 1, 2], [0, 2.45, .6], [0, -2.55, 1.6]], front = [[1.42, 0, 0], [-1.72, 0, -.8], [0, 2.0, -2], [0, -2.1, 0]], cans = [[2.95, -1, 1.2], [-2.95, -1, 1.2], [0, 2.2, 0], [0, -2.25, 1]], rolls = [[2.12, 0, .3], [-2.12, 0, .3], [0, 2.75, 0], [0, -3.2, 0]], fork = [[2.05, 0, .6], [-2.05, 0, .6], [0, 3.0, 0], [0, -2.15, .5]];
  const draft = [[2.2, 0, 0], [-2.2, 0, 0], [0, 2.6, -1], [0, -2.0, 0]], ringf = [[2.1, 0, .3], [-2.1, 0, .3], [0, 2.55, 0], [0, -2.55, .5]], bob = [[1.35, 0, .5], [-1.35, 0, .5], [0, 2.05, .4], [0, -1.95, .5]], cone = [[1.9, 0, .4], [-1.9, 0, .4], [0, 3.62, 0], [0, -2.62, .8]], hood = [[2.35, 0, 1], [-2.35, 0, 1], [0, 2.55, 1.6], [0, -1.75, 1.3]], box = [[2.65, 0, 1], [-2.65, 0, 1], [0, 2.4, 0], [0, -2.2, 1]], lid = [[2.05, 0, 1], [-2.05, 0, 1], [0, 1.6, 0], [0, -2.0, 1]];
  const aisle = [[1.1, 0, 0], [-1.1, 0, 0], [0, 1.85, 0], [0, -1.85, 0]], pile = [[2.15, 0, 1.4], [-2.15, 0, 1.4], [0, 2.4, 0], [0, -2.25, 1.4]], ball = [[2.15, 0, 0], [-2.15, 0, 0], [0, 2.25, 0], [0, -2.05, 0]], three = [[2.05, 0, 0], [-2.05, 0, 0], [0, 1.75, 0], [0, -1.55, .9]], desk = [[1.75, 0, .4], [-1.98, 0, .1], [0, 2.25, 0], [0, -2.1, .4]], turn = [[2.3, 0, 0], [-2.3, 0, 0], [0, 1.95, 1.6], [0, -1.35, 2.2]], one = [[1.9, 0, .4], [-1.9, 0, .4], [0, 2.3, 0], [0, -2.2, .4]];
  /* the last scene: the cones stand above the form and move up with it, so it never covers them */
  const last = fit(S.quote, h * .62 - 16, Y.quote, 1.1, stand);
  return [fit(0, L('home'), 0, .9, [[2.35, 0, 0], [-2.35, 0, 0], [0, 2.45, 0], [0, -2.55, 1.8]]), fit(.8, h * .84, -.9, 1.3, [[2.2, 0, 0], [-2.2, 0, 0], [0, 3.2, 0], [0, -2.2, 1.8]]),
    at('boll', -.1, Y.boll, 1.6, shut), at('boll', .20, Y.boll, 1.5, open), at('boll', .40, Y.boll, 1.3, open), at('boll', .72, Y.boll + .3, 1.1, picked),
    at('press', -.04, Y.gin + 1.2, 1.9, mouth), at('press', .06, Y.gin + .2, 1.5, rolled), at('press', .15, Y.gin + .1, 1.3, rolled), at('press', .275, Y.bale + .6, 2.0, stack), at('press', .62, Y.bale + .6, 1.9, stack), at('press', .70, Y.bale, 2.2, block),
    at('open', -.06, Y.bale, 2.8, block), at('open', .12, Y.bale, 2.4, block), at('open', .34, Y.bale, 2.0, torn), at('open', .49, Y.clean, 1.8, mill), at('open', .80, Y.clean, 1.2, mill),
    at('card', -.07, Y.card, 1.7, side, -2.42), at('card', .16, Y.card, 1.4, side, -2.38), at('card', .36, Y.card - 1.0, 1.1, front, -.30), at('card', CARD, Y.card - 1.0, 1.0, front, -.26), at('card', .645, Y.cans, 1.6, cans), at('card', .80, Y.cans, 1.6, cans),
    at('draw', -.06, Y.cans, 1.6, cans), at('draw', .24, Y.cans, 1.4, cans), at('draw', .42, Y.rolls, 1.2, rolls), at('draw', .80, Y.rolls, .8, rolls),
    at('rove', -.06, Y.rove, 1.2, fork), at('rove', .5, Y.rove, .9, fork), at('rove', .80, Y.rove - .5, .8, fork),
    at('spin', -.06, Y.spin + 5.2, .9, draft), at('spin', .12, Y.spin + 4.2, .9, draft), at('spin', .34, Y.spin, .8, ringf), at('spin', .80, Y.spin, .9, ringf),
    at('wind', -.06, Y.wind - .6, .9, bob), at('wind', .07, Y.wind - .5, .8, bob), at('wind', .20, Y.wind, .9, cone), at('wind', .28, Y.wind, .9, cone), at('wind', .42, Y.pack + .5, 1.2, hood), at('wind', .54, Y.pack + .5, 1.2, hood), at('wind', .68, Y.pack - .7, 1.2, box), at('wind', .80, Y.pack - .8, 1.2, lid),
    at('mill', -.06, Y.hall + .8, 3.0, aisle), at('mill', .02, Y.hall - .3, 1.0, aisle), at('mill', .17, Y.hall - .35, .7, aisle), at('mill', .27, Y.stock, 1.8, pile), at('mill', .36, Y.stock, 1.6, pile), at('mill', .46, Y.globe, .8, ball), at('mill', .57, Y.globe, .6, ball), at('mill', .67, Y.tags, .8, three), at('mill', .80, Y.tags, .8, three),
    at('test', -.06, Y.test, 1.0, desk), at('test', .38, Y.test, .8, desk), at('test', .80, Y.test, .7, desk),
    at('green', -.06, Y.green, 1.9, turn), at('green', .80, Y.green, 1.7, turn),
    ...['yarns', 'carded', 'compact', 'melange'].flatMap((k) => [at(k, -.06, Y[k], 1.0, one), at(k, .80, Y[k] - .1, .8, one)]),
    last, [S.quote + 1, Y.quote - last[2] * site.free(), ...last.slice(2)]]; };

/* room that belongs to the objects. No loose cotton is placed in it: [middle x, half its width, from, to, how far behind the object it stays free] */
export const ROOM = [[0, 3.0, Y.boll - 14, Y.boll - 2.6, -5.5], [0, 2.9, Y.gin - 3.4, Y.gin + 5, -3], [0, 2.8, Y.bale + 7, Y.gin - 3.4, -1.5], [0, 3.8, Y.bale - 3, Y.bale + 7.5, -4], [0, 4.2, Y.clean - 5, Y.clean + 5.5, -3], [-3.6, 2.0, Y.card + 2.4, Y.clean - 5, 0], [-2.4, 4.2, Y.card - 3.4, Y.card + 3.2, -4], [0, 4.4, Y.cans - 2.6, Y.cans + 4.6, -3], [0, 2.4, Y.rolls + 3, Y.cans - 2.6, -1], [0, 3.4, Y.rolls - 3.6, Y.rolls + 3.2, -3], [0, 9, Y.rove - 6, Y.rove + 3.6, -4.4], [0, 9, Y.spin - 3.4, Y.spin + 8.6, -3.4], [0, 1.7, Y.wind + 3.8, Y.spin - 3.4, -1], [0, 3.2, Y.wind - 3, Y.wind + 3.8, -3], [0, 3.6, Y.pack - 3.6, Y.pack + 4.6, -4], [0, 99, Y.hall - 9.5, Y.hall + 5.6, -99], [0, 2.8, Y.stock - 3, Y.stock + 10, -2.4], [0, 3.0, Y.globe - 3, Y.globe + 3, -3], [0, 2.5, Y.tags - 2.2, Y.tags + 9, -1.6], [0, 2.6, Y.test - 3, Y.test + 4, -3], [0, 3.6, Y.green - 3, Y.green + 3.4, -3.6],
  ...['yarns', 'carded', 'compact', 'melange'].map((k) => [0, 3.8, Y[k] - 4, Y[k] + 6, -4.5]), [0, 3.6, Y.quote - 3.4, Y.quote + 4.2, -4]];
