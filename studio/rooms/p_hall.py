"""THE SPINNING HALL at sunset, seen from above the middle aisle: row after row of ring frames running towards a glowing window wall. Behind the figures."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ringframe import *; from real import _new, _n, _coords, _ramp, _bump, _world, _mix, _math
W_ = 'wide' in sys.argv
start(21, exposure=.55); P = palette(); on('bg'); Y1 = 52.; HI = 5.4
hall(P, 9.4, -6, Y1, HI, '', lamps=(-7.1, -4.1, -2.04, 0., 2.04, 4.1, 7.1), lamp=6.5, cols=(), lanes=(), gear='LR', back=False, floor=floor_mat(), lampcol='#dfe9ff')
# the window wall at the end
box('sillwall', (0, Y1, .45), (19, .3, .9), P.wall, 'x', 0); box('lintelwall', (0, Y1, 4.95), (19, .3, .9), P.wall, 'x', 0)
for i in range(7): x = -9.6 + i * 3.2; box('pier', (x, Y1, 2.7), (.55, .3, 3.7), P.wall, 'x', 0)
for i in range(6):
    for k in range(1, 5): box('mull', (-9.6 + i * 3.2 + .275 + k * .53, Y1, 2.7), (.05, .06, 3.6), P.frame, 'x', 0)
    for z in (2.1, 3.3): box('mullh', (-8. + i * 3.2, Y1, z), (2.65, .05, .05), P.frame, 'x', 0)
on('off'); L = [section(P, 'm', plastic('tubem', '#1b365d', .4)), *extras(P, 'm', 3, (RAILS, BRACKETS))[:2]]; R = [section(P, 'w', plastic('tubew', '#c86d51', .4)), *extras(P, 'w', 5, (RAILS, BRACKETS))[:2]]      # machine, bobbins and threads, rails over the bobbins
for o in L + R: o.location.z -= 60; o.hide_render = True
bpy.context.view_layer.update()
def put(parts, x, ys, side, layer, also=''):
    for q in frame(parts, x, ys, side, layer, also): q.matrix_world = Matrix.Translation((0, 0, 60)) @ q.matrix_world; q.hide_render = False
Y = lambda a, b: [i * STEP_ for i in range(a, b)]
for k, x in enumerate((-7.14, -5.1, -3.06, -1.02, 1.02, 3.06, 5.1, 7.14)):
    kind = L if x == -1.02 else R; l = 'fg' if abs(x) < 2 else 'c1' if abs(x) < 4 else 'bg'
    for side in (-1, 1):
        if l == 'fg': put(kind[:2], x, Y(-1, 2), side, 'c3', 'mid'); put(kind[2:], x, Y(-1, 4), side, 'fg', 'mid'); put(kind[:2], x, Y(2, 6), side, 'mid', 'bg'); put(kind[2:], x, Y(4, 6), side, 'mid', 'bg')
        else: put(kind, x, Y(-1, 6), side, l, 'bg')
        put(kind, x, Y(6, 40), side, 'bg'); on(l); box('cleanrail', (x + .22 * side, 22, 2.145), (.016, 56, .040), P.rail, 'x', .003)       # all rails lie in one plane, so they stay straight when the camera moves
on('top'); cleaner(P, 1.02, 7.6, 2.385); on('c4')
for x, y, no in ((-3.06, 13., '02'), (-1.02, 21., '04'), (3.06, 17., '05'), (5.1, 9.5, '06'), (-7.14, 9., '01')): cleaner(P, x, y, 2.385, no)
LIGHT = [float(v) for v in os.environ.get('LIGHT', '11 2.6 2200 66 23').split()]          # sun: strength and height; glow of the window wall; fill from behind the camera; lamps over the aisles
# ---------------------------------------------------------------- light: the sun stands low in the windows at the end
w = bpy.context.scene.world; w.use_nodes = True; nt = w.node_tree; b_ = nt.nodes['Background']; co = _n(nt, 'TexCoord'); sp = _n(nt, 'SeparateXYZ'); nt.links.new(co.outputs['Generated'], sp.inputs[0]); nt.links.new(_ramp(nt, sp.outputs[2], [(.0, (1., .42, .14)), (.10, (1., .56, .27)), (.24, (.62, .48, .50)), (.55, (.16, .22, .42))]), b_.inputs[0]); b_.inputs[1].default_value = 2.6
sun(LIGHT[0], LIGHT[1], 176, '#ff9a4d', 1.); area(LIGHT[2], (0, Y1 - .6, 2.8), (0, 0, 1.2), 17, 3.4, '#ffa35c', 'sunset'); area(LIGHT[3], (0, -4, 5.0), (0, 6, 1), 9, 1.5, '#b9ccff', 'fill')
for x in (-4.1, 0, 4.1):
    for y in (4, 13, 24, 36): area(LIGHT[4], (x, y, 4.8), (x, y, 0), .5, 8, '#dfe9ff', 'aisle')
c = bpy.context.scene.cycles; c.diffuse_bounces = 2; c.max_bounces = 4; c.glossy_bounces = 3
if __name__ == '__main__': roll_film('hall', {'tall': ((0., -2.1, 2.98), (.0, 7., .82)), 'wide': ((.3, -2.3, 2.9), (-1.35, 7., 1.55))})
