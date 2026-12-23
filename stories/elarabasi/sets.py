"""Five stages, 200 units apart in height: gate, party room, far market, void, pit."""
from kit import *
from engine.toon import Atlas, card, counter, curtain, gaslamp, room

ROOM, MARKET, VOID, PIT = V(0, -200, 0), V(0, -400, 0), V(0, -600, 0), V(0, -800, 0)
art = Atlas(2048)
art.plate("gumruk", "GÜMRÜK", "#24407e", "#fff3d6", 1024, 256)
art.plate("sinir", "SINIR KAPISI", "#8e2430", "#ffe9b8", 1024, 200)
art.plate("satilik", "SATILIK", "#1d6f6a", "#ffeeb8", 1024, 250, border=False)
art.plate("elarabasi", "EL ARABASI", "#1d6f6a", "#ffd77a", 1024, 230, border=False)
art.plate("mutlu", "MUTLU EMEKLİLİKLER!", "#f3d9a0", "#a32634", 1024, 180)
art.plate("gun", "GÜN", "#241a26", "#ffd98a", 400, 180)
art.plate("dur", "DUR", "#c8323c", "#fff6df", 512, 256)
art.digits()

WEST, SOUTH = rot(-pi / 2), eye3


def hill(x, z):
    """Ground height at the gate: flat around the road, rolling behind it."""
    d = np.maximum(0, np.abs(z + 1) - 9)
    return .0028 * d ** 2 * (1 + .35 * np.sin(x * .11 + z * .07)) + np.minimum(1, d / 6) * (.7 * np.sin(x * .16 + 1.3) * np.cos(z * .13) + .35 * np.sin(x * .37 + z * .21))


def gate(m):
    a = np.linspace(-80, 95, 141); b = np.linspace(-95, 40, 109)
    x, z = np.meshgrid(a, b)
    m.add(np.stack((x, hill(x, z) - .02, z), 2)[::-1], GRASS, 0, closed=False)
    B(m, (0, -.08, 0), (170, .2, 5.4), ROAD)
    for s in (-1, 1):                                   # kerb stones
        for i, xx in enumerate(np.arange(-34, 40, 1.45)):
            B(m, (xx, .07, s * 2.85), (1.28, .22 + .04 * (i % 3), .34), 92, 0, rot(.03 * sin(i * 5)))
    r = np.random.default_rng(4)
    for i in range(900):
        xx, zz = r.uniform(-30, 38), r.choice([r.uniform(-22, -3.4), r.uniform(3.3, 12)])
        if (0.8 < xx < 6.2 and -8 < zz < -3) or ((xx - 14) ** 2 + (zz + 12) ** 2 < 60):
            continue
        tuft(m, V(xx, float(hill(xx, zz)) - .03, zz), r.uniform(.28, .62), r)
    # gantry
    for s in (-1,):
        B(m, (0, 2.9, s * 3.45), (.95, 5.8, .95), 92)
        B(m, (0, .25, s * 3.45), (1.25, .5, 1.25), 92)
        B(m, (0, 5.9, s * 3.45), (1.25, .26, 1.25), 80, TONES["sand"])
        shape(m, V(0, 6.0, s * 3.45), [.01, .34, .40, .30, .01], [0, 0, .3, .62, .74], 80, TONES["gold"])
    B(m, (0, 5.15, -.6), (.42, 1.15, 5.9), TIMBER)                # one strong pier carries the sign, so nothing hides the road
    B(m, (0, 5.15, -.35), (.50, .98, 5.3), 80, TONES["wine"])
    tube(m, [V(0, 3.3, -3.1), V(0, 4.7, -1.2)], .13, 80, TONES["iron"], n=9)
    for R, xx in ((WEST, -.27), (rot(pi / 2), .27)):
        card(m, V(xx, 5.15, -.35), 5.1, .92, art.uv, "sinir", R)
    # hut
    o = V(3.5, 0, -5.9)
    B(m, o + V(0, .35, 0), (3.9, .7, 3.4), 92)
    for x0, w in ((-1.45, .8), (1.45, .8)):
        B(m, o + V(x0, 2.5, 1.5), (w, 3.7, .3), PLASTER)
    B(m, o + V(0, 1.2, 1.5), (2.2, 1.1, .3), PLASTER); B(m, o + V(0, 3.85, 1.5), (2.2, 1.1, .3), PLASTER)
    for x0 in (-1.75, 1.75):
        B(m, o + V(x0, 2.5, 0), (.3, 3.7, 3.0), PLASTER)
    B(m, o + V(0, 2.5, -1.4), (3.5, 3.7, .3), PLASTER)
    B(m, o + V(0, 2.52, 1.2), (2.2, 1.6, .05), 94, 1.)
    for x0 in (-1.1, 0, 1.1):
        B(m, o + V(x0, 2.52, 1.68), (.13, 1.75, .12), TIMBER)
    for y0 in (1.70, 2.6, 3.36):
        B(m, o + V(0, y0, 1.68), (2.45, .13, .14), TIMBER)
    B(m, o + V(0, 1.64, 1.86), (2.7, .12, .5), TIMBER)
    q = V(0, 0, 0)
    for s in (-1, 1):                                   # two roof slopes
        B(m, o + V(0, 5.05, s * 1.05), (4.7, .20, 2.75), TILE, 0, tilt(s * .52))
    B(m, o + V(0, 5.74, 0), (4.8, .2, .3), TILE)
    B(m, o + V(0, 4.45, 0), (3.6, .5, 2.9), PLASTER)
    B(m, o + V(-.72, 3.92, 2.42), (2.40, .72, .12), TIMBER)
    card(m, o + V(-.72, 3.92, 2.49), 2.28, .62, art.uv, "gumruk")
    for x0 in (-1.7, .3):
        B(m, o + V(x0, 4.32, 2.1), (.09, .09, .8), 80, TONES["iron"])
    B(m, o + V(-2.45, 1.6, 1.4), (.14, 3.2, .14), 80, TONES["steel"])
    # day counter post
    B(m, (6.6, 1.5, -4.0), (.2, 3.0, .2), TIMBER)
    # fence
    for z0, z1 in ((-5.4, -40),):
        zs = np.arange(z0, z1, np.sign(z1 - z0) * 2.4)
        for i, zz in enumerate(zs):
            y = float(hill(0, zz))
            tube(m, [V(0, y - .2, zz), V(.05 * sin(i), y + 2.5, zz)], .09, TIMBER, 0, n=9)
        for h in (.7, 1.4, 2.1):
            for u, v in zip(zs, zs[1:]):
                p0, p1 = V(0, float(hill(0, u)) + h, u), V(0, float(hill(0, v)) + h, v)
                tube(m, bez(p0, (p0 + p1) / 2 - V(0, .12, 0), p1, 6), .018, 80, TONES["iron"], n=5)
                c = (p0 + p1) / 2 - V(0, .06, 0)
                for e in (V(.09, .09, 0), V(.09, -.09, 0)):
                    tube(m, [c - e, c + e], .012, 80, TONES["iron"], n=4)
    gaslamp(m, V(-4.4, 0, -3.7)); gaslamp(m, V(9.5, 0, -3.7))
    for i, (xx, zz, h) in enumerate(((-9, -9, 5.5), (-15, -15, 7), (-6, -19, 6.5), (6.5, -20, 7), (24, -10, 6), (29, -19, 8), (-22, -8, 6), (3, -30, 8), (36, -8, 6), (-30, -20, 8), (20, -30, 9), (-12, 9, 6), (40, -26, 9))):
        tree(m, V(xx, float(hill(xx, zz)) - .1, zz), h, i)
    for i, (xx, zz, h, w) in enumerate(((-40, -80, 22, 24), (-14, -88, 30, 30), (18, -86, 25, 26), (44, -84, 33, 32), (72, -76, 24, 26), (-66, -70, 27, 28), (95, -40, 26, 26), (100, -10, 22, 24), (-95, -20, 27, 30), (-90, 8, 22, 26))):
        t = np.linspace(0, 2 * pi, 29)
        rows = [np.stack((xx + w * u * (1 + .16 * np.sin(5 * t + i) + .07 * np.sin(11 * t)) * np.sin(t), h * (1 - u) ** 1.15 + 1.2 * np.sin(7 * t + i) * u * (1 - u) * 4 - 2, zz + w * .6 * u * np.cos(t)), 1) for u in np.linspace(1, 0, 11)]
        m.add(np.stack(rows), HILL, 0)
    for i, (xx, zz, s) in enumerate(((-2.4, -4.0, .5), (7.6, -5.2, .7), (-7.4, 3.9, .6), (5.4, 3.8, .45), (-12, -4.4, .8))):
        m.ball(V(xx, .12 * s, zz), s * V(1, .62, .8), 80, TONES["stone"], rot(i), 13, 9)
    for i in range(3):                                  # sandbags by the hut
        for j in range(3 - i):
            m.ball(V(-1.7 - .95 * j - .47 * i, .22 + .36 * i, -4.3), V(.52, .23, .36), BURLAP, 0, rot(.1 * sin(i + j)), 21, 11)


def party(m):
    o = ROOM
    room(m, o, 11, 10, 7.4, (96, 1), (PARQUET, 0), front=False)
    B(m, o + V(0, 1.18, -2.6), (4.8, .16, 1.7), 93, .5)
    for x in (-2.1, 2.1):
        B(m, o + V(x, .57, -2.6), (.28, 1.14, 1.4), 103)
    B(m, o + V(0, .75, -1.95), (4.1, .8, .12), 103)
    B(m, o + V(0, 5.3, -4.72), (4.9, .92, .06), 80, TONES["sand"])
    card(m, o + V(0, 5.3, -4.66), 4.8, .84, art.uv, "mutlu")
    for i in range(23):                                 # paper garland
        u = i / 22; x = -5.2 + 10.4 * u; y = 6.75 - 1.1 * sin(pi * ((u * 3) % 1)) * .55
        m.shape(o + V(x, y - .34, -4.3), [.01, .20], [0, .40], 80, (4, 11, 9, 23, 2)[i % 5], n=4)
        tube(m, [o + V(x - .24, y + .06, -4.3), o + V(x + .24, y + .06, -4.3)], .016, 80, 3, n=5)
    # wall clock, cabinet, coat stand, portrait
    c = o + V(-3.4, 4.2, -4.7)
    m.shape(c, [.01, .62, .66, .60, .01], [0, 0, .06, .12, .12], 80, TONES["wood"], tilt(pi / 2), n=41)
    m.shape(c + V(0, 0, .10), [.01, .52, .01], [0, .01, .03], 80, TONES["cream"], tilt(pi / 2), n=41)
    for a, l in ((.6, .38), (2.6, .27)):
        tube(m, [c + V(0, 0, .15), c + V(l * sin(a), l * cos(a), .15)], .025, 80, 16, n=6)
    B(m, o + V(4.2, 1.7, -4.2), (1.8, 3.4, 1.2), 103)
    for y in (1.0, 2.0, 3.0):
        B(m, o + V(4.2, y, -3.58), (.30, .08, .08), 80, TONES["gold"])
    curtain(m, o + V(-5.0, 0, -3.3), 1.6, 6.2, 0., 80, TONES["wine"], rot(pi / 2))


SOLD = ("red", "sky", "gold", "teal", "orange", "purple", "pink", "mint", "olive", "turquoise", "cream", "steel")


def market(m):
    o = MARKET
    a = np.linspace(-60, 60, 61)
    x, z = np.meshgrid(a, a)
    d = np.maximum(0, np.hypot(x, z + 4) - 20)
    m.add(np.stack((x, .006 * d ** 2 + .4 * np.sin(x * .2) * np.minimum(1, d / 5) - .02, z), 2)[::-1] + o, GRASS, 0, closed=False)
    B(m, o + V(0, -.06, 0), (26, .16, 24), ROAD)
    # stall
    s = o + V(2.9, 0, -4.6)
    for xx in (-2.3, 2.3):
        for zz in (-1.1, 1.2):
            B(m, s + V(xx, 1.9, zz), (.18, 3.8 - .3 * (zz > 0), .18), TIMBER)
    for i in range(10):
        B(m, s + V(-2.45 + (i + .5) * .49, 3.75, .1), (.49, .09, 3.0), 80, TONES["cream" if i % 2 else "teal"], tilt(.16))
        m.ball(s + V(-2.45 + (i + .5) * .49, 3.42, 1.58), V(.245, .17, .05), 80, TONES["cream" if i % 2 else "teal"], n=13, m=9)
    B(m, s + V(0, .62, .7), (4.6, 1.24, .8), 93, .25); B(m, s + V(0, 1.28, .7), (4.9, .12, 1.05), 93, .5)
    B(m, s + V(-.6, 5.0, .9), (3.7, 1.72, .14), TIMBER)
    card(m, s + V(-.6, 5.40, .99), 3.5, .80, art.uv, "satilik"); card(m, s + V(-.6, 4.62, .99), 3.5, .76, art.uv, "elarabasi")
    # hundreds of sold barrows in rows behind the stall
    k = 0
    for j in range(7):
        for i in range(9):
            if j < 2 and i > 4:
                continue
            p = o + V(-7.6 + 2.0 * i + .15 * sin(j * 3 + i), .02 * j, -8.6 - 3.3 * j)
            barrow(m, p, .10 * sin(i * 7 + j), SOLD[(i * 5 + j * 7) % 12], 0.)
            k += 1
    for i, (xx, zz, h) in enumerate(((-14, -16, 7), (15, -13, 7), (18, -24, 9), (-20, -26, 9), (13, -34, 9), (-10, -36, 9))):
        tree(m, o + V(xx, .2, zz), h, i + 20)
    dune(m, o + V(-8.0, 0, -3.6), 6.6, 5.6, SAND, 1.3, 97, 40)
    for i, (xx, zz, h, w) in enumerate(((-34, -56, 22, 24), (0, -58, 27, 28), (34, -56, 23, 24))):
        t = np.linspace(0, 2 * pi, 29)
        m.add(o + np.stack([np.stack((xx + w * u * (1 + .16 * np.sin(5 * t + i)) * np.sin(t), h * (1 - u) ** 1.15 - 2 + 0 * t, zz + w * .5 * u * np.cos(t)), 1) for u in np.linspace(1, 0, 11)]), HILL, 0)


def void(m):
    o = VOID
    shape(m, o + V(0, -.3, 0), [.01, 30, 30, .01], [0, 0, .3, .3], STAGE, 0, n=65)
    for a in range(8):
        R = rot(a * pi / 4)
        B(m, o + R @ V(0, 12, -17), (16, 36, .4), STAGE, 1, R)
    B(m, o + V(0, 24, 0), (50, .4, 50), STAGE, 1)


def pit(m):
    o = PIT
    for s in (-1, 1):
        B(m, o + V(s * 9.1, -7.0, -2.2), (14.2, 14.0, 4.4), EARTH, 0)
        B(m, o + V(s * 9.1, .06, -2.2), (14.2, .16, 4.4), GRASS)
        for i in range(26):
            tuft(m, o + V(s * (2.3 + i * .24), .12, -.10 - .15 * (i % 5)), .38, np.random.default_rng(i + 50 * s + 60))
    B(m, o + V(0, -12.4, -2.2), (4.2, 5., 4.4), EARTH, 0)
    B(m, o + V(0, -5., -4.5), (4.4, 10., .2), EARTH, 1)
    B(m, o + V(0, .02, -6.0), (32, .16, 3.6), GRASS)
    B(m, o + V(0, .17, -2.6), (6.2, .14, 2.3), TIMBER)    # planks across the hole
    for xx in np.linspace(-2.7, 2.7, 10):
        B(m, o + V(xx, .25, -2.6), (.52, .06, 2.4), 93, .25)
    for d in (-1, 1):                                   # ladder
        B(m, o + V(1.25 + .3 * d, -4.7, -3.9), (.10, 10.2, .10), TIMBER)
    for y in np.arange(-9.4, .3, .62):
        B(m, o + V(1.25, y, -3.86), (.6, .08, .08), TIMBER)
    m.ball(o + V(-3.5, -4.6, .02), V(.55, .16, .10), 80, TONES["parchment"], roll(.5), 17, 9)   # a bone
    for e in (-1, 1):
        for d in (-1, 1):
            m.ball(o + V(-3.5, -4.6, .02) + roll(.5) @ V(e * .55, d * .11, 0), V(.15, .15, .10), 80, TONES["parchment"], n=13, m=9)
    for i, (xx, zz, h) in enumerate(((-6, -7, 6), (6.5, -7, 6.5))):
        tree(m, o + V(xx, 0, zz), h, i + 40)


def world(m):
    for build in (gate, party, market, void, pit):
        build(m)
