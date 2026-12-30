"""python leads.py [scene-shape ...]   how much nearer should the page draw each layer of a room?
Every layer is drawn a little nearer than the one before it, by one step, so that layers that touch do not flicker. Too much of it puts things in front of what should cover them.
Counts such places from where the pictures were taken (points in blobs, all points, the worst pairs) and prints the best steps under the present ones. The answer goes into LEAD in film.py. Run it after "grade.py full"."""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
from grade import exr, SRC, ROOT
UNIT = .0009 / .08      # one step of lead, in 1/metre


def truth(name, ids):
    """outline and distance of every layer, straight from the render"""
    al, z = [], []
    for l in ids:
        a = np.asarray(Image.open(f'{SRC}/{name}_{l}.png').convert('RGBA'))[..., 3].astype(np.float32) / 255; d = exr(f'{SRC}/{name}_{l}_z.exr'); k = a.shape[0] // d.shape[0]; ok = d[..., 3] > .5; q = np.where(ok, d[..., 0], np.inf)
        if not ok.all() and ok.any(): q = q[tuple(nd.distance_transform_edt(~ok, return_distances=False, return_indices=True))]
        al.append(np.ones_like(a) if l == 'bg' else a); z.append(np.repeat(np.repeat(q, k, 0), k, 1)[:a.shape[0], :a.shape[1]])
    return np.stack(al), np.stack(z)


def page(name, film):
    """what the page knows: outline and 1/distance of every layer, at half the size of the render"""
    o = film[name]; TX, TY = o['tan']; al, D = [], []; W, H = (640, 1392) if TY > TX else (1280, 832)
    X, Y = np.meshgrid(((np.arange(W) + .5) / W * 2 - 1) * TX, (1 - (np.arange(H) + .5) / H * 2) * TY)
    for l in o['layers']:
        if 'right' in l: continue
        c = l['crop']; p = np.asarray(Image.open(f'{ROOT}/../film/{name}-{l["id"]}.webp').convert('RGBA'))[..., 3].astype(np.float32) / 255; z = np.asarray(Image.open(f'{ROOT}/../film/{name}-{l["id"]}-z.webp').convert('RGB')).astype(np.float32); n = l.get('fine', 1); z = (z[..., 0] * n + z[..., 1]) / (256 * n - 1) if n > 1 else z[..., 0] / 255
        u, v = (X - c[0]) / (c[2] - c[0]), (c[3] - Y) / (c[3] - c[1]); at = lambda im: nd.map_coordinates(im, [v * (im.shape[0] - 1), u * (im.shape[1] - 1)], order=1, mode='nearest'); inside = (u >= 0) & (u <= 1) & (v >= 0) & (v <= 1)
        al.append(np.ones_like(X) if l['id'] == 'bg' else np.where(inside, at(p), 0)); D.append(l['disp'][0] + (l['disp'][1] - l['disp'][0]) * at(z))
    return [l['id'] for l in o['layers'] if 'right' not in l], np.stack(al), np.stack(D)


def study(name, film):
    ids, pa, D = page(name, film); al, z = truth(name, ids); s = al.shape[1] // pa.shape[1]; al, z = al[:, ::s, ::s][:, :pa.shape[1], :pa.shape[2]], z[:, ::s, ::s][:, :pa.shape[1], :pa.shape[2]]
    al = np.minimum(al, np.where(pa > .5, 1, 0)); zz = np.where(al > .5, z, np.inf); tru = zz.argmin(0); zt = zz.min(0); on = pa > .5; n = len(ids)
    def cost(lead, say=False):
        E = np.where(on, D + np.array(lead)[:, None, None] * UNIT + np.arange(n)[:, None, None] * 1e-6, -9); e = E.argmax(0); ze = np.take_along_axis(z, e[None], 0)[0]; bad = (e != tru) & (ze > zt * 1.01 + .04); blob = nd.binary_opening(bad, np.ones((3, 3)))
        if say: return int(blob.sum()), int(bad.sum()), {f'{ids[a]} over {ids[b]}': int(c) for a in range(n) for b in range(n) if (c := (blob & (e == a) & (tru == b)).sum()) > 60}
        return blob.sum() + .5 * bad.sum()
    now = [l.get('lead', i) for i, l in enumerate(film[name]['layers']) if 'right' not in l]; best, c0 = list(now), cost(now)
    for sweep in range(2):
        for k in range(n):
            c, v = min((cost(best[:k] + [v] + best[k + 1:]) + abs(v - now[k]) * 2, v) for v in range(-8, 13)); best[k] = v if c < cost(best) - 40 else best[k]
    print(name, dict(zip(ids, now)), cost(now, True), '\n   best', dict(zip(ids, best)), cost(best, True), flush=True); return dict(zip(ids, best))


if __name__ == '__main__':
    film = json.load(open(f'{ROOT}/../film/film.json'))
    for n in sys.argv[1:] or list(film): study(n, film)
