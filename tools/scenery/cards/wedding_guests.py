"""Who sits at the table of cards/wedding.py: every guest is drawn for this one picture by the character generator (tools/art2/chars), in clothes
for the day and with a face of his own. Without Blender:

  python cards/wedding_guests.py sheet out.png [names ..]        everybody with a name under him
  python cards/wedding_guests.py draw <name> <density> out.png

WHO[name] = (id, anim, frame, what changes about the pose, what changes about the clothes). front=True in the pose: the face is turned to us; only
one person has that. picture(name, den) -> (picture, foot x, foot y, density), kept in the cache of the scenery until the line of WHO changes."""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHARS = os.path.join(HERE, '..', '..', 'art2', 'chars')
KEEP = os.path.join(os.environ.get('SCENERY_CACHE', os.path.join(HERE, '..', '.cache')), 'wedding')
V = 1
J = lambda c, kind='jacket', **k: dict(dict(color=c, kind=kind, sleeves='long', open=True, stripe=None, trim=None, length='waist', collar=None), **k)
UP, DOWN, AHEAD = (.9, -.9), (.9, 1.), (1.1, 0.)

WHO = dict(
    # ---- the two
    nico=('nico', 'stand', 0, dict(expr='surprised', front=True, look=(-.1, .1), tilt=-1., hn=(9.6, -22.5), hand_n='relax', lean=1.), dict(jacket=J('#f6bd2e', stripe='red'))),
    tess=('tess_fair', 'stand', 0, dict(expr='tender', look=(1.2, -.35), tilt=-5., lean=3., hn_at=None, hn=(10.4, -21.), eb_n='back', hand_n='relax'), dict(shirt='#fffaf0', skirt='#fff6ea')),
    # ---- the front of the picture
    frank=('frank', 'drum', 0, dict(expr='tender', look=DOWN, tilt=8.), {}),
    little_ed=('strands_heavy', 'offer', 2, dict(expr='smile', look=AHEAD), {}),
    dot=('dot', 'sit', 0, dict(expr='tender', look=(1.1, -.6), hn=(6.4, -17.6), hf=(8.6, -17.2), hand_n='relax', hand_f='relax', lean=-1.), dict(apron=None)),
    pip=('pip', 'cower', 0, dict(expr='surprised', look=(.6, .8), hip=(-2., -9.), lean=22., fn=(5., 0.), ff=(-5., 0.), hn=(11., -9.), hf=(8.5, -7.), hand_n='relax'), {}),
    # ---- behind the table, left
    benny=('benny', 'stand', 0, dict(expr='effort', look=(.3, -.7), tilt=-8., hn=(6.6, -27.5), hf=(8.6, -25.5), eb_n='back'), dict(jacket=J('#c0282e', 'track', open=False, trim='white'), extras=('tie:#2fa35c',))),
    otis=('otis', 'stand', 0, dict(expr='grin', look=UP, tilt=-9., hn=(-8.5, -44.), eb_n='back', hand_n='fist'), dict(extras=('bowtie:red',))),
    alvarez=('alvarez', 'stand', 0, dict(expr='happy', lean=46., tilt=14., look=DOWN, hn=(16., -21.), hf=(13., -21.), hand_n='relax'), dict(extras=())),
    # ---- behind the table, right
    clerk=('clerk', 'stamp', 0, dict(expr='busy', hn=(17., -31.)), {}),
    eli=('eli', 'stand', 0, dict(expr='busy', look=DOWN, tilt=12., lean=8., hn=(9.5, -22.), hf=(11.5, -21.), hand_n='relax'), dict(extras=('bowtie:#c8382e',), jacket=J('#3f7a58', 'cardigan'))),
    mara=('mara', 'stand', 0, dict(expr='wry', look=(1.2, .1), tilt=1., lean=5., hn=(13.5, -25.), hand_n='relax'), dict(hat=('bandana_puff', '#e8a030'))),
    price=('price', 'stand', 0, dict(expr='sad', look=(1.1, -.1), tilt=-1., hn=(9.4, -27.), hf=(11.4, -27.)), {}),
    arthur=('arthur', 'watch', 2, dict(expr='bliss', tilt=7., look=DOWN), {}),
    duke=('duke', 'stand', 0, dict(expr='scared', look=(1.1, .7), tilt=6., hn=(15.5, -19.), hf=(13., -18.5), eb_n='back'), dict(extras=('bowtie:#f4efe4',), jacket=J('leather', 'vest', sleeves='none'))),
    birdie=('birdie', 'hold', 1, dict(expr='laugh'), {}),
    walter=('walter', 'play', 1, dict(expr='bliss'), {}),
    jett=('jett', 'jump', 1, dict(expr='grin', look=(1., 0.), hn=(13., -42.), hf=(-10., -42.), fn=(4., -5.), ff=(-6., -8.), hand_n='relax'), {}),
    # ---- the back rows
    otto=('otto', 'stand', 0, dict(expr='sad', look=AHEAD), dict(hat=None, extras=('suspenders:brown', 'bowtie:#d8a030'))),
    rhea=('rhea', 'stand', 0, dict(expr='wry', look=(1.1, .3), hn=(5., -22.), hf=(13., -38.)), dict(apron=None)),
    lou=('lou', 'stand', 0, dict(expr='laugh', look=AHEAD), dict(apron=None, extras=())),
    kiki=('kiki', 'stand', 0, dict(expr='awe', look=AHEAD, tilt=-2.), dict(hat=None, extras=('paint',))),
    mags=('mags', 'stand', 0, dict(expr='happy', look=AHEAD, hn=(5., -24.), hf=(13.5, -40.)), {}),
    rosa=('rosa', 'stand', 0, dict(expr='tender', look=AHEAD, tilt=4.), {}),
    hollis=('hollis', 'stand', 0, dict(expr='talk', look=AHEAD, tilt=3.), {}),
    hollis_sister=('odette', 'stand', 0, dict(expr='wry', look=UP, tilt=-4.), dict(jacket=J('#6a7a4a', 'cardigan'), hcol='#c8c4cc', shirt='#f0e0b8')),
    sal=('sal', 'stand', 0, dict(expr='smile', look=AHEAD), dict(apron=None, extras=('tie:#3a5aa0',))),
    mae=('mae', 'stand', 0, dict(expr='composed', look=(1., .2), hn=(7.6, -28.5), hf=(3.2, -29.), eb_n='down', hand_n='fist', hand_f='fist', near_arm_under=False), {}),
    gus=('gus', 'stand', 0, dict(expr='laugh', look=AHEAD), dict(hat=None)),
    gus_brother=('gus', 'stand', 0, dict(expr='tender', look=AHEAD, tilt=4.), dict(hcol='#4a3a34', fhcol='#4a3a34', jacket=J('#3a5a8c', 'jacket'), shirt='#f0e6d0')),
    hank=('hank', 'stand', 0, dict(expr='bliss', look=AHEAD, tilt=4.), dict(apron=None, extras=('bowtie:#3a6ab0',))),
    lind=('alvarez', 'stand', 0, dict(expr='tender', look=(1.1, -.2), tilt=0.), dict(extras=(), shawl='#3f8f9a', dress='#d8a0b8', hcol='white', glasses='round')),
    abel=('townb', 'stand', 0, dict(expr='shy', look=(1., .1), tilt=5.), dict(hair='bald_fringe', hcol='white', hat=None, extras=('bowtie:#c8382e',))),
    insp_a=('insp_brawler', 'attention', 0, dict(expr='tender', look=AHEAD), {}),
    insp_b=('insp_flanker', 'attention', 0, dict(expr='smile', look=AHEAD), {}),
    insp_c=('insp_thrower', 'attention', 0, dict(expr='sad', look=AHEAD), {}),
    insp_d=('insp_heavy', 'attention', 0, dict(expr='composed', look=AHEAD, load=0), {}),
    tuck=('tuck', 'stand', 0, dict(expr='composed', look=DOWN, tilt=6., hf=(12.5, -33.)), {}),
    teddy=('teddy', 'stand', 0, dict(expr='smile', hn=(13., -30.), hf=(9., -36.)), {}),
)


def _draw(name, den, path):
    sys.path.insert(0, CHARS)
    import draw as dr
    import gen_chars2 as g
    import pose
    cid, anim, i, more, wear = WHO[name]
    more = dict(more)
    if more.pop('front', False):
        F = dr.Frame
        face, eye, ell, hp = F.face, F.eye, F.H_ell, F.HP
        on = []

        def eye2(self, gr, c, rx, ry, near, e):
            eye(self, gr, (c[0], .14), .205 if near else .180, ry, near, e)
        turn = lambda x: (x - .60) * 1.10 + .335                                            # the middle of the face comes round to the middle of the head

        def face2(self, gr):
            on.append(1)
            try:
                face(self, gr)
            finally:
                on.pop()
        F.face, F.eye = face2, eye2
        F.HP = lambda self, pts: hp(self, [(turn(p[0]), p[1]) for p in pts] if on else pts)
    if anim == 'stand' and cid != 'biscuit' and 'stand' not in g.anims_for(g.spec_for(cid)):
        anim = 'talk'                                                                       # who has no way of standing at ease has one of talking
    known = g.spec_for
    g.spec_for = lambda q: dict(known(q), **wear) if q == cid else known(q)
    im, ox, oy = pose.draw(cid, anim, i, den, more)
    im.save(path + '.tmp', 'PNG')
    with open(path[:-4] + '.json', 'w') as fh:
        json.dump(dict(ox=ox, oy=oy, den=den), fh)
    os.replace(path + '.tmp', path)


def _path(name, den):
    return os.path.join(KEEP, f'{name}_{hashlib.md5(repr((V, WHO[name], den)).encode()).hexdigest()[:10]}.png')


def paint(names, den=4, at_once=2):
    """draws what is missing, two at a time"""
    os.makedirs(KEEP, exist_ok=True)
    todo, run = [n for n in names if not os.path.exists(_path(n, den))], []
    while todo or run:
        while todo and len(run) < at_once:
            n = todo.pop(0)
            run.append((n, subprocess.Popen([sys.executable, os.path.abspath(__file__), 'draw', n, str(den), _path(n, den)], stdout=subprocess.DEVNULL)))
        n, p = run.pop(0)
        if p.wait():
            print('NOT DRAWN:', n)


def picture(name, den=4):
    from PIL import Image
    p = _path(name, den)
    if not os.path.exists(p):
        paint([name], den)
    with open(p[:-4] + '.json') as fh:
        m = json.load(fh)
    return Image.open(p).convert('RGBA'), m['ox'], m['oy'], m['den']


def sheet(path, names, den=4, cell=230, cols=9):
    from PIL import Image, ImageDraw
    paint(names, den)
    rows = -(-len(names) // cols)
    im = Image.new('RGB', (cell * cols, (cell + 50) * rows), '#6a5a62')
    d = ImageDraw.Draw(im)
    for k, n in enumerate(names):
        try:
            q, ox, oy, _ = picture(n, den)
        except Exception as e:
            print(n, repr(e)[:200])
            continue
        x, y = (k % cols) * cell + cell // 2 - 20, (k // cols + 1) * (cell + 50) - 16
        im.paste(q, (round(x - ox), round(y - oy)), q)
        d.text((x - 40, y + 2), n, fill='white')
        d.line((x - 60, y, x + 60, y), fill='#a090a0')
    im.save(path)


if __name__ == '__main__':
    if sys.argv[1] == 'draw':
        _draw(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    else:
        sheet(sys.argv[2], sys.argv[3:] or list(WHO))
