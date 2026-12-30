"""Photo kit: true-to-life materials, a mill hall, film light, and layered camera pictures ("plates").
Z up, metres, the camera looks towards +Y. Shapes come from kit.py.

Every object gets a layer: o['layer'] = 'bg' | 'mid' | 'fg'. plates() renders one picture per layer from the same camera, each with a
picture of how far away every pixel is. The page (js/core/plates.js) unfolds those pictures back into 3D and moves a camera through them.
"""
import bpy, math, os, sys, time, json, numpy as np
from mathutils import Vector, Matrix, Euler, noise
import kit
from kit import hexl, link, mesh, box, lathe, cyl, tube, extrude, lump, place, smooth_by_angle, arc, ring, instance, to_mesh, _apply, _select
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'out'); PLATES = os.path.join(OUT, 'plates')
THREADS = int(os.environ.get('THREADS', '0')); LAYER = ['bg']; LAYERS = ('bg', 'b1', 'b2', 'mid', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'fg', 'top')      # from far to near
rng = np.random.default_rng(3)


def start(seed=3, samples=96, look='AgX - Medium High Contrast', exposure=0.):
    global rng; rng = np.random.default_rng(seed); LAYER[0] = 'bg'; kit.reset(seed); s = bpy.context.scene; c = s.cycles; bpy.data.materials.clear() if hasattr(bpy.data.materials, 'clear') else None
    c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'
    c.max_bounces = 7; c.diffuse_bounces = 4; c.glossy_bounces = 4; c.transmission_bounces = 6; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure; s.render.use_persistent_data = True
    if THREADS: s.render.threads_mode = 'FIXED'; s.render.threads = THREADS
    return s


def on(layer):
    """objects made from now on belong to this layer"""
    tag(); LAYER[0] = layer


def tag():
    """give every untagged object the current layer"""
    for o in bpy.context.scene.objects:
        if 'layer' not in o: o['layer'] = LAYER[0]


# ---------- materials ----------
def _new(name, base, rough, metal=0., **inp):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexl(base) if isinstance(base, str) else tuple(base) + (1,); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    for k, v in inp.items(): p.inputs[k.replace('_', ' ')].default_value = v
    return m, nt, p


def _n(nt, kind, **kw):
    n = nt.nodes.new('ShaderNode' + kind)
    for k, v in kw.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n


def _coords(nt, scale=(1, 1, 1), kind='Object'):
    c = _n(nt, 'TexCoord'); m = _n(nt, 'Mapping'); m.inputs['Scale'].default_value = scale; nt.links.new(c.outputs[kind], m.inputs['Vector']); return m.outputs[0]


def _world(nt, scale=(1, 1, 1)):
    g = _n(nt, 'NewGeometry'); m = _n(nt, 'Mapping'); m.inputs['Scale'].default_value = scale; nt.links.new(g.outputs['Position'], m.inputs['Vector']); return m.outputs[0]


def _ramp(nt, src, stops):
    r = _n(nt, 'ValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (at, c) in zip(e, stops): q.position = at; q.color = c if len(c) == 4 else tuple(c) + (1,)
    nt.links.new(src, r.inputs[0]); return r.outputs[0]


def _mix(nt, fac, a, b, blend='MIX'):
    m = _n(nt, 'Mix', data_type='RGBA', blend_type=blend)
    for sock, v in ((m.inputs[0], fac), (m.inputs[6], a), (m.inputs[7], b)):
        if hasattr(v, 'links') or hasattr(v, 'is_linked'): nt.links.new(v, sock)
        else: sock.default_value = v
    return m.outputs[2]


def _bump(nt, p, src, strength, dist=.002, sock='Normal'):
    b = _n(nt, 'Bump', Strength=strength, Distance=dist); nt.links.new(src, b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs[sock]); return b


def paint(name, col, rough=.42, dust=.35, coat=0., speck=.15):
    """powder-coated sheet metal: a little uneven, with lint dust lying on everything that faces up"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, nt, p = _new(name, col, rough, Coat_Weight=coat, Coat_Roughness=.12); L = nt.links
    big = _n(nt, 'TexNoise', Scale=1.7, Detail=5, Roughness=.62); L.new(_world(nt), big.inputs['Vector']); c0 = hexl(col); lo = tuple(x * (1 - speck) for x in c0[:3]) + (1,)
    base = _mix(nt, big.outputs[0], lo, c0)
    g = _n(nt, 'NewGeometry'); s = _n(nt, 'SeparateXYZ'); L.new(g.outputs['Normal'], s.inputs[0]); up = _n(nt, 'MapRange'); up.inputs['From Min'].default_value = .55; up.inputs['From Max'].default_value = 1; L.new(s.outputs[2], up.inputs[0])
    fine = _n(nt, 'TexNoise', Scale=26, Detail=6, Roughness=.7); L.new(_world(nt), fine.inputs['Vector']); k = _n(nt, 'Math', operation='MULTIPLY'); L.new(up.outputs[0], k.inputs[0]); r = _ramp(nt, fine.outputs[0], [(.35, (0, 0, 0)), (.7, (dust, dust, dust))]); L.new(r, k.inputs[1])
    L.new(_mix(nt, k.outputs[0], base, (.72, .69, .63, 1)), p.inputs['Base Color'])
    q = _n(nt, 'MapRange'); q.inputs['To Min'].default_value = rough - .08; q.inputs['To Max'].default_value = rough + .14; L.new(big.outputs[0], q.inputs[0]); L.new(q.outputs[0], p.inputs['Roughness'])
    peel = _n(nt, 'TexNoise', Scale=420, Detail=1); L.new(_world(nt), peel.inputs['Vector']); _bump(nt, p, peel.outputs[0], .10, .0006); return m


def metal(name, col='#c3c6c9', rough=.26, brush=(1, 1, 60), scratch=.35, aniso=0.):
    """bare steel: fine lines along one direction, a few smudges"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, nt, p = _new(name, col, rough, 1., Anisotropic=aniso); L = nt.links
    a = _n(nt, 'TexNoise', Scale=18, Detail=4, Roughness=.6); L.new(_coords(nt, brush), a.inputs['Vector']); b = _n(nt, 'TexNoise', Scale=3, Detail=5); L.new(_world(nt), b.inputs['Vector'])
    q = _n(nt, 'MapRange'); q.inputs['To Min'].default_value = rough * (1 - scratch); q.inputs['To Max'].default_value = rough * (1 + scratch) + .06; mixv = _n(nt, 'Math', operation='ADD'); half = _n(nt, 'Math', operation='MULTIPLY'); half.inputs[1].default_value = .5
    L.new(a.outputs[0], mixv.inputs[0]); L.new(b.outputs[0], mixv.inputs[1]); L.new(mixv.outputs[0], half.inputs[0]); L.new(half.outputs[0], q.inputs[0]); L.new(q.outputs[0], p.inputs['Roughness'])
    _bump(nt, p, a.outputs[0], .06, .0005); return m


def plastic(name, col, rough=.35, spec=.5, sss=0.):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, nt, p = _new(name, col, rough, Specular_IOR_Level=spec, Subsurface_Weight=sss, Subsurface_Scale=.02); return m


def worn(name, col, rough=.5, sss=.12):
    """moulded plastic that has been pushed around a mill for years: rub marks, grey smears, dirt near the floor"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, nt, p = _new(name, col, rough, Specular_IOR_Level=.4, Subsurface_Weight=sss, Subsurface_Scale=.02); L = nt.links; c0 = hexl(col); dim = lambda k, t=(1, 1, 1): tuple(v * k * q for v, q in zip(c0[:3], t)) + (1,)
    a = _n(nt, 'TexNoise', Scale=2.6, Detail=7, Roughness=.68); L.new(_world(nt), a.inputs['Vector']); base = _ramp(nt, a.outputs[0], [(.34, dim(.80, (1, .985, .95))), (.60, c0)])
    r = _n(nt, 'TexNoise', Scale=1., Detail=6, Roughness=.72, Distortion=.3); L.new(_world(nt, (1.5, 1.5, 85)), r.inputs['Vector']); w = _n(nt, 'TexNoise', Scale=5, Detail=3); L.new(_world(nt), w.inputs['Vector']); k = _n(nt, 'Math', operation='MULTIPLY'); L.new(_ramp(nt, r.outputs[0], [(.565, (0, 0, 0)), (.64, (1, 1, 1))]), k.inputs[0]); L.new(_ramp(nt, w.outputs[0], [(.44, (0, 0, 0)), (.68, (.42,) * 3)]), k.inputs[1]); base = _mix(nt, k.outputs[0], base, (.20, .19, .175, 1))
    g = _n(nt, 'NewGeometry'); s = _n(nt, 'SeparateXYZ'); L.new(g.outputs['Position'], s.inputs[0]); low = _n(nt, 'MapRange'); low.inputs['From Min'].default_value = .34; low.inputs['From Max'].default_value = .02; low.inputs['To Max'].default_value = .55; L.new(s.outputs[2], low.inputs[0]); q = _n(nt, 'Math', operation='MULTIPLY'); L.new(low.outputs[0], q.inputs[0]); L.new(_ramp(nt, w.outputs[0], [(.25, (.35,) * 3), (.7, (1, 1, 1))]), q.inputs[1]); base = _mix(nt, q.outputs[0], base, (.24, .225, .20, 1))
    L.new(base, p.inputs['Base Color']); v = _n(nt, 'MapRange'); v.inputs['To Min'].default_value = rough - .14; v.inputs['To Max'].default_value = rough + .20; L.new(a.outputs[0], v.inputs[0]); L.new(v.outputs[0], p.inputs['Roughness']); return m


def glow(name, col, strength):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, nt, p = _new(name, '#000000', .5); p.inputs['Emission Color'].default_value = hexl(col); p.inputs['Emission Strength'].default_value = strength; return m


def glass(name='glass', col='#eaf2f2', shine=.10):
    """window glass: you see through it, tinted, with a soft reflection on top"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); L = nt.links; t = _n(nt, 'BsdfTransparent', Color=hexl(col)); g = _n(nt, 'BsdfGlossy', Roughness=.03); f = _n(nt, 'LayerWeight', Blend=.5); q = _n(nt, 'Math', operation='POWER'); q.inputs[1].default_value = 5.; L.new(f.outputs['Facing'], q.inputs[0]); k = _n(nt, 'Math', operation='MULTIPLY_ADD'); k.inputs[1].default_value = .8; k.inputs[2].default_value = shine; k.use_clamp = True; x = _n(nt, 'MixShader'); L.new(q.outputs[0], k.inputs[0]); L.new(k.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); L.new(x.outputs[0], nt.nodes['Material Output'].inputs[0]); return m


def floor_mat(name='floor', col=(.235, .24, .245), gloss=.24, line=None):
    """grey epoxy floor of a mill: worn, a little cloudy, reflecting the windows"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, nt, p = _new(name, col, gloss); L = nt.links; w = _world(nt)
    a = _n(nt, 'TexNoise', Scale=.55, Detail=8, Roughness=.62, Distortion=.4); b = _n(nt, 'TexNoise', Scale=6, Detail=7, Roughness=.7); c = _n(nt, 'TexNoise', Scale=70, Detail=3)
    for t in (a, b, c): L.new(w, t.inputs['Vector'])
    d = tuple(x * .62 for x in col) + (1,); e = tuple(min(1, x * 1.3) for x in col) + (1,); base = _ramp(nt, a.outputs[0], [(.32, d), (.5, tuple(col) + (1,)), (.72, e)]); base = _mix(nt, .35, base, _ramp(nt, b.outputs[0], [(.35, d), (.7, e)]))
    L.new(base, p.inputs['Base Color']); r = _ramp(nt, b.outputs[0], [(.3, (gloss * .55,) * 3), (.72, (min(1, gloss * 1.9),) * 3)]); L.new(r, p.inputs['Roughness']); _bump(nt, p, c.outputs[0], .05, .001); return m


def plaster(name, col, rough=.85, stain=.12):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, nt, p = _new(name, col, rough, Specular_IOR_Level=.25); L = nt.links; c0 = hexl(col)
    a = _n(nt, 'TexNoise', Scale=.8, Detail=8, Roughness=.65); L.new(_world(nt, (1, 1, .35)), a.inputs['Vector']); L.new(_ramp(nt, a.outputs[0], [(.3, tuple(x * (1 - stain * 2) for x in c0[:3])), (.62, c0)]), p.inputs['Base Color'])
    b = _n(nt, 'TexNoise', Scale=60, Detail=4); L.new(_world(nt), b.inputs['Vector']); _bump(nt, p, b.outputs[0], .12, .003); return m


def sliver_mat(name='sliver', col=(.86, .79, .66), along=5., across=150., sss=.18):
    """soft rope of parallel cotton fibres. Needs uv: x once round, y metres along the rope"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, nt, p = _new(name, col, .95, Subsurface_Weight=sss, Subsurface_Scale=.012, Sheen_Weight=.35, Sheen_Roughness=.5, Specular_IOR_Level=.12); p.inputs['Subsurface Radius'].default_value = (1., .8, .55); L = nt.links; uv = _coords(nt, (across / 10, along, 1), 'UV')
    a = _n(nt, 'TexNoise', Scale=2.2, Detail=5, Roughness=.62, Distortion=.35); L.new(uv, a.inputs['Vector']); b = _n(nt, 'TexNoise', Scale=7.5, Detail=4, Roughness=.72, Distortion=.5); L.new(uv, b.inputs['Vector'])
    s = _n(nt, 'Math', operation='MULTIPLY_ADD'); s.inputs[1].default_value = .62; h = _n(nt, 'Math', operation='MULTIPLY'); h.inputs[1].default_value = .38; L.new(b.outputs[0], s.inputs[0]); L.new(a.outputs[0], h.inputs[0]); L.new(h.outputs[0], s.inputs[2]); d = tuple(x * q for x, q in zip(col, (.50, .44, .37))) + (1,); e = tuple(min(1, x * q) for x, q in zip(col, (1.08, 1.10, 1.14))) + (1,)
    L.new(_ramp(nt, s.outputs[0], [(.36, d), (.48, tuple(col) + (1,)), (.62, e)]), p.inputs['Base Color']); _bump(nt, p, s.outputs[0], 1., .011); return m


def fibre_mat(name='fibre', col=(.93, .87, .76)):
    """loose fibres: light shines through them"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, nt, p = _new(name, col, .8, Sheen_Weight=.4, Specular_IOR_Level=.3); L = nt.links; t = _n(nt, 'BsdfTranslucent', Color=tuple(col) + (1,)); mx = _n(nt, 'MixShader'); mx.inputs[0].default_value = .45; o = nt.nodes['Material Output']
    L.new(p.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m


# ---------- cotton ----------
def hairs(name, P, r, material, layer=None):
    """P: array (fibres, points, 3). r: radius in metres (number or one per point). Real curves, so hundreds of thousands are fine"""
    P = np.asarray(P, np.float32); n, k = P.shape[:2]; h = bpy.data.hair_curves.new(name); h.add_curves([k] * n); h.points.foreach_set('position', P.reshape(-1, 3).ravel())
    R = np.broadcast_to(np.asarray(r, np.float32), (n, k)).ravel() if np.ndim(r) else np.full(n * k, r, np.float32); h.points.foreach_set('radius', np.ascontiguousarray(R)); h.materials.append(material)
    o = bpy.data.objects.new(name, h); link(o); o['layer'] = layer or LAYER[0]; return o


def rope(name, path, w, h, material, seg=14, lump_=.12, seed=0, uvscale=1.):
    """a soft strand along a path: w/h half sizes (numbers or one per point), a little uneven. uv.x round, uv.y metres"""
    P = np.asarray(path, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; up = np.array([0, 0, 1.]); S = np.cross(T, up); l = np.linalg.norm(S, axis=1, keepdims=True); S = np.where(l > .15, S / np.maximum(l, 1e-6), [1, 0, 0]); U = np.cross(S, T); U /= np.linalg.norm(U, axis=1, keepdims=True) + 1e-9
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); a = np.linspace(0, 2 * np.pi, seg + 1); W = np.broadcast_to(w, (n,)); H = np.broadcast_to(h, (n,))
    f = np.array([1 + lump_ * noise.noise((x * 9 + seed * 7.7, seed * 3.1, 0)) + lump_ * .6 * noise.noise((x * 31 + seed, 5, 0)) for x in L])
    V = P[:, None] + (S[:, None] * (np.cos(a)[None, :, None] * (W * f)[:, None, None]) + U[:, None] * (np.sin(a)[None, :, None] * (H * f)[:, None, None])); k = seg + 1
    uv = np.stack([np.broadcast_to(a / (2 * np.pi), (n, k)), np.broadcast_to(L[:, None] * uvscale, (n, k))], -1).reshape(-1, 2)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing='ij'); q = i * k + j; F = np.stack([q, q + 1, q + k + 1, q + k], -1).reshape(-1, 4)
    o = fast_mesh(name, V.reshape(-1, 3), F, material, uv); o['layer'] = LAYER[0]; return o


def fast_mesh(name, V, F, material, uv=None, smooth=True):
    """quads from arrays, quick for big meshes"""
    V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); c = F.shape[1]; me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F))
    me.polygons.foreach_set('loop_start', np.arange(0, F.size, c, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.full(len(F), smooth))
    if uv is not None: l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.asarray(uv, np.float32)[F.ravel()].ravel())
    me.materials.append(material); me.update(calc_edges=True); me.validate(); return link(bpy.data.objects.new(name, me))


def fuzz(path, w, h, count, length=.03, off=.35, rad=.00006, seed=1, spread=.35, name='fuzz', material=None, pts=7, bold=.12):
    """stray fibres along a strand: they start in its skin, run along it and stand off a little"""
    g = np.random.default_rng(seed); P = np.asarray(path, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; S = np.cross(T, [0, 0, 1.]); l = np.linalg.norm(S, axis=1, keepdims=True); S = np.where(l > .15, S / np.maximum(l, 1e-6), [1, 0, 0]); U = np.cross(S, T)
    i = g.uniform(0, len(P) - 2, count); j = i.astype(int); f = (i - j)[:, None]; mix = lambda A: A[j] * (1 - f) + A[j + 1] * f; p, t, s, u = mix(P), mix(T), mix(S), mix(U); a = g.uniform(-.3, np.pi + .3, count); n = s * np.cos(a)[:, None] + u * np.sin(a)[:, None]
    root = p + s * (np.cos(a) * w)[:, None] * .93 + u * (np.sin(a) * h)[:, None] * .93; L = length * g.uniform(.4, 1.5, count); d = t * g.choice([-1, 1], count)[:, None] + g.normal(0, spread, (count, 3)); x = np.linspace(0, 1, pts); side = np.cross(t, n); ph = g.uniform(0, 6.28, count); cu = g.uniform(.4, 2.2, count)
    C = root[:, None] + (d[:, None] * x[None, :, None] + n[:, None] * (off * g.uniform(.1, 1.6, count)[:, None] * np.sin(np.pi * x * .72)[None])[..., None] + side[:, None] * (.22 * np.sin(ph[:, None] + x[None] * 6.28 * cu[:, None]))[..., None]) * L[:, None, None]
    R = rad * (1 - .7 * x)[None] * np.where(g.random(count) < bold, 3.6, 1.)[:, None]; return hairs(name, C, R, material or fibre_mat())      # a few fibres in every tuft hang together and are seen as one


def gnoise(P, f=1., seed=0.):
    """smooth noise -1..1 for whole arrays of points"""
    P = np.asarray(P, np.float64) * f + seed * 17.13; i = np.floor(P).astype(np.int64); u = P - i; w = u * u * u * (u * (u * 6 - 15) + 10); out = np.zeros(len(P))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                n = ((i[:, 0] + dx) * 374761393 + (i[:, 1] + dy) * 668265263 + (i[:, 2] + dz) * 1440662683 + 1013) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n ^= n >> 16
                g = np.stack([(n & 1023) / 511.5 - 1, ((n >> 10) & 1023) / 511.5 - 1, ((n >> 20) & 1023) / 511.5 - 1], 1); q = (g * (u - [dx, dy, dz])).sum(1); out += q * (w[:, 0] if dx else 1 - w[:, 0]) * (w[:, 1] if dy else 1 - w[:, 1]) * (w[:, 2] if dz else 1 - w[:, 2])
    return out * 1.45


def fnoise(P, f=1., seed=0., octaves=4, gain=.5):
    return sum(gnoise(P, f * 2.03 ** k, seed + k * 1.7) * gain ** k for k in range(octaves))


def verts(o):
    v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3)


def normals(o):
    v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('normal', v); return v.reshape(-1, 3)


def setverts(o, v):
    o.data.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.update()


def on_surface(o, n, seed=1, keep=None):
    """n random points on a mesh, evenly spread by area: points and normals in the object's own space. keep(points, normals) -> chance 0..1"""
    g = np.random.default_rng(seed); me = o.data; me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); V, N = verts(o), normals(o); a, b, c = V[t[:, 0]], V[t[:, 1]], V[t[:, 2]]; w = np.linalg.norm(np.cross(b - a, c - a), axis=1); i = g.choice(len(t), n, p=w / w.sum()); r1, r2 = np.sqrt(g.random(n)), g.random(n); k = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1)[..., None]
    P = (np.stack([a[i], b[i], c[i]], 1) * k).sum(1); M = (np.stack([N[t[i, 0]], N[t[i, 1]], N[t[i, 2]]], 1) * k).sum(1); M /= np.linalg.norm(M, axis=1, keepdims=True) + 1e-9
    if keep is not None: q = g.random(n) < keep(P, M); P, M = P[q], M[q]
    return P, M


def fur(o, n, length=.05, rad=.0004, lift=.5, curl=1., comb=None, seed=1, material=None, keep=None, pts=8, name='fur', sink=.25):
    """loose fibres growing out of a surface: they lie along it, curl, and some stand off. comb: a direction field f(points) the fibres follow"""
    g = np.random.default_rng(seed); P, N = on_surface(o, n, seed, keep); n = len(P); T = g.normal(size=(n, 3)) if comb is None else comb(P) + g.normal(size=(n, 3)) * .35; T -= N * (T * N).sum(1, keepdims=True); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; S = np.cross(N, T); L = length * g.uniform(.35, 1.6, n); x = np.linspace(0, 1, pts); up = lift * g.uniform(0, 1, n) ** 2.2; ph, fr = g.uniform(0, 6.28, (2, n)), g.uniform(.5, 1.6, (2, n)) * curl
    a = np.cumsum(np.cos(ph[0][:, None] * 0 + 1.9 * np.sin(ph[0][:, None] + 6.28 * fr[0][:, None] * x)), 1) / pts; b = np.cumsum(np.sin(1.9 * np.sin(ph[0][:, None] + 6.28 * fr[0][:, None] * x)), 1) / pts; h = up[:, None] * np.sin(x * 2.4) + .10 * np.sin(ph[1][:, None] + 6.28 * fr[1][:, None] * x) - sink * (x[None] < .001)
    C = P[:, None] + (T[:, None] * a[..., None] + S[:, None] * b[..., None] + N[:, None] * h[..., None]) * L[:, None, None]; R = rad * (1 - .6 * x)[None] * g.uniform(.6, 1.3, (n, 1)); f = hairs(name, C, R, material or fibre_mat()); f.matrix_world = o.matrix_world.copy(); return f


def cotton_mat(name='cottonwool', col=(.94, .925, .89), sss=.45, radius=.05):
    """a mass of loose cotton: soft white, light goes a little way in"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, nt, p = _new(name, col, 1., Subsurface_Weight=sss, Subsurface_Scale=radius, Sheen_Weight=.3, Sheen_Roughness=.6, Specular_IOR_Level=.05); p.inputs['Subsurface Radius'].default_value = (1., .82, .62); L = nt.links; w = _world(nt)
    a = _n(nt, 'TexNoise', Scale=38, Detail=8, Roughness=.75, Distortion=1.2); L.new(w, a.inputs['Vector']); b = _n(nt, 'TexNoise', Scale=5, Detail=6, Roughness=.6); L.new(w, b.inputs['Vector']); lo = tuple(x * q for x, q in zip(col, (.84, .80, .73))) + (1,); L.new(_ramp(nt, b.outputs[0], [(.32, lo), (.6, tuple(col) + (1,))]), p.inputs['Base Color']); _bump(nt, p, a.outputs[0], .8, .012); return m


def raw_cotton(name='rawcotton', col=(.90, .865, .785), trash=.5, sss=.25, reach=.02):
    """pressed raw cotton: creamy, with yellow spots and specks of leaf and seed coat"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, nt, p = _new(name, col, 1., Subsurface_Weight=sss, Subsurface_Scale=reach, Subsurface_Radius=(1., .85, .7), Sheen_Weight=.25, Specular_IOR_Level=.05); L = nt.links; w = _world(nt)
    b = _n(nt, 'TexNoise', Scale=6, Detail=7, Roughness=.68); L.new(w, b.inputs['Vector']); lo = tuple(x * q for x, q in zip(col, (.80, .72, .58))) + (1,); base = _ramp(nt, b.outputs[0], [(.30, lo), (.52, tuple(col) + (1,)), (.8, tuple(min(1, x * 1.06) for x in col) + (1,))])
    t = _n(nt, 'TexNoise', Scale=150, Detail=2, Roughness=.6); L.new(w, t.inputs['Vector']); L.new(_mix(nt, _ramp(nt, t.outputs[0], [(.70, (0, 0, 0)), (.76, (trash,) * 3)]), base, (.16, .10, .05, 1)), p.inputs['Base Color'])
    a = _n(nt, 'TexNoise', Scale=55, Detail=7, Roughness=.75, Distortion=1.0); L.new(w, a.inputs['Vector']); _bump(nt, p, a.outputs[0], .9, .010); return m


def bale(name, s, material, seed=1, step=.018, loose=0., straps=0, layers=.075):
    """a pressed block of cotton, size s, standing on z=0 round the origin: sheets with soft edges on the sides. loose: the top is torn open into tufts. straps: number of bands that bite into it"""
    h = np.array(s) / 2; r = .06; V, F, off = [], [], 0
    for a in range(3):
        b, c = [(1, 2), (2, 0), (0, 1)][a]; nb, nc = [max(3, int(round(2 * h[k] / step))) + 1 for k in (b, c)]; B, C = np.meshgrid(np.linspace(-h[b], h[b], nb), np.linspace(-h[c], h[c], nc), indexing='ij')
        for sg in (-1, 1):
            if a == 2 and sg < 0: continue
            q = np.zeros((nb * nc, 3)); q[:, a] = sg * h[a]; q[:, b] = B.ravel(); q[:, c] = C.ravel(); V.append(q); i, j = np.meshgrid(np.arange(nb - 1), np.arange(nc - 1), indexing='ij'); k = (i * nc + j).ravel() + off; f = np.stack([k, k + nc, k + nc + 1, k + 1], 1); F.append(f if sg > 0 else f[:, ::-1]); off += nb * nc
    q = np.concatenate(V); F = np.concatenate(F); c = np.clip(q, -(h - r), h - r); n = q - c; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; p = c + n * r; side = np.clip(1 - 1.4 * np.abs(n[:, 2]), 0, 1); o = seed * 7.3
    z = p[:, 2] / layers + gnoise(p * [1, 1, .3], 1.9, o) * 1.7 + gnoise(p, 6., o + 4) * .55; k = np.floor(z); f = z - k; cell = np.abs(np.sin(k * 12.9898 + o) * 43758.5453) % 1; sheet = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)) * (.35 + .65 * cell); puff = 1 - np.abs(gnoise(p, 9, o + 2)) * 1.8; fine = 1 - np.abs(gnoise(p, 24, o + 6)) * 1.8; d = side * .040 * sheet + .012 * puff + .006 * fine
    top = np.clip((p[:, 2] + h[2] * (.1 if loose else 9)) / (h[2] * 1.0), 0, 1) if loose else np.zeros(len(p)); top = top * top * (3 - 2 * top); up = np.clip(n[:, 2], 0, 1) ** 2; big, mid = 1 - np.abs(gnoise(p, 3.4, o + 8)) * 2.0, 1 - np.abs(gnoise(p, 7.5, o + 9)) * 2.0; d += loose * top * (.075 * big + .045 * mid + .016 * fine); lift = loose * up * (.10 * gnoise(p * [1, 1, 0], 2.0, o + 12) + .05 * big)
    if straps:
        X = (np.arange(straps) - (straps - 1) / 2) * s[0] / straps; dx = np.abs(p[:, 0][:, None] - X[None]).min(1); g = s[0] / straps / 2; t = np.clip(dx / g, 0, 1); d = d * .6 + .060 * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * (1 - np.abs(n[:, 0]) ** 2)
    v = p + n * d[:, None]; v[:, 2] += lift + h[2]; return fast_mesh(name, v, F, material)


def blobs(name, C, R, material, vox=.02, relax=5, sub=3):
    """one even skin round many soft balls"""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); s = bpy.context.object; sv = np.array([v.co for v in s.data.vertices]); sf = np.array([tuple(q.vertices) for q in s.data.polygons]); bpy.data.objects.remove(s); C, R = np.asarray(C, float), np.asarray(R, float); R = R if R.ndim == 2 else np.stack([R] * 3, 1); V = (sv[None] * R[:, None] + C[:, None]).reshape(-1, 3); F = (sf[None] + np.arange(len(C))[:, None, None] * len(sv)).reshape(-1, 3)
    o = fast_mesh(name, V, F, material); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m2 = o.modifiers.new('s', 'SMOOTH'); m2.factor = .6; m2.iterations = relax; kit._apply([o]); return o


def billow(P, f, seed=0., octaves=5, gain=.5, lac=2.15):
    """soft lumps with narrow creases, at several sizes, like cotton wool: 0 in the creases, about 1 on the lumps"""
    P = np.asarray(P, float); w = .35 / f * np.stack([gnoise(P, f * .8, seed + 21.), gnoise(P, f * .8, seed + 22.), gnoise(P, f * .8, seed + 23.)], 1); out = np.zeros(len(P))
    for k in range(octaves): out += np.sqrt(np.abs(gnoise(P + w, f * lac ** k, seed + 3.3 * k)) * 1.9 + 1e-4) * gain ** k
    return out / sum(gain ** k for k in range(octaves))


def cotton_bale(name, s, material, seed=1, step=.006, layers=.07, rough=1., lumps=1.):
    """an opened bale: pressed sheets of cotton on the sides, torn and lumpy on top, cotton wool all over down to a few millimetres"""
    h = np.array(s) / 2; r = .055; V, F, off = [], [], 0
    for a in range(3):
        b, c = [(1, 2), (2, 0), (0, 1)][a]; nb, nc = [max(3, int(round(2 * h[k] / step))) + 1 for k in (b, c)]; B, C = np.meshgrid(np.linspace(-h[b], h[b], nb), np.linspace(-h[c], h[c], nc), indexing='ij')
        for sg in (-1, 1):
            if a == 2 and sg < 0: continue
            q = np.zeros((nb * nc, 3)); q[:, a] = sg * h[a]; q[:, b] = B.ravel(); q[:, c] = C.ravel(); V.append(q); i, j = np.meshgrid(np.arange(nb - 1), np.arange(nc - 1), indexing='ij'); k = (i * nc + j).ravel() + off; f = np.stack([k, k + nc, k + nc + 1, k + 1], 1); F.append(f if sg > 0 else f[:, ::-1]); off += nb * nc
    q = np.concatenate(V); F = np.concatenate(F); c = np.clip(q, -(h - r), h - r); n = q - c; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; p = c + n * r; o = seed * 7.3; side = np.clip(1.2 - 1.6 * np.abs(n[:, 2]), 0, 1); up = np.clip(n[:, 2], 0, 1) ** 2
    near = np.clip((p[:, 2] + h[2] * .1) / h[2], 0, 1); near = near * near * (3 - 2 * near)                    # how far up the side: the top third is torn loose
    z = p[:, 2] / layers + gnoise(p * [1, 1, .35], 2.1, o) * 1.3 + gnoise(p, 7., o + 4) * .55 + gnoise(p, 19., o + 5) * .22; k = np.floor(z); t = z - k; cell = np.abs(np.sin(k * 12.9898 + o) * 43758.5453) % 1; sheet = np.clip(1 - np.abs(2 * t - 1) ** 3.2, 0, 1) * (.30 + .70 * cell)
    P1 = p * np.where(side[:, None] > .5, [1, 1, 1.9], [1, 1, 1.])                                                # lumps on the sides are pressed flat
    d = side * .030 * sheet * (1 - .5 * near) + rough * (.026 * (billow(P1, 9., o + 30, 2) - .5) * (1 + .8 * near) + .017 * (billow(P1, 23., o + 40, 2) - .5) + .0085 * (billow(P1, 62., o + 50, 2 if step < .008 else 1) - .5)) + near * .05 * lumps * (billow(p, 4.2, o + 60, 2) - .45)
    lift = up * lumps * (.055 * gnoise(p * [1, 1, 0], 2.4, o + 12) + .045 * (billow(p, 6.5, o + 70, 2) - .5)); v = p + n * d[:, None]; v[:, 2] += lift + h[2]; return fast_mesh(name, v, F, material)


def tuft_shapes(k=10, seed=1, sub=3):
    """a few lumps of matted cotton, about 2 wide, flat: soft lobes, a few deep folds, wispy corners"""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); q = bpy.context.object; d = np.array([v.co for v in q.data.vertices]); f = np.array([tuple(p.vertices) for p in q.data.polygons]); bpy.data.objects.remove(q); out = []; lobe = lambda P, a, b: np.abs(gnoise(P, a, b)) * 2.2
    for i in range(k):
        o = seed * 3.1 + i * 7.7; r = 1 + .55 * gnoise(d, 1.3, o) + .30 * (lobe(d, 1.9, o + 1) - .5) + .20 * (lobe(d, 4.0, o + 2) - .5) + .10 * (lobe(d, 8.5, o + 3) - .5) + .30 * np.clip(gnoise(d, 2.7, o + 7) - .28, 0, 1); v = d * r[:, None]; v[:, 2] *= .5
        out.append(v + .20 * np.stack([gnoise(v, 1.8, o + 4), gnoise(v, 1.8, o + 5), gnoise(v, 1.8, o + 6)], 1))
    return out, f


def tufted(o, n, size, material, seed=1, sub=3, keep=None, sink=.10, name='tufts', shapes=8):
    """the skin of torn cotton: thousands of matted tufts pressed onto the surface of o. On upright sides they lie flat, in level layers. Joined into one mesh, with the matrix of o"""
    g = np.random.default_rng(seed); P, N = on_surface(o, n, seed, keep); n = len(P); shp, f = tuft_shapes(shapes, seed, sub); z = np.array([0, 0, 1.]); side = np.clip(1.25 - 1.5 * np.abs(N[:, 2]), 0, 1); lv = np.cross(z, N); l = np.linalg.norm(lv, axis=1, keepdims=True); rnd = g.normal(size=(n, 3)); rnd -= N * (rnd * N).sum(1, keepdims=True); rnd /= np.linalg.norm(rnd, axis=1, keepdims=True) + 1e-9; T = np.where(l > .2, lv / np.maximum(l, 1e-6), rnd); T = T * side[:, None] + rnd * (1 - side[:, None]) + rnd * .22; T -= N * (T * N).sum(1, keepdims=True); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    M = N + g.normal(0, .20, (n, 3)); M /= np.linalg.norm(M, axis=1, keepdims=True); T -= M * (T * M).sum(1, keepdims=True); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; S = np.cross(M, T); s = size * np.exp(g.normal(0, .34, n)); sx, sy, sz = s * (1 + .55 * side), s * (1 - .42 * side), s * (1 - .25 * side); w = g.integers(len(shp), size=n); V = np.empty((n, len(shp[0]), 3))
    for k in range(len(shp)):
        i = np.where(w == k)[0]; v = shp[k]; V[i] = P[i, None] + T[i, None] * (v[None, :, 0] * sx[i, None])[..., None] + S[i, None] * (v[None, :, 1] * sy[i, None])[..., None] + M[i, None] * ((v[None, :, 2] - sink) * sz[i, None])[..., None]
    F = (f[None] + np.arange(n)[:, None, None] * len(shp[0])).reshape(-1, 3); t = fast_mesh(name, V.reshape(-1, 3), F, material); t.matrix_world = o.matrix_world.copy(); return t


def yarn_mat(name, col, wraps=90, cross=6., depth=.0016, mix_=0., rough=.8, fuzz=.35):
    """wound yarn. Needs a lathe uv: x once round, y along the profile. cross: how steeply the wraps cross (0 = side by side, as on a ring bobbin)"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    c0 = hexl(col) if isinstance(col, str) else tuple(col) + (1,); m, nt, p = _new(name, col, rough, Sheen_Weight=fuzz, Sheen_Roughness=.45, Specular_IOR_Level=.25); L = nt.links; tc = _n(nt, 'TexCoord'); sp = _n(nt, 'SeparateXYZ'); L.new(tc.outputs['UV'], sp.inputs[0]); M = lambda op, a, b=None, c=None: _math(nt, op, a, b, c)
    n1 = _n(nt, 'TexNoise', Scale=3.5, Detail=3); L.new(_coords(nt, (cross + 1, 9, 1), 'UV'), n1.inputs['Vector']); wob = M('MULTIPLY', M('SUBTRACT', n1.outputs[0], .5), .9)
    def wrap(sign):
        a = M('ADD', M('ADD', M('MULTIPLY', sp.outputs[1], wraps), M('MULTIPLY', sp.outputs[0], sign * max(1, round(cross)))), wob); f = M('FRACT', a); h = M('SQRT', M('MAXIMUM', M('SUBTRACT', 1., M('POWER', M('ABSOLUTE', M('SUBTRACT', M('MULTIPLY', f, 2.), 1.)), 2.)), 0.)); return h, M('FLOOR', a)
    h1, i1 = wrap(1)
    if cross:
        h2, i2 = wrap(-1); s_ = _n(nt, 'TexNoise', Scale=1., Detail=2); L.new(_coords(nt, (cross * 5, wraps * .22, 1), 'UV'), s_.inputs['Vector']); k = M('GREATER_THAN', s_.outputs[0], .5); h = M('ADD', M('MULTIPLY', h1, k), M('MULTIPLY', M('MULTIPLY', h2, .92), M('SUBTRACT', 1., k)))
        h = M('MAXIMUM', h, M('MULTIPLY', M('MINIMUM', h1, h2), 1.)); i = M('ADD', M('MULTIPLY', i1, k), M('MULTIPLY', i2, M('SUBTRACT', 1., k)))
    else: h, i = h1, i1
    wn = _n(nt, 'TexWhiteNoise', noise_dimensions='1D'); L.new(i, wn.inputs['W']); dk = tuple(x * .50 for x in c0[:3]) + (1,); shade = _mix(nt, M('POWER', h, .55), dk, c0); var = _ramp(nt, wn.outputs[0], [(0, (.90,) * 3), (1, (1.,) * 3)]); shade = _mix(nt, 1., shade, var, 'MULTIPLY')
    if mix_: fl = _n(nt, 'TexNoise', Scale=60, Detail=4, Roughness=.8); L.new(_coords(nt, (cross + 2, 40, 1), 'UV'), fl.inputs['Vector']); shade = _mix(nt, _ramp(nt, fl.outputs[0], [(.42, (0, 0, 0)), (.6, (mix_,) * 3)]), shade, (.93, .90, .84, 1))
    L.new(shade, p.inputs['Base Color']); _bump(nt, p, h, 1., depth); return m


def _math(nt, op, a, b=None, c=None):
    n = _n(nt, 'Math', operation=op)
    for s_, v in zip(n.inputs, (a, b, c)):
        if v is None: continue
        if hasattr(v, 'is_linked'): nt.links.new(v, s_)
        else: s_.default_value = v
    return n.outputs[0]


def coil_path(R_out=.29, R_in=.07, loops=64, per_layer=17, w=.0175, h=.0150, dome=.05, seed=1, pts=60):
    """how a coiler lays sliver into a can: circle after circle, each turned a little further round the middle, and every new circle resting on the ones below it"""
    g = np.random.default_rng(seed); r = (R_out + R_in) / 2 - w * .4; e = (R_out - R_in) / 2 - w * .6; n = loops * pts; a = np.arange(n) / pts * 2 * np.pi; c = a / per_layer + g.uniform(0, 6); wob = np.array([noise.noise((x * .11, seed * 2.7, 0)) for x in a]); wob2 = np.array([noise.noise((x * .23, seed * 5.1, 3)) for x in a])
    rr = r * (1 + .05 * wob); x = e * np.cos(c) + rr * np.cos(a) + .004 * wob2; y = e * np.sin(c) + rr * np.sin(a)
    # drop every point onto a height map of what already lies there; soft rope, so it sinks in and bridges gaps
    N = 128; S = R_out + .05; grid = np.zeros((N, N)); gx = ((x + S) / (2 * S) * (N - 1)); gy = ((y + S) / (2 * S) * (N - 1)); z = np.zeros(n); k = int(np.ceil(w * 1.05 / (2 * S) * (N - 1))); oy, ox = np.mgrid[-k:k + 1, -k:k + 1]; d = np.hypot(ox, oy) / (w * 1.02 / (2 * S) * (N - 1)); foot = d <= 1; bump = np.sqrt(np.clip(1 - d ** 2, 0, 1)) * h * 2 * .62
    for lo in range(0, n, pts // 4):          # a quarter circle at a time
        idx = range(lo, min(n, lo + pts // 4)); base = []
        for i in idx: cx, cy = int(round(gx[i])), int(round(gy[i])); q = grid[cy - k:cy + k + 1, cx - k:cx + k + 1]; base.append(np.percentile(q[foot], 62))
        base = np.convolve(np.pad(base, 4, mode='edge'), np.ones(9) / 9, 'valid')
        for i, b in zip(idx, base): z[i] = b
        for i in idx: cx, cy = int(round(gx[i])), int(round(gy[i])); q = grid[cy - k:cy + k + 1, cx - k:cx + k + 1]; np.maximum(q, np.where(foot, z[i] + bump, 0), out=q)
    z = np.convolve(np.pad(z, 5, mode='edge'), np.hanning(11) / np.hanning(11).sum(), 'valid') + h * .6
    # soft rope packs down where most circles cross: bring the pile to the ring shape it has in a real can
    yy, xx = np.mgrid[0:N, 0:N]; rad = np.hypot(xx / (N - 1) * 2 * S - S, yy / (N - 1) * 2 * S - S) / R_out; bins = np.linspace(0, 1.12, 24); A = np.array([np.percentile(grid[(rad >= lo) & (rad < hi)], 80) if ((rad >= lo) & (rad < hi)).any() else 0 for lo, hi in zip(bins[:-1], bins[1:])]); mid = (bins[:-1] + bins[1:]) / 2
    q = np.hypot(x, y) / R_out; want = dome * 2.6 * (1 - .42 * np.clip((q - .52) / .48, 0, 1.1) ** 2 - .22 * np.clip((.5 - q) / .28, 0, 1) ** 2); f = want / np.maximum(np.interp(q, mid, A), .02); f = np.convolve(np.pad(f, 6, mode='edge'), np.hanning(13) / np.hanning(13).sum(), 'valid')
    z = z * np.minimum(f, 1.6); return np.stack([x, y, z], 1)


# ---------- the hall ----------
def area(e, loc, tgt, sx, sy, col='#ffffff', name='area', spread=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = e; l.color = hexl(col)[:3]; l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); link(o); o['layer'] = 'light'; o.visible_camera = False
    if spread: l.spread = math.radians(spread)
    return o


def sun(strength, elevation, azimuth, col='#ffdcae', size=.6):
    """elevation above the horizon, azimuth: 0 = from behind the camera (-y), 90 = from the right (+x), degrees"""
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = strength; l.color = hexl(col)[:3]; l.angle = math.radians(size); o = bpy.data.objects.new('sun', l); a, h = math.radians(azimuth), math.radians(elevation); d = Vector((math.sin(a) * math.cos(h), -math.cos(a) * math.cos(h), math.sin(h))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); link(o); o['layer'] = 'light'; return d


def world(col='#cfdcea', strength=.6):
    w = bpy.context.scene.world; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = hexl(col); b.inputs[1].default_value = strength


def quick():
    """light that has already bounced sees plain colours instead of the detailed materials: the same picture in half the time"""
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('quick'): continue
        nt = m.node_tree; p = nt.nodes.get('Principled BSDF'); o = nt.nodes.get('Material Output')
        if not p or not o or not o.inputs[0].links or not any(i.is_linked for i in p.inputs): continue
        q = nt.nodes.new('ShaderNodeBsdfPrincipled')
        for a in ('Base Color', 'Metallic', 'Roughness'): q.inputs[a].default_value = p.inputs[a].default_value
        q.inputs['Specular IOR Level'].default_value = min(.3, p.inputs['Specular IOR Level'].default_value); l = nt.nodes.new('ShaderNodeLightPath'); x = nt.nodes.new('ShaderNodeMixShader'); src = o.inputs[0].links[0].from_socket; nt.links.new(l.outputs['Is Camera Ray'], x.inputs[0]); nt.links.new(q.outputs[0], x.inputs[1]); nt.links.new(src, x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); m['quick'] = 1


# ---------- camera pictures ----------
TALL, WIDE = (.46, 1.0, 2784), (.86, .56, 2560)     # half width and half height of the picture at one metre, pixels along the longer side


def camera(shape, loc, target, res=None, roll=0.):
    """shape 'tall' (phones) or 'wide'. The page shows a part of this picture, the rest is room for the camera to move"""
    tx, ty, full = TALL if shape == 'tall' else WIDE; res = res or full; s = bpy.context.scene; c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam_' + shape, c); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); link(o); o['layer'] = 'light'
    c.sensor_fit = 'VERTICAL' if ty > tx else 'HORIZONTAL'; c.angle = 2 * math.atan(max(tx, ty)); c.clip_start = .05; c.clip_end = 400; o['shape'] = shape; o['tx'] = tx; o['ty'] = ty
    s.camera = o; k = res / max(tx, ty); s.render.resolution_x = int(round(tx * k / 8) * 8); s.render.resolution_y = int(round(ty * k / 8) * 8); s.render.resolution_percentage = 100; bpy.context.view_layer.update(); return o


def fix_uv():
    """joined meshes can lose the mark that says which uv map is drawn; without it wound yarn looks smooth"""
    for me in bpy.data.meshes:
        if len(me.uv_layers) and not any(l.active_render for l in me.uv_layers): me.uv_layers[0].active_render = True


def preview(name, samples=48):
    """everything in one picture"""
    fix_uv()
    s = bpy.context.scene; tag(); quick(); s.cycles.samples = samples; s.render.film_transparent = False; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.render.filepath = os.path.join(OUT, 'prev', name + '.png'); t = time.time(); bpy.ops.render.render(write_still=True); print('PREVIEW', name, f'{s.render.resolution_x}x{s.render.resolution_y}', round(time.time() - t, 1), 's', flush=True)


def _depth_material():
    m = bpy.data.materials.new('depth'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); c = nt.nodes.new('ShaderNodeCameraData'); e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(c.outputs['View Z Depth'], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); return m


def _basis(m): return {'right': [m[0][0], m[2][0], -m[1][0]], 'up': [m[0][1], m[2][1], -m[1][1]], 'back': [m[0][2], m[2][2], -m[1][2]]}


def plates(name, samples=16, layers=None, note=None, blur=None, views=None, few=None, again=None):
    """one picture and one distance picture per layer, all from the scene camera. Written to out/plates/<name>-<shape>_<layer>.png / _z.exr and .json
    views: layers with a picture of their own direction, from the same place: {layer: (target, half width, half height, pixels along the longer side)}. few: {layer: samples}. again: {layer: layer}, the same things once more in a view of their own.
    An object with a second layer in o['also'] is in both pictures: the last piece of a near layer also stands in the one behind it, so no gap opens between them when the camera moves"""
    again = again or {}; fix_uv()
    s = bpy.context.scene; tag(); quick(); os.makedirs(PLATES, exist_ok=True); r = s.render; cam = s.camera; vl = bpy.context.view_layer; name = f"{name}-{cam['shape']}"
    every = [l for l in LAYERS if l in again or any(o.get('layer') == l for o in s.objects)]; only = [x for x in sys.argv[1:] if x in LAYERS]; layers = only or every; obs = [o for o in s.objects if o.type in ('MESH', 'CURVES', 'CURVE') and o.get('layer') in LAYERS + ('off',)]; keep = {o.name: o.visible_camera for o in obs}; dm = _depth_material(); m = cam.matrix_world
    info = {'pos': [m[0][3], m[2][3], -m[1][3]], 'right': [m[0][0], m[2][0], -m[1][0]], 'up': [m[0][1], m[2][1], -m[1][1]], 'back': [m[0][2], m[2][2], -m[1][2]], 'tan': [cam['tx'], cam['ty']], 'layers': every, 'views': {}, **(note or {})}   # y up, as on the page
    base = (cam.rotation_euler.copy(), cam.data.sensor_fit, cam.data.angle, r.resolution_x, r.resolution_y)
    def aim(l):
        if views and l in views: tgt, tx, ty, px = views[l]; cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.sensor_fit = 'VERTICAL' if ty > tx else 'HORIZONTAL'; cam.data.angle = 2 * math.atan(max(tx, ty)); k = px / max(tx, ty); r.resolution_x = int(round(tx * k / 8) * 8); r.resolution_y = int(round(ty * k / 8) * 8); vl.update(); return {**_basis(cam.matrix_world), 'tan': [tx, ty]}
        cam.rotation_euler, cam.data.sensor_fit, cam.data.angle, r.resolution_x, r.resolution_y = base; vl.update()
    for l in every: v = aim(l); info['views'].update({l: v} if v else {})
    json.dump(info, open(os.path.join(PLATES, name + '.json'), 'w'))
    for l in layers:
        aim(l)
        for o in obs: o.visible_camera = keep[o.name] and again.get(l, l) in (o['layer'], o.get('also'))
        if blur: cam.data.dof.use_dof = l in blur; (cam.data.dof.__setattr__('focus_distance', blur[l][0]), cam.data.dof.__setattr__('aperture_fstop', blur[l][1])) if l in blur else None
        s.cycles.samples = (few or {}).get(l, samples * (2 if blur and l in blur else 1)); s.cycles.use_denoising = True; r.film_transparent = l != 'bg'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA' if l != 'bg' else 'RGB'; r.image_settings.color_depth = '8'; r.image_settings.compression = 15; r.filepath = os.path.join(PLATES, f'{name}_{l}.png'); t = time.time(); bpy.ops.render.render(write_still=True); a = time.time() - t
        cam.data.dof.use_dof = False; vl.material_override = dm; s.cycles.samples = 1; s.cycles.use_denoising = False; rx, ry, fw = r.resolution_x, r.resolution_y, s.cycles.filter_width; r.film_transparent = True; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '32'; r.filepath = os.path.join(PLATES, f'{name}_{l}_z.exr'); s.cycles.filter_width = .01; r.resolution_x //= 2; r.resolution_y //= 2; bpy.ops.render.render(write_still=True)
        vl.material_override = None; s.cycles.filter_width = fw; r.resolution_x, r.resolution_y = rx, ry; print('PLATE', name, l, f'{rx}x{ry}', round(a), 's, depth', round(time.time() - t - a), 's', flush=True)
    aim(None)
    for o in obs: o.visible_camera = keep[o.name]


def roll_film(name, cams, samples=16, **k):
    """command line: <script>.py test|plates [size] [samples] [tall|wide]. cams: {'tall': (loc, target), 'wide': (loc, target)}"""
    a = [x for x in sys.argv[1:] if not x.startswith('-')]; mode = a[0] if a else 'test'; shapes = [x for x in a if x in cams] or list(cams); nums = [int(x) for x in a if x.isdigit()]
    for sh in shapes:
        big = [n for n in nums if n > 300]; few = [n for n in nums if n <= 300]; camera(sh, *cams[sh], res=big[0] if big else (640 if mode == 'test' else None))
        if mode == 'test': preview(f'{name}-{sh}', few[0] if few else 12)
        if mode == 'plates': n = few[0] if few else samples; plates(name, n, **{'few': {'bg': max(8, round(n * .75))}, **k})
