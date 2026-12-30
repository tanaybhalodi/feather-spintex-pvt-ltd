"""python grade.py [full] <scene-shape...>   turns the raw layer pictures in out/plates into the files the page loads (../film), for example: grade.py draw-tall draw-wide
Per layer: a colour picture in two sizes and a small distance picture. Per scene: one flat still for the first paint and for browsers without 3D.
What the camera never sees is left out, which makes the files much smaller. seen.js finds it, so a new render takes three steps: grade.py full <scene-shape>, node seen.js <scene-shape>, grade.py <scene-shape>
"""
import sys, os, json, base64, numpy as np
os.environ.setdefault('OPENCV_IO_ENABLE_OPENEXR', '1')
from PIL import Image
from scipy import ndimage as nd
ROOT = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(ROOT, 'out/plates'); DST = os.path.join(ROOT, '../film')
# pictures per screen shape: 'hd' for most, 's' for old phones, slow connections and data saver
SIZE = {'hd': 1., 's': .5}
QUALITY = {'bg': 84, 'b1': 84, 'b2': 84, 'mid': 86, 'fg': 87, 'top': 88, 'c1': 88, 'c2': 88, 'c3': 88, 'c4': 88, 'c5': 88, 'c6': 88}


def exr(path):
    import bpy
    i = bpy.data.images.load(path); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)[::-1]


def grade(c, g):
    """film look: a gentle curve, cool shade, warm light"""
    x = c.astype(np.float32) / 255; x = np.clip(x * g.get('gain', 1.), 0, 1.2); l = (x * [.2126, .7152, .0722]).sum(-1, keepdims=True)
    k = g.get('contrast', .10); s = lambda v: v + k * (v - .5) * v * (1 - np.clip(v, 0, 1)) * 4 * .5
    x = s(x); w = np.clip(l, 0, 1); cool, warm = np.array(g.get('cool', (.955, 1., 1.05))), np.array(g.get('warm', (1.035, 1.0, .945))); x = x * (cool * (1 - w) + warm * w); l = (x * [.2126, .7152, .0722]).sum(-1, keepdims=True); x = l + (x - l) * g.get('sat', 1.05); return np.clip(x, 0, 1)


def hidden(name, l, W, H, T):
    """the part of a layer that never comes into view, as a mask of its full picture, or None"""
    f = os.path.join(ROOT, 'out/seen', name + '.json'); o = json.load(open(f)).get(l) if os.path.exists(f) else None
    if not o: return None
    if os.path.getmtime(f) < os.path.getmtime(os.path.join(SRC, f'{name}_{l}.png')): print('   ', name, l, 'is newer than out/seen: run seen.js again'); return None
    m = np.unpackbits(np.frombuffer(base64.b64decode(o['bits']), 'uint8')).reshape(256, 256); c = o['crop']; x0, x1, y0, y1 = [round(v) for v in ((c[0] / T[0] + 1) / 2 * W, (c[2] / T[0] + 1) / 2 * W, (1 - c[3] / T[1]) / 2 * H, (1 - c[1] / T[1]) / 2 * H)]
    M = np.zeros((H, W), bool); at = lambda n: np.minimum(((np.arange(n) + .5) / n * 256).astype(int), 255); M[y0:y1, x0:x1] = m[np.ix_(at(y1 - y0), at(x1 - x0))] > 0; return nd.distance_transform_edt(~M) > ROOM


def spread(d, st):
    """the page has one distance per grid cell: the nearest thing wins, and every edge spreads outwards a little. d: 1/distance, st: pixels of d per cell"""
    r = max(1, int(round(st * 1.45))); y, x = np.mgrid[-r:r + 1, -r:r + 1]; return nd.gaussian_filter(nd.maximum_filter(d, footprint=x ** 2 + y ** 2 <= r * r + .5), .6 * st)


def standing(name, info, d):
    """1/distance of the farthest thing that stands before the background, everywhere. Beside a near part of the background the spread edge would otherwise swallow a piece of it"""
    lim = np.full(d.shape, np.inf, np.float32)
    for o in info['layers']:
        if o == 'bg' or o in info.get('views', {}): continue
        z = exr(os.path.join(SRC, f'{name}_{o}_z.exr')); a = np.asarray(Image.open(os.path.join(SRC, f'{name}_{o}.png')).convert('RGBA'))[..., 3]; n = a.shape[0] // z.shape[0]; q = 1 / np.maximum(z[..., 0], .05); m = (z[..., 3] > .5) & (a[n // 2::n, n // 2::n] > 128) & (q > d * 1.01); lim = np.where(m, np.minimum(lim, q * .985), lim)
    return lim


def run(name, full=False):
    """name: scene-shape, for example draw-tall"""
    info = json.load(open(os.path.join(SRC, name + '.json'))); TX, TY = info['tan']; out = {k: [round(v, 6) for v in info[k]] for k in ('pos', 'right', 'up', 'back', 'tan')}; g = {**GRADE.get(name.split('-')[0], {}), **info.get('grade', {})}; layers = []; kb = {'hd': 0, 's': 0}; still = None
    for l in info['layers']:
        view = info.get('views', {}).get(l); TX, TY = (view or info)['tan']
        a = np.asarray(Image.open(os.path.join(SRC, f'{name}_{l}.png')).convert('RGBA')); z = exr(os.path.join(SRC, f'{name}_{l}_z.exr')); H, W = a.shape[:2]; k = z.shape[0] / H; x0, x1, y0, y1 = 0, W, 0, H
        if l in g.get('soft', {}): a = a.copy(); a[..., 3] = nd.gaussian_filter(a[..., 3].astype(np.float32), g['soft'][l]) + .5      # thin, see-through things come out of the render grainy
        if l in g.get('cut', ()):     # where a machine is cut between two layers, the inside of the cut is pitch black: take it away, the layer behind shows what belongs there
            lab, n_ = nd.label((a[..., 3] > 128) & (a[..., :3].max(-1) <= 6), np.ones((3, 3))); at = np.setdiff1d(np.unique(lab[nd.binary_dilation(a[..., 3] < 60, iterations=4)]), [0]); at = at[nd.sum(lab > 0, lab, at) > 30] if len(at) else at
            if len(at): a = a.copy(); a[..., 3][nd.binary_dilation(np.isin(lab, at), iterations=2)] = 0
        hid = None if full or l in ('b1', 'b2') else hidden(name, l, W, H, (TX, TY))
        if hid is not None and l != 'bg': a = a.copy(); a[..., 3][hid] = 0
        if l != 'bg':     # keep only the part that has something in it
            al = a[..., 3] > 6; ys, xs = np.where(al.any(1))[0], np.where(al.any(0))[0]
            if not len(ys): continue
            m = 12; x0, x1, y0, y1 = max(0, xs[0] - m) // 8 * 8, min(W, (xs[-1] + m + 7) // 8 * 8), max(0, ys[0] - m) // 8 * 8, min(H, (ys[-1] + m + 7) // 8 * 8)
        if l in ('b1', 'b2') and g.get('sky'): q_ = a[..., 3:].astype(np.float32) / 255; a = np.concatenate([(a[..., :3] * q_ + np.array(g['sky'], np.float32) * (1 - q_) + .5).astype('uint8'), np.full(a.shape[:2] + (1,), 255, 'uint8')], 2)       # what is seen through the windows
        if l in ('b1', 'b2'): f_ = np.clip(np.linspace(0, 1, W) / .16, 0, 1); f_ = f_ * f_ * (3 - 2 * f_); a = a.copy(); a[..., 3] = (a[..., 3] * (f_[::-1] if l == 'b1' else f_)).astype('uint8')       # melts into the picture beside it
        c = a[y0:y1, x0:x1]; col = grade(c[..., :3], g); al = c[..., 3].astype(np.float32) / 255; still = col if still is None else still
        if l == 'bg' and hid is not None and hid.any(): i = nd.distance_transform_edt(hid, return_distances=False, return_indices=True); far = col[tuple(i)]; far = np.stack([nd.gaussian_filter(far[..., k], 9) for k in range(3)], -1); col = np.where(hid[..., None], far, col)       # never seen: anything plain will do
        if l != 'bg':     # the colour runs on under the transparent part, so edges get no dark line
            if not view:
                if still.shape[:2] != (H, W): still = np.asarray(Image.fromarray((still * 255 + .5).astype('uint8')).resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
                box = still[y0:y1, x0:x1]; still[y0:y1, x0:x1] = box * (1 - al[..., None]) + col * al[..., None]
            i = nd.distance_transform_edt(al < .6, return_distances=False, return_indices=True); soft = col[tuple(i)]; keep = np.clip((al - .3) / .4, 0, 1)[..., None]; col = col * keep + soft * (1 - keep)
        for size, s in SIZE.items():
            w, h = max(8, round((x1 - x0) * s)), max(8, round((y1 - y0) * s)); rgb = Image.fromarray((np.clip(col, 0, 1) * 255 + .5).astype('uint8')); rgb = rgb.resize((w, h), Image.LANCZOS) if s != 1 else rgb; f = os.path.join(DST, f'{name}-{l}' + ('-s' if size == 's' else '') + '.webp')
            if l != 'bg': A = Image.fromarray((al * 255 + .5).astype('uint8')); rgb.putalpha(A.resize((w, h), Image.LANCZOS) if s != 1 else A)
            rgb.save(f, quality=QUALITY[l] + g.get('q', 0), method=6, **({} if l == 'bg' else dict(alpha_quality=85))); kb[size] += os.path.getsize(f)
        # distance -> 1/distance
        q = z[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)]; ok = q[..., 3] > .5; d = np.where(ok, 1 / np.maximum(q[..., 0], .05), 0)
        if not ok.all(): d = d[tuple(nd.distance_transform_edt(~ok, return_distances=False, return_indices=True))]
        st = STEP[l] * k; gh, gw = max(4, round(d.shape[0] / st)), max(4, round(d.shape[1] / st)); true = d; d = spread(d, st); d = np.minimum(d, standing(name, info, true)) if l == 'bg' and g.get('under') else d; at = lambda n, m: np.linspace(0, m, n) - .5; d = nd.map_coordinates(d, np.meshgrid(at(gh, d.shape[0]), at(gw, d.shape[1]), indexing='ij'), order=1, mode='nearest')       # at the corners of the cells
        lo, hi = float(np.percentile(d, .02)), float(d.max()); lo = min(lo, hi * .995); fine = 4 if hi - lo > .6 else 1; v = (np.clip((d - lo) / (hi - lo), 0, 1) * (256 * fine - 1) + .5).astype('int32'); f = os.path.join(DST, f'{name}-{l}-z.webp')       # layers that come very near get 4 times finer steps, or straight edges would look wavy while the camera moves: the rest of the division goes into the green channel
        Image.fromarray((v if fine == 1 else np.stack([v // fine, v % fine, v * 0], -1)).astype('uint8')).save(f, lossless=True, method=6)
        for s in kb: kb[s] += os.path.getsize(f)
        layers.append({'id': l, 'crop': [round(v, 5) for v in ((x0 / W * 2 - 1) * TX, (1 - y1 / H * 2) * TY, (x1 / W * 2 - 1) * TX, (1 - y0 / H * 2) * TY)], 'disp': [round(lo, 6), round(hi, 6)], 'grid': [gw, gh], **({'fine': fine} if fine > 1 else {}), **({k: [round(v, 6) for v in view[k]] for k in ('right', 'up', 'back')} if view else {})})
    TX, TY = info['tan']; own = os.path.join(ROOT, 'out/prev', name + '-still.png')
    if os.path.exists(own): still = grade(np.asarray(Image.open(own).convert('RGB')), g)
    out['layers'] = layers; json.dump(out, open(os.path.join(DST, name + '.json'), 'w'), separators=(',', ':'))
    im = Image.fromarray((np.clip(still, 0, 1) * 255 + .5).astype('uint8')); w = 540 if TY > TX else 1280; im = im.resize((w, round(w * im.height / im.width)), Image.LANCZOS); im.save(os.path.join(DST, name + '-still.webp'), quality=70, method=6); print(name, 'KB hd', kb['hd'] // 1024, 'small', kb['s'] // 1024, 'still', os.path.getsize(os.path.join(DST, name + '-still.webp')) // 1024, [(l['id'], l['grid']) for l in layers], flush=True)


ROOM = 20         # pixels of the full picture that stay round everything that was seen
STEP = {'bg': 9, 'b1': 7, 'b2': 7, 'mid': 6, 'fg': 6, 'top': 6, 'c1': 6, 'c2': 6, 'c3': 6, 'c4': 6, 'c5': 6, 'c6': 6}         # pixels of the full picture per cell of the 3D surface
GRADE = {'card': dict(soft={'c3': 1.}), 'yarn': dict(sky=(167, 182, 198)), 'open': dict(contrast=.14, sat=1.02), 'draw': dict(contrast=.18), 'spin': dict(q=-8, cut=('fg', 'c5'), under=True), 'rove': dict(q=-5, cut=('fg',)), 'hall': dict(q=-4, under=True), 'boll': dict(contrast=.06, sat=1.03, cool=(.99, 1., 1.01), warm=(1.01, 1., .985))}        # per scene: gain, contrast, sat, cool, warm, soft: {layer: pixels} blurs its outline, under: keeps the background behind what stands before it, q: picture quality for rooms with very fine detail, sky: colour behind the windows
if __name__ == '__main__':
    a = sys.argv[1:]; full = a[:1] == ['full']
    for n in a[full:]: run(n, full)
