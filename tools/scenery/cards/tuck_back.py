"""THE LAST PHOTOGRAPH: Mr. Tuck keeps the ticket house on Seagate Steps. The card in the window says BACK.
Night, everybody else has gone home; the one warm window. Behind the glass stands a man who has put his umbrella away.
The light in the little house stays on while the picture fades (LIGHT)."""
from scn.all import *
from scn import photo

ROOM = 'bw_steps@open'
STATE = 'tuck_back'
PROPS = False
VIEW = (650., 770., 138., 213.)
LIGHT = [(689, 741, 158, 190)]


def dress(K):
    photo.clear(560, 860)
    photo.dim(X(640), X(780), .34)                               # the lamp under the eaves is nearly out, ..
    photo.dim(X(705), X(730), 1.9, D(217) + .2, D(217) + 1.)     # .. the one inside is not
    photo.move('card sharp', -.425, .13, .53)                    # the card hangs in the left pane: he is meant to be seen
    person('tuck', X(712), D(217) + .93, .17, 'stand', 0, glow=.22, k=.82, tint='#fff0e2')
