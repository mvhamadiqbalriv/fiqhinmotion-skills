"""Latar jalan kompleks, pagi setelah angin kencang: aspal, kanstin, rumput pinggir jalan dengan pohon bugenvil, pagar dan rumah di seberang.
Jalan memanjang kiri-kanan layar. Pohonnya menandai tempat dahan. Dipasang lewat pasang() sebelum gaya.siapkan()."""
import bpy, random
from math import sin, cos, pi, radians as rad
import karakter as K, ruang as A, gaya as G
from karakter import V, M, mat, flat, sheet, loft, ball, piv, lock, capsule, join, mesh
box = A.box
X = 1.95
POHON = V((.15, -4.3, 0))
PAGI = ("#BFDDE0", "#D3E6DC", "#EDEBD0", "#FBE7BE", "#FFFBEF", "#9DB394", "#86A083", "#B7C8A2", "#FFF3CF")      # warna menyala, tidak diberi bayangan
KULIT, DAUN, DAUN2, BUNGA, BUNGA2 = ("#8A6246", "#664530"), ("#7F9E62", "#5B7A47"), ("#94B072", "#6B8A53"), ("#D9627F", "#B0435F"), ("#EA8A9C", "#C5617A")


def helai(at, yaw, k, m, miring=0, induk=None, hadap=0):
    """Satu daun kecil."""
    q = M.Rotation(-hadap, 3, "X") @ M.Rotation(yaw, 3, "Z") @ M.Rotation(miring, 3, "X")
    f = lambda u, v: V(at) + q @ V(((u - .5) * 2 * .13 * k * sin(pi * (.04 + .92 * v)) ** .8, (v - .5) * .46 * k, .05 * k * abs(u - .5) * 2 + .02))
    return sheet(f, 2, 6, induk, m, thick=.02, line=.014, sub=0)


def mekar(c, k, a0, n):
    """Tiga kelopak bugenvil (seludang) mengelilingi titik c, menghadap arah n."""
    x = n.orthogonal().normalized(); y = n.cross(x); out = []
    for j in range(3):
        d = x * cos(b := a0 + j * 2 * pi / 3) + y * sin(b); w = n.cross(d); L, B = .30 * k, .15 * k; vs = [c + n * .03]
        vs += [c + d * (L * u) + w * (B * v) + n * (.03 + .10 * k * u) for u, v in ((.25, -.7), (.62, -1), (.9, -.45), (1.06, 0), (.9, .45), (.62, 1), (.25, .7))] + [c + d * (.55 * L) + n * (.03 + .12 * k)]
        out.append((vs, [(8, i, i + 1) for i in range(0, 7)] + [(8, 7, 0)]))
    return out


def dahan():
    """Dahan bugenvil berduri. Titik nol = pangkal yang tidak berduri (tempat memegang), memanjang ke +x."""
    p = piv("dika_dahan"); T = [V(q) for q in ((0, 0, 0), (.55, .03, .07), (1.1, -.04, .20), (1.7, .06, .26), (2.3, -.02, .20), (2.85, .08, .30))]
    R = [.115, .105, .095, .08, .065, .035]
    B = [capsule(a, b, r, s) for a, b, r, s in zip(T, T[1:], R, R[1:])]
    CB = ((T[2], V((1.55, .52, .46)), V((1.95, .66, .74))), (T[3], V((2.05, -.44, .52)), V((2.45, -.56, .82))), (T[4], V((2.62, .36, .42)), V((3.0, .52, .56))))
    for a, b, c in CB: B += [capsule(a, b, .06, .05), capsule(b, c, .05, .025)]
    v, q = join(B); mesh(v, q, p, mat(*KULIT), remesh=.028, sub=0, line=.028)
    D = []                                                    # duri; 0,75 pertama bersih
    ruas = [(T[i], T[i + 1]) for i in range(1, 5)] + [(a, b) for a, b, _ in CB] + [(b, c) for _, b, c in CB]; k = 0
    for a, b in ruas:
        d = (b - a).normalized(); n = d.orthogonal().normalized()
        for u in (.42, .85):
            c = a + (b - a) * u
            if c.x < .78: continue
            w = (M.Rotation(k * 2.2, 3, d) @ n); w.z = abs(w.z) * .9 + .15; w = (w + d * .35).normalized(); k += 1
            D.append(capsule(c, c + w * .33, .055, .006))
    v, q = join(D); mesh(v, q, p, mat("#F3DDB2", "#CDA877"), sub=0, line=.016)
    r = random.Random(5)
    for i, c in enumerate([q[2] for q in CB] + [q[1] for q in CB] + [T[5]]):
        for j in range(2):
            if (i + j) % 2: helai(c + V((r.uniform(-.14, .14), r.uniform(-.14, .14), .05 * j)), r.uniform(0, 6.28), 1.05, mat(*(DAUN if j else DAUN2)), .5, p)
        if i in (0, 2, 6):
            mesh(*join(mekar(c + V((0, 0, .06)), 1.0, i, V((.1, .75, .65)).normalized())), p, mat(*(BUNGA if i % 2 else BUNGA2)), line=.016, sub=0)
    return p


def ranting():
    """Ranting kecil untuk penutup, tanpa duri."""
    p = piv("dika_ranting")
    v, q = join([capsule((0, 0, 0), (.6, .02, .05), .075, .065), capsule((.6, .02, .05), (1.2, -.06, .04), .065, .035), capsule((.55, .02, .05), (.9, .16, .34), .05, .028), capsule((.85, -.03, .05), (1.1, -.2, .22), .04, .022)])
    mesh(v, q, p, mat(*KULIT), remesh=.022, sub=0, line=.026); helai((1.0, .18, .40), .8, .8, mat(*DAUN2), .3, p)


def bungkusan():
    """Kantong kertas bubur yang dijinjing Rafi. Titik nol = pegangannya."""
    p = piv("rafi_bungkus"); k = mat("#D9B07A", "#B58955")
    loft([(0, 0, z, a, b) for z, a, b in ((-1.42, .36, .24), (-1.40, .40, .27), (-.95, .41, .28), (-.50, .40, .26), (-.46, .38, .24))], p, k, p=5, line=.026)
    for y in (-.2, .2): sheet(lambda u, v: V((.2 * cos(a := pi * u), y * (1 - sin(a)), -.48 + .46 * sin(a) + .04 * v)), 12, 1, p, mat("#8A5F3C", "#66442A"), thick=.04, line=.014, sub=0)
    box((0, .285, -.98), (.5, .02, .34), flat("#FFFBEF"), .012, p)
    for y in (.30,): ball((.13, .012, .07), (0, y, -1.0), p, flat("#C8896F"), line=0, sub=0)


def pohon():
    x, y, _ = POHON
    v, q = join([capsule((x, y, -.2), (x + .06, y, 2.2), .40, .31), capsule((x + .06, y, 2.2), (x - .06, y, 5.2), .31, .27), capsule((x - .06, y, 5.2), (x + 1.7, y, 8.4), .25, .14), capsule((x - .06, y, 5.0), (x - 1.8, y, 8.2), .24, .13), capsule((x, y, 5.0), (x, y - .2, 8.8), .22, .12),
                 capsule((x, y, .1), (x + .75, y + .25, -.05), .24, .1), capsule((x, y, .1), (x - .7, y + .2, -.05), .24, .1)])
    mesh(v, q, None, mat(*KULIT), remesh=.07, sub=0, line=.035)
    r = random.Random(3); KB = {True: [], False: []}
    for dx, dz, s in ((-2.9, 9.3, 1.5), (-1.5, 8.6, 1.35), (0, 9.4, 1.8), (1.5, 8.5, 1.4), (2.9, 9.2, 1.5), (-2.0, 10.7, 1.7), (.6, 11.3, 1.9), (2.4, 10.7, 1.6), (-.6, 12.4, 1.8)):
        ball((s, s * .8, s * .82), (x + dx, y - .2 + r.uniform(-.3, .3), dz), None, mat(*(DAUN if r.random() < .5 else DAUN2)), line=.035)
        for _ in range(9):                                    # gerombol bunga di sisi yang terlihat
            a, b = r.uniform(-1.3, 1.3), r.uniform(-1.0, .7); c = V((x + dx + s * sin(a) * cos(b), y - .1 + s * .8 * cos(a) * cos(b), dz + s * .82 * sin(b)))
            KB[r.random() < .55] += [(c, r.uniform(.8, 1.35), r.uniform(0, 2), V((sin(a) * cos(b), .55 * cos(a) + .5, sin(b))).normalized())]
    for k, isi in KB.items(): mesh(*join([q for c, z, a, n in isi for q in mekar(c, z, a, n)]), None, mat(*(BUNGA if k else BUNGA2)), line=.016, sub=0)


def rumput(x, y, k):
    for i in range(5):
        a = (i - 2) * .32; lock([V((x + .05 * i, y, -.02)), V((x + .05 * i + .2 * k * sin(a), y + .03, .28 * k)), V((x + .05 * i + .5 * k * sin(a), y + .06, .52 * k))], .06 * k, .03, None, mat(*(DAUN if i % 2 else DAUN2)), line=.012)


def rumah(x, w, dinding, genting, pintu):
    y, h = -13.5, 6.6
    box((x, y, h / 2), (w, 1, h), mat(*dinding), .03); box((x, y + .55, .5), (w + .04, .1, 1.0), mat("#C8896F", "#A56A52"), .02)
    g = mat(*genting); mesh([(x - w * .60, y + 1.3, h - .1), (x + w * .60, y + 1.3, h - .1), (x + w * .42, y - .4, h + 2.5), (x - w * .42, y - .4, h + 2.5)], [(0, 1, 2, 3)], None, g, line=.04, sub=0, thick=.16)
    for i in range(1, 6): q = i / 6; box((x, y + 1.40 - 1.7 * q, h - .02 + 2.6 * q), (2 * w * (.60 - .18 * q), .03, .06), flat("#9A5C45"), 0)
    box((x + pintu * w * .24, y + .56, 2.2), (1.7, .12, 4.4), mat("#A06C45", "#7F5233"), .03)
    jx = x - pintu * w * .20; box((jx, y + .56, 3.5), (2.7, .1, 2.2), flat("#FFF3CF"), 0)
    for dx in (-1.35, 0, 1.35): box((jx + dx, y + .62, 3.5), (.16, .1, 2.3), mat("#F6F0E2", "#D8CCB4"), .015)
    for dz in (-1.1, 1.1): box((jx, y + .62, 3.5 + dz), (2.9, .1, .16), mat("#F6F0E2", "#D8CCB4"), .015)


def pagar(x0, x1, tembok, besi):
    y, w, c = -7.0, x1 - x0, (x0 + x1) / 2
    box((c, y, .75), (w, .4, 1.5), tembok, .03); box((c, y, 1.56), (w + .1, .56, .16), mat("#F6F0E2", "#D8CCB4"), .02)
    for z in (2.0, 3.35): box((c, y, z), (w, .1, .1), besi, .012)
    n = int(w / .55)
    for i in range(n + 1): box((x0 + w * i / n, y, 2.6), (.08, .08, 1.9), besi, .012)
    for x in (x0, x1): box((x, y, 2.0), (.62, .62, 4.0), tembok, .03); box((x, y, 4.06), (.82, .82, .18), mat("#F6F0E2", "#D8CCB4"), .02); ball((.24, .24, .26), (x, y, 4.42), None, flat("#FFF3CF"), line=.02)


def jalan():
    for o in [o for o in bpy.data.objects if o.type == "MESH" and not o.parent and o.data.materials and o.data.materials[0].name == "flat#CDBDA2"]:      # bayangan di jalan ikut karakter
        o.name = "bayang_dika" if o.location.x > 0 else "bayang_rafi"; o.data.materials[0] = flat("#7C746E")
    box((0, 6.2, -.06), (90, 17.6, .1), flat("#A39A92"), 0)      # aspal
    r = random.Random(11)
    for i in range(46): s = r.uniform(.05, .13); ball((s * 1.7, s, .008), (r.uniform(-8, 8), r.uniform(-2, 7), .0), None, flat("#8F867F" if i % 2 else "#B5ACA3"), line=0, sub=0)
    for i in range(-14, 15): box((i * 1.5, -2.75, .13), (1.47, .36, .36), mat("#F6F0E2", "#D8CCB4") if i % 2 else mat("#5B5754", "#403D3B"), .02)      # kanstin hitam putih
    box((0, -4.95, .08), (90, 4.0, .2), flat("#A3B97F"), 0)      # rumput pinggir jalan
    for i in range(34):
        x = -9 + i * .55 + r.uniform(-.2, .2)
        if abs(x - POHON.x) > .9: rumput(x, r.uniform(-5.6, -3.4), r.uniform(.7, 1.15))
    box((0, -10.5, .05), (90, 7.0, .1), flat("#C9B79A"), 0)
    pagar(-15, -3.7, mat("#EAD6B4", "#C5AD86"), mat("#5E6B5A", "#434E41")); pagar(3.9, 15, mat("#E3C3A0", "#BF9B76"), mat("#6B4A38", "#4B3226"))
    besi = mat("#5E6B5A", "#434E41")                           # gerbang geser di tengah, sebagian tertutup pohon
    for z in (.5, 3.3): box((.1, -7.1, z), (7.0, .1, .14), besi, .012)
    for i in range(14): box((-3.2 + i * .5, -7.1, 1.9), (.09, .08, 2.9), besi, .012)
    rumah(-7.0, 8.4, ("#F0DDB8", "#CDB48C"), ("#C27A58", "#985A3E"), 1); rumah(5.0, 9.0, ("#CFDCCB", "#A6B7A2"), ("#B9744F", "#8E5437"), -1); rumah(16.5, 8, ("#F0DDB8", "#CDB48C"), ("#C27A58", "#985A3E"), 1)
    # tiang lampu jalan
    v, q = join([capsule((-4.9, -4.6, 0), (-4.9, -4.6, 10.2), .13, .09), capsule((-4.9, -4.6, 10.2), (-3.9, -4.1, 10.7), .08, .06)]); mesh(v, q, None, mat("#6E7672", "#4F5653"), sub=0, line=.026); ball((.42, .28, .14), (-3.7, -4.0, 10.65), None, mat("#F6F0E2", "#D8CCB4"), line=.02)
    pohon(); dahan(); ranting(); bungkusan(); langit()
    # daun dan bunga yang rontok semalam, tidak di tempat kaki berpijak dekat kamera
    W = (mat(*DAUN), mat(*DAUN2), mat("#C9A24E", "#A07C33"), mat(*BUNGA), mat(*BUNGA2))
    for i in range(58):
        x, y, z, k = r.uniform(-6.5, 6.5), r.uniform(-2.3, 4.6), r.uniform(0, 6.28), r.uniform(.7, 1.15)
        if not (-.2 < x < 2.6 and .1 < y < 2.0): helai((x, y, .10), z, k, W[i % 5], hadap=.55)      # tempat ranting penutup dibiarkan bersih supaya terbaca
    for i in range(24): helai((r.uniform(-6.5, 6.5), r.uniform(-6.2, -3.1), .30), r.uniform(0, 6.28), r.uniform(.7, 1.1), W[i % 5], hadap=.55)
    for i in range(5): p = piv(f"dika_melayang{i}"); helai((0, 0, 0), 0, 1.25, W[(0, 3, 2, 1, 4)[i]], 0, p)      # daun yang masih jatuh


def langit():
    for i, c in enumerate(("#BFDDE0", "#D3E6DC", "#EDEBD0", "#FBE7BE")):
        b = 19 - i * 3.4; sheet(lambda u, v: V((-50 + 100 * u, -29 + i * .05, b - 3.8 + (26 if i == 0 else 4.6) * v + .3 * sin(u * 24 + i * 1.3))), 40, 1, None, flat(c), thick=.01, line=0, sub=0)
    for x, z, k in ((7.5, 16.2, 1.2), (-6.5, 14.6, 1.0), (-13, 17, 1.1)):
        for dx, dz, s in ((-1.3, 0, .75), (0, .35, 1.05), (1.3, .05, .8), (2.3, -.1, .5)): ball((s * k * 1.3, .05, s * k * .62), (x + dx * k, -28, z + dz * k), None, flat("#FFFBEF"), line=0)
    for i in range(-9, 10): ball((2.4 + .5 * (i % 3), .2, 2.2 + .5 * (i % 4)), (i * 3.2, -24, 6.4), None, flat(("#9DB394", "#86A083", "#B7C8A2")[i % 3]), line=0)
    box((0, -24.2, 2), (100, .1, 9), flat("#86A083"), 0)


def pasang():
    A.X = X; A.room = jalan; G.extras = lambda: None; G.sinar = lambda: None; G.LUAR = tuple(G.LUAR) + PAGI
