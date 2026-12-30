"""ROVING: a long speed frame, its flyers turning round soft bobbins of roving. The near frame runs the melange lot. Tall: the frame stands on the right; wide: on the left."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flyframe import *
S = -1 if 'wide' in sys.argv else 1
start(8, exposure=.35); P = palette(); on('bg'); band_b = plastic('bandb', '#1f4fa3', .4); band_r = plastic('bandr', '#b5262b', .4)
hall(P, 8.2, -5, 44, 5.0, 'L' if S > 0 else 'R', sill=1.5, head=4.0, lamps=(-4.8, 0., 4.8), lamp=8.5, cols=(), lanes=(-S * .30,), gear='R' if S > 0 else 'L'); lint((-3, 3, -1, 16), 6000)
on('off'); a_, *T_ = extras(P, 'm', 3); M_ = [section(P, 'm', plastic('tubem', '#1d4fa0', .35)), a_]; W_ = [section(P, 'w', plastic('tubew', '#2f7d5b', .35)), *extras(P, 'w', 5)]; park(M_ + T_ + W_)
X = S * 1.30; Y = lambda a, b: [i * LEN + .35 for i in range(a, b)]
frame(M_, X, Y(0, 1), -S, 'fg', 'mid'); frame(M_, X, Y(1, 3), -S, 'mid', 'bg'); frame(M_ + T_, X, Y(3, 9), -S, 'bg'); [(frame([t], X, Y(0, 1), -S, near, far), frame([t], X, Y(1, 3), -S, far, 'bg')) for t, near, far in zip(T_, ('c4', 'c3'), ('c2', 'c1'))]
frame(W_, X + S * 5.2, Y(-1, 16), -S, 'bg'); frame(W_, X - S * 5.4, Y(-1, 16), -S, 'bg')
on('fg'); soft_bobbin('m', [.35 + i * PIT for i in range(-3, 5)], -S, X, 16000, 4)
# the creel of the next frame on the other side of the aisle: cans of drawn sliver, one strand rising from each
sl = sliver_mat(col=(.95, .915, .845)); g = np.random.default_rng(4); n = 0
for i in range(26):
    y = .70 + i * .56
    for r in range(2):
        layer = 'fg' if y < 1.6 and r == 0 else 'mid' if y < 5 else 'bg'; on(layer); x = -S * (1.05 + r * .58 + (i % 2) * .05)
        if y < 8: sliver_can(P, x, y, .255, .98, band_b if (i + r) % 3 else band_r, sl, 1 + (i + r) % 4, 1., 24000 if y < 1.6 and r == 0 else 0)
        else: q = sliver_can(P, x, y, .255, .98, band_b if i % 3 else None, sl, 1 + i % 3) if n < 2 else None; n += 1
        if y < 8: rope('rise', bend([(x + .05, y, .93), (x + .03 * S, y + .02, 1.3), (x - .02 * S, y + .04, 2.02), (x - .5 * S, y + .04, 2.10), (x - 1.6 * S, y + .04, 2.06)], 70, 9), .0125, .0105, sl, 10, .16, 300 + i * 2 + r)
on('mid')
for q in (1.12, 1.9): cyl('creelbar', (-S * q, 8, 2.08), .02, 18, P.rail, 'x', 'y', 24, .001)
for y in np.arange(1.9, 18, 2.8): box('creelpost', (-S * 1.36, y, 1.05), (.045, .045, 2.1), P.panel2, 'x', .004)
# ---------------------------------------------------------------- light
world('#a9c4e6', .8); sun(8.5, 15, -S * 74, '#ffcf9c', .8); area(170, (-S * 7.2, 4, 3.0), (S * 1, 4, 1.0), 12, 2.2, '#dfeaff', 'sky1'); area(80, (-S * .6, -2.4, 3.4), (S * .9, 2.5, 1.), 2.6, 1.4, '#fff1df', 'fill')
for y in (5, 13, 22): area(60, (0, y, 4.3), (0, y, 0), .5, 6, '#eef4ff', 'aisle')
c = bpy.context.scene.cycles; c.diffuse_bounces = 2; c.max_bounces = 4; c.glossy_bounces = 3
if __name__ == '__main__': roll_film('rove', {'tall': ((-.10, -.42, 1.50), (.74, 1.25, 1.06)), 'wide': ((.16, -.62, 1.46), (-.62, 1.5, 1.08))})
