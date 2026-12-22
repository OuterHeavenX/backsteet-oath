#!/usr/bin/env python3
"""One figure in one picture, as sharp as wanted, for pictures that show people larger than the game does (the photographs of the ending,
tools/scenery/cards):

  python3 pose.py dot offer 0 8 out.png            density 8 = 8 texels per unit (the sheets of the game have 2)
  python3 pose.py nico+tess hug 1 8 out.png        a couple (pair.py)
  python3 pose.py jett carry 0 8 out.png '{"expr": "laugh"}'     the same pose with something changed (rig.py DEFAULT_POSE: a face, a hand ..), for this one picture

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


def draw(cid, anim, i, den, more=None):
    """(picture, ox, oy); more = what this picture changes about the pose of the sheet"""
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
    g.DEN, known = den, g.anims_for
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
            i %= len(A[anim]['frames'])
            if more:
                fr = list(A[anim]['frames'])
                fr[i] = dict(fr[i], **{k: tuple(v) if isinstance(v, list) else v for k, v in more.items()})
                A[anim] = dict(A[anim], frames=fr)
                g.anims_for = lambda spec: A
            r = g.render_frame((cid, anim, i))
    finally:
        raster.Canvas.__init__, raster.Canvas.finish = init, fin
        g.anims_for = known
    return Image.frombytes('RGBA', r[3], r[2]), -r[4]['ox'], -r[4]['oy']


if __name__ == '__main__':
    if len(sys.argv) not in (6, 7):
        sys.exit(__doc__)
    cid, anim, i, den, path = sys.argv[1:6]
    den = float(den)
    im, ox, oy = draw(cid, anim, int(i), int(den) if den == int(den) else den, json.loads(sys.argv[6]) if len(sys.argv) > 6 else None)
    im.save(path + '.tmp', 'PNG')
    with open(os.path.splitext(path)[0] + '.json', 'w') as fh:
        json.dump(dict(ox=ox, oy=oy, den=den), fh)
    os.replace(path + '.tmp', path)
