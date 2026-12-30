"""Small things that make a machine believable: displays, screws, warning labels, numbers painted on the covers, joints between panels."""
import glob, math, os
import bpy, numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from real import _new, _n, _world, _ramp, fast_mesh, lathe, link, tag, LAYER

FACE = {'-y': ((1, 0, 0), (0, 0, 1)), '+x': ((0, 1, 0), (0, 0, 1)), '-x': ((0, -1, 0), (0, 0, 1)), '+z': ((1, 0, 0), (0, 1, 0))}       # right and up of a label, by the side it looks to


def font_file():
    own = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'Montserrat-Black.ttf')
    return next((q for q in sorted(glob.glob('/usr/share/fonts/**/*.ttf', recursive=True)) if 'Bold' in q and 'Sans' in q and 'Oblique' not in q and 'Italic' not in q), own)


def picture(name, w, h, draw, light=0., rough=.5, back=(238, 234, 224)):
    """a material with a picture drawn by draw(d, font, w, h). light: glows like a display"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    im = Image.new('RGB', (w * 2, h * 2), back); d = ImageDraw.Draw(im); f = font_file(); draw(d, lambda s: ImageFont.truetype(f, s * 2), w, h); im = im.resize((w, h), Image.LANCZOS)
    a = np.asarray(im.transpose(Image.FLIP_TOP_BOTTOM)).astype(np.float32) / 255; b = bpy.data.images.new(name, w, h); b.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1), np.float32)], 2).ravel()); b.update()
    m, nt, p = _new(name, '#050608' if light else '#ffffff', rough); t = _n(nt, 'TexImage'); t.image = b; nt.links.new(_n(nt, 'TexCoord').outputs['UV'], t.inputs[0])
    if light: nt.links.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = light
    else: nt.links.new(t.outputs[0], p.inputs['Base Color'])
    return m


def sheet(name, c, w, h, m, side='-y', turn=0.):
    """a flat picture w by h metres around the point c, looking to one side"""
    r, u = (np.array(v, float) for v in (FACE[side] if isinstance(side, str) else side)); a = math.radians(turn); r, u = r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a); c = np.array(c, float)
    return fast_mesh(name, [c - r * w / 2 - u * h / 2, c + r * w / 2 - u * h / 2, c + r * w / 2 + u * h / 2, c - r * w / 2 + u * h / 2], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False)


def _box(d, x0, y0, x1, y1, **k): d.rectangle([v * 2 for v in (x0, y0, x1, y1)], **k)
def _text(d, x, y, s, f, fill, anchor='la'): d.text((x * 2, y * 2), s, font=f, fill=fill, anchor=anchor)


def hmi(name='hmi', title='CARD 04', big='98.4', unit='% EFFICIENCY', rows=(('SPEED', '182 m/min'), ('SLIVER', 'Ne 0.12'), ('OUTPUT', '64.2 kg/h')), seed=1, light=1.15):
    """the display of a machine: a dark screen with tiles, numbers and a running chart"""
    g = np.random.default_rng(seed)
    def draw(d, font, w, h):
        _box(d, 0, 0, w, h, fill=(16, 26, 40)); _box(d, 0, 0, w, 44, fill=(27, 92, 160)); _text(d, 16, 9, title, font(22), (240, 246, 252)); _text(d, w - 16, 12, '06:42', font(18), (200, 220, 240), 'ra')
        _box(d, 14, 58, 214, 190, fill=(24, 44, 66)); _text(d, 28, 70, big, font(56), (110, 231, 150)); _text(d, 28, 146, unit, font(15), (170, 190, 210))
        for i, (a, b) in enumerate(rows): y = 58 + i * 46; _box(d, 226, y, w - 14, y + 40, fill=(24, 44, 66)); _text(d, 238, y + 11, a, font(14), (150, 172, 196)); _text(d, w - 26, y + 9, b, font(17), (236, 242, 248), 'ra')
        x0, x1, y0, y1 = 14, w - 14, 204, h - 58; _box(d, x0, y0, x1, y1, fill=(12, 20, 31)); n = 90; v = np.convolve(g.normal(0, 1, n + 8), np.ones(5) / 5, 'same')[4:-4]; pts = [((x0 + 4 + (x1 - x0 - 8) * i / (n - 1)) * 2, ((y0 + y1) / 2 - v[i] * (y1 - y0) * .28) * 2) for i in range(n)]
        for k in range(1, 4): y = y0 + (y1 - y0) * k / 4; d.line((x0 * 2, y * 2, x1 * 2, y * 2), fill=(32, 48, 66), width=2)
        d.line(pts, fill=(255, 190, 80), width=4)
        for i, (c, t) in enumerate((((38, 140, 86), 'RUN'), ((52, 74, 98), 'LOT'), ((52, 74, 98), 'DATA'), ((150, 52, 44), 'STOP'))): a = 14 + i * (w - 28 + 8) / 4; _box(d, a, h - 46, a + (w - 28 + 8) / 4 - 8, h - 12, fill=c); _text(d, a + ((w - 28) / 4 - 6) / 2, h - 29, t, font(15), (240, 244, 248), 'mm')
    return picture(name, 480, 340, draw, light, .18)


def warning(kind=0):
    """the yellow warning sticker that sits on every guard"""
    words = (('ROTATING', 'PARTS'), ('KEEP GUARD', 'CLOSED'), ('HIGH', 'VOLTAGE'))[kind]
    def draw(d, font, w, h):
        _box(d, 0, 0, w, h, fill=(244, 190, 24)); d.polygon([(80 * 2, 18 * 2), (146 * 2, 134 * 2), (14 * 2, 134 * 2)], fill=(20, 20, 20)); d.polygon([(80 * 2, 38 * 2), (128 * 2, 124 * 2), (32 * 2, 124 * 2)], fill=(244, 190, 24))
        if kind == 2: d.polygon([(v[0] * 2, v[1] * 2) for v in ((86, 56), (66, 94), (79, 94), (72, 118), (95, 82), (82, 82))], fill=(20, 20, 20))
        else: _box(d, 75, 66, 85, 100, fill=(20, 20, 20)); _box(d, 75, 106, 85, 115, fill=(20, 20, 20))
        _box(d, 160, 14, w - 12, h - 14, fill=(250, 248, 240)); _text(d, 172, 42, words[0], font(25), (20, 20, 20)); _text(d, 172, 78, words[1], font(25), (20, 20, 20))
    return picture('warn%d' % kind, 360, 150, draw, 0, .35)


def painted(text, col=(246, 247, 248), back=(28, 77, 156), w=320, h=110, size=78, name=None):
    """a number painted on a cover. back: the colour of the cover"""
    return picture(name or 'no_' + text, w, h, lambda d, font, w, h: (_box(d, 0, 0, w, h, fill=back), _text(d, w / 2, h / 2, text, font(size), col, 'mm')), 0, .3, back)


def typeplate(name='typeplate'):
    """the small metal plate with the machine's data"""
    def draw(d, font, w, h):
        _box(d, 0, 0, w, h, fill=(196, 200, 203)); _box(d, 4, 4, w - 4, h - 4, outline=(60, 64, 70), width=3)
        for i, (a, b) in enumerate((('TYPE', 'CARD 1.6 M'), ('NO.', '0412'), ('YEAR', '2021'), ('POWER', '18.5 KW'), ('AIR', '6 BAR'))): y = 14 + i * 27; _text(d, 16, y, a, font(15), (60, 64, 70)); _text(d, 104, y, b, font(16), (30, 34, 40)); d.line((14 * 2, (y + 22) * 2, (w - 14) * 2, (y + 22) * 2), fill=(120, 124, 130), width=1)
    return picture(name, 260, 156, draw, 0, .3)


def screws(pts, n=(0, 0, 1), r=.0075, m=None):
    """round screw heads with a hexagon socket, sitting on a surface that looks towards n"""
    q = Vector(n).to_track_quat('Z', 'Y'); out = []; one = None
    for p in pts:
        if one is None: one = o = lathe('screw', [(0, r * .28), (r * .42, r * .28), (r * .46, r * .58), (r * .62, r * .62), (r * .92, r * .42), (r, r * .12), (r, 0)], m, 'x', (0, 0, 0), 'z', 24)
        else: o = one.copy(); link(o)
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; o.location = p; o['layer'] = LAYER[0]; out.append(o)
    return out


def joint(a, b, m, w=.0035, n=(0, 0, 1), lift=.0006):
    """the dark line where two panels meet, from a to b on a surface that looks towards n"""
    a, b, n = Vector(a), Vector(b), Vector(n).normalized(); s = (b - a).cross(n).normalized() * w / 2; k = n * lift
    return fast_mesh('joint', [tuple(v) for v in (a - s + k, a + s + k, b + s + k, b - s + k)], [(0, 1, 2, 3)], m, smooth=False)


def lcd(k):
    """the little display on a winding head: the number of the head and the metres wound"""
    g = np.random.default_rng(100 + k); no, m = 1 + (k * 7) % 48, int(g.integers(12, 98)) * 100
    def draw(d, font, w, h): _box(d, 0, 0, w, h, fill=(150, 206, 226)); _box(d, 0, 0, w, 30, fill=(30, 66, 96)); _text(d, 10, 5, 'HEAD %02d' % no, font(17), (235, 245, 250)); _text(d, w - 10, 40, f'{m:,}', font(38), (18, 34, 48), 'ra'); _text(d, w - 10, 88, 'm', font(19), (18, 34, 48), 'ra'); _box(d, 10, 96, 10 + int((w - 50) * m / 9800), 106, fill=(18, 34, 48))
    return picture('lcd%d' % k, 160, 120, draw, 1.05, .2)


def ticket(k, dyed=False):
    """the lot card stuck on a can"""
    lot = ('M-204', 'C-118', 'C-121', 'K-077', 'C-119')[0 if dyed else 1 + k % 4]; g = np.random.default_rng(50 + k); ink = (26, 30, 36)
    def draw(d, font, w, h):
        _box(d, 0, 0, w, h, fill=(246, 244, 236)); _box(d, 0, 0, w, 44, fill=(184, 88, 56) if dyed else ((38, 92, 158), (44, 128, 88), (204, 160, 40), (110, 74, 140))[k % 4]); _text(d, 14, 9, 'LOT ' + lot, font(25), (252, 252, 250)); _text(d, 14, 56, 'DRAWN SLIVER', font(18), ink); _text(d, 14, 84, 'NE 0.12   PASS 2', font(18), ink); _text(d, 14, 112, 'CAN %d' % g.integers(100, 400), font(18), ink); x = 150
        while x < w - 14: q = int(g.integers(2, 6)); _box(d, x, 112, x + q, h - 14, fill=ink); x += q + int(g.integers(2, 6))
    return picture('ticket%d%s' % (k % 4, 'd' if dyed else ''), 260, 168, draw, 0, .55)


def curved(name, x, y, R, z, w, h, m, angle=0., tilt=0.):
    """a sheet of paper on a round can. angle in degrees: 0 looks to -y, positive turns it to +x"""
    n = 14; u = np.linspace(0, 1, n); a = math.radians(angle) + (u - .5) * w / R; V, T = [], []
    for v in (0, 1): V += [(x + (R + .0009) * math.sin(q), y - (R + .0009) * math.cos(q), z + (v - .5) * h + (e - .5) * w * math.tan(math.radians(tilt))) for q, e in zip(a, u)]; T += [(e, v) for e in u]
    return fast_mesh(name, V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m, uv=T)


def stamp(name, w, h, draw, col=(.045, .05, .065), wear=.35, rough=.75):
    """ink printed straight onto cardboard: draw() paints white on black, only the white parts become ink, a little uneven like flexo print"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    im = Image.new('RGB', (w * 2, h * 2), (0, 0, 0)); d = ImageDraw.Draw(im); f = font_file(); draw(d, lambda s: ImageFont.truetype(f, s * 2), w, h); im = im.resize((w, h), Image.LANCZOS)
    a = np.asarray(im.transpose(Image.FLIP_TOP_BOTTOM)).astype(np.float32) / 255; b = bpy.data.images.new(name, w, h); b.colorspace_settings.name = 'Non-Color'; b.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1), np.float32)], 2).ravel()); b.update()
    m, nt, p = _new(name, col, rough, Specular_IOR_Level=.2); L = nt.links; t = _n(nt, 'TexImage'); t.image = b; L.new(_n(nt, 'TexCoord').outputs['UV'], t.inputs[0]); n = _n(nt, 'TexNoise', Scale=260, Detail=5, Roughness=.75); L.new(_world(nt), n.inputs['Vector']); k = _n(nt, 'Math', operation='MULTIPLY')
    L.new(t.outputs[0], k.inputs[0]); L.new(_ramp(nt, n.outputs[0], [(.36, (1 - wear * 1.6,) * 3), (.52, (.93,) * 3)]), k.inputs[1]); x = _n(nt, 'MixShader'); q = _n(nt, 'BsdfTransparent'); L.new(k.outputs[0], x.inputs[0]); L.new(q.outputs[0], x.inputs[1]); L.new(p.outputs[0], x.inputs[2]); L.new(x.outputs[0], nt.nodes['Material Output'].inputs[0]); return m


def handling(d, x, y, s, kind):
    """the marks on an export carton: 'up' (this side up), 'dry' (keep dry), 'hook' (no hooks). x, y: top left corner, s: size"""
    c = (255, 255, 255); X = lambda v: (x + v * s) * 2; Y = lambda v: (y + v * s) * 2; d.rounded_rectangle((X(0), Y(0), X(1), Y(1)), s * .16, outline=c, width=int(s * .10))
    if kind == 'up':
        for u in (.33, .67): d.polygon([(X(u - .15), Y(.42)), (X(u + .15), Y(.42)), (X(u), Y(.18))], fill=c); d.rectangle((X(u - .055), Y(.40), X(u + .055), Y(.72)), fill=c)
        d.rectangle((X(.18), Y(.77), X(.82), Y(.83)), fill=c)
    elif kind == 'dry':
        d.pieslice((X(.18), Y(.28), X(.82), Y(.92)), 180, 360, fill=c); d.rectangle((X(.475), Y(.58), X(.525), Y(.80)), fill=c); d.arc((X(.475), Y(.72), X(.63), Y(.86)), 0, 180, fill=c, width=int(s * .10))
        for u in (.28, .5, .72): d.line((X(u), Y(.12), X(u - .04), Y(.22)), fill=c, width=int(s * .08))
    else:
        d.line((X(.40), Y(.18), X(.40), Y(.52)), fill=c, width=int(s * .12)); d.arc((X(.38), Y(.38), X(.70), Y(.78)), 0, 180, fill=c, width=int(s * .12)); d.line((X(.24), Y(.18), X(.56), Y(.18)), fill=c, width=int(s * .12)); d.line((X(.14), Y(.86), X(.86), Y(.14)), fill=c, width=int(s * .09))


def stretch_film(name='stretchfilm'):
    """the clear film wound round a loaded pallet: nearly invisible, with long wrinkles that catch the light"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, nt, p = _new(name, '#f4f6f8', .16, Specular_IOR_Level=.8); L = nt.links; n = _n(nt, 'TexNoise', Scale=1., Detail=3, Roughness=.5, Distortion=.4); L.new(_world(nt, (1.6, 1.6, 22)), n.inputs['Vector']); b = _n(nt, 'Bump', Strength=.40, Distance=.006); L.new(n.outputs[0], b.inputs['Height']); g = _n(nt, 'BsdfGlossy', Roughness=.24); L.new(b.outputs[0], g.inputs['Normal'])
    f = _n(nt, 'LayerWeight', Blend=.30); L.new(b.outputs[0], f.inputs['Normal']); k = _ramp(nt, f.outputs['Facing'], [(.0, (.035,) * 3), (.55, (.09,) * 3), (1., (.5,) * 3)]); x = _n(nt, 'MixShader'); q = _n(nt, 'BsdfTransparent', Color=(.95, .96, .965, 1)); L.new(k, x.inputs[0]); L.new(q.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); L.new(x.outputs[0], nt.nodes['Material Output'].inputs[0]); return m
