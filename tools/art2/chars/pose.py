#!/usr/bin/env python3
"""One figure in one picture, as sharp as wanted, for pictures that show people larger than the game does (the photographs of the ending,
tools/scenery/cards):

  python3 pose.py dot offer 0 8 out.png            density 8 = 8 texels per unit (the sheets of the game have 2)
  python3 pose.py nico+tess hug 1 8 out.png        a couple (pair.py)

The lines grow with the figure, but less than the figure does, so a large one looks drawn and not enlarged. Beside the picture stands
out.json: {"ox", "oy"} = where the feet are in the picture, "den" = its density.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import raster                            # noqa: E402

THIN = .62                               # line width against plain enlargement


def draw(cid, anim, i, den):
    """(picture, ox, oy)"""
    from PIL import Image
    k = max(1., den / 2 * (THIN if den > 3 else 1.))
    init, fin = raster.Canvas.__init__, raster.Canvas.finish

    def init2(self, *a, **kw):
        init(self, *a, **kw)
        self.line_scale = k

    def fin2(self, outline_tx=2., rim=True, rim_tx=1., mirrored=None):
        fin(self, outline_tx * k, rim, rim_tx * k, mirrored)
    raster.Canvas.__init__, raster.Canvas.finish = init2, fin2
    import gen_chars2 as g
    g.DEN = den
    try:
        if '+' in cid:
            who = cid.split('+')
            import pair
            A = pair.anims()
            r = g._pair_frame((who, anim, i % len(A[anim]['frames'])))
        elif cid == 'biscuit':
            import dog
            r = g._dog_frame((anim, i % len(dog.anims()[anim]['frames'])))
        else:
            A = g.anims_for(g.spec_for(cid))
            if anim not in A:
                sys.exit(f'{cid} has no {anim!r}; there are {" ".join(sorted(A))}')
            r = g.render_frame((cid, anim, i % len(A[anim]['frames'])))
    finally:
        raster.Canvas.__init__, raster.Canvas.finish = init, fin
    return Image.frombytes('RGBA', r[3], r[2]), -r[4]['ox'], -r[4]['oy']


if __name__ == '__main__':
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    cid, anim, i, den, path = sys.argv[1:]
    den = float(den)
    im, ox, oy = draw(cid, anim, int(i), int(den) if den == int(den) else den)
    im.save(path + '.tmp', 'PNG')
    with open(os.path.splitext(path)[0] + '.json', 'w') as fh:
        json.dump(dict(ox=ox, oy=oy, den=den), fh)
    os.replace(path + '.tmp', path)
