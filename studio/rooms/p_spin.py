"""RING SPINNING: the aisle between two ring frames, hundreds of spindles running to the end of the hall. The left frame spins the melange lot."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ringframe import *
S = -1 if 'wide' in sys.argv else 1          # wide: everything mirrored, the melange frame stands on the right
start(5, exposure=.35); P = palette(); on('bg')
hall(P, 9., -5, 46, 4.6, 'R' if S > 0 else 'L', sill=1.5, head=3.7, lamps=(-6., -3., 0., 3., 6.), lamp=8.5, cols=(), lanes=(), gear='L' if S > 0 else 'R'); lint((-3, 3, -1, 16), 5000)
def parts(lot, tube, seed):
    """machine, covers, thin things in front (threads and their wire eyes, they would bend whatever stands behind them), strands from the back row of bobbins, front and rear guide bar"""
    body = section(P, lot, tube, False); more, thin, back, bar, rear = extras(P, lot, seed, (THREADS, BACKROW, FRONTBAR, BACKBAR)); eyes = section(P, lot, tube, True); kit._select([eyes, thin]); bpy.context.view_layer.objects.active = thin; bpy.ops.object.join(); return [body, more, thin, back, bar, rear]
on('off'); L = parts('m', plastic('tubem', '#1b365d', .4), 3); R = parts('w', plastic('tubew', '#c86d51', .4), 5)
for o in L + R: o.location.z -= 60; o.hide_render = True
bpy.context.view_layer.update()
def put(parts, x, ys, side, layer, also=''):       # also: the last section stands in that layer too, so no gap opens between them
    for q in frame(parts, x, ys, side, layer, also): q.matrix_world = Matrix.Translation((0, 0, 60)) @ q.matrix_world; q.hide_render = False
Y = lambda a, b: [i * STEP_ for i in range(a, b)]
# close to the camera the threads have a layer of their own: behind them stand the posts, and one distance picture can not hold both
put(L[:2], -1.02 * S, Y(-1, 1), S, 'c4', 'c3'); put(L[:2], -1.02 * S, Y(1, 3), S, 'c3', 'mid'); put(L[2:3], -1.02 * S, Y(-1, 3), S, 'fg', 'mid'); put(R[:2], 1.02 * S, Y(-1, 3), -S, 'c3', 'mid'); put(R[2:3], 1.02 * S, Y(-1, 3), -S, 'fg', 'mid')
put(L[3:4], -1.02 * S, Y(-1, 3), S, 'c5', 'mid'); put(R[3:4], 1.02 * S, Y(-1, 3), -S, 'c5', 'mid')       # the strands of the back row cross the front ones: in one layer each would bend the other
put(L[4:5], -1.02 * S, Y(-1, 3), S, 'c6', 'mid'); put(R[4:5], 1.02 * S, Y(-1, 3), -S, 'c6', 'mid')       # the front guide bar on its own stays straight
put(L[:5], -1.02 * S, Y(3, 7), S, 'mid', 'bg'); put(L, -1.02 * S, Y(7, 34), S, 'bg'); put(R, -1.02 * S, Y(7, 34), -S, 'bg')
put(R[:5], 1.02 * S, Y(3, 7), -S, 'mid', 'bg'); put(R, 1.02 * S, Y(7, 34), -S, 'bg'); put(R, 1.02 * S, Y(7, 34), S, 'bg')
for x in (-1.02, 1.02): put(R, x * S, Y(-1, 7), S if x > 0 else -S, 'c2', 'bg')       # the backs of both frames near the camera: seen through the threads, with the next aisle behind them
for x in (-5.1, 5.1): put(R, x, Y(-1, 34), 1, 'bg'); put(R, x, Y(-1, 34), -1, 'bg')
put(L[5:], -1.02 * S, Y(-1, 7), S, 'c1', 'bg'); put(R[5:], 1.02 * S, Y(-1, 7), -S, 'c1', 'bg')       # the rear guide bar on its own: the threads in front of it would bend it
on('top'); cleaner(P, -1.02 * S, 6.4, 2.55, '07', (S,)); cleaner(P, 1.02 * S, 13.5, 2.55, '08', (-S,)); on('bg')
on('c1')
for x in (-1.02, 1.02):
    for s in (-.22, .22): box('cleanrail', (x + s, 20, 2.34), (.03, 50, .05), P.rail, 'x', .004)
on('bg')
world('#a9c4e6', .8); sun(10., 13, 62 * S, '#ffd0a0', .8); area(120, (0, -2.6, 3.6), (0, 3, 1), 3, 1.4, '#fff1df', 'fill'); area(150, (9.4 * S, 6, 2.8), (0, 6, 1.2), 12, 2, '#dfeaff', 'sky1')
for y in (4, 12, 22): area(70, (0, y, 4.0), (0, y, 0), .5, 6, '#eef4ff', 'aisle')
c = bpy.context.scene.cycles; c.diffuse_bounces = 2; c.max_bounces = 4; c.glossy_bounces = 3
if __name__ == '__main__': roll_film('spin', {'tall': ((-.02, -.62, 1.52), (-.66, 1.5, 1.04)), 'wide': ((-.06, -.80, 1.48), (.34, 2.6, 1.12))})
