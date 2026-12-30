"""An automatic cone winder at true size: one head every 32 cm. Cops from the ring frame stand in a round magazine, their yarn climbs past tension, clearer and splicer, over a grooved drum, onto a cone."""
from halls import *; from real import _new, _n, _coords, _ramp, _bump, _world, _mix, _math
from detail import *
PITCH = .32; ZD, YD, RD, LD = 1.37, -.115, .047, .168       # drum: axis height, axis depth, radius, length
CL, TAN = .150, math.tan(math.radians(4.3))                  # cone: length, taper
CONE = {'m': (.50, .150, .058), 'w': (.95, .925, .865), 'n': (.90, .84, .72)}

def cone_mat(lot): return yarn_mat('cone_' + lot, CONE[lot], 190, 118, .0010, .08 if lot == 'm' else 0., .85, .3)
def cop_mat(lot): return yarn_mat('copw_' + lot, CONE[lot], 120, 0, .0008, .08 if lot == 'm' else 0.)

def cone_profile(r1, L=CL):
    """yarn body, base at z=0. r1: radius at the base"""
    e = .006; r0 = r1 - L * TAN; P = [(.036, .001)]
    for t in np.linspace(0, 1, 6): a = math.radians(-90 + 90 * t); P.append((r1 - e + e * math.cos(a), e + e * math.sin(a)))
    for z in np.linspace(.02, L - .02, 5): P.append((r1 - z * TAN, z))
    for t in np.linspace(0, 1, 6): a = math.radians(90 * t); P.append((r0 - e + e * math.cos(a), L - e + e * math.sin(a)))
    return P + [(.021, L - .001)]
def tube_profile(L=CL): return [(.0345, -.012), (.0365, -.010), (.0365, -.002), (.0345, .0), (.0205, L), (.0185, L + .022), (.0165, L + .023), (.0150, L + .021), (.0170, L), (.0315, 0), (.0330, -.011), (.0345, -.012)]

def thread_mat(name, col, rough=.8, fz=.3, mix=0., scale=900, white=(.90, .84, .74, 1)):
    """the yarn itself, seen close: matt, a little velvety. mix: white fibres spun in with the coloured ones"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, nt, p = _new(name, col, rough, Sheen_Weight=fz, Sheen_Roughness=.4, Specular_IOR_Level=.3); L = nt.links; h = _n(nt, 'HairInfo'); v = _ramp(nt, h.outputs['Random'], [(0, tuple(c * .80 for c in col[:3])), (1, tuple(min(1, c * 1.06) for c in col[:3]))])
    if mix: n = _n(nt, 'TexNoise', Scale=scale, Detail=3, Roughness=.8); L.new(_coords(nt), n.inputs['Vector']); v = _mix(nt, _ramp(nt, n.outputs[0], [(.50, (0, 0, 0)), (.60, (mix,) * 3)]), v, white)
    L.new(v, p.inputs['Base Color']); return m

def wound(r1, strokes=620, rad=.00030, turns=.93, seed=1, L=CL):
    """the outer layers of a cross-wound cone, thread by thread, base at z=0"""
    g = np.random.default_rng(seed); s = np.linspace(0, 1, 64); e = .045; f = np.where(s < e, s ** 2 / (2 * e), np.where(s > 1 - e, 1 - e - (1 - s) ** 2 / (2 * e), s - e / 2)); f = (f - f[0]) / (f[-1] - f[0]); z = .0035 + f * (L - .007); k = np.arange(strokes); up = np.where(k % 2 == 0, 1, -1)[:, None]; a = (k * 2.39996 + g.normal(0, .02, strokes))[:, None] + up * turns * 2 * np.pi * s[None] + .012 * np.sin(s[None] * 9 + g.uniform(0, 6, (strokes, 1))); ed = np.minimum(z, L - z); r = r1 - z * TAN - .004 * np.exp(-ed / .0022) + rad * .4 + (k / strokes)[:, None] * .0011
    return np.stack([r * np.cos(a), r * np.sin(a), np.broadcast_to(z, a.shape)], -1), rad

def threads(o, lot, r1, seed=1, strokes=480, rad=.00036):
    """real threads over the cone o (made by lathe with cone_profile)"""
    C, rad = wound(r1, strokes, rad, seed=seed); h = hairs('threads', C, rad, thread_mat('threads_' + lot, CONE[lot], mix=.5 if lot == 'm' else 0.)); bpy.context.view_layer.update(); h.matrix_world = o.matrix_world.copy(); return h

def standing_cone(x, y, z, lot, r1=.125, tubem=None, turn=0., seg=96):
    a = lathe('cone', cone_profile(r1), cone_mat(lot), 'x', (x, y, z + .012), 'z', seg, 60); b = lathe('conetube', tube_profile(), tubem or plastic('conetube_' + lot, '#c86d51' if lot != 'm' else '#1b365d', .4), 'x', (x, y, z + .012), 'z', 48); a.rotation_euler = (0, 0, turn); return [a, b]

def grooved_drum(m):
    """the drum lays the yarn to and fro with its spiral groove"""
    TR = LD * .44; GW = .0052; na, nz = 110, 96; tri = lambda c: math.asin(.985 * math.sin(2 * math.pi * c)) / math.asin(.985); V, F = [], []
    for i in range(nz + 1):
        x = -LD / 2 + LD * i / nz
        for j in range(na): t = 2 * math.pi * j / na; d = min(abs(x - TR * tri((t + 2 * math.pi * k) / (8 * math.pi))) for k in range(4)); q = max(0, 1 - (d / GW) ** 2); r = RD - .009 * q ** .7 - .003 * max(0, (abs(x) - LD * .47) / (LD * .03)); V.append((x, r * math.cos(t), r * math.sin(t)))
    F = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nz) for j in range(na)]; V += [(-LD / 2, 0, 0), (LD / 2, 0, 0)]; F += [(len(V) - 2, (j + 1) % na, j) for j in range(na)] + [(len(V) - 1, nz * na + j, nz * na + (j + 1) % na) for j in range(na)]
    return smooth_by_angle(mesh('drum', V, F, m, 'x', True), 40)

def head(P, lot, r1, cops=9, seed=1, near=True):
    """one winding head, front towards -y, standing on z=0 round x=0"""
    g = np.random.default_rng(seed); keep = set(bpy.data.objects); B = lambda n, c, s, m, b=.008, **k: box(n, c, s, m, 'x', b, **k); hw = PITCH / 2; dark = P.dark; soft = plastic('soft', '#23272e', .42, .5); lid = plastic('lid', '#e3e7ea', .32, .5); accent = plastic('head_blue', '#1f56a8', .3, .5); tm = plastic('coptube_' + lot, '#1b365d' if lot == 'm' else '#d9622f', .35); ct = plastic('conetube_' + lot, '#1b365d' if lot == 'm' else '#c86d51', .4); chrome = P.chrome
    # housing: a light shell, a dark working face, a blue flank
    prof = [(.30, .42), (-.02, .42), (-.05, .46), (-.05, 1.20), (-.02, 1.26), (.02, 1.27), (.02, 1.50), (.06, 1.56), (.30, 1.56)]; extrude('shell', prof, -hw + .003, hw - .003, lid, 'x', .010, plane='yz'); B('face', (-.035, -.056, .86), (.20, .022, .66), soft, .010); B('flank', (.108, -.075, .93), (.086, .066, .56), accent, .016); B('flankface', (.108, -.111, 1.09), (.066, .006, .15), dark, .004)
    sheet('display', (.108, -.1146, 1.125), .052, .039, lcd(seed))
    for k in range(3): cyl('key', (.091 + k * .017, -.1155, 1.075), .0055, .004, (P.yellow, P.white, P.red)[k], 'x', 'y', 16, .001)
    B('led', (.108, -.110, 1.195), (.044, .008, .012), glow('led_' + ('g' if g.random() < .85 else 'y'), '#35e07a' if g.random() < .85 else '#ffb42e', 5.), .002); sheet('plate', (.108, -.1088, .72), .058, .035, typeplate())
    # yarn path
    B('tension', (-.035, -.085, .98), (.075, .045, .055), P.rail, .006); lathe('disc', [(0, 0), (.022, 0), (.026, -.006), (.026, -.008), (.010, -.004), (0, -.004)], chrome, 'x', (-.035, -.112, .985), 'y', 32); B('splicer', (-.035, -.092, 1.085), (.082, .060, .070), dark, .010); B('splicerface', (-.035, -.1235, 1.085), (.050, .004, .045), chrome, .004); B('clearer', (-.035, -.092, 1.205), (.060, .050, .042), accent, .005); B('clearerslot', (-.035, -.1175, 1.205), (.012, .004, .036), dark, 0); B('clearled', (-.014, -.118, 1.215), (.006, .003, .006), glow('clr', '#4dff8a', 6.), 0)
    lathe('guide', [(.009, 0), (.012, .003), (.009, .006), (.006, .003), (.009, 0)], chrome, 'x', (-.035, -.115, .875), 'z', 24); B('guidearm', (-.035, -.088, .878), (.008, .05, .006), chrome, 0)
    tube('suck', bend([(.055, -.07, 1.02), (.055, -.13, 1.03), (.050, -.165, 1.12), (.045, -.165, 1.26)], 30, 7), .011, soft, 'x', 16); lathe('mouth', [(.0116, -.05), (.0122, -.012), (.0122, 0), (.017, .012), (.034, .020), (.034, .024), (.012, .018)], soft, 'x', (.045, -.165, 1.255), 'z', 24)
    # drum, cone, cradle
    d = grooved_drum(chrome); d.location = (-.012, YD, ZD); d.rotation_euler = (g.uniform(0, 6.28), 0, 0)
    for s in (-1, 1): B('bearing', (-.012 + s * (LD / 2 + .012), YD + .02, ZD), (.016, .11, .10), soft, .006)
    a_ = math.atan(TAN); r0 = r1 - CL * TAN; lean = math.radians(24); c0 = np.array([-.012 - CL / 2, YD - math.sin(lean) * 0 + math.sin(lean) * (RD + r1), ZD + math.cos(lean) * (RD + r1)]); ax = Vector((math.cos(a_), -math.sin(a_) * math.sin(lean), -math.sin(a_) * math.cos(lean))); q = ax.to_track_quat('Z', 'Y').to_euler()
    for nme, pr, m, sg in (('cone', cone_profile(r1), cone_mat(lot), 96), ('conetube', tube_profile(), ct, 40)): o = lathe(nme, pr, m, 'x', tuple(c0), 'z', sg, 60); o.rotation_euler = q; body = o if nme == 'cone' else body
    hair = threads(body, lot, r1, seed) if near else None
    piv = np.array([0, .10, ZD + .13]); c1 = c0 + np.array(ax) * CL
    for c, dx, r in ((c0, -.030, .034), (c1, .034, .020)): e = c + np.array(ax) * (dx * .5); cyl('chuck', tuple(e), r, abs(dx) * .8, dark, 'x', 'x', 32, .003); L_ = np.array([e[0] + dx * .6, *piv[1:]]); arm = np.array([[e[0] + dx * .6, c[1], c[2]], L_]); mid_ = arm.mean(0); v = arm[1] - arm[0]; o = box('arm', tuple(mid_), (.012, float(np.linalg.norm(v)) + .05, .034), P.rail, 'x', .006); o.rotation_euler = (math.atan2(v[2], v[1]), 0, 0)
    B('bracket', (0, .125, ZD + .13), (PITCH - .03, .05, .06), dark, .008)
    # the cop being unwound, its yarn, the round magazine with the next ones
    ym = plastic('yarn_' + lot, '#d08a6c' if lot == 'm' else '#f4efe4', .7, .2); cop = [(.0115, .020), (.0205, .026), (.0215, .045), (.0215, .135), (.0195, .150), (.0098, .196), (.0095, .200)]; ctube = [(.0, -.004), (.0125, -.004), (.0125, .018), (.0092, .10), (.0078, .222), (.0060, .224), (.0055, .20)]
    def put(x, y, z, rot): 
        for nme, pr, m, sg in (('cop', cop, cop_mat(lot), 40), ('coptube', ctube, tm, 20)): o = lathe(nme, pr, m, 'x', (x, y, z), 'z', sg, 60); o.rotation_euler = rot
    put(-.035, -.115, .60, (0, 0, 0)); B('pegplate', (-.035, -.10, .592), (.07, .09, .012), dark, .003)
    top = np.array([-.035, -.115, .824]); ya = [top, (-.035, -.115, .876), (-.035, -.116, .985), (-.035, -.1235, 1.085), (-.035, -.1185, 1.205), (-.012 + g.uniform(-.06, .06), YD - RD * .98, ZD - .004), (-.012 + g.uniform(-.05, .05), YD - RD * .5, ZD + RD * .88)]; tube('ya', [tuple(p) for p in ya], .00042, ym, 'x', 6)
    M0 = Vector((.022, -.245, .74)); tilt = Matrix.Rotation(math.radians(27), 4, 'X'); keep2 = set(bpy.data.objects)
    lathe('mag', [(.0, 0), (.112, 0), (.116, .003), (.116, .012), (.112, .015), (.0, .015)], lid, 'x', (0, 0, 0), 'z', 64); lathe('magring', [(.086, .125), (.112, .125), (.114, .128), (.112, .131), (.086, .131), (.084, .128), (.086, .125)], lid, 'x', (0, 0, 0), 'z', 64); cyl('maghub', (0, 0, .09), .020, .18, accent, 'x', 'z', 32, .004); cyl('magknob', (0, 0, .195), .030, .03, dark, 'x', 'z', 32, .006); miss = set(g.choice(9, int(g.integers(1, 4)), replace=False).tolist())
    for k in range(9):
        a = k / 9 * 2 * math.pi + .3
        if k not in miss: put(.092 * math.cos(a), .092 * math.sin(a), .016, (-.16 * math.sin(a), .16 * math.cos(a), g.uniform(0, 6)))
        B('spoke', (.052 * math.cos(a), .052 * math.sin(a), .128), (.066, .006, .005), lid, 0, rot=(0, 0, a))
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - keep2: o.matrix_world = Matrix.Translation(M0) @ tilt @ o.matrix_world
    B('magarm', (.022, -.15, .66), (.05, .24, .035), P.rail, .006, rot=(math.radians(18), 0, 0))
    new = [o for o in bpy.data.objects if o not in keep and o is not hair]; bpy.context.view_layer.update(); kit._apply(new); kit._select(new); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = 'head'; return [o, hair] if hair else [o]

def bed(P, n, seed=1, lot='w', full=True):
    """what runs along the machine for n heads: base, belts, pipes, rail, finished cones on the belt behind"""
    g = np.random.default_rng(seed); keep = set(bpy.data.objects); L = n * PITCH; B = lambda nme, c, s, m, b=.008, **k: box(nme, c, s, m, 'x', b, **k); accent = plastic('head_blue', '#1f56a8', .3, .5); x0 = (n - 1) * PITCH / 2
    B('base', (x0, .06, .24), (L, .62, .34), P.panel, .012); B('baseline', (x0, -.252, .34), (L, .004, .05), accent, 0); B('kick', (x0, .06, .035), (L, .56, .07), P.dark, 0); B('belt', (x0, -.13, .455), (L, .16, .018), P.rubber, .003); B('beltrim', (x0, -.215, .465), (L, .008, .05), P.rail, .002); B('back', (x0, .33, .95), (L, .06, 1.3), P.panel2, .006)
    cyl('vac', (x0, .22, 1.70), .085, L, P.panel2, 'x', 'x', 40, .001); B('conebelt', (x0, .46, 1.40), (L, .30, .03), P.rubber, .003)
    for s in (.30, .62): B('beltside', (x0, s, 1.425), (L, .012, .08), P.rail, .003)
    B('toprail', (x0, .02, 2.02), (L, .06, .09), P.rail, .006); B('railcover', (x0, .24, 2.10), (L, .40, .16), P.panel, .02); B('railline', (x0, .038, 2.10), (L, .004, .06), accent, 0); B('light', (x0, .05, 1.995), (L * .98, .03, .012), glow('ledstrip', '#f4f7ff', 5.), 0)
    for i in range(0, n, 5): B('post', (i * PITCH - PITCH / 2, .22, 1.25), (.05, .06, 1.75), P.panel2, .006); B('joint', (i * PITCH - PITCH / 2, -.2505, .24), (.004, .006, .30), P.dark, 0)
    for i in range(n):
        sheet('num', (i * PITCH, .0354, 2.10), .07, .045, painted('%02d' % (i + 1), (24, 34, 48), (238, 236, 228), 110, 70, 50))
        if full and g.random() < .72: standing_cone(i * PITCH + g.uniform(-.03, .03), .46, 1.415, lot, .125, turn=g.uniform(0, 6), seg=64)
        for _ in range(int(g.integers(0, 3))): o = lathe('empty', [(.0, -.004), (.0125, -.004), (.0125, .018), (.0078, .222), (0, .224)], plastic('coptube_' + lot, '#d9622f', .35), 'x', (i * PITCH + g.uniform(-.15, .1), -.13 + g.uniform(-.04, .04), .478), 'x', 20); o.rotation_euler = (o.rotation_euler[0], o.rotation_euler[1], g.uniform(-.25, .25))
    new = [o for o in bpy.data.objects if o not in keep]; bpy.context.view_layer.update(); kit._apply(new); kit._select(new); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = 'bed'; return o

def doffer(P, x, y=0.):
    """the carriage that travels on top, swaps full cones for empty tubes"""
    accent = plastic('head_blue', '#1f56a8', .3, .5); B = lambda nme, c, s, m, b=.012, **k: box(nme, (x + c[0], y + c[1], c[2]), s, m, 'x', b, **k); B('dof', (0, -.02, 2.30), (.62, .52, .40), P.panel, .04); B('dofline', (0, -.283, 2.36), (.56, .006, .12), accent, .004); B('doflow', (0, -.13, 1.93), (.30, .16, .42), P.panel2, .03); B('dofarm', (.10, -.20, 1.74), (.05, .06, .22), P.rail, .01); sheet('dofscreen', (x + .17, y - .2812, 2.23), .14, .099, hmi('hmi_doff', 'DOFFER 1', '18', 'CONES WAITING', (('HEAD', '22'), ('LOT', 'M-204'), ('CONE', '1.89 kg')), 9)); sheet('dofplate', (x - .14, y - .2812, 2.22), .20, .0833, warning(0)); cyl('beacon', (-.22, -.05, 2.54), .035, .09, glow('beacon', '#ffb42e', 5.), 'x', 'z', 24, .01)

def put(parts, W, layer, also=''):
    out = []
    for p in parts: q = p.copy(); link(q); q.matrix_world = W @ Matrix.Translation((0, 0, 60)) @ p.matrix_world; q['layer'] = layer; q['also'] = also; q.hide_render = False; out.append(q)
    return out
def park(parts):
    for o in parts: o.location.z -= 60; o.hide_render = True
    bpy.context.view_layer.update()
