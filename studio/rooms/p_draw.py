"""DRAWING as a photo: full cans of sliver in front, the draw frame behind them, a long hall with low sun."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from real import *
from detail import *
start(4, exposure=.35)
W2, DEEP, HI = 7.5, 34., 5.2          # half width, length and height of the hall
panel = paint('panel', '#cfd6dc', .38); panel2 = paint('panel2', '#b9c3cc', .4); blue = paint('hood', '#1c4d9c', .26, .06, .6); dark = paint('dark', '#23272d', .5, .4); rail = metal('rail', '#b7bbc0', .3); chrome = metal('chrome', '#d9dbdd', .12); white = paint('white', '#dfe3e4', .45, .5)
can_m = worn('can', '#d9cfb9'); band_r = plastic('bandr', '#b5262b', .4); band_b = plastic('bandb', '#1f4fa3', .4); rubber = plastic('rubber', '#15171a', .75, .3); sl = sliver_mat(col=(.95, .905, .81)); dyed = sliver_mat('dyed', (.56, .175, .085)); red = paint('red', '#b3261e', .35, .15, .4); steelbox = paint('steelbox', '#aeb7bd', .42, .3); yellow = paint('yellow', '#e0a80f', .4, .1); paper = plastic('paper', '#eceae2', .6)

# ---------------------------------------------------------------- hall
on('bg')
fl = floor_mat(); box('floorslab', (0, DEEP / 2 - 6, -.05), (W2 * 2, DEEP + 12, .1), fl, 'x', 0)
wall = plaster('wall', '#c9ccca'); lower = plaster('dado', '#8f9a9c')
box('wl', (-W2 - .1, DEEP / 2 - 6, HI / 2), (.2, DEEP + 12, HI), wall, 'x', 0); box('dl', (-W2 + .005, DEEP / 2 - 6, .6), (.02, DEEP + 12, 1.2), lower, 'x', 0); box('back', (0, DEEP - .1, HI / 2), (W2 * 2, .2, HI), wall, 'x', 0)
# right wall with a band of windows: piers, sill, lintel
sill, head = 1.5, 4.1; bay = 3.4; frame = paint('frame', '#e8ebea', .4, .3)
box('sill', (W2 + .1, DEEP / 2 - 6, sill / 2), (.24, DEEP + 12, sill), wall, 'x', 0); box('lintel', (W2 + .1, DEEP / 2 - 6, (HI + head) / 2), (.24, DEEP + 12, HI - head), wall, 'x', 0); box('dr', (W2 - .02, DEEP / 2 - 6, .6), (.02, DEEP + 12, 1.2), lower, 'x', 0)
y = -8.
while y < DEEP:
    box('pier', (W2 + .1, y, (sill + head) / 2), (.24, .7, head - sill), wall, 'x', 0)
    for i in range(1, 4): box('mull', (W2 + .1, y + .35 + i * (bay - .7) / 4, (sill + head) / 2), (.07, .06, head - sill), frame, 'x', 0)
    for z in (sill + (head - sill) / 3, sill + 2 * (head - sill) / 3): box('bar', (W2 + .1, y + bay / 2, z), (.06, bay - .7, .05), frame, 'x', 0)
    y += bay
# ceiling: panels between beams, lamps, big air ducts
ceil = paint('ceil', '#c3c8c8', .6, 0); beam = paint('beam', '#aab1b3', .5, .1); box('ceiling', (0, DEEP / 2 - 6, HI + .05), (W2 * 2, DEEP + 12, .1), ceil, 'x', 0)
for y in np.arange(-5, DEEP, 3.4): box('beam', (0, y, HI - .16), (W2 * 2, .16, .32), beam, 'x', .01)
for x in np.arange(-7, 7.1, 1.0): box('rib', (x, DEEP / 2 - 6, HI - .02), (.03, DEEP + 12, .05), beam, 'x', 0)
lamp = glow('lamp', '#eef4ff', 9.)
for x in (-4.6, 0, 4.6):
    for y in np.arange(-3.2, DEEP - 2, 3.4): box('tray', (x, y, HI - .42), (.16, 1.5, .06), white, 'x', .01); box('tube', (x, y, HI - .465), (.09, 1.42, .03), lamp, 'x', .01)
duct = metal('duct', '#a9afb3', .38, (1, 40, 1), .3)
def spiral(name, path, r):
    o = tube(name, path, r, duct, 'x', 40); return o
def seams(path, r, step=.55):
    P = np.asarray(path, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    for d in np.arange(.2, L[-1], step):
        i = min(np.searchsorted(L, d), len(P) - 1); p = P[i]; t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; o = lathe('seam', [(r, -.012), (r + .012, -.006), (r + .012, .006), (r, .012)], duct, 'x', tuple(p), 'z', 40); o.rotation_euler = Vector(t).to_track_quat('Z', 'Y').to_euler()
main = [(-2.6, y, 4.25) for y in np.linspace(-6, DEEP - 1, 60)]; spiral('main', main, .42); seams(main, .42, 1.1)
for y in (9.5, 16.5, 23.5):
    br = [(-2.6, y, 4.25), (-1.7, y, 4.25), (-1.1, y, 4.2), (-.8, y, 3.95), (-.7, y, 3.6), (-.7, y, 2.0)]; P = np.array(br, float); t = np.linspace(0, len(P) - 1, 40); sm = np.stack([np.interp(t, range(len(P)), P[:, k]) for k in range(3)], 1); sm = np.stack([np.convolve(np.pad(sm[:, k], 3, mode='edge'), np.ones(7) / 7, 'valid') for k in range(3)], 1); spiral('branch', sm, .2); seams(sm, .2, .5)
for x in (-4.9, 2.4): box('traytop', (x, DEEP / 2 - 4, 3.75), (.3, DEEP + 6, .05), rail, 'x', .005)
for y in np.arange(-4, DEEP, 6.8): box('col', (4.9, y, HI / 2), (.36, .36, HI), white, 'x', .02); box('colbase', (4.9, y, .55), (.40, .40, 1.1), paint('warn', '#d9a514', .45, .2), 'x', .02)
# left wall: switch cabinets, cable tray, pipes, extinguishers, notices, a door
def cabinet(y, n, w=.8, h=2.05):
    for i in range(n):
        Y = y + i * (w + .015); box('cab', (-W2 + .24, Y, h / 2 + .06), (.46, w, h), steelbox, 'x', .012); box('cabgap', (-W2 + .475, Y - w / 2 - .007, h / 2 + .06), (.012, .012, h - .02), dark, 'x', 0); box('cabfoot', (-W2 + .24, Y, .04), (.44, w, .08), dark, 'x', 0)
        box('cabhandle', (-W2 + .485, Y + w * .36, 1.15), (.03, .03, .22), dark, 'x', .006); box('cablabel', (-W2 + .476, Y, h - .22), (.006, .30, .08), paper, 'x', 0); box('warnsign', (-W2 + .476, Y, h - .50), (.006, .14, .13), yellow, 'x', 0)
        for k in range(3): cyl('pilot', (-W2 + .485, Y - .12 + k * .12, h - .36), .018, .02, glow('pl%d' % k, ('#2fdc74', '#ffb021', '#e8372c')[k], (4., .6, .3)[k]), 'x', 'x', 16)
cabinet(8.3, 4); cabinet(18.5, 5); box('cabtray', (-W2 + .22, DEEP / 2 - 4, 3.05), (.34, DEEP + 6, .06), rail, 'x', .005)
for z, r_, m_ in ((3.42, .055, red), (3.60, .035, rail), (3.72, .035, rail)): tube('pipe', [(-W2 + .12, yy, z) for yy in (-6, DEEP - 1)], r_, m_, 'x', 20)
for yy in np.arange(-4, DEEP, 2.4): box('clip', (-W2 + .08, yy, 3.56), (.12, .05, .46), rail, 'x', .004)
for yy in (6.6, 15.6, 26.): lathe('ext', [(.0, 0), (.075, 0), (.08, .02), (.08, .42), (.05, .49), (.025, .51), (.025, .55), (0, .55)], red, 'x', (-W2 + .13, yy, .75), 'z', 40); box('extsign', (-W2 + .012, yy, 1.72), (.012, .28, .28), red, 'x', 0); box('extsign2', (-W2 + .02, yy, 1.74), (.006, .12, .16), paper, 'x', 0)
box('door', (-W2 + .02, 13.9, 1.12), (.05, 1.1, 2.24), paint('door', '#3f6f9e', .4, .15), 'x', .01); box('doorf', (-W2 + .015, 13.9, 1.15), (.03, 1.26, 2.34), frame, 'x', .01)
for yy, c_ in ((11.95, '#1f63b0'), (12.45, '#2a8a4a'), (17.2, '#1f63b0'), (24.6, '#2a8a4a')): box('notice', (-W2 + .012, yy, 1.75), (.012, .40, .56), paint('n' + c_, c_, .4, 0), 'x', 0); box('noticep', (-W2 + .02, yy, 1.70), (.006, .32, .38), paper, 'x', 0)
# lanes on the floor
lane = paint('lane', '#d8a81c', .5, 0, 0, .35)
for x in (-1.35, 4.2): box('lane', (x, DEEP / 2 - 4, .002), (.09, DEEP + 6, .004), lane, 'x', 0)

# ---------------------------------------------------------------- cans
CW, CH = .0166, .0152                               # half width and half thickness of the sliver
def coil_objects(seed, m):
    P = coil_path(R_in=.092, loops=70, per_layer=17, w=CW, h=CH, dome=.036, seed=seed); o = rope('coil', P, CW, CH, m, 14, .14, seed); return P, o
kinds = [coil_objects(s, sl) for s in (1, 2, 3)]; dyed_kind = coil_objects(5, dyed); kinds.append(dyed_kind)
for P, o in kinds: o.location = (0, 0, -50)
def can(x, y, h=1.05, band=band_r, fill=1.0, kind=0, near=False, hairs_=0, empty=False):
    R = .305; made = []
    made.append(lathe('can', [(R - .02, .05), (R, .05), (R, .06), (R + .004, .35), (R + .002, h - .06), (R - .004, h - .06), (R - .006, .3), (R - .02, .06)], can_m, 'x', (x, y, 0), 'z', 72))
    made.append(lathe('rim', [(R - .006, h - .075), (R + .006, h - .075), (R + .010, h - .06), (R + .010, h - .008), (R + .004, h), (R - .012, h), (R - .016, h - .008), (R - .012, h - .075)], chrome, 'x', (x, y, 0), 'z', 96))
    made.append(lathe('band', [(R + .001, h - .125), (R + .006, h - .123), (R + .006, h - .08), (R + .001, h - .078)], band, 'x', (x, y, 0), 'z', 72)); made.append(lathe('foot', [(R - .03, .03), (R + .004, .03), (R + .006, .06), (R + .004, .11), (R - .01, .11)], rail, 'x', (x, y, 0), 'z', 64))
    for a in (.6, 2.17, 3.74, 5.31): made.append(cyl('wheel', (x + .2 * math.cos(a), y + .2 * math.sin(a), .03), .03, .025, rubber, 'x', 'x', 20))
    if not empty:
        P, src = kinds[3] if kind == 'dyed' else kinds[kind % 3]; o = src.copy(); link(o); o.location = (x, y, h + .018 - (1 - fill) * .15); o.rotation_euler = (0, 0, rng.uniform(0, 6.28)); made.append(o)
        for k in (1, 2):             # the layers below, so that the hole in the middle looks deep
            q = src.copy(); link(q); q.location = (x, y, o.location.z - .074 * k); q.rotation_euler = (0, 0, o.rotation_euler.z + 2.1 * k); q.scale = (1 - .012 * k, 1 - .012 * k, 1); made.append(q)
        if hairs_:
            f = fuzz(P[-3300:], CW, CH, hairs_, .030, .16, .00006, seed=int(abs(x) * 100) % 97, spread=.12, material=fibre_mat('fibred', (.74, .27, .15)) if kind == 'dyed' else None); f.location = o.location; f.rotation_euler = o.rotation_euler; made.append(f)
    if near: q = int(abs(x * 31 + y * 17)); made.append(curved('ticket', x, y, R + .0035, h - .235, .150, .097, ticket(q, kind == 'dyed'), {'dyed': 6}.get(kind, (q * 13) % 50 - 25) - math.degrees(math.atan2(x, y + .3)) * .0, (q % 5 - 2) * .8))
    for m in made: m['layer'] = LAYER[0]
    return made

# ---------------------------------------------------------------- draw frame
def machine(x0, y0, side=1):
    """delivery side of a draw frame, about 2.4 m wide"""
    B = lambda n, c, s, m, b=.012, **k: box(n, (x0 + side * c[0], y0 + c[1], c[2]), s, m, 'x', b, **k)
    B('plinth', (0, 0, .06), (2.2, 1.25, .12), dark, .005); B('body', (.32, .05, .66), (1.5, 1.1, 1.08), panel, .02); B('bodygap', (.32, -.508, .66), (.012, .01, 1.02), dark, 0); B('bodygap2', (.32, -.508, .92), (1.44, .01, .008), dark, 0)
    for i in range(7): B('vent', (.72, -.509, .32 + i * .035), (.36, .012, .012), dark, 0)
    B('handle', (.22, -.53, .75), (.025, .03, .16), chrome, .008); B('handle', (.42, -.53, .75), (.025, .03, .16), chrome, .008); B('shelf', (.1, -.05, 1.225), (2.1, 1.15, .045), panel2, .01)
    # hood: a bent sheet with a dark window
    prof = [(-.52, 1.25), (-.50, 1.36), (-.38, 1.56), (-.18, 1.66), (.22, 1.68), (.44, 1.60), (.50, 1.42), (.50, 1.25)]; h = extrude('hood', [(a, b) for a, b in prof], x0 + side * .32 - .62, x0 + side * .32 + .62, blue, 'x', .012, plane='yz'); h.location.y += y0
    win = extrude('window', [(-.515, 1.37), (-.39, 1.575), (-.36, 1.56), (-.485, 1.36)], x0 + side * .32 - .46, x0 + side * .32 + .46, glass('smoke', '#8fa0ad', .12), 'x', .003, plane='yz'); win.location.y += y0
    # inside the hood: lit rollers with the slivers running through
    B('inner', (.32, .22, 1.44), (1.10, .02, .36), dark, 0); B('innerlamp', (.32, -.16, 1.60), (.96, .03, .02), glow('inlamp', '#f2f6ff', 14.), 0)
    for k, (dy, z, r_) in enumerate(((-.30, 1.30, .028), (-.20, 1.33, .022), (-.08, 1.34, .022), (.05, 1.34, .024))): cyl('fluted', (x0 + side * .32, y0 + dy, z), r_, 1.04, chrome, 'x', 'x', 36); [cyl('cot', (x0 + side * (.32 + q), y0 + dy + .005, z + r_ + .026), .027, .30, rubber, 'x', 'x', 32) for q in (-.24, .24)]
    for q in (-.24, .24): B('arm', (.32 + q, -.12, 1.425), (.10, .42, .035), panel2, .008)
    for q in np.linspace(-.36, .36, 8): rope('inweb', [(x0 + side * (.32 + q), y0 + .20, 1.352), (x0 + side * (.32 + q), y0 - .06, 1.366), (x0 + side * (.32 + q * .9), y0 - .30, 1.332), (x0 + side * (.32 + q * .6), y0 - .40, 1.29)], .022, .006, sl, 10, .1, 3)
    for i in (-1, 1): B('hinge', (.32 + i * .5, .46, 1.62), (.1, .06, .05), dark, .008)
    # switch cabinet with a screen, and the signal lamp
    B('cab', (1.45, .35, 1.0), (.66, .8, 2.0), panel, .02); B('cabgap', (1.45, -.055, 1.0), (.6, .012, .006), dark, 0); B('screenbox', (1.45, -.08, 1.45), (.40, .06, .30), dark, .012); sheet('screen', (x0 + side * 1.45, y0 - .1115, 1.45), .35, .248, hmi('hmi_draw', 'DRAW FRAME 02', '612', 'METRES PER MINUTE', (('EVENNESS', '2.1 CV%'), ('DOUBLING', '8'), ('CAN', '4,180 m')), 7)); B('lock', (1.68, -.06, .95), (.03, .02, .10), chrome, .004)
    px, py = x0 + side * -.95, y0 - .42; tube('pole', [(px, py, 1.25), (px, py, 2.62)], .014, rail, 'x', 12)
    for i, c in enumerate(('#e2332b', '#f0b321', '#25d07a')): cyl('sig', (px, py, 2.66 + i * .055), .024, .05, glow('sig' + c, c, 6. if i == 2 else .25), 'x', 'z', 20)
    for i, (c_, e_) in enumerate((('#2bd06b', 3.), ('#e23a2e', .4), ('#f2b01e', .4))): cyl('btn', (x0 + side * (1.33 + i * .08), y0 - .062, 1.17), .021, .03, glow('btn' + c_, c_, e_), 'x', 'y', 20)
    cyl('stop', (x0 + side * 1.63, y0 - .075, 1.17), .033, .05, red, 'x', 'y', 28); cyl('stopb', (x0 + side * 1.63, y0 - .058, 1.17), .045, .012, yellow, 'x', 'y', 28); sheet('plate', (x0 + side * 1.45, y0 - .0515, 1.80), .44, .115, painted('DRAW 02', (24, 44, 84), (238, 238, 232), 420, 110, 70)); sheet('plate2', (x0 + side * .90, y0 - .5012, 1.06), .24, .10, warning(0)); sheet('tri', (x0 + side * -.12, y0 - .5012, 1.06), .24, .10, warning(1)); sheet('type', (x0 + side * 1.66, y0 - .0515, .62), .14, .084, typeplate()); sheet('volt', (x0 + side * 1.27, y0 - .0515, .62), .19, .079, warning(2)); screws([(x0 + side * (1.45 + i * .30), y0 - .0515, z) for i in (-1, 1) for z in (.09, .93, 1.07, 1.93)], (0, -1, 0), .008, rail); B('lamp', (.32, -.36, 1.255), (1.1, .03, .02), glow('strip', '#f3f7ff', 5.), 0)
    for i in range(4): cyl('bolt', (x0 + side * (-.40 + 1.44 * (i % 2)), y0 - .512, .22 + .86 * (i // 2)), .009, .012, chrome, 'x', 'y', 12)
    for i in range(3): tube('cable', [(x0 + side * (1.25 + i * .05), y0 + .75, 1.98), (x0 + side * (1.25 + i * .05), y0 + .78, 2.6), (x0 + side * (1.25 + i * .05), y0 + .78, 3.75)], .011, rubber, 'x', 10)
    # coiler: plate over the can that is being filled, can on its turntable
    B('coilhead', (-.72, -.18, 1.17), (.74, .78, .07), panel2, .015); cyl('disc', (x0 + side * -.72, y0 - .18, 1.125), .27, .03, chrome, 'x', 'z', 64); cyl('table', (x0 + side * -.72, y0 - .18, .1), .34, .06, rail, 'x', 'z', 48)
    # hoses
    for k, (a, b) in enumerate((((.9, .5), (1.2, .7)), ((.7, .55), (.2, .8)))):
        p = np.array([[x0 + side * a[0], y0 + a[1], 1.25], [x0 + side * (a[0] + .05), y0 + a[1] + .1, 1.9], [x0 + side * (b[0]), y0 + b[1], 2.4], [x0 + side * b[0], y0 + b[1] + .1, 3.6]]); t = np.linspace(0, 3, 30); s = np.stack([np.interp(t, range(4), p[:, q]) for q in range(3)], 1); s = np.stack([np.convolve(np.pad(s[:, q], 3, mode='edge'), np.ones(7) / 7, 'valid') for q in range(3)], 1); tube('hose', s, .055, rubber, 'x', 20)

def creel(x0, y0, x1, cans, z=2.02):
    """rails over the cans; every sliver rises, turns over a small roller and runs to the machine"""
    for y in (y0 - .16, y0 + .16): box('rail', ((x0 + x1) / 2, y, z - .1), (abs(x1 - x0), .035, .05), rail, 'x', .006)
    for x in np.linspace(x0, x1, 4): box('post', (x, y0 + .16, z / 2 - .05), (.05, .05, z - .1), panel2, 'x', .008)
    for i, (x, y) in enumerate(cans):
        cyl('roll', (x, y0, z), .035, .34, chrome, 'x', 'y', 28); yy = y0 + (-.12 if y < y0 else .12); s = np.sign(x1 - x); top = [(x - s * .035, yy, z), (x - s * .02, yy, z + .034), (x + s * .012, yy, z + .046), (x + s * .06, yy, z + .043)]
        rise = [(x - s * .035 + (1 - t) ** 2 * .10 * math.sin(i * 2.1), yy + (y - yy) * (1 - t) ** 1.7, 1.12 + (z - 1.12) * t) for t in np.linspace(0, 1, 14)][:-1]; run = [(x + s * .06 + (x1 + s * .5 - x - s * .06) * t, yy + (y0 - yy) * t * .7, z + .043 - .045 * math.sin(math.pi * t * 4) ** 2 * .5 - .40 * max(0, t - .72) ** 1.5 / .148) for t in np.linspace(.04, 1, 26)]
        P = np.array(rise + top + run); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); q = np.arange(0, L[-1], .02); P = np.stack([np.interp(q, L, P[:, k]) for k in range(3)], 1); rope('up', P, .0145, .0115, dyed if i == 6 else sl, 10, .18, i + 11)
        if LAYER[0] != 'bg': fuzz(P, .0145, .0115, 900, .03, .6, .00007, seed=i)

on('mid')
row = [(-3.7, 4.35), (-3.7, 5.05), (-3.03, 4.35), (-3.03, 5.05), (-2.36, 4.35), (-2.36, 5.05), (-1.69, 4.35), (-1.69, 5.05), (-1.02, 4.35), (-1.02, 5.05)]
machine(.85, 5.0)
for i, (x, y) in enumerate(row): can(x, y, band=band_b if i % 3 == 0 else band_r, kind='dyed' if i == 6 else i, fill=.6)
can(.13, 4.82, 1.02, band_b, empty=True); creel(-4.1, 4.7, -.45, row); tag()
on('bg')
for k, (dy, sx) in enumerate(((7.2, 1), (14.4, 1), (21.6, 1))):
    machine(.85, 5.0 + dy); q = [(x, y + dy) for x, y in row]
    for i, (x, y) in enumerate(q): can(x, y, band=band_b if (i + k) % 3 == 0 else band_r, kind=i, fill=.6)
    can(.13, 4.82 + dy, 1.02, band_b, empty=True); creel(-4.1, 4.7 + dy, -.45, q)
for i in range(12): can(5.9 + .0 * i, 1.2 + i * .72, band=band_r if i % 4 else band_b, empty=i % 3 == 0, kind=i); can(6.6, 1.5 + i * .72, band=band_b if i % 4 else band_r, empty=i % 2 == 0, kind=i)
tag()
for i, (x, y) in enumerate(((-.62, 1.05), (.06, .92), (.76, 1.12), (-1.32, 1.4), (1.46, 1.5), (-.30, 1.66), (.40, 1.72), (1.12, 2.1), (-1.0, 2.1))): on('top' if i == 1 else 'fg'); can(x, y, band=band_b if i in (0, 4, 6) else band_r, kind='dyed' if i == 1 else i, near=True, hairs_=70000 if i < 3 else 16000)
tag()

on('bg')
g_ = np.random.default_rng(9); n_ = 5200; c0 = np.stack([g_.uniform(-6.5, 6.5, n_), g_.uniform(0, 14, n_), np.full(n_, .004)], 1); a_ = g_.uniform(0, 6.28, n_); L_ = g_.uniform(.012, .05, n_); t_ = np.linspace(-1, 1, 6); cu_ = g_.uniform(-.9, .9, n_)
hairs('lint', c0[:, None] + np.stack([np.cos(a_[:, None] + cu_[:, None] * t_) * t_, np.sin(a_[:, None] + cu_[:, None] * t_) * t_, .12 * (1 - t_ ** 2) * np.ones((n_, 1))], -1) * L_[:, None, None], .00022, fibre_mat())
for k in range(46): lump('tuft', (g_.uniform(-6, 6), g_.uniform(.5, 12), .012), g_.uniform(.012, .035), fibre_mat(), 'x', squash=.45, seed=k) if False else None

# ---------------------------------------------------------------- light: low sun through the windows on the right, cool lamps above
world('#a9c4e6', .9); area(170, (-4.6, 6, 4.7), (-6.6, 9, 1), 3, 9, '#e6eefc', 'leftfill'); sun(10.5, 15.5, 58, '#ffcf9c', .7)
area(260, (W2 + 1.2, 3, 3.2), (0, 3, 1.2), 9, 2.6, '#dfeaff', 'sky1'); area(160, (W2 + 1.2, 16, 3.2), (0, 16, 1.2), 14, 2.6, '#dfeaff', 'sky2'); area(60, (-2.5, -3.5, 4.2), (0, 2.5, 1), 3, 1.6, '#fff1e0', 'fill')
bpy.context.scene.cycles.diffuse_bounces = 3; bpy.context.scene.cycles.max_bounces = 5; bpy.context.scene.cycles.glossy_bounces = 3
roll_film('draw', {'tall': ((.30, -.80, 2.16), (.38, 1.85, 1.24)), 'wide': ((-.15, -.70, 1.92), (-.05, 4.3, 1.46))})
