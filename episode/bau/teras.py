"""Latar teras rumah Dika, sesudah Magrib: tembok dengan pintu di kiri layar dan jendela di tengah, meja kecil dengan cobek sambal, tiang pagar di kanan layar.
Jendelanya berlubang sungguhan; di dalamnya ada tempat Dika sikat gigi. Dipasang lewat pasang() sebelum gaya.siapkan()."""
import bpy, random
from math import sin, cos, pi, radians as rad
import karakter as K, ruang as A, gaya as G
from karakter import V, M, mat, flat, sheet, loft, ball, piv, lock, capsule, join, mesh
box = A.box
X = 1.95
TB = -4.6                                                    # letak tembok
JX, JW, J0, J1 = 0.0, 3.5, 3.3, 7.7                          # jendela: tengah, lebar, bawah, atas
PX, PW, PT = 3.45, 2.1, 7.5                                  # pintu: tengah, lebar, tinggi
TIANG = V((-4.95, -.75, 0))                                  # tiang pagar yang mentok di punggung Rafi
MEJA = V((.1, -3.35, 2.35))                                  # permukaan meja
MALAM = ("#46527A", "#5D648C", "#857B9C", "#B78F98", "#DBA98F", "#FFF3CF", "#FFE9B8", "#F9E2B4", "#F1D49C", "#33425A", "#3E5060", "#4C5E66", "#FFFBEF", "#FFD98A", "#CFE3E0", "#E9F3EE")      # warna menyala, tidak diberi bayangan


def alas(ft, s, induk):
    """Satu sandal jepit dua tali."""
    dk = mat("#7A4F3A", "#553526"); ol = lambda z, k: (0, .13, z, .34 * k, .62 * k)
    loft([ol(-.49, .9), ol(-.47, 1), ol(-.38, 1), ol(-.36, .93)], induk, dk, p=2.6)
    for y, r in ((.27, .285), (-.02, .30)):
        sheet(lambda u, v: V((r * 1.02 * cos(a := pi * u), y - .11 + .22 * v, -.38 + (r + .07) * sin(a) ** .8)), 14, 3, induk, dk, thick=.06)


def kaki_dika():
    """Di rumah Dika memakai sandal, bukan sepatu."""
    for s in (1, -1):
        ft = bpy.data.objects["dika_foot" + "LR"[s > 0]]
        for o in list(ft.children): bpy.data.objects.remove(o)
        P = [capsule((0, -.2, -.12), (0, .3, -.2), .23, .2)]
        P += [capsule((-s * (-.17 + .087 * i), .36, -.26), (-s * (-.17 + .087 * i), .56 - .035 * i, -.27), .085, .095 - .009 * i) for i in range(5)]
        v, q = join(P); mesh(v, q, ft, mat(K.SKIN, K.SKIN_S), remesh=.025, sub=0, line=.026); alas(ft, s, ft)


def pot(x, y, z, k, n=11, warna=("#C8896F", "#A56A52")):
    loft([(x, y, z + a * k, r * k, r * k) for a, r in ((0, .5), (.05, .6), (.9, .75), (1.1, .78))], None, mat(*warna))
    for i in range(n):
        a, L = i * 2.4, (1.5 + .35 * (i % 3)) * k
        lock([V((x, y, z + k)), V((x + .4 * k * cos(a), y + .3 * k * sin(a), z + k + L * .7)), V((x + 1.1 * k * cos(a), y + .7 * k * sin(a), z + k + L)), V((x + 1.6 * k * cos(a), y + k * sin(a), z + .7 * k + L))], .3 * k, .05, None, mat("#7F9A6C", "#5C7650"), line=.02)


def meja():
    """Meja kecil di bawah jendela: cobek berisi sambal, ulekan, bawang merah mentah, dan piring kosong."""
    x, y, z = MEJA; ky, ky2 = mat("#B98357", "#94643F"), mat("#A06C45", "#7F5233")
    box((x, y, z - .08), (2.7, 1.5, .16), ky, .03); box((x, y, z - .30), (2.4, 1.2, .28), ky2, .02)
    for a in (-1.12, 1.12):
        for b in (-.55, .55): box((x + a, y + b, (z - .16) / 2), (.18, .18, z - .16), ky2, .025)
    batu, sb = mat("#6B6864", "#4B4845"), mat("#C8402E", "#97291F")
    c = V((x + .52, y + .12, z))
    loft([(c.x, c.y, c.z + a, r, r * .8) for a, r in ((0, .34), (.05, .38), (.12, .40), (.30, .66), (.36, .68), (.35, .58), (.24, .46), (.20, .2))], None, batu, line=.028)
    loft([(c.x, c.y, c.z + a, r, r * .8) for a, r in ((.24, .50), (.31, .50), (.36, .34), (.38, .1))], None, sb, line=.014)
    r = random.Random(4)
    for i in range(12):                                       # irisan bawang di dalam sambal
        a, q = i * 2.4, .40 * (i / 12) ** .5; o = loft([(0, 0, h, .085, .06) for h in (0, .03)], None, mat("#F0D3DC", "#C98FA6") if i % 3 else mat("#F6E9C8", "#D6BD86"), line=.01, sub=0); o.location = (c.x + q * cos(a), c.y + .8 * q * sin(a), c.z + .375); o.rotation_euler = (r.uniform(-.5, .5), r.uniform(-.5, .5), a)
    v, q = join([capsule((c.x + .16, c.y + .1, c.z + .44), (c.x + .74, c.y + .05, c.z + .92), .15, .10)]); mesh(v, q, None, batu, line=.026)
    p = V((x - .62, y + .1, z))
    loft([(p.x, p.y, p.z + a, r, r * .75) for a, r in ((0, .30), (.03, .42), (.10, .60), (.12, .61), (.10, .55), (.055, .40), (.05, .2))], None, mat("#F6F0E2", "#D8CCB4"), n=36, line=.024)
    for i in range(7): ball((.035, .02, .02), (p.x + .3 * cos(i * 2.1) * (.3 + .1 * i), p.y + .2 * sin(i * 2.1), p.z + .09), None, flat("#FFFBEF"), line=.008, sub=0)      # sisa nasi
    for a, b, k in ((-.02, .46, 1), (.12, .30, .85), (-1.12, .42, .9)):      # bawang merah utuh
        o = piv("bawang", None, (x + a, y + b, z + .13 * k)); o.rotation_quaternion = M.Rotation(rad(70), 3, "Y").to_quaternion()
        loft([(0, 0, h * k, w * k, w * k) for h, w in ((-.16, .02), (-.12, .09), (-.02, .145), (.06, .12), (.13, .05), (.22, .018))], o, mat("#B4567A", "#863A58"), n=16, line=.018)


def lampu_dinding(x, z):
    box((x, TB + .22, z), (.30, .12, .5), mat("#7A4F33"), .02); box((x, TB + .5, z + .32), (.07, .6, .07), mat("#7A4F33"), .012)
    loft([(x, TB + .8, z + a, r, r) for a, r in ((.34, .06), (.28, .36), (.20, .40))], None, mat("#7A4F33"), line=.02)
    loft([(x, TB + .8, z + a, r, r) for a, r in ((.20, .30), (.0, .34), (-.24, .24), (-.32, .08))], None, flat("#FFE9B8"), line=.02)
    for r, a in ((q * .42, .035) for q in range(1, 8)): sheet(lambda u, v: V((x + r * v * cos(2 * pi * u), TB + .23 + .01 * r, z + r * v * sin(2 * pi * u))), 40, 1, None, G.trans("#FFD98A", a), thick=0, line=0, sub=0)


def tembok(krem):
    """Tembok disusun dari potongan supaya jendela dan pintunya benar-benar berlubang."""
    R, Lk, atas = -3.15, 9.0, 11.6; ob = []
    ja, jb, pa, pb = JX - JW / 2, JX + JW / 2, PX - PW / 2, PX + PW / 2
    for x0, x1, z0, z1 in ((R, ja, 0, atas), (ja, jb, 0, J0), (ja, jb, J1, atas), (jb, pa, 0, atas), (pa, pb, PT, atas), (pb, Lk, 0, atas)):
        ob.append(box(((x0 + x1) / 2, TB - .2, (z0 + z1) / 2), (x1 - x0, .4, z1 - z0), krem, 0))
    bata = mat("#B9744F", "#8E5437")
    for x0, x1 in ((R, pa - .16), (pb + .16, Lk)): ob.append(box(((x0 + x1) / 2, TB + .05, .55), (x1 - x0, .14, 1.1), bata, .02))
    ob.append(box((R, TB - .2, atas / 2), (.34, .52, atas), mat("#F6F0E2", "#D8CCB4"), .03))      # sudut rumah
    ob.append(box((R - .05, TB - 4, atas / 2), (.3, 7.4, atas), krem, .0))
    for o in ob: o.visible_shadow = False                    # supaya Dika di dalam tidak gelap


def kusen():
    putih, ky2, ky = mat("#F6F0E2", "#D8CCB4"), mat("#A06C45", "#7F5233"), mat("#B98357", "#94643F"); ob = []
    for x in (JX - JW / 2, JX + JW / 2): ob.append(box((x, TB + .06, (J0 + J1) / 2), (.26, .34, J1 - J0 + .26), ky2, .025))
    for z in (J0, J1): ob.append(box((JX, TB + .06, z), (JW + .5, .42 if z == J0 else .34, .26), ky2, .025))
    kain = mat("#C98F8A", "#A06A66")
    for s in (-1, 1): ob.append(sheet(lambda u, v, s=s: V((JX + s * (JW / 2 - .02 - .62 * u * (1 - .35 * sin(pi * v))), TB - .5 + .06 * sin(u * 4 * pi), J1 - .1 - (J1 - J0 - .15) * v)), 20, 8, None, kain, thick=.03, line=.02))
    for x in (PX - PW / 2, PX + PW / 2): ob.append(box((x, TB + .06, PT / 2), (.28, .36, PT), ky2, .025))
    ob.append(box((PX, TB + .06, PT), (PW + .28, .36, .3), ky2, .025))
    d = piv("pintu", None, (PX + PW / 2 - .1, TB - .1, 0)); d.rotation_quaternion = M.Rotation(rad(74), 3, "Z").to_quaternion()      # daun pintu terbuka ke dalam
    box((-PW / 2 + .1, 0, PT / 2 - .1), (PW - .2, .14, PT - .25), ky, .025, d)
    for z in (1.9, 5.2): box((-PW / 2 + .1, .09, z), (PW - .8, .05, 2.5), ky2, .015, d)
    for o in ob: o.visible_shadow = False


def dalam():
    """Bagian rumah yang terlihat lewat jendela dan pintu: dinding hangat, cermin, rak sikat gigi, handuk."""
    y = TB - 5.2
    box((1.5, y, 5), (13, .2, 14), flat("#F9E2B4"), 0); box((1.5, TB - 2.6, -.04), (12, 5.0, .1), flat("#F1D49C"), 0)
    for i in range(-5, 9): box((i * 1.0, y + .12, 3.4), (.04, .02, 3.6), flat("#F1D49C"), 0)      # ubin dinding sampai setinggi dada
    for z in (2.2, 3.2, 4.2, 5.2): box((1.5, y + .12, z), (13, .02, .04), flat("#F1D49C"), 0)
    box((-1.05, y + .2, 6.6), (1.5, .14, 1.9), mat("#A06C45", "#7F5233"), .02); box((-1.05, y + .29, 6.6), (1.2, .06, 1.6), flat("#CFE3E0"), 0)      # cermin
    box((1.35, y + .35, 6.0), (1.5, .5, .12), mat("#B98357", "#94643F"), .02)
    for a, c in ((-.45, "#8C9583"), (-.1, "#C8896F"), (.35, "#EAE0CD")): loft([(1.35 + a, y + .35, 6.06 + h, r, r) for h, r in ((0, .13), (.4, .13), (.46, .07), (.55, .07))], None, mat(c), line=.018)
    box((1.35, y + .3, 7.35), (1.5, .06, .06), mat("#7A4F33"), .01); sheet(lambda u, v: V((1.0 + .7 * u, y + .36, 7.35 - 1.0 * v)), 4, 4, None, mat("#7F9A8C", "#5E786B"), thick=.05, line=.02, sub=0)


def alat_mandi():
    """Sikat gigi (titik nol = genggaman, kepalanya ke +x) dan busa di mulut. Nama diawali 'dika' supaya warnanya terang."""
    p = piv("dika_sikat"); v, q = join([capsule((-.45, 0, 0), (.35, 0, 0), .065, .05), capsule((.35, 0, 0), (.80, 0, .02), .05, .06)]); mesh(v, q, p, mat("#3F8FA0", "#2C6A78"), sub=0, line=.022)
    box((.68, -.10, .01), (.30, .14, .11), mat("#FFFBF0", "#DAD2C0"), .014, p)
    b = piv("dika_busa", bpy.data.objects["dika_skull"], (0, 0, 0))
    for i, (x, z, r) in enumerate(((0, -.52, .15), (.14, -.55, .12), (-.14, -.54, .13), (.05, -.66, .11), (-.08, -.65, .10), (.22, -.62, .07), (-.22, -.64, .07))): ball((r, r * .6, r), K.on(90 - x * 60, z, .02), b, mat("#FFFFFF", "#DCE8EA"), line=.014)
    for i in range(3): q = piv(f"dika_gelembung{i}"); ball((.12 + .03 * i,) * 3, (0, 0, 0), q, mat("#FFFFFF", "#CFE3E0"), line=.016)


def pagar():
    bata, putih, besi = mat("#C7A47C", "#9A7A58"), mat("#F6F0E2", "#D8CCB4"), mat("#4F5B50", "#384138")
    def tiang(x, y):
        box((x, y, 2.55), (.86, .86, 5.1), bata, .03); box((x, y, .3), (1.04, 1.04, .6), mat("#B9744F", "#8E5437"), .03); box((x, y, 5.16), (1.14, 1.14, .2), putih, .025)
        ball((.34, .34, .36), (x, y, 5.6), None, flat("#FFF3CF"), line=.022)
        for r, a in ((.3 + q * .2, .035) for q in range(1, 8)): sheet(lambda u, v: V((x + r * v * cos(2 * pi * u), y - .5 - .02 * r, 5.6 + r * v * sin(2 * pi * u))), 36, 1, None, G.trans("#FFD98A", a), thick=0, line=0, sub=0)
    tiang(*TIANG[:2]); y = -8.0
    box((-12, y, .8), (18, .4, 1.6), bata, .03); box((-12, y, 1.66), (18.1, .56, .16), putih, .02)      # pagar belakang
    for z in (2.2, 4.0): box((-12, y, z), (18, .1, .12), besi, .012)
    for i in range(32): box((-3.3 - i * .55, y, 3.1), (.09, .08, 2.7), besi, .012)
    x = TIANG.x                                              # pagar samping, dari tiang ke belakang
    for z in (1.0, 3.9): box((x, (y + TIANG.y) / 2, z), (.12, TIANG.y - y, .14), besi, .012)
    for i in range(1, 13): box((x, TIANG.y - i * .55, 2.45), (.1, .1, 2.9), besi, .012)


def teras():
    kaki_dika()
    for o in [o for o in bpy.data.objects if o.type == "MESH" and not o.parent and o.data.materials and o.data.materials[0].name == "flat#CDBDA2"]:      # bayangan di lantai ikut karakter
        o.name = "bayang_dika" if o.location.x > 0 else "bayang_rafi"; o.data.materials[0] = flat("#8E6B54")
    for i in range(-8, 9):                                    # tegel teras: selang-seling dengan wajik di tengahnya
        for j in range(8):
            x, y = i * 1.7, -3.7 + j * 1.7; box((x, y, -.06), (1.66, 1.66, .1), flat("#C98F70" if (i + j) % 2 else "#E0C39A"), 0)
            if (i + j) % 2 == 0: sheet(lambda u, v: V((x + .42 * (u + v - 1), y + .42 * (u - v), .0)), 1, 1, None, flat("#8C9B84"), thick=.01, line=0, sub=0)
    box((0, -14, -.12), (120, 19, .1), flat("#7F8F6A"), 0)
    tembok(mat("#D9C7A0", "#B09B76")); kusen(); dalam(); meja(); alat_mandi(); pagar()
    # lisplang dan rangka atap teras
    ky, ky2 = mat("#B98357", "#94643F"), mat("#A06C45", "#7F5233"); at = [box((2.9, -.9, 10.5), (12.4, .4, .6), ky, .03)]
    for i in range(12): at.append(box((-3.0 + i * 1.1, -2.7, 10.95), (.2, 3.8, .26), ky2, .02))
    for o in at: o.visible_shadow = False
    lampu_dinding(1.98, 8.55)
    # keset, dan sandal Dika yang ditinggal saat dia di dalam
    sheet(lambda u, v: V((PX - .95 + 1.9 * u, TB + .35 + 1.0 * v, .02)), 2, 2, None, flat("#7A5E4C"), thick=.05, line=.02, sub=0)
    for s in (-1, 1): p = piv("sandal_dika" + "LR"[s > 0], None, (PX - .95 + s * .36, TB + 1.95 + .08 * s, .49)); p.rotation_quaternion = M.Rotation(rad(176 - 6 * s), 3, "Z").to_quaternion(); alas(p, s, p)
    pot(-2.35, -3.75, 0, .95); pot(5.6, -2.9, 0, 1.0); pot(-3.75, -4.3, 0, .7, 9, ("#8C9583", "#6B7462"))
    langit()


def langit():
    for i, c in enumerate(("#46527A", "#5D648C", "#857B9C", "#B78F98", "#DBA98F")):      # sisa senja di bawah, biru malam di atas
        b = 17.5 - i * 2.6; sheet(lambda u, v: V((-50 + 100 * u, -29 + i * .05, b - 3.4 + (30 if i == 0 else 3.8) * v + .25 * sin(u * 24 + i * 1.3))), 40, 1, None, flat(c), thick=.01, line=0, sub=0)
    r = random.Random(9)
    for i in range(40): s = r.uniform(.05, .11); ball((s, .03, s), (r.uniform(-22, 3), -28.4, r.uniform(12.5, 24)), None, flat("#FFFBEF"), line=0, sub=0)
    for i in range(-9, 4): ball((2.4 + .5 * (i % 3), .2, 2.0 + .5 * (i % 4)), (i * 3.0, -25, 5.2), None, flat(("#33425A", "#3E5060", "#4C5E66")[i % 3]), line=0)
    box((-10, -25.2, 1), (80, .1, 9), flat("#33425A"), 0)
    for x, w, h in ((-8.4, 5.2, 4.6), (-14.6, 5.6, 5.0)):      # rumah tetangga, jendelanya menyala
        y = -17; box((x, y, h / 2), (w, .6, h), flat("#4C5E66"), .03)
        mesh([(x - w * .6, y + .6, h - .1), (x + w * .6, y + .6, h - .1), (x + w * .42, y, h + 1.9), (x - w * .42, y, h + 1.9)], [(0, 1, 2, 3)], None, flat("#33425A"), line=.03, sub=0, thick=.1)
        for k in (-.22, .22): box((x + k * w, y + .36, h * .62), (.9, .06, 1.1), flat("#FFD98A"), .02)


def pasang():
    A.X = X; A.room = teras; G.extras = lambda: None; G.sinar = lambda: None; G.LUAR = tuple(G.LUAR) + MALAM
