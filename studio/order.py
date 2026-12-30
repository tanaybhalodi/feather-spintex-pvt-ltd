"""python order.py [scene-shape ...]   in which order should the layers of a room be drawn?
The soft edge of a layer hides whatever is drawn after it, even when that lies behind. Where a farther layer comes later, a thin line of the background shows round the nearer one.
Counts that for every pair of layers and prints the best order next to the present one. The answer goes into ORDER in film.py. Run it after film.py. Differences below about 50 cannot be seen on the page."""
import sys, json, itertools, numpy as np
from PIL import Image
from scipy import ndimage as nd
from grade import exr, SRC, ROOT


def study(name, have):
    col, al, z = [], [], []
    for l in have:
        im = Image.open(f'{SRC}/{name}_{l}.png').convert('RGBA'); a = np.asarray(im).astype(np.float32) / 255; d = exr(f'{SRC}/{name}_{l}_z.exr'); k = a.shape[0] // d.shape[0]
        ok = d[..., 3] > .5; q = np.where(ok, d[..., 0], np.inf)
        if not ok.all() and ok.any(): q = q[tuple(nd.distance_transform_edt(~ok, return_distances=False, return_indices=True))]
        q = np.repeat(np.repeat(q, k, 0), k, 1)[:a.shape[0], :a.shape[1]]; col.append(a[..., :3]); al.append(a[..., 3]); z.append(q)
    col, al, z = np.stack(col), np.stack(al), np.stack(z); n = len(have); C = np.zeros((n, n)); zz = np.where(al > .5, z, np.inf)
    for i in range(1, n):
        e = (al[i] > .04) & (al[i] < .96); oth = zz.copy(); oth[i] = np.inf; near = oth.argmin(0); dn = oth.min(0); vis = e & (dn > z[i] * 1.004) & np.isfinite(dn)
        for j in range(1, n):
            if j == i: continue
            p = vis & (near == j)
            if p.any(): C[i, j] = ((1 - al[i][p]) * np.abs(col[j][p] - col[0][p]).mean(-1)).sum()       # i drawn before j: the background shines through instead of j
    cost = lambda o: sum(C[o[a], o[b]] for a in range(n) for b in range(a + 1, n)); now = list(range(n)); best = min(((0, *p) for p in itertools.permutations(range(1, n))), key=lambda o: (round(cost(o), 3), sum(abs(a - b) for a, b in zip(o, now))))
    print(name, '\n   now ', have, round(cost(now), 1), '\n   best', [have[i] for i in best], round(cost(best), 1), '\n   ', {f'{have[i]}<{have[j]}': round(C[i, j], 1) for i in range(n) for j in range(n) if C[i, j] > 3}, flush=True)


if __name__ == '__main__':
    film = json.load(open(ROOT + '/../film/film.json'))
    for n in sys.argv[1:] or list(film): study(n, [l['id'] for l in film[n]['layers'] if 'right' not in l])       # layers with a camera of their own stay where they are
