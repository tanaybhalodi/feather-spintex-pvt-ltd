"""A ring spinning frame at true size, long enough to run to the end of the hall. Used by the spinning room and by the evening hall."""
from halls import *; from real import _new, _n, _coords, _ramp, _bump, _world, _mix, _math
from detail import *
K = 1.19 / (17 * .285); DZ = .595; STEP_ = 17 * .285 * K         # first model -> metres, height of the spindle rail above it, length of one section

THREADS, BACKROW, FRONTBAR, BACKBAR, RAILS, BRACKETS = ('rs', 'ya', 'ba'), ('rk',), ('guidebar',), ('guideback',), ('creelrail', 'posta'), ('postb',)

def yarn_colours():
    """white yarn, and the melange lot: terracotta fibres spun together with white ones"""
    return dict(white=yarn_mat('cop_w', (.93, .90, .835), 120, 0, .0008), melange=yarn_mat('cop_m', (.50, .150, .058), 120, 0, .0008, .08), rovw=yarn_mat('rov_w', (.95, .925, .87), 88, 0, .0042, 0, 1., .5), rovm=yarn_mat('rov_m', (.52, .165, .068), 88, 0, .0042, .10, 1., .3))

def section(P, lot, tubecol, eyes=None):
    """one section with 17 spindles, front towards -y, standing round the origin. eyes: False leaves out the wire eyes that guide the yarn, True makes nothing but them"""
    C = yarn_colours(); m = dict(paint=P.panel, navy=tubecol, char=P.dark, steel=P.chrome, darksteel=metal('gun', '#6d7278', .3), yarn=C['melange' if lot == 'm' else 'white'], roving=C['rovm' if lot == 'm' else 'rovw'], **{'*': P.rail})
    return butt(borrow('spin', m, Matrix.Translation((0, 0, DZ)) @ Matrix.Scale(K, 4), keep=('eye.',) if eyes else None, skip=() if eyes else (('eye.',) if eyes is False else ()) + ('plate', 'shaft', 'sheave', 'base', 'creel_beam', 'rovingbobbin', 'rovingtube', 'hanger', 'guide_rod', 'wheel', 'fork', 'pin', 'disc', 'rim', 'drum', 'tape', 'lifter', 'floor', 'wall')), STEP_ / 2, .012)

def extras(P, lot, seed=1, split=False):
    """what the first model did not have at true size: roving bobbins in the creel, roving strands, yarns with their balloons, covers. Same place and direction as section().
    split: groups of names that come as objects of their own, so they can have their own layer: the threads, and the rails above the bobbins"""
    C = yarn_colours(); rv = C['rovm' if lot == 'm' else 'rovw']; col = (.52, .165, .068) if lot == 'm' else (.95, .925, .87); g = np.random.default_rng(seed); ym = plastic('yarn_' + lot, '#b5532f' if lot == 'm' else '#f4efe4', .7, .2); rs = sliver_mat('strand_' + lot, col, 9., 60., .1); made = []; H = STEP_ / 2; p = .285 * K; xs = [k * p for k in range(-8, 9)]
    keep = set(bpy.data.objects); tb = plastic('rtube', '#2f7d5b' if lot == 'm' else '#3463a8', .45); reel = ([], [], [])
    for row, (y, off) in enumerate(((-.40, 0.), (-.225, .07), (-.06, 0.))):          # three staggered rows of hanging roving bobbins
        for x in np.arange(-H + .07 + off, H, .14 if row < 2 else .28):
            z = 1.80; r = .066 * g.uniform(.86, 1.05); reel[row].append((x, r)); lathe('rb', [(.024, -.20), (.030, -.196), (r * .80, -.150), (r * .97, -.128), (r, -.118), (r, .118), (r * .97, .128), (r * .80, .150), (.030, .196), (.024, .20)], rv, 'x', (x, y, z), 'z', 48, 60).rotation_euler = (0, 0, g.uniform(0, 6.28)); cyl('rt', (x, y, z), .021, .47, tb, 'x', 'z', 28, .002); cyl('hang', (x, y, z + .26), .006, .10, P.chrome, 'x', 'z', 12, .001)
    for y in (-.40, -.225, -.06): box('creelrail', (0, y, 2.112), (STEP_, .024, .024), P.rail, 'x', .003)
    for n, y in (('guidebar', -.46), ('guideback', -.30)): cyl(n, (0, y, 1.46), .008, STEP_, P.chrome, 'x', 'x', 16, .001)
    F = np.array([-1.57, 1.93]) * K; F[1] += DZ; d = np.array([math.cos(math.radians(50)), math.sin(math.radians(50))]); bk = F + d * .33 * K
    for i, x in enumerate(xs):       # roving down into the rollers, yarn out of them
        y0 = (-.40, -.225)[i % 2]; xb = x + g.uniform(-.02, .02); cx, cr = min(reel[i % 2], key=lambda q: abs(q[0] - xb)); f = math.asin(max(-.5, min(.5, (xb - cx) / cr))); cr += .006; sx = cx + cr * math.sin(f)       # it leaves the bobbin where it touches the surface, and runs over the front of its guide bar
        Q = bend([(sx, y0 - cr * math.cos(f), 1.715), (sx + (x - sx) * .4, y0 - .066, 1.60), (x + .004, -.4708 if i % 2 == 0 else -.3108, 1.46), (x, bk[0] + .02, bk[1] + .05), (x, bk[0], bk[1])], 40, 7); rope(('rs', 'rk')[i % 2], Q, .0021, .0016, rs, 8, .25, seed * 40 + i)
        nip = (x, F[0], F[1]); eye = (x, -1.8 * K, 1.56 * K + DZ); tube('ya', [nip, eye], .00042, ym, 'x', 6); zr = .985 * K + DZ; a0 = g.uniform(0, 6.28); t = np.linspace(0, 1, 34); top, bot = 1.55 * K + DZ, zr
        for gh in range(3): a = a0 + gh * .55 + t * 2.3; rr = .029 * np.sin(np.pi * np.minimum(1, t * .80 + .0)) ** .9 + .0005; tube('ba', np.stack([x + rr * np.cos(a), -1.8 * K + rr * np.sin(a), top + (bot - top) * t], 1), .00040 if gh == 0 else .00022, ym, 'x', 6)
    box('skirt', (0, -.24, .33), (STEP_, .30, .60), P.panel, 'x', .006); box('skirtline', (0, -.392, .50), (STEP_, .004, .05), P.blue, 'x', 0); box('kick', (0, -.26, .04), (STEP_, .30, .08), P.dark, 'x', 0); box('suction', (0, -1.30 * K, F[1] - .075), (STEP_, .055, .045), P.rail, 'x', .012)
    for i in range(3): box('joint', (-H + .0 + i * STEP_ / 3, -.391, .33), (.004, .006, .58), P.dark, 'x', 0)
    sheet('warn', (-H + STEP_ / 6, -.3908, .33), .20, .0833, warning(seed % 2)); sheet('plate', (-H + STEP_ / 2, -.3908, .30), .15, .09, typeplate()); screws([(-H + i * STEP_ / 3 + q, -.390, z) for i in range(3) for q in (.03, STEP_ / 3 - .03) for z in (.10, .60)], (0, -1, 0), .007, P.rail)
    for x in (-H + .02,): box('postc', (x, -.05, 1.315), (.06, .06, 1.53), P.panel2, 'x', .006); box('posta', (x, -.24, 2.10), (.026, .46, .034), P.panel2, 'x', .004); box('postb', (x, -.22, 2.2145), (.018, .018, .199), P.panel2, 'x', .003)
    new = [o for o in bpy.data.objects if o not in keep]; bpy.context.view_layer.update(); kit._apply(new); groups = [THREADS + BACKROW + FRONTBAR] if split is True else list(split or []); of = lambda o: next((i for i, q in enumerate(groups) if o.name.split('.')[0] in q), -1); out = []
    for name, part in [('extras', [o for o in new if of(o) < 0])] + [('part%d' % i, [o for o in new if of(o) == i]) for i in range(len(groups))]:
        if part: kit._select(part); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; out.append(o)
    return out if split else out[0]

def frame(parts, x, ys, side, layer, also=''):
    """sections of one side of a frame. side +1: the spindles face +x"""
    out = []
    for y in ys:
        W = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.pi / 2 * side, 4, 'Z')
        for p in parts: q = p.copy(); link(q); q.matrix_world = W @ p.matrix_world; q['layer'] = layer; q['also'] = also if y == ys[-1] else ''; out.append(q)
    return out

def cleaner(P, x, y, z=2.55, no='03', sides=(-1, 1)):
    """travelling cleaner that runs on two rails above the frame, blowing down and sucking lint from the floor through its hanging hoses. sides: where hoses hang"""
    B = lambda n, c, s, m, b=.012: box(n, (x + c[0], y + c[1], z + c[2]), s, m, 'x', b); black = P.dark
    B('unit', (0, 0, .03), (.52, .92, .27), P.white, .05); B('skirtu', (0, 0, -.125), (.54, .94, .07), P.blue, .02); B('seam1', (0, -.15, .03), (.523, .004, .262), black, 0); B('seam2', (0, .15, .03), (.523, .004, .262), black, 0)
    cyl('ring', (x, y + .02, z + .175), .185, .035, P.rail, 'x', 'z', 48, .006); cyl('fan', (x, y + .02, z + .185), .165, .03, black, 'x', 'z', 48); cyl('motor', (x, y + .02, z + .25), .062, .12, P.steelbox, 'x', 'z', 32, .01)
    for r in (.055, .085, .115, .145): a = np.linspace(0, 2 * np.pi, 40); tube('grill', np.stack([x + r * np.cos(a), y + .02 + r * np.sin(a), np.full(40, z + .204)], 1), .0022, P.chrome, 'x', 6)
    for k in range(4): a = k * math.pi / 4; cyl('spoke', (x, y + .02, z + .202), .0022, .32, P.chrome, 'x', 'x', 6).rotation_euler = (0, math.pi / 2, a)
    sheet('label', (x, y - .462, z + .045), .40, .1375, painted('CLEANER ' + no, (28, 77, 156), (226, 229, 230), 480, 165, 62)); sheet('warnu', (x + .262, y - .30, z + .04), .15, .0625, warning(0), '+x'); sheet('warnv', (x - .262, y - .30, z + .04), .15, .0625, warning(0), '-x'); cyl('lampu', (x + .19, y - .40, z + .185), .018, .05, glow('greenlamp', '#58f29a', 5.), 'x', 'z', 20, .006)
    screws([(x + a, y - .4605, z + b) for a in (-.225, .225) for b in (-.07, .13)], (0, -1, 0), .008, P.rail)
    for sx in (-1, 1):
        for dy in (-.36, .36): cyl('wheelu', (x + sx * .22, y + dy, z - .185), .034, .022, black, 'x', 'x', 24, .004)
        if sx not in sides: continue
        for dy, end in ((-.20, .10), (.20, .10)):
            cyl('stub', (x + sx * .30, y + dy, z + .02), .052, .11, P.rail, 'x', 'x', 32, .004); H = bend([(x + sx * .34, y + dy, z + .02), (x + sx * .60, y + dy, z + .02), (x + sx * .75, y + dy, z - .10), (x + sx * .78, y + dy, z - .38), (x + sx * .78, y + dy, z - 1.3), (x + sx * .77, y + dy, end - .02)], 90, 15); hose(H, .040, P.rubber); cyl('clampu', (x + sx * .352, y + dy, z + .02), .046, .016, P.chrome, 'x', 'x', 32, .002)
            lathe('nozzle', [(.043, .14), (.046, .10), (.075, .02), (.078, 0.)], black, 'x', (x + sx * .77, y + dy, end - .01), 'z', 32); cyl('clampn', (x + sx * .77, y + dy, end + .12), .047, .014, P.chrome, 'x', 'z', 32, .002)
        for k, dy in enumerate((-.05, .06)): tube('blow', bend([(x + sx * .27, y + dy, z - .10), (x + sx * (.36 + k * .05), y + dy, z - .16), (x + sx * (.40 + k * .06), y + dy, z - .34)], 16, 5), .017, P.rail, 'x', 14)
