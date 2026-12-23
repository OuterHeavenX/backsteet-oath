"""Single things of Salt Street (make.py thing sx_salt [names]).

icicle   what falls from the vault when somebody heavy hits the floor: square in section, 12 x 22. Pictures: 0 it hangs, its upper middle at the anchor;
         1 it lies broken in cubes, the anchor is the floor under it; 2 crumbs, the same place"""
import random

from kit import salt as sa
from scn import geo
from scn.all import *


def icicle(K, i):
    x, d, r = X(K.u), D(K.y), random.Random(11 + i)
    m, g = sa.salt('#fbf5ef', glow=.10), G('icicle')
    if i == 0:
        top, t = 0., 0.
        for L, w in ((.20, .34), (.22, .27), (.18, .18), (.14, .10)):
            g.rbox(x + r.uniform(-.012, .012), d, -t - L, w, w, L + .01, .05, m)
            t += L
        for _ in range(7):
            s = r.choice((.06, .08, .10))
            g.rbox(x + r.uniform(-.17, .17), d - .14, -r.uniform(.02, .20), s, s, s, r.uniform(-.07, .07), m)
    elif i == 1:
        for px, s, h, a in ((-.17, .19, .17, .3), (.06, .23, .20, -.2), (.24, .13, .12, .5), (-.04, .12, .10, .9), (.14, .09, .08, .1), (-.29, .09, .08, .6)):
            g.rbox(x + px, d + r.uniform(-.10, .10), 0, s, s, h, a, m)
        g.rbox(x + .02, d, .19, .11, .11, .10, .4, m)
    else:
        for _ in range(15):
            s = r.choice((.035, .05, .065))
            g.rbox(x + r.gauss(0, .15), d + r.uniform(-.14, .14), 0, s, s, s, r.uniform(-.5, .5), m)
    g.build()


THINGS = dict(icicle=dict(fn=icicle, room='sx_salt', u=640, y=280, cell=(-16, 16, -12, 30), frames=3))
