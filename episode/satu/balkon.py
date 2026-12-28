"""Latar balkon lantai dua, sore: bangku kayu di depan pagar, atap rumah tetangga dan langit di belakang, tembok dan pintu rumah di kanan layar.
Dika dan Rafi duduk di bangku tanpa alas kaki; piring kurma dan kotak oleh-oleh ada di antara mereka. Dipasang lewat pasang() sebelum gaya.siapkan()."""
import bpy, glob, os
from math import sin, cos, pi, radians as rad
import karakter as K, ruang as A, gaya as G
from karakter import V, M, mat, flat, sheet, loft, ball, piv, lock, capsule, join, mesh
box = A.box
HURUF = next(iter(glob.glob(os.path.dirname(os.path.abspath(A.__file__)) + "/../font/baloo*-latin-800-normal.woff")))
SENJA = ("#A8CBD0", "#C9DAD0", "#F3E3BD", "#FBD9A0", "#F9C58A", "#FFF3CF", "#93A68A", "#7E9478", "#B9C0A6", "#FFF8E6", "#FFE3A3")      # warna menyala, tidak diberi bayangan
X = 1.98                                                     # jarak duduk dari tengah
DUDUK = 1.5; TURUN = .32                                     # tinggi bangku; badan turun sebanyak ini saat duduk
KOTAK = .74                                                  # tinggi kotak oleh-oleh; piring ditaruh di atasnya supaya isinya kelihatan
PIRING = V((0, .55, DUDUK + KOTAK)); BESAR = 1.22             # kurma sedikit dibesarkan supaya jumlahnya terbaca di HP
KURMA = [PIRING + V((x, y, .24)) for x, y in ((.56, -.04), (0, .10), (-.56, -.04))]      # tempat tiga kurma di piring; [0] paling dekat Dika


def kaki_duduk(nm, kain):
    """Kaki berdiri diganti paha ke depan, betis ke bawah, dan telapak kaki telanjang."""
    ob = bpy.data.objects; root = ob[nm]
    for s in (1, -1):
        lg, ft = ob[f"{nm}_leg" + "LR"[s > 0]], ob[f"{nm}_foot" + "LR"[s > 0]]
        for o in [*lg.children, *ft.children]:
            if o.type == "MESH": bpy.data.objects.remove(o)
        z = DUDUK + TURUN + .42; k = V((s * .44, 1.02, z - .02))
        v, q = join([capsule((s * .36, -.12, z + .02), k, .44, .41), capsule(k, (s * .44, 1.08, .62 + TURUN), .40, .33)])
        mesh(v, q, root, kain, remesh=.05, sub=0, line=.03)
        o = loft([(s * .44, 1.08, .60 + TURUN + a, r, r) for a, r in ((0, .30), (.02, .355), (.12, .36), (.14, .30))], root, kain, line=.022)
        lg.location = (s * .44, 1.02, ft.location.z * -1 + .49 + TURUN)
        P = [capsule((0, -.2, -.12), (0, .3, -.2), .23, .2), capsule((0, -.12, -.1), (0, -.1, .35), .2, .19)]
        P += [capsule((-s * (-.17 + .087 * i), .36, -.26), (-s * (-.17 + .087 * i), .56 - .035 * i, -.27), .085, .095 - .009 * i) for i in range(5)]
        v, q = join(P); mesh(v, q, ft, mat(K.SKIN, K.SKIN_S), remesh=.025, sub=0, line=.026)


def tulisan(isi, at, besar, m):
    """Tulisan 3D tegak menghadap kamera (+y)."""
    c = bpy.data.curves.new("tulisan", "FONT"); c.body, c.size, c.align_x, c.align_y, c.extrude = isi, besar, "CENTER", "CENTER", .006
    c.font = bpy.data.fonts.load(HURUF, check_existing=True); c.space_line = .82
    o = bpy.data.objects.new("tulisan", c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.materials.clear(); me.materials.append(m); o = bpy.data.objects.new("tulisan", me); bpy.context.collection.objects.link(o)
    o.location = at; o.rotation_euler = (rad(90), 0, rad(180)); return o


def pot(x, y, z, k, n=11):
    loft([(x, y, z + a * k, r * k, r * k) for a, r in ((0, .5), (.05, .6), (.9, .75), (1.1, .78))], None, mat("#C8896F", "#A56A52"))
    for i in range(n):
        a, L = i * 2.4, (1.5 + .35 * (i % 3)) * k
        lock([V((x, y, z + k)), V((x + .4 * k * cos(a), y + .3 * k * sin(a), z + k + L * .7)), V((x + 1.1 * k * cos(a), y + .7 * k * sin(a), z + k + L)), V((x + 1.6 * k * cos(a), y + k * sin(a), z + .7 * k + L))], .3 * k, .05, None, mat("#93A877", "#728858"), line=.02)


def kurma():
    """Tiga kurma utuh dan dua belahan. Nama diawali 'dika' supaya warnanya ikut terang seperti karakter."""
    kulit, isi = mat("#8A4B2A", "#5E2F1B"), mat("#D79A62", "#B4773F")
    for i in range(3):
        p = piv(f"dika_kurma{i}")
        loft([(0, .012 * (j % 2), -.25 + .5 * j / 8, r, r * .92) for j, r in enumerate((.02, .085, .125, .138, .145, .138, .128, .09, .03))], p, kulit, n=18, line=.022)
        ball((.05, .05, .02), (0, 0, .25), p, mat("#C99760", "#A37243"), line=.012)      # pangkal buah
    for i in range(2):
        p = piv(f"dika_belah{i}")
        loft([(0, 0, z, r, r * .92) for z, r in ((-.25, .02), (-.19, .085), (-.12, .125), (-.03, .142), (0, .142))], p, kulit, n=18, line=.022)
        loft([(0, 0, z, r, r * .92) for z, r in ((.0, .118), (.012, .112))], p, isi, n=18, line=0, sub=0)


def bangku():
    ky, ky2 = mat("#B98357", "#94643F"), mat("#A06C45", "#7F5233")
    for i in range(3): box((0, -.66 + i * .66, DUDUK - .09), (8.0, .62, .18), ky, .03)
    for x in (-3.6, 3.6):
        for y in (-.7, .7): box((x, y, (DUDUK - .18) / 2), (.26, .26, DUDUK - .18), ky2, .03)
    box((0, .7, DUDUK - .36), (6.8, .12, .3), ky2, .02)
    p = piv("dika_piring", None, PIRING)
    loft([(0, 0, a, r, r * .62) for a, r in ((0, .40), (.02, .55), (.05, .62), (.12, .86), (.145, .87), (.13, .80), (.075, .60), (.07, .3))], p, mat("#F6F0E2", "#D8CCB4"), n=40, line=.026)
    loft([(0, 0, a, r, r * .62) for a, r in ((.136, .845), (.150, .845), (.150, .815), (.136, .815))], p, mat("#8C9583", "#6B7462"), n=40, line=0, sub=0)
    # kotak oleh-oleh tertutup, jadi alas piring
    k = mat("#4F7F5F", "#3A6248"); box((0, .5, DUDUK + KOTAK / 2 - .03), (1.62, .98, KOTAK - .06), k, .025); box((0, .5, DUDUK + KOTAK - .07), (1.70, 1.06, .14), mat("#5E9070", "#456F54"), .025)
    e = flat("#F3E3B8"); box((0, .995, DUDUK + .30), (1.36, .02, .50), e, 0)
    tulisan("oleh-oleh", (0, 1.012, DUDUK + .42), .22, flat("#3A6248")); tulisan("UMRAH", (0, 1.012, DUDUK + .20), .26, flat("#B04E2C"))


def balkon():
    for o in [o for o in bpy.data.objects if o.type == "MESH" and not o.parent and o.data.materials and o.data.materials[0].name == "flat#CDBDA2"]: bpy.data.objects.remove(o)      # bayangan berdiri tidak dipakai
    kaki_duduk("dika", mat("#6F6C55", "#524F3D")); kaki_duduk("rafi", mat("#CFAE8C", "#B08D6C"))
    ky, ky2, krem, putih = mat("#B98357", "#94643F"), mat("#A06C45", "#7F5233"), mat("#F0DDB8", "#CDB48C"), mat("#F6F0E2", "#D8CCB4")
    for i in range(-7, 8):                                    # ubin
        for j in range(7): box((i * 1.6, -1.4 + j * 1.6, -.06), (1.56, 1.56, .1), flat("#D9B78E" if (i + j) % 2 else "#CFA57C"), 0)
    bangku(); kurma()
    # pagar balkon
    y = -1.75
    box((0, y, .16), (40, .42, .32), krem, .03); box((0, y, 3.55), (40, .42, .2), ky2, .03); box((0, y, .62), (40, .16, .14), ky2, .02)
    for i in range(-14, 15): loft([(i * .72, y, .68 + 2.78 * v, r, r) for v, r in ((0, .09), (.12, .09), (.2, .15), (.32, .17), (.5, .09), (.86, .07), (.9, .12), (1, .12))], None, putih, n=12, line=.022)
    # tembok rumah dan pintu di kanan layar, tiang di kiri layar, lisplang atap di atas
    wx = -4.05
    box((wx - 3, -1.3, 7), (6, 1.4, 14.4), krem, .03); box((wx - 3, -.58, .5), (6.02, .1, 1.0), mat("#C8896F", "#A56A52"), .02)
    box((wx - .95, -.52, 3.5), (1.5, .16, 7.0), ky2, .03)
    for z in (1.6, 3.8, 5.8): box((wx - .95, -.42, z), (1.0, .08, 1.6), ky, .02)
    ball((.09, .09, .09), (wx - .38, -.36, 3.4), None, mat("#D9BE8A", "#B4965C"), line=.015)
    box((5.05, y, 6), (.55, .55, 12), krem, .03); box((5.05, y, .5), (.75, .75, 1.0), mat("#C8896F", "#A56A52"), .03)
    box((0, y + .1, 10.55), (40, .5, .7), ky, .03)
    for i in range(-9, 10): box((i * 1.15, y + 1.2, 11.0), (.22, 3.2, .3), ky2, .02)
    # lampu gantung dan tanaman gantung
    x, z = -3.15, 8.6
    box((x, y + .5, z + 1.2), (.05, .05, 1.6), mat("#7A4F33"), 0); loft([(x, y + .5, z + a, r, r) for a, r in ((.5, .06), (.44, .2), (.2, .5), (.14, .52))], None, ky2, line=.02)
    ball((.24, .24, .26), (x, y + .5, z + .05), None, flat("#FFF3CF"), line=.02)
    x, z = 3.55, 7.7
    for s in (-1, 0, 1): box((x + s * .24, y + .5, z + 1.5), (.03, .03, 2.0), mat("#7A4F33"), 0)
    loft([(x, y + .5, z + a, r, r) for a, r in ((0, .3), (.05, .42), (.5, .56), (.6, .58))], None, mat("#EAE0CD", "#C9B797"))
    for i in range(13):
        a, q = i * 2.4, .8 + .5 * (i % 3)
        lock([V((x, y + .5, z + .5)), V((x + .5 * cos(a), y + .5 + .4 * sin(a), z + .95 + .15 * (i % 4))), V((x + .85 * cos(a), y + .5 + .5 * sin(a), z + .4 - .3 * q)), V((x + .95 * cos(a), y + .5 + .5 * sin(a), z - q))], .26, .05, None, mat("#8FA374", "#6C8156"), line=.02)
    pot(4.3, -.9, 0, 1.15); pot(-4.6, .9, 0, .7)
    langit()


def rumah(x, y, w, z, dinding, genting):
    """Rumah tetangga dilihat dari lantai dua: atap pelana dan sedikit dinding."""
    box((x, y, z - 3.2), (w, 1, 6.4), flat(dinding), .03)
    g = flat(genting); h = w * .30
    mesh([(x - w * .62, y + .7, z), (x + w * .62, y + .7, z), (x + w * .40, y - .4, z + h), (x - w * .40, y - .4, z + h)], [(0, 1, 2, 3)], None, g, line=.04, sub=0, thick=.08)
    for i in range(1, 5):                                     # baris genting
        q = i / 5; a = w * (.62 - .22 * q); box((x, y + .78 - 1.1 * q, z + h * q), (2 * a, .03, .05), flat("#A56A52"), 0)
    for k in (-.22, .22): box((x + k * w, y + .55, z - 1.0), (w * .16, .06, 1.0), flat("#7A5E4C"), 0)


def langit():
    for i, c in enumerate(("#A8CBD0", "#C9DAD0", "#F3E3BD", "#FBD9A0", "#F9C58A")):
        b = 19.5 - i * 3.0; sheet(lambda u, v: V((-45 + 90 * u, -28 + i * .05, b - 3.4 + (24 if i == 0 else 4.0) * v + .25 * sin(u * 24 + i * 1.3))), 40, 1, None, flat(c), thick=.01, line=0, sub=0)
    ball((1.15, .1, 1.15), (-5.6, -27.2, 8.6), None, flat("#FFF3CF"), line=0)
    for x, z, k in ((8.5, 15.2, 1.2), (-1.0, 13.6, .9), (-9, 16.2, 1.1)):      # awan
        for dx, dz, r in ((-1.3, 0, .75), (0, .35, 1.05), (1.3, .05, .8), (2.3, -.1, .5)): ball((r * k * 1.3, .05, r * k * .62), (x + dx * k, -27.1, z + dz * k), None, flat("#FFF8E6"), line=0)
    box((0, -26.5, 1), (90, .1, 9), flat("#93A68A"), 0)
    for i in range(-9, 10): ball((2.6 + .5 * (i % 3), .2, 1.4 + .35 * (i % 4)), (i * 3.4, -26.3, 5.6), None, flat("#93A68A" if i % 2 else "#B9C0A6"), line=0)
    for x, z, r in ((-7.4, 4.6, 1.7), (-1.6, 4.2, 1.5), (4.6, 4.8, 1.8), (10.5, 4.6, 1.9)): ball((r, .2, r * 1.15), (x, -20, z), None, flat("#7E9478"), line=0)
    rumah(-4.6, -13.5, 5.6, 3.1, "#EAD6B4", "#C8896F"); rumah(1.9, -15.5, 6.2, 3.5, "#E3CDAA", "#B9744F"); rumah(8.4, -13.5, 5.8, 3.0, "#EAD6B4", "#C8896F"); rumah(-11, -15.5, 6, 3.4, "#E3CDAA", "#B9744F")


def pasang():
    A.X = X; A.room = balkon; G.extras = lambda: None; G.sinar = lambda: None; G.LUAR = tuple(G.LUAR) + SENJA
