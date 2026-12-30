"""DISPATCH: pallets of export cartons by the open loading door, evening sun coming in from the yard, one carton still open with its cones. Behind the quote form."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from winder import *; from real import _new, _n, _coords, _ramp, _bump, _world, _mix, _math
from PIL import Image, ImageDraw, ImageFont
W_ = 'wide' in sys.argv; S = -1 if W_ else 1
start(17, exposure=.4); P = palette()

from detail import picture as picture2; from detail import stamp, handling, stretch_film, sheet, painted, warning, screws, _text, _box
def picture(name, w, h, draw):
    """a printed label, drawn with PIL"""
    import glob; f = next((q for q in glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) if 'Bold' in q and 'Sans' in q and 'Oblique' not in q and 'Italic' not in q), None); im = Image.new('RGB', (w, h), (238, 234, 224)); d = ImageDraw.Draw(im); font = lambda s: ImageFont.truetype(f, s) if f else ImageFont.load_default(); draw(d, font, w, h)
    a = np.asarray(im.transpose(Image.FLIP_TOP_BOTTOM)).astype(np.float32) / 255; b = bpy.data.images.new(name, w, h); b.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1), np.float32)], 2).ravel()); b.update(); m, nt, p = _new(name, '#ffffff', .6); t = _n(nt, 'TexImage'); t.image = b; nt.links.new(_n(nt, 'TexCoord').outputs['UV'], t.inputs[0]); nt.links.new(t.outputs[0], p.inputs['Base Color']); return m
def art(d, font, w, h):
    ink = (30, 34, 41); d.rectangle((0, 0, w, 96), fill=(169, 79, 53)); d.text((34, 22), 'FEATHER SPINTEX', font=font(46), fill=(250, 248, 243)); d.text((34, 124), 'COTTON YARN ON CONES', font=font(34), fill=ink); d.line((34, 184, w - 34, 184), fill=ink, width=3); d.text((34, 204), 'COUNT', font=font(24), fill=ink); d.text((34, 252), 'LOT', font=font(24), fill=ink); d.text((34, 300), 'NET KG', font=font(24), fill=ink); g = np.random.default_rng(1); x = 300
    while x < w - 40: k = int(g.integers(2, 8)); d.rectangle((x, 214, x + k, 330), fill=ink); x += k + int(g.integers(3, 8))
label = picture('label', 640, 360, art)
def kraft(name, col):
    m, nt, p = _new(name, col, .82, Specular_IOR_Level=.2); L = nt.links; n = _n(nt, 'TexNoise', Scale=90, Detail=6, Roughness=.8); L.new(_world(nt, (1, 1, .35)), n.inputs['Vector']); b = _n(nt, 'TexNoise', Scale=2.2, Detail=3); L.new(_world(nt), b.inputs['Vector']); c0 = hexl(col); L.new(_mix(nt, 1., _ramp(nt, n.outputs[0], [(.3, tuple(x * .82 for x in c0[:3])), (.7, tuple(min(1, x * 1.12) for x in c0[:3]))]), _ramp(nt, b.outputs[0], [(.3, (.86,) * 3), (.7, (1.,) * 3)]), 'MULTIPLY'), p.inputs['Base Color']); _bump(nt, p, n.outputs[0], .25, .0006); return m
KR = [kraft('kraft%d' % i, c) for i, c in enumerate(('#c39a68', '#b98f5c', '#cba676'))]; tape = plastic('tape', '#d2b27c', .22, .5); pallet_m = kraft('palletwood', '#b08a5a'); BX = (.60, .40, .36)
def quad(name, P_, m):
    o = mesh(name, P_, [(0, 1, 2, 3)], m, 'x', False, [(0, 0), (1, 0), (1, 1), (0, 1)]); return o
def carton(x, y, z, turn=0., k=0, lab=True):
    """a taped export carton, long side along x before the turn"""
    keep = set(bpy.data.objects); a, b, h = BX; box('carton', (0, 0, h / 2), (a, b, h), KR[k % 3], 'x', .006); box('tapetop', (0, 0, h + .0008), (a + .001, .05, .0012), tape, 'x', 0)
    for s in (-1, 1): box('tapeside', (s * (a / 2 + .0008), 0, h - .035), (.0012, .05, .07), tape, 'x', 0); box('seam', (s * (a / 2 + .0002), 0, h / 2), (.0010, .003, h - .02), P.dark, 'x', 0)
    if lab:
        for s in (-1, 1): X0, X1, Z0, Z1 = -.24, .06, .10, .27; q = [(X0, -b / 2 - .0012, Z0), (X1, -b / 2 - .0012, Z0), (X1, -b / 2 - .0012, Z1), (X0, -b / 2 - .0012, Z1)]; quad('label', [(s * p[0], s * p[1], p[2]) for p in q], label)
        for s in (-1, 1): y0, z0 = .02, .09; q = [(s * (a / 2 + .0014), -s * -.17, z0), (s * (a / 2 + .0014), -s * -.17 + s * .0 - s * .0, z0)]; quad('label', [(s * (a / 2 + .0014), s * -.17, .10), (s * (a / 2 + .0014), s * .13, .10), (s * (a / 2 + .0014), s * .13, .27), (s * (a / 2 + .0014), s * -.17, .27)], label)
    bpy.context.view_layer.update(); W = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z')
    for o in set(bpy.data.objects) - keep: o.matrix_world = W @ o.matrix_world
wrap_m = stretch_film()
def pallet(x, y, turn=0., tall_=5, seed=1, top=99, wrap=True):
    """a wooden pallet with layers of cartons"""
    g = np.random.default_rng(seed); keep = set(bpy.data.objects)
    for i in range(7): box('plank', (0, -.54 + i * .18, .135), (1.22, .11, .022), pallet_m, 'x', .002)
    for i in (-1, 0, 1): box('skid', (i * .55, 0, .06), (.10, 1.18, .10), pallet_m, 'x', .002); box('foot', (i * .55, 0, .011), (.10, 1.18, .022), pallet_m, 'x', .002)
    n = 0
    for l in range(tall_):
        for i in range(2):
            for j in range(3):
                if n >= top: break
                carton(-.302 + i * .604 + g.normal(0, .004), -.404 + j * .404 + g.normal(0, .004), .148 + l * (BX[2] + .001), (math.pi if g.random() < .5 else 0) + g.normal(0, .008), int(g.integers(3))); n += 1
    H_ = tall_ * (BX[2] + .001)
    if wrap: box('film', (0, 0, .10 + (H_ + .056) / 2), (1.236, 1.240, H_ + .056), wrap_m, 'x', .03)
    bpy.context.view_layer.update(); W = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(turn, 4, 'Z')
    for o in set(bpy.data.objects) - keep: o.matrix_world = W @ o.matrix_world

# ---------------------------------------------------------------- the loading hall, its big door open to the yard
on('bg'); Y1 = 13.; hall(P, 7.5, -5, Y1, 6.0, '', lamps=(-3.6, 1.2), lamp=5., cols=(), lanes=(-1.1 * S, 1.6 * S), gear='', back=False); DX = .45 * S; DW, DH = 3.6, 3.9
for s in (-1, 1): a = 7.6 - s * DX - DW / 2; box('endwall', (s * (7.6) - s * a / 2, Y1, 3.), (a, .3, 6.), P.wall, 'x', 0); box('doorpost', (DX + s * (DW / 2 + .06), Y1 - .17, DH / 2), (.14, .10, DH), P.yellow, 'x', .01)
box('overdoor', (DX, Y1, (DH + 6.) / 2), (DW, .3, 6. - DH), P.wall, 'x', 0); cyl('shutter', (DX, Y1 - .32, DH + .22), .24, DW + .3, P.rail, 'x', 'x', 48); box('doorhead', (DX, Y1 - .16, DH + .02), (DW + .3, .12, .12), P.dark, 'x', .01)
box('yard', (0, Y1 + 40, -.06), (160, 80, .1), paint('concrete', '#8d8880', .85, 0, 0, .4), 'x', 0); g = np.random.default_rng(4)
for i in range(26): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=(g.uniform(-60, 60), g.uniform(70, 90), 1)); o = bpy.context.object; o.scale = (g.uniform(4, 8), 4, g.uniform(4, 9)); o.data.materials.append(paint('trees', '#2c3420', .9, 0))
# what hangs on the end wall: dock number, door control with its cable, lamp, extinguisher, notices, a clock, pipes
wy = Y1 - .152; sg = lambda n, x, z, w, h, m: sheet(n, (x, wy - .006, z), w, h, m); xl, xr = DX - DW / 2 - .75, DX + DW / 2 + .62
for s in (-1, 1): a = 7.6 - s * DX - DW / 2 - .13; box('dado', (s * 7.6 - s * a / 2, Y1 - .155, .6), (a, .012, 1.2), P.lower, 'x', 0)
box('dockplate', (xl, wy, 2.95), (.92, .02, .62), P.blue, 'x', .004); sheet('dockno', (xl, wy - .0115, 2.95), .86, .56, painted('DOCK 1', w=430, h=280, size=88)); box('dlampbox', (xl, wy - .06, 2.35), (.20, .12, .44), P.dark, 'x', .012)
for z, c, e in ((2.46, '#ff3a2c', .5), (2.24, '#2fe07a', 9.)): cyl('docklamp', (xl, wy - .125, z), .066, .02, glow('dock' + c, c, e), 'x', 'y', 32, .004)
box('control', (xr, wy - .05, 1.42), (.24, .10, .40), P.yellow, 'x', .012); box('controlf', (xr, wy - .102, 1.42), (.18, .006, .33), P.panel2, 'x', .002); tube('conduit', [(xr, wy - .03, 1.62), (xr, wy - .03, 4.6)], .016, P.rail, 'x', 14)
for z, m in ((1.53, P.white), (1.42, P.dark), (1.31, P.red)): cyl('button', (xr, wy - .112, z), .030, .022, m, 'x', 'y', 28, .005)
sg('warn', xr, 1.86, .30, .125, warning(1)); xe = xr + .75
lathe('ext', [(.0, 0), (.075, 0), (.08, .02), (.08, .42), (.05, .49), (.025, .51), (.025, .55), (0, .55)], P.red, 'x', (xe, wy - .12, .75), 'z', 40); box('exthose', (xe + .09, wy - .12, 1.0), (.02, .02, .34), P.rubber, 'x', .008); box('extsign', (xe, wy - .006, 1.72), (.28, .012, .28), P.red, 'x', 0); box('extsign2', (xe, wy - .014, 1.74), (.12, .006, .16), P.paper, 'x', 0)
for i, c in enumerate(('#1f63b0', '#2a8a4a', '#c23a2a')): xn = xl - .95 - i * .62; box('notice', (xn, wy - .006, 1.78), (.44, .012, .60), paint('n' + c, c, .4, 0), 'x', 0); box('noticep', (xn, wy - .014, 1.73), (.36, .006, .42), P.paper, 'x', 0)
cyl('clock', (xl - 1.55, wy - .03, 3.05), .24, .05, P.dark, 'x', 'y', 56, .008); cyl('clockface', (xl - 1.55, wy - .058, 3.05), .215, .006, P.paper, 'x', 'y', 56, 0); box('hand', (xl - 1.55 + .045, wy - .064, 3.05 + .035), (.13, .004, .014), P.dark, 'x', 0, rot=(0, -.66, 0)); box('hand', (xl - 1.55, wy - .066, 3.05 - .075), (.012, .004, .17), P.dark, 'x', 0)
for z, r_, m in ((4.72, .055, P.red), (4.90, .032, P.rail), (5.0, .032, P.rail)): tube('wpipe', [(-7.4, wy - .10, z), (7.4, wy - .10, z)], r_, m, 'x', 18)
for x in np.arange(-6.6, 7.2, 2.2): box('wclip', (x, wy - .05, 4.86), (.05, .10, .46), P.rail, 'x', .004)
for s in (-1, 1): box('bumper', (DX + s * 1.05, Y1 - .20, .42), (.24, .12, .56), P.rubber, 'x', .02); tube('bollard', [(DX + s * 2.25, Y1 - .75, 0), (DX + s * 2.25, Y1 - .75, 1.0)], .075, P.yellow, 'x', 28); lathe('bcap', [(0, .03), (.05, .022), (.075, 0)], P.yellow, 'x', (DX + s * 2.25, Y1 - .75, 1.0), 'z', 28)
# a container truck waiting in the yard, its doors open towards the hall
tx, ty = DX + .1 * S, Y1 + 1.2; cont = paint('container', '#a5472d', .5, .2)
for s in (-1, 1): box('cside', (tx + s * 1.2, ty + 3.05, 2.35), (.06, 6.1, 2.5), cont, 'x', .01); box('cdoor', (tx + s * 1.82, ty - .02, 2.35), (1.16, .06, 2.5), cont, 'x', .01); box('cbar', (tx + s * 1.7, ty - .08, 2.35), (.04, .05, 2.3), P.rail, 'x', .005)
box('croof', (tx, ty + 3.05, 3.62), (2.46, 6.1, .06), cont, 'x', .01); box('cfloor', (tx, ty + 3.05, 1.10), (2.46, 6.1, .08), pallet_m, 'x', 0); box('cend', (tx, ty + 6.1, 2.35), (2.4, .06, 2.5), cont, 'x', 0)
for i in range(14): box('crib', (tx + 1.165, ty + .3 + i * .42, 2.35), (.03, .10, 2.4), cont, 'x', .004); box('crib', (tx - 1.165, ty + .3 + i * .42, 2.35), (.03, .10, 2.4), cont, 'x', .004)
for s in (-.8, .8): box('wheel', (tx + s, ty + 2, .5), (.3, 1., 1.), P.rubber, 'x', .2)
box('ramp', (DX, Y1 + .55, .52), (2.3, 1.9, .06), P.rail, 'x', .004, rot=(math.radians(30), 0, 0))
for i in range(3):
    for j in range(4): carton(tx - .62 + i * .62, ty + 2.6, 1.15 + j * .362, 0, i + j, True)
for k, (x, y, n, t) in enumerate(((-3.6, 9.2, 5, .02), (-3.6, 7.6, 5, -.02), (-4.95, 9.3, 5, .01), (-4.95, 7.7, 5, 0), (-4.95, 6.1, 5, .02), (4.6, 9.6, 5, .02), (4.6, 8.1, 5, 0), (5.95, 9.6, 5, .01), (5.95, 8.0, 4, .02), (4.6, 6.5, 4, -.02))): pallet(x * S, y, t, n, 20 + k)
on('mid'); pallet(-2.35 * S, 5.2, .03, 5, 3); pallet(3.05 * S, 5.0, -.04, 4, 5); pallet(-3.7 * S, 4.6, -.02, 5, 8)
# ---------------------------------------------------------------- in front: the packing table with an open carton full of cones
on('fg'); T = .74; X0 = (.30 if not W_ else -.42); Y0 = 1.72; box('ptable', (X0, Y0, T - .02), (1.7, .84, .04), P.steelbox, 'x', .006); box('ptedge', (X0, Y0 - .425, T - .03), (1.7, .02, .06), P.blue, 'x', .004)
for a in (-1, 1):
    for b in (-1, 1): box('pleg', (X0 + a * .78, Y0 + b * .36, T / 2 - .02), (.05, .05, T - .04), P.panel2, 'x', .004)
def open_carton(x, y, z, turn):
    keep = set(bpy.data.objects); a, b, h = .66, .46, .20; t = .006
    for s in (-1, 1): box('w', (0, s * b / 2, h / 2), (a, t, h), KR[0], 'x', .001); box('w', (s * a / 2, 0, h / 2), (t, b, h), KR[0], 'x', .001)
    box('w', (0, 0, .004), (a, b, t), KR[0], 'x', .001)
    for s in (-1, 1): box('flap', (0, s * (b / 2 + .075), h + .035), (a - .01, .17, t), KR[1], 'x', .001, rot=(s * .55, 0, 0)); box('flap', (s * (a / 2 + .06), 0, h - .055), (.16, b - .01, t), KR[1], 'x', .001, rot=(0, s * .85, 0))
    def print_(d, font, w, h):
        c = (255, 255, 255); _text(d, 22, 26, 'FEATHER SPINTEX', font(76), c); d.line((24 * 2, 128 * 2, 770 * 2, 128 * 2), fill=c, width=10); _text(d, 24, 148, '100% COTTON YARN ON CONES', font(41), c); _text(d, 24, 212, 'NE 30/1 COMBED       MADE IN INDIA', font(27), c)
        for i, k in enumerate(('up', 'dry', 'hook')): handling(d, 818 + i * 142, 72, 126, k)
    sheet('print', (0, -b / 2 - t / 2 - .0007, .099), .60, .60 * 280 / 1260, stamp('cartonprint', 1260, 280, print_)); sheet('seamline', (.0, -b / 2 - t / 2 - .0005, h - .004), a - .004, .0022, P.dark)
    g = np.random.default_rng(3)
    for i in range(3):
        for j in range(2): standing_cone(-.213 + i * .213, -.108 + j * .216, .010, 'm' if (i, j) in ((0, 0), (1, 0)) else 'w', .100, turn=g.uniform(0, 6), seg=96)
    bpy.context.view_layer.update(); W = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z')
    for o in set(bpy.data.objects) - keep: o.matrix_world = W @ o.matrix_world
open_carton(X0 - .28 * S, Y0 - .06, T, .16 * S); 
for k, (dx, dy, lot) in enumerate(((.28, -.20, 'm'), (.50, -.06, 'w'), (.34, .10, 'w'))): threads(standing_cone(X0 + dx * S, Y0 + dy, T, lot, .100, turn=1. + k)[0], lot, .100, k + 1)
# tools of the packing table: tape dispenser, packing list on a clipboard, pen
tx_, ty_ = (X0 - .62, Y0 - .24) if W_ else (X0 + .19, Y0 - .335); tapem = plastic('taperoll', '#b98a4e', .28, .5)
lathe('taperoll', [(.038, -.024), (.056, -.024), (.056, .024), (.038, .024), (.038, -.024)], tapem, 'x', (tx_, ty_, T + .060), 'x', 56); lathe('tapecore', [(.034, -.0245), (.038, -.0245), (.038, .0245), (.034, .0245), (.034, -.0245)], kraft('core', '#c9b08a'), 'x', (tx_, ty_, T + .060), 'x', 48)
clip_ = plastic('clipboard', '#3a4350', .5); cx_, cy_ = X0 + .10 * S, Y0 - .33
def list_(d, font, w, h):
    ink = (40, 46, 56); _box(d, 0, 0, w, h, fill=(250, 249, 245)); _text(d, 24, 22, 'PACKING LIST', font(26), ink); _text(d, w - 24, 26, 'NO. 0418', font(18), ink, 'ra'); g = np.random.default_rng(8)
    for i in range(13):
        y = 78 + i * 26; d.line((24 * 2, (y + 20) * 2, (w - 24) * 2, (y + 20) * 2), fill=(170, 176, 184), width=2)
        for x, n in ((26, 5), (120, 9), (268, 5)): _text(d, x, y, ''.join(g.choice(list('0123456789'), n - 2)) + ' KG', font(14), ink)
if not W_: cx_ += 3.       # out of the picture on phones
o1 = box('board', (0, 0, T + .004), (.235, .325, .006), clip_, 'x', .003); o2 = sheet('list', (0, -.008, T + .0082), .205, .285, picture2('plist', 360, 500, list_), '+z'); o3 = box('clamp', (0, .148, T + .012), (.10, .026, .012), P.chrome if hasattr(P, 'chrome') else P.rail, 'x', .004)
for o in (o1, o2, o3): bpy.context.view_layer.update(); o.matrix_world = Matrix.Translation((cx_ + .36 * S, cy_ + .02, 0)) @ Matrix.Rotation(-.22 * S, 4, 'Z') @ o.matrix_world
lint((-3, 3, 0, 12), 2500)
# ---------------------------------------------------------------- light: the evening sun stands in the door
w = bpy.context.scene.world; w.use_nodes = True; nt = w.node_tree; b_ = nt.nodes['Background']; co = _n(nt, 'TexCoord'); sp = _n(nt, 'SeparateXYZ'); nt.links.new(co.outputs['Generated'], sp.inputs[0]); nt.links.new(_ramp(nt, sp.outputs[2], [(.0, (1., .60, .30)), (.12, (1., .72, .46)), (.3, (.60, .62, .70)), (.7, (.26, .40, .66))]), b_.inputs[0]); b_.inputs[1].default_value = 1.7
sun(13., 14, 160 * S, '#ffb46c', .8); area(260, (DX, Y1 - .4, 2.2), (0, 0, .8), 3.4, 3.6, '#ffc488', 'door'); area(130, (-1.5 * S, -2.6, 3.6), (0, 2.5, .8), 3.4, 1.6, '#e2ebff', 'fill'); area(120, (0, 5, 5.4), (0, 5, 0), 6, 6, '#eef3ff', 'top')
c = bpy.context.scene.cycles; c.diffuse_bounces = 3; c.max_bounces = 5; c.glossy_bounces = 3
if __name__ == '__main__': roll_film('pack', {'tall': ((.06, .42, 1.40), (.20, 2.4, 1.06)), 'wide': ((.10, -.35, 1.50), (-.02, 3.2, 1.16))})
