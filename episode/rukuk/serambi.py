"""Latar serambi masjid menjelang Magrib: halaman, undakan, serambi berlengkung, pintu ruang salat di kiri layar, langit senja di kanan layar.
Dipasang lewat pasang() sebelum gaya.siapkan(). Dika memakai sandal; sandal kanannya lepas sendiri (dika_sandal)."""
import bpy
from math import sin, cos, pi, radians as rad
import karakter as K, ruang as A, gaya as G
from karakter import V, M, mat, flat, sheet, loft, ball, piv, lock, capsule, join, mesh
box = A.box
PORCH = .56                                                  # tinggi lantai serambi
SENJA = ("#6F6A8E", "#9A7B93", "#C98C84", "#E9A46F", "#F6C27A", "#FFE0A0", "#5E6B52", "#4C5A48", "#7A5E63", "#FFD98A", "#FFEFC4", "#F3C777")      # warna menyala, tidak diberi bayangan


def lengkung(x, w, z0, h):
    """Tinggi lengkung runcing pada jarak x dari tengah bukaan selebar w."""
    q = min(1, abs(x) / (w / 2)); return z0 + h * (1 - q ** 2.1) ** .62


def alas(ft, s, induk):
    """Satu sandal dua tali."""
    dk = mat("#7A4F3A", "#553526"); ol = lambda z, k: (0, .13, z, .34 * k, .62 * k)
    loft([ol(-.49, .9), ol(-.47, 1), ol(-.38, 1), ol(-.36, .93)], induk, dk, p=2.6)
    for y, r in ((.27, .285), (-.02, .30)):
        sheet(lambda u, v: V((r * 1.02 * cos(a := pi * u), y - .11 + .22 * v, -.38 + (r + .07) * sin(a) ** .8)), 14, 3, induk, dk, thick=.06)


def kaki_dika():
    """Sepatu Dika diganti kaki bersandal, karena ceritanya tentang sandal yang lepas."""
    for s in (1, -1):
        ft = bpy.data.objects["dika_foot" + "LR"[s > 0]]
        for o in list(ft.children): bpy.data.objects.remove(o)
        P = [capsule((0, -.2, -.12), (0, .3, -.2), .23, .2)]
        P += [capsule((-s * (-.17 + .087 * i), .36, -.26), (-s * (-.17 + .087 * i), .56 - .035 * i, -.27), .085, .095 - .009 * i) for i in range(5)]
        v, q = join(P); mesh(v, q, ft, mat(K.SKIN, K.SKIN_S), remesh=.025, sub=0, line=.026)
        alas(ft, s, piv("dika_sandal" + "LR"[s > 0], ft))
    for s in (1, -1):                                         # sandal Rafi juga dibuat bisa dilepas
        ft = bpy.data.objects["rafi_foot" + "LR"[s > 0]]; p = piv("rafi_sandal" + "LR"[s > 0], ft)
        for o in list(ft.children):
            if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("#6B4A38"): o.parent = p


def lampu(x, y, z):
    box((x, y, z + 1.5), (.05, .05, 2.2), mat("#7A4F33"), 0)
    loft([(x, y, z + a, r, r) for a, r in ((.42, .06), (.36, .30), (.28, .34))], None, mat("#7A4F33"), line=.02)
    loft([(x, y, z + a, r, r) for a, r in ((.28, .28), (.05, .36), (-.22, .30), (-.34, .12))], None, flat("#FFEFC4"), line=.02)


def pot(x, y, z, k, n=11):
    loft([(x, y, z + a * k, r * k, r * k) for a, r in ((0, .5), (.05, .6), (.9, .75), (1.1, .78))], None, mat("#C8896F", "#A56A52"))
    for i in range(n):
        a, L = i * 2.4, (1.5 + .35 * (i % 3)) * k
        lock([V((x, y, z + k)), V((x + .4 * k * cos(a), y + .3 * k * sin(a), z + k + L * .7)), V((x + 1.1 * k * cos(a), y + .7 * k * sin(a), z + k + L)), V((x + 1.6 * k * cos(a), y + k * sin(a), z + .7 * k + L))], .3 * k, .05, None, mat("#93A877", "#728858"), line=.02)


def serambi():
    kaki_dika()
    for o in [o for o in bpy.data.objects if o.type == "MESH" and not o.parent and o.data.materials and o.data.materials[0].name == "flat#CDBDA2"]:      # bayangan di lantai ikut karakter
        o.name = "bayang_dika" if o.location.x > 0 else "bayang_rafi"; o.data.materials[0] = flat("#A98662")
    krem, sage, bata = mat("#F0DDB8", "#CDB48C"), mat("#A9B08F", "#7F8868"), mat("#C98F70", "#A06A50")
    for i in range(-8, 9):                                    # ubin halaman
        for j in range(10): box((i * 2.2, -1.9 + j * 2.2, -.06), (2.16, 2.16, .1), flat("#D9B78E" if (i + j) % 2 else "#D0AB80"), 0)
    box((0, -30, -.12), (120, 56, .1), flat("#C6A57E"), 0)
    box((0, -3.35, .14), (40, .7, .28), bata, .02); box((0, -7.4, PORCH / 2), (40, 7.5, PORCH), bata, .02)          # undakan dan lantai serambi
    for i in range(-9, 10): box((i * 2.0, -7.4, PORCH + .006), (.05, 7.4, .012), flat("#A8745A"), 0)
    # deretan tiang dan lengkung
    y, z0, h, top, W = -6.3, 6.4, 2.7, 15, 4.9
    for c in range(-3, 3):
        x = (c + .5) * W; w = W - .9
        for dy, m in ((0, krem),): sheet(lambda u, v: V((x + (u - .5) * W, y + dy, (a := lengkung((u - .5) * W, w, z0, h) if abs(u - .5) * W < w / 2 else z0) + (top - a) * v)), 44, 6, None, m, thick=.5, line=.03, sub=0)
        sheet(lambda u, v: V((x + (u - .5) * w * (1 + .10 * v), y + .3, lengkung((u - .5) * w, w, z0, h) + .02 + .24 * v)), 44, 2, None, sage, thick=.10, line=.02, sub=0)
        lampu(x, y - 1.0, 7.3)
    for c in range(-3, 4):
        x = c * W; box((x, y, PORCH + 2.95), (.8, .8, 5.9), krem, .03)
        box((x, y, PORCH + .3), (1.05, 1.05, .6), sage, .03); box((x, y, 6.45), (1.08, 1.0, .3), sage, .03)
    # dinding ruang salat (kiri layar) dan pintunya yang terang
    yw, dx, dw = -10.6, 2.45, 3.1
    box((dx + dw / 2 + 9, yw, 8), (18, .3, 16), krem, 0); box(((dx - dw / 2 - .2) / 2, yw, 8), (dx - dw / 2 + .2, .3, 16), krem, 0)
    sheet(lambda u, v: V((dx + (u - .5) * dw, yw + .15, (a := lengkung((u - .5) * dw, dw, 5.4, 1.7)) + (16 - a) * v)), 30, 2, None, krem, thick=.3, line=.03, sub=0)
    box((dx + .7, yw - 3.2, 5), (5.2, .1, 12), flat("#F3C777"), 0); box((dx + .5, yw - 1.6, PORCH), (4.6, 3.2, .06), flat("#8FA374"), 0)        # ruang salat: dinding terang, karpet hijau
    for i in range(3): box((dx + .5, yw - .7 - i * .9, PORCH + .04), (4.6, .1, .02), flat("#FFEFC4"), 0)
    sheet(lambda u, v: V((dx + (u - .5) * 1.9, yw - 3.1, PORCH + (lengkung((u - .5) * 1.9, 1.9, 3.6, 1.1) - PORCH) * v)), 24, 2, None, flat("#FFE0A0"), thick=.02, line=.02, sub=0)
    sheet(lambda u, v: V((dx + (u - .5) * dw * (1 + .13 * v), yw + .34, lengkung((u - .5) * dw, dw, 5.4, 1.7) + .28 * v)), 30, 2, None, sage, thick=.1, line=.02, sub=0)
    for s in (-1, 1): box((dx + s * (dw / 2 + .1), yw + .3, 3), (.28, .16, 4.9), sage, .02)
    # senja (kanan layar)
    for i, c in enumerate(("#6F6A8E", "#9A7B93", "#C98C84", "#E9A46F", "#F6C27A", "#FFE0A0")):
        b = 13.4 - i * 2.0; sheet(lambda u, v: V((-26 + 27 * u, -24 + i * .05, b - 3.4 + 7 * v * (1 if i == 0 else .49) + .25 * sin(u * 9 + i))), 30, 1, None, flat(c), thick=.01, line=0, sub=0)
    ball((.75, .05, .75), (-3.9, -23.2, 5.0), None, flat("#FFEFC4"), line=0)
    for x, z, r, c in ((-1.0, 2.4, 1.7, "#5E6B52"), (-3.2, 1.8, 1.6, "#4C5A48"), (-5.6, 2.6, 1.9, "#5E6B52"), (-8.2, 2.2, 2.0, "#4C5A48"), (-11, 2.8, 2.4, "#5E6B52")): ball((r, .2, r), (x, -19 + .1 * x, z), None, flat(c), line=0)
    for x, w, z in ((-4.4, 2.6, 2.4), (-7.6, 3.0, 2.9)):
        box((x, -17, z / 2), (w, .2, z), flat("#7A5E63"), 0); mesh([(x - w * .62, -16.9, z), (x + w * .62, -16.9, z), (x, -16.9, z + 1.1)], [(0, 1, 2)], None, flat("#4C5A48"), line=0, sub=0)
        box((x + .5, -16.8, z * .55), (.5, .05, .6), flat("#FFD98A"), 0)
    # rak sandal dan tanaman
    kayu = mat("#A06C45", "#7F5233")
    for z in (.42, 1.12): box((-4.35, -2.55, z), (2.2, .75, .09), kayu, .02)
    for x in (-5.4, -3.3): box((x, -2.55, .62), (.1, .75, 1.25), kayu, .02)
    for i, (x, z, c) in enumerate(((-5.0, .47, "#8C9583"), (-4.55, .47, "#8C9583"), (-3.95, 1.17, "#C8896F"), (-3.6, 1.17, "#C8896F"))): loft([(x, -2.5, z + a, .16, .30) for a in (0, .02, .1, .12)], None, mat(c), line=.015)
    pot(4.9, -2.3, 0, .95); pot(-6.6, -2.2, 0, .9)
    # bangku kecil untuk rehal, hanya tampak saat kartu hadis
    TY = 4.9; m = set(bpy.data.objects); box((0, TY, 1.55), (4.4, 1.6, .18), mat("#B98357", "#94643F"), .03)
    for x in (-1.75, 1.75):
        for y in (TY - .6, TY + .6): box((x, y, .73), (.2, .2, 1.46), kayu, .03)
    A.TABLE.extend(o for o in bpy.data.objects if o not in m)


def pasang():
    A.room = serambi; G.extras = lambda: None; G.sinar = lambda: None; G.LUAR = tuple(G.LUAR) + SENJA
