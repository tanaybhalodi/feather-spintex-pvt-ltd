"""WINDING: a long automatic winder, cones turning on their drums, cops waiting in the round magazines. The near heads wind the melange lot. Tall: the machine stands on the right; wide: on the left."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from winder import *; from real import _new, _n, _coords, _ramp, _bump, _world, _mix, _math
S = -1 if 'wide' in sys.argv else 1
start(9, exposure=.35); P = palette(); on('bg')
hall(P, 7.8, -5, 40, 4.8, 'L' if S > 0 else 'R', sill=1.4, head=3.9, lamps=(-4.8, -.6 * S, 4.8), lamp=8.5, cols=(), lanes=(-S * .55,), gear='R' if S > 0 else 'L'); lint((-3, 3, -1, 16), 3000)
on('off'); g = np.random.default_rng(5); HM = [head(P, 'm', r, seed=i + 1) for i, r in enumerate((.112, .070, .125, .092))]; HW = [head(P, 'w', r, seed=i + 11) for i, r in enumerate((.120, .080, .055, .104, .128))]; BM = bed(P, 10, 3, 'm'); BW = bed(P, 10, 4, 'w'); park([o for h in HM + HW for o in h] + [BM, BW])
def machine(x, side, i0, i1, lot, near=True):
    """heads i0..i1 of a machine that runs along +y. side +1: the front faces +x. near: the machine beside the camera, spread over the layers top, fg, mid and c1 (its far half, apart from the wall behind it)"""
    W = lambda y: Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.pi / 2 * side, 4, 'Z')
    for i in range(i0, i1):
        layer = ('top' if i < 2 else 'fg' if i < 7 else 'mid' if i < 19 else 'c1') if near else 'bg'; H = HM if (lot == 'm' or (lot == 'mix' and i < 10)) else HW; h = H[(i * 7 + i // 3) % len(H)]; put(h if near and i < 12 else h[:1], W(i * PITCH), layer, {1: 'fg', 6: 'mid', 18: 'c1'}.get(i, '') if near else '')
    for j in range(math.floor(i0 / 10), math.ceil(i1 / 10)): put([BM if lot == 'mix' and j < 1 else BW], W(j * 10 * PITCH + (9 * PITCH if side < 0 else 0)), ('mid' if j < 2 else 'c1') if near else 'bg', 'c1' if near and j == 1 else '')
machine(S * .92, -S, 0, 90, 'mix'); machine(S * 4.2, -S, -10, 90, 'w', False); machine(-S * 3.6, S, -10, 90, 'w', False)
on('mid'); keep = set(bpy.data.objects); doffer(P, 0, 0); bpy.context.view_layer.update()
for o in set(bpy.data.objects) - keep: o.matrix_world = Matrix.Translation((S * .92, 4.7, 0)) @ Matrix.Rotation(-math.pi / 2 * S, 4, 'Z') @ o.matrix_world
# a trolley with finished cones on the other side of the aisle
on('mid')
def trolley(x, y, lot, seed):
    q = np.random.default_rng(seed)
    for z in (.24, .62, 1.0, 1.38): box('shelf', (x, y, z), (.62, 1.36, .025), P.rail, 'x', .004)
    for a in (-1, 1):
        for b in (-1, 1): box('tpost', (x + a * .30, y + b * .67, .86), (.03, .03, 1.5), P.blue, 'x', .004); cyl('twheel', (x + a * .27, y + b * .60, .07), .07, .04, P.dark, 'x', 'x', 28)
    for z in (.24, .62, 1.0, 1.38):
        for i in range(5):
            for j in range(2): standing_cone(x - .15 + j * .30, y - .53 + i * .265, z + .013, lot, .125, turn=q.uniform(0, 6), seg=64)
trolley(-S * 1.42, 3.3, 'w', 1); on('bg'); trolley(-S * 1.42, 5.4, 'm', 2); trolley(-S * 1.42, 8.2, 'w', 3)
# ---------------------------------------------------------------- light
world('#a9c4e6', .8); sun(11., 15, -S * 72, '#ffcf9c', .8); area(170, (-S * 7., 4, 3.0), (S * 1, 4, 1.0), 12, 2.2, '#dfeaff', 'sky1'); area(75, (-S * .6, -2.4, 3.2), (S * .9, 2.5, 1.1), 2.6, 1.4, '#fff1df', 'fill')
for y in (5, 13, 22): area(60, (0, y, 4.2), (0, y, 0), .5, 6, '#eef4ff', 'aisle')
c = bpy.context.scene.cycles; c.diffuse_bounces = 2; c.max_bounces = 4; c.glossy_bounces = 3
if __name__ == '__main__': roll_film('wind', {'tall': ((.02, -.42, 1.66), (.74, 1.15, 1.20)), 'wide': ((.10, -.62, 1.60), (-.60, 1.5, 1.20))})
