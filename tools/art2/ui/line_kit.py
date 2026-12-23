"""A canvas in units of the game for the small pictures of A Hundred Lamps: U(width, height, density).

Works like vec.Layer, but every coordinate and every width is in units, whatever the density is. part() is a shape with a dark
contour, a shadow away from the lamp (upper left) and a light edge towards it; bare() the same without the contour."""
import math
import os

import numpy as np
from PIL import Image, ImageFont

from vec import Layer, hx, mix, tones, bez, rot_pts, ell_pts, star_pts, shift, dilate, INK, F_BUNGEE, F_COND_B, F_BARLOW_B, ROOT  # noqa: F401

FONTS = os.path.join(ROOT, 'tools', 'scenery', 'fonts')
F = {k: os.path.join(FONTS, v) for k, v in dict(slab='AlfaSlabOne-Regular.ttf', bebas='BebasNeue-Regular.ttf', deco='Federo-Regular.ttf', lime='Limelight-Regular.ttf', script='Yellowtail-Regular.ttf',
     oleo='OleoScript-Bold.ttf', marker='PermanentMarker-Regular.ttf', rock='RockSalt-Regular.ttf', brush='SedgwickAveDisplay-Regular.ttf', rye='Rye-Regular.ttf', stencil='StardosStencil-Bold.ttf', abril='AbrilFatface-Regular.ttf',
     poiret='PoiretOne-Regular.ttf', lobster='Lobster-Regular.ttf', pacifico='Pacifico-Regular.ttf').items()}
F.update(bungee=F_BUNGEE, cond=F_COND_B, barlow=F_BARLOW_B)
_mono = '/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf'
F['type'] = _mono if os.path.exists(_mono) else F['slab']                # the one typewriter in the building


class U(Layer):
    def __init__(self, w, h, den=4, sub=4):
        super().__init__(w, h, den * sub)
        self.den, self.sub = den, sub

    def image(self):
        s, h, w = self.sub, self.h * self.den, self.w * self.den
        c = self.c.reshape(h, s, w, s, 3).mean(axis=(1, 3))
        a = self.a.reshape(h, s, w, s).mean(axis=(1, 3))
        rgb = np.where(a[..., None] > 1e-4, c / np.maximum(a[..., None], 1e-4), 0)
        return Image.fromarray(np.dstack([np.clip(rgb, 0, 1) * 255, np.clip(a, 0, 1) * 255]).round().astype(np.uint8), 'RGBA')

    def bare(self, m, col, sh=.7, li=.35, light=(-.7, -1)):
        self.cel(m, hx(col) if isinstance(col, str) else col, light=light, sh_off=sh, li_off=li)
        return m

    def part(self, m, col, sh=.7, li=.35, w=.5, ink=None):
        col = hx(col) if isinstance(col, str) else col
        self.fill(np.clip(self.dil(m, w) - m, 0, 1), ink or tones(col)[3])
        return self.bare(m, col, sh, li)

    def line(self, pts, w, col, on=None, a=1.0):
        m = self.stroke(pts, w)
        self.fill(m if on is None else m * on, col, a)
        return m

    def word(self, txt, font, size, x, y, col, anchor='mm', a=1.0, rot=0.0, spacing=0.0, on=None):
        """Lettering, turned by `rot` degrees round its anchor."""
        m = self.text(txt, F.get(font, font), size, x, y, anchor, spacing)
        if rot:
            im = Image.fromarray((m * 255).astype(np.uint8)).rotate(-rot, Image.BICUBIC, center=(x * self.ss, y * self.ss))
            m = np.asarray(im, np.float32) / 255
        self.fill(m if on is None else m * on, col, a)
        return m

    def fit(self, txt, font, size, most):
        """The size at which this text is not wider than `most`."""
        return min(size, size * most / self.wide(txt, font, size))

    def wide(self, txt, font, size):
        return ImageFont.truetype(F.get(font, font), int(round(size * self.ss))).getlength(txt) / self.ss


def wave(x0, x1, y, amp, n, ph=0.0, k=60):
    return [(x0 + (x1 - x0) * i / k, y + amp * math.sin(ph + 2 * math.pi * n * i / k)) for i in range(k + 1)]


def turn(pts, a, x, y):
    return rot_pts(pts, a, x, y)
