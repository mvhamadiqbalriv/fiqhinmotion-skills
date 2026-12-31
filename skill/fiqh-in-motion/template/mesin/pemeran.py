"""Pustaka pemeran: teman Dika dan Rafi, orang-orang yang sering muncul, kucing, dan alat dagang. Profil tiap tokoh: references/karakter.md.
Pakai di fungsi latar episode (A.room), sebelum gaya.siapkan(), supaya bahan dan cahayanya ikut dibuat:
    import pemeran as C
    C.hadir("haji", x=4.5, y=-3, yaw=20)                      # nama tokoh dipakai juga oleh A.set_arm("haji", 1, P["open"])
    C.hadir("kucing", x=0, y=2, sikap="duduk", tag="2")       # tag supaya tokoh yang sama bisa muncul dua kali: "kucing2"
    C.gerobak_bakso(x=-4, y=-4)
Arah dan ukuran sama dengan karakter.py: menghadap +y, kiri layar = +x, telapak di z=0. Nama sendi juga sama: <nama>_body, _head, _armR, _elbowR, _handR, _legR, _footR."""
import bpy, glob, os
from math import sin, cos, pi, radians as rad
import karakter as K, ruang as A, gaya as G
from karakter import V, M, mat, flat, piv, mesh, sheet, loft, ball, lock, capsule, join, on, LINE, SKIN, SKIN_S
from ruang import P, box

HURUF = next(iter(glob.glob(os.path.dirname(os.path.abspath(K.__file__)) + "/../font/baloo*-latin-800-normal.woff")), None)
UBAN, UBAN_S = "#C9C3B8", "#9C958A"                          # rambut dan janggut yang memutih
G.KAIN.update({UBAN: "rambut", "#F3EDDF": "garis", "#7E99A8": "halus", "#B4553F": "halus", "#4C5870": "twill", "#6E5A72": "rajut", "#E2B458": "halus", "#C8796A": "halus",
               "#E6D8BE": "garis", "#8E9AA0": "garis", "#3F3A44": "beludru", "#C4574A": "halus", "#C08A95": "halus", "#8FA38C": "halus", "#3E6A70": "halus", "#5F7F66": "twill",
               "#57504C": "twill", "#A98F70": "twill", "#6B5F58": "twill", "#C9B08C": "twill", "#7A4B3E": "twill", "#D9A05A": "halus", "#F4F1E8": "halus"})


# ------------------------------------------------------------------ pakaian
def warnai(ob, n, pilih, *warna):
    """Warna kedua dan seterusnya pada satu mesh loft/sheet (n = jumlah sisi per baris). pilih(i, j) mengembalikan 0 (tetap), 1, 2, ..."""
    for w in warna: ob.data.materials.append(w); ob.data.materials.append(flat(LINE, True))
    for q in ob.data.polygons:
        k = pilih(q.index % n, q.index // n)
        if k: q.material_index = 2 * k


class Badan:
    """Badan atas. w = lebar, perut = perut maju, z0 = batas bawah baju."""
    def __init__(s, w=1.0, perut=0.0, z0=2.15, kembang=.22):
        s.w, s.perut, s.z0, s.kembang = w, perut, z0, kembang

    def prof(s, z): return s.w * (.66 + s.kembang * (1 - (z - 2.15) / 2.2)) - (.38 + .5 * (s.w - 1)) * max(0, (z - 3.95) / .5) ** 2
    def maju(s, z): return s.perut * max(0, 1 - ((z - 2.75) / 1.1) ** 2)

    def kulit(s, x, z, off=0.0):                             # titik di permukaan depan baju
        rx, ry = s.prof(z), s.prof(z) * .70 + .02 + s.maju(z)
        return V((x, s.maju(z) * .45 + ry * max(0, 1 - (abs(x) / rx) ** 2.3) ** (1 / 2.3) + off, z))

    def keliling(s, th, z, off=0.0):                         # titik di sekeliling badan, 90 = depan
        rx, ry = s.prof(z) + off, s.prof(z) * .70 + .02 + s.maju(z) + off; c, d = cos(rad(th)), sin(rad(th))
        f = lambda q: abs(q) ** (2 / 2.3) * (1 if q >= 0 else -1)
        return V((rx * f(c), s.maju(z) * .45 + ry * f(d), z))

    def isi(s, body, kain, baris=18):
        zs = [s.z0 + (4.42 - s.z0) * i / baris for i in range(baris + 1)]
        rings = [(0, 0, s.z0 - .02, s.prof(s.z0) * .96, s.prof(s.z0) * .66)] + [(0, s.maju(z) * .45, z, s.prof(z), s.prof(z) * .70 + .02 + s.maju(z)) for z in zs]
        return loft(rings, body, kain, n=40, p=2.3)


def lengan(nm, body, s, pose, kain, jenis, w=1.0, ujung=None):
    """jenis: panjang | gulung | pendek."""
    if jenis != "pendek":
        K.arm(nm, body, s, pose, kain, "roll" if jenis == "gulung" else "band")
    else:
        o = lambda v: V((v[0] * s, v[1], v[2])); u, f, h, pn, curl, spread = pose; d = "LR"[s > 0]; kl = mat(SKIN, SKIN_S)
        sh = piv(nm + "_arm" + d, body, (s * .60, 0, 3.98)); qu, qf, qh = K.aim(o(u), (0, 1, 0)), K.aim(o(f), (0, 1, .5)), K.aim(o(h), o(pn)); sh.rotation_quaternion = qu
        loft([(0, 0, .2, .15, .15), (0, 0, -.72, .195, .195), (0, 0, -.86, .12, .12)], sh, kl)
        q = loft([(0, 0, .26, .10, .10), (0, 0, .2, .21, .21), (0, 0, .04, .285, .285), (0, 0, -.30, .31, .31), (0, 0, -.46, .325, .325), (0, 0, -.56, .33, .33), (0, 0, -.60, .22, .22)], sh, kain)
        if ujung: warnai(q, 28, lambda i, j: j == 4, ujung)
        el = piv(nm + "_elbow" + d, sh, (0, 0, -.72)); el.rotation_quaternion = qu.inverted() @ qf
        loft([(0, 0, .16, .08, .08), (0, 0, .08, .18, .18), (0, 0, -.2, .185, .185), (0, 0, -.66, .15, .15), (0, 0, -.90, .135, .135)], el, kl)
        wr = piv(nm + "_hand" + d, el, (0, 0, -.93)); wr.rotation_quaternion = qf.inverted() @ qh; K.hand(wr, s, curl, spread)
    bpy.data.objects[nm + "_arm" + "LR"[s > 0]].location.x = s * (.60 + (w - 1) * .62)


def kaki(nm, root, kain, jenis="celana", alas="sandal", warna=None, w=1.0):
    """jenis: celana | tanggung (di bawah lutut, menutup aurat) | betis (hanya betis, untuk di bawah sarung dan rok). alas: sandal | sepatu | bot."""
    kl = mat(SKIN, SKIN_S)
    for s in (1, -1):
        d = "LR"[s > 0]; lg = piv(nm + "_leg" + d, root, (s * .37 * w, 0, 2.3)); k = w
        if jenis != "celana": loft([(0, 0, -.6, .2, .2), (0, 0, -1.2, .235, .245), (0, 0, -1.7, .18, .19), (0, 0, -1.9, .15, .16)], lg, kl)
        if jenis == "celana":
            loft([(0, 0, .1, .40 * k, .42), (0, 0, -.3, .41 * k, .46), (0, 0, -.9, .39 * k, .43), (0, 0, -1.4, .41 * k, .44), (0, 0, -1.68, .36 * k, .38), (0, 0, -1.78, .30, .32)], lg, kain, p=2.2)
            sheet(lambda u, v: V((.365 * k * cos(a := 2 * pi * u), .385 * sin(a), -1.62 - .13 * v)), 24, 2, lg, kain, thick=.05, wrap=True)
        elif jenis == "tanggung":
            loft([(0, 0, .1, .40 * k, .42), (0, 0, -.3, .41 * k, .46), (0, 0, -.8, .42 * k, .46), (0, 0, -1.22, .44 * k, .47), (0, 0, -1.26, .30, .32)], lg, kain, p=2.2)
            sheet(lambda u, v: V((.445 * k * cos(a := 2 * pi * u), .475 * sin(a), -1.10 - .13 * v)), 24, 2, lg, kain, thick=.05, wrap=True)
        ft = piv(nm + "_foot" + d, lg, (0, 0, -1.8)); ft.rotation_quaternion = M.Rotation(rad(-s * 11), 3, "Z").to_quaternion()
        if alas == "sandal":
            dk = warna or mat("#6B4A38", "#4B3226"); q = [capsule((0, -.2, -.12), (0, .3, -.2), .23, .2)]
            q += [capsule((-s * (-.17 + .087 * i), .36, -.26), (-s * (-.17 + .087 * i), .56 - .035 * i, -.27), .085, .095 - .009 * i) for i in range(5)]
            mesh(*join(q), ft, kl, remesh=.025, sub=0, line=.026); ol = lambda z, k: (0, .13, z, .34 * k, .62 * k)
            loft([ol(-.49, .9), ol(-.47, 1), ol(-.38, 1), ol(-.36, .93)], ft, dk, p=2.6)
            for y, r in ((.27, .285), (-.02, .30)): sheet(lambda u, v, y=y, r=r: V((r * 1.02 * cos(a := pi * u), y - .11 + .22 * v, -.38 + (r + .07) * sin(a) ** .8)), 14, 3, ft, dk, thick=.06)
        else:
            up, cr = (warna or mat("#94705A", "#6F503E")), mat("#F3E9D6", "#D6C6A8") if alas == "sepatu" else mat("#2F2A2C", "#1F1B1D"); ol = lambda z, k: (0, .14, z, .345 * k, .64 * k)
            loft([ol(-.49, .92), ol(-.47, 1), ol(-.36, 1), ol(-.33, .94)], ft, cr, p=2.5)
            loft([(0, .13, -.36, .31, .58), (0, .10, -.24, .32, .56), (0, .0, -.08, .29, .42), (0, -.12, .06, .25, .28), (0, -.13, .12, .2, .22)], ft, up, p=2.3)
            ball((.275, .24, .17), (0, .53, -.26), ft, cr if alas == "sepatu" else up)
            if alas == "sepatu":
                for i in range(3): mesh(*capsule((-.14, .40 - .12 * i, -.075 + .07 * i), (.14, .40 - .12 * i, -.075 + .07 * i), .032, .032), ft, cr, sub=0, line=.018)


def sarung(root, dasar, garis=None, z0=.42, z1=2.62, lebar=.86, kembang=1.0):
    """Sarung (dengan kotak-kotak) atau rok panjang. Menempel di pinggul, jadi langkah kaki harus pendek."""
    n, m = 48, 30
    def f(u, v):
        a, z = 2 * pi * u, z1 - (z1 - z0) * v; k = lebar * (.90 + .10 * v * kembang + .02 * sin(5 * a) * v)
        c, d = cos(a), sin(a); g = lambda q: abs(q) ** (2 / 2.3) * (1 if q >= 0 else -1); return V((k * g(c), (k * .70 + .04) * g(d), z))
    o = sheet(f, n, m, root, dasar, thick=.06, wrap=True)
    if garis: warnai(o, n, lambda i, j: (2 if i % 8 == 0 and j % 6 == 2 else 1) if i % 8 == 0 or j % 6 == 2 else 0, *garis)
    loft([(0, 0, z0 + .05, .7, .45), (0, 0, z0 + .10, lebar * .9, lebar * .62), (0, 0, z0 + .5, lebar * .8, lebar * .55)], root, dasar, line=0)      # isi, supaya tidak kelihatan kosong dari bawah
    return o


def kerah_koko(body, b, kain, kancing="#6E7656"):
    sheet(lambda u, v: b.kulit(-.13 + .26 * u, 4.27 - v * 1.75, .02), 4, 16, body, kain, thick=.04, line=.022)
    for z in (4.10, 3.72, 3.34, 2.96): ball((.055, .035, .055), b.kulit(0, z, .055), body, mat(kancing), line=.018)
    sheet(lambda u, v: V(((.37 - .01 * v) * cos(a := rad(90 + 11 + u * 338)), (.36 - .01 * v) * sin(a), 4.28 + .25 * v)), 30, 3, body, kain, thick=.07)


def saku(body, b, kain, x=-.60, z=3.72, tutup=True):
    sheet(lambda u, v: b.kulit(x + .38 * u, z - v * (.42 + .06 * (1 - abs(2 * u - 1))), .02), 6, 6, body, kain, thick=.04, line=.022)
    if tutup: sheet(lambda u, v: b.kulit(x + .38 * u, z - v * .09, .045), 6, 2, body, kain, thick=.03, line=.02)


def kerah_kemeja(body, kain):
    for s in (1, -1):
        def fl(u, v, s=s):
            th = 90 - s * (6 + 174 * u); tip = max(0, 1 - u * 3.2); r = .40 + (.18 + .08 * tip) * v
            return V((r * cos(rad(th)) * 1.04, r * .88 * sin(rad(th)) + .05 * v * tip, 4.52 - v * (.20 + .26 * tip) + .05 * sin(pi * v)))
        sheet(fl, 20, 4, body, kain, thick=.06)


def kerah_kaus(body, kain): sheet(lambda u, v: V(((.42 + .05 * v) * cos(a := 2 * pi * u), (.36 + .05 * v) * sin(a), 4.42 - .12 * v)), 30, 2, body, kain, thick=.07, wrap=True)


def celemek(body, b, kain, z1=3.75, z0=1.75):
    """Celemek di depan baju: dada menyempit, saku lebar, tali leher dan pinggang."""
    lebar = lambda z: .40 + .36 * min(1, max(0, (3.45 - z) / .5)) if z > 2.9 else .76 + .04 * (2.9 - z)
    def f(u, v):
        z = z1 - (z1 - z0) * v; w = min(lebar(z) * b.w, b.prof(max(z, b.z0)) * .93); x = w * (2 * u - 1); q = b.kulit(x, max(z, b.z0), .07); q.z = z; return q
    sheet(f, 14, 18, body, kain, thick=.05)
    sheet(lambda u, v: b.kulit(-.34 + .68 * u, 2.72 - .46 * v, .125), 8, 5, body, kain, thick=.03, line=.02)
    for s in (1, -1): sheet(lambda u, v: V((s * (.34 - .06 * u + .07 * (v - .5)), b.kulit(.34, 3.7 + .55 * u, .10).y * (1 - .15 * u), 3.70 + .66 * u)), 8, 1, body, kain, thick=.04, line=.02)
    sheet(lambda u, v: b.keliling(150 + 240 * u, 2.95 - .10 * v, .04), 24, 1, body, kain, thick=.04, line=.02)


def handuk(body, b, kain, garis, s=1):
    """Handuk kecil tersampir di satu bahu."""
    x = s * .43
    def f(u, v):
        t = 2 * v - 1; dx = (u - .5) * .36; z = 4.36 - .06 * abs(t) - 1.05 * max(0, abs(t) - .22); y = (1 if t > 0 else -1) * (abs(b.kulit(x, min(4.2, z)).y) + .07) if abs(t) > .22 else t / .22 * .36
        return V((x + dx + s * .04 * abs(t), y, z + .06 * (abs(t) < .22)))
    o = sheet(f, 4, 26, body, kain, thick=.07); warnai(o, 4, lambda i, j: j in (1, 3, 22, 24), garis)


# ------------------------------------------------------------------ kepala
def rambut_pendek(g, warna=(K.HAIR, K.HAIR_S), depan=(), turun=.75):
    """Rambut rapi dan pendek. depan: daftar (sudut, z ujung, geser, lebar) seperti K.hair."""
    m = mat(*warna)
    def cap(u, v): return on(90 + 58 + u * (360 - 116), .98 - v * (.42 + 1.02 * turun * min(1, min(u, 1 - u) * 6) ** .7), .06 + .04 * sin(pi * v))
    sheet(cap, 40, 12, g, m, thick=.09); ball((1.07, 1.01, .60), (0, -.02, .50), g, m)
    for s in (1, -1):
        a = lambda d: 90 - s * d; lock([on(a(62), .6, .06), on(a(70), .2, .09), on(a(72), -.20, .06)], .20, .08, g, m)
    for i, th in enumerate(range(186, 360, 19)): lock([on(th, .4, .1), on(th, -.1, .12), on(th + 3, -.62 * turun - .08 * (i % 2), .07)], .24, .08, g, m)
    for th, z1, dth, w in depan: lock([on(th, .80, .07), on(th + dth * .35, .5 + z1 * .3, .13), on(th + dth, z1, .07)], w, .09, g, m)


def rambut_ikal(g):
    m = mat(K.HAIR, K.HAIR_S); ball((1.08, 1.02, .66), (0, -.03, .48), g, m)
    for r, (z, n, a0, a1) in enumerate(((.98, 7, 0, 360), (.70, 13, 0, 360), (.36, 11, 146, 394), (.0, 9, 172, 368), (-.36, 7, 190, 350))):
        for i in range(n):
            th = a0 + (a1 - a0) * (i + .5 * (r % 2)) / n; q = on(th, z, .06); ball((.27, .27, .25), q, g, m, line=.03)


def janggut(g, warna=(UBAN, UBAN_S), pjg=.36):
    """Janggut tepi rahang. Wajah tetap kosong: tidak ada mulut dan kumis."""
    m = mat(*warna)
    def f(u, v):
        th = 90 + 74 * (2 * u - 1); t = 1 - abs(2 * u - 1) ** 2; atas = -.20 - .48 * t ** .55
        z = atas + (-1.0 - atas) * v * (.62 + .38 * t); q = on(th, max(-1.02, z), .05 + .05 * sin(pi * v)); q.z -= pjg * t ** 1.5 * v ** 1.6; q.y += .10 * t * v; return q
    sheet(f, 28, 9, g, m, thick=.10)
    for i in range(7):
        a = (i - 3) / 3; q0 = on(90 + 40 * a, -.80, .10); lock([q0, q0 + V((0, .07, -.14)), q0 + V((-.05 * a, .02, -.26 - pjg * .7 * (1 - a * a)))], .15, .08, g, m, line=.024)


def topi(nm, g, at=(0, -.02, .5), miring=(5, 3)):
    h = piv(nm + "_hat", g, at); h.rotation_quaternion = (M.Rotation(rad(miring[0]), 3, "X") @ M.Rotation(rad(miring[1]), 3, "Y")).to_quaternion(); return h


def peci(nm, g, warna, tinggi=1.0, miring=(5, 3)):
    h = topi(nm, g, miring=miring); t = tinggi
    loft([(0, 0, -.06, 1.0, .96), (0, 0, -.05, 1.19, 1.13), (0, 0, .1, 1.2, 1.14), (0, 0, .45 * t, 1.13, 1.08), (0, 0, .76 * t, 1.05, 1.0), (0, 0, .85 * t, 1.0, .95), (0, 0, .905 * t, .85, .8), (0, 0, .92 * t, .4, .4)], h, warna, n=44, p=2.1)


def kopiah_haji(nm, g, warna):
    """Kopiah putih rajut yang pas di kepala, atasnya membulat."""
    h = topi(nm, g, (0, -.04, .46), (7, 0))
    loft([(0, 0, -.04, 1.0, .95), (0, 0, -.03, 1.17, 1.11), (0, 0, .14, 1.18, 1.12), (0, 0, .36, 1.12, 1.06), (0, 0, .56, .98, .93), (0, 0, .70, .74, .70), (0, 0, .78, .42, .40), (0, 0, .80, .1, .1)], h, warna, n=44)
    for z, r in ((.06, 1.185), (.22, 1.17)): sheet(lambda u, v: V((r * cos(a := 2 * pi * u), r * .95 * sin(a), z + .045 * v + .03 * abs(sin(12 * a)))), 72, 1, h, mat("#D9CFBB", "#B9AE98"), thick=.03, wrap=True, line=.012, sub=0)


def topi_rimba(nm, g, warna):
    h = topi(nm, g, (0, -.02, .48), (6, -4))
    loft([(0, 0, .0, 1.02, .98), (0, 0, .02, 1.14, 1.09), (0, 0, .5, 1.02, .98), (0, 0, .66, .92, .88), (0, 0, .72, .7, .68), (0, 0, .74, .2, .2)], h, warna, n=44)
    sheet(lambda u, v: V(((r := 1.10 + .42 * v) * cos(a := 2 * pi * u), r * .97 * sin(a), .10 - .24 * v ** 1.3 + .025 * sin(3 * a) * v)), 44, 5, h, warna, thick=.07, wrap=True)


def topi_pet(nm, g, warna, hadap=1, lidah=None, tinggi=.80, lencana=None):
    """hadap 1 = lidah ke depan, -1 = topi dibalik."""
    h = topi(nm, g, (0, -.02, .48), (6 if hadap > 0 else -4, 4))
    loft([(0, 0, -.03, 1.0, .96), (0, 0, -.02, 1.16, 1.11), (0, 0, .2, 1.17, 1.12), (0, 0, .5 * tinggi / .8, 1.05, 1.0), (0, 0, .70 * tinggi / .8, .78, .74), (0, 0, tinggi - .02, .42, .40), (0, 0, tinggi, .1, .1)], h, warna, n=44)
    sheet(lambda u, v: V((x := (.95 - .10 * v) * (2 * u - 1), hadap * (1.12 * max(0, 1 - (x / 1.17) ** 2) ** .5 + v * .62 * max(.05, 1 - (2 * u - 1) ** 2) ** .45), .04 - .16 * v - .10 * (2 * u - 1) ** 2)), 18, 6, h, lidah or warna, thick=.07)
    ball((.09, .09, .05), (0, 0, tinggi), h, lidah or warna, line=.02)
    if lencana: ball((.17, .05, .19), (0, 1.12, .32), h, lencana, line=.022)


def helm(nm, g, warna, garis):
    h = topi(nm, g, (0, -.05, .12), (4, 0))
    o = sheet(lambda u, v: V((1.32 * cos(b := v * pi / 2 * .999) ** .85 * cos(a := 2 * pi * u), 1.27 * cos(b) ** .85 * sin(a), (.34 if sin(a) > .35 else .34 - .62 * min(1, (.35 - sin(a)) * 1.6)) * (1 - v) + 1.24 * sin(b) * (v > 0))), 48, 16, h, warna, thick=.10, wrap=True)
    warnai(o, 48, lambda i, j: 10 <= i <= 13 and j > 1, garis)
    sheet(lambda u, v: V(((r := 1.36 + .05 * v) * cos(a := rad(24 + 132 * u)), r * .97 * sin(a), .46 + .34 * v * sin(pi * (.12 + .76 * u)) ** .5)), 24, 5, h, mat("#6F8890", "#50666D"), thick=.03, line=.024)      # kaca dinaikkan
    for s in (1, -1):
        ball((.07, .17, .17), (s * 1.34, .12, .46), h, garis, line=.02)
        sheet(lambda u, v: V((s * (1.12 - .55 * u ** 2), .06 + .10 * (v - .5) + .25 * u, -.28 - .86 * u)), 10, 1, h, mat("#57504C", "#3D3835"), thick=.04, line=.02)


def kerudung(nm, g, body, warna, ciput, panjang=3.15):
    """Kerudung: tudung di kepala (ikut kepala) dan kain yang jatuh menutup dada dan bahu (ikut badan)."""
    kain = mat(*warna)
    for o in list(g.children):                               # telinga tertutup kerudung
        if o.type == "MESH" and min(abs(v.co.x) for v in o.data.vertices) > .85: bpy.data.objects.remove(o)
    def f(u, v):
        a = 2 * pi * u; t0 = rad(58 - 3 * sin(a) + (5 if sin(a) < 0 else 0) * abs(sin(a))); t = t0 + (pi * .999 - t0) * v; o = .10 + .09 * sin(pi * min(1, v * 1.4)) ** .7
        q = V(((1.04 + o) * sin(t) * cos(a), (.97 + o) * cos(t), (1.06 + o) * sin(t) * sin(a))); q.z -= .10 * max(0, -sin(a)) * sin(t); return q
    sheet(f, 48, 18, g, kain, thick=.08, wrap=True)
    ball((.14, .05, .14), (0, -1.075, 0), g, kain, line=0)      # titik temu kain di belakang kepala
    sheet(lambda u, v: V(((1.045) * sin(t := rad(60 - 10 * v * sin(pi * u) ** .6)) * cos(a := rad(-14 + 208 * u)), .985 * cos(t) + .02, 1.075 * sin(t) * sin(a))), 36, 3, g, mat(*ciput), thick=.05, line=.02)
    def j(u, v, o=0.0):                                      # kain di bahu; depan lebih panjang dan meruncing
        a = 2 * pi * u; dp = max(0, sin(a)); z1 = panjang - .42 * dp ** 3 + .30 * abs(cos(a)) ** 4; z = 4.98 + (z1 - 4.98) * v
        r = .60 + .52 * min(1, v * 1.7) ** .75 + .05 * v + .018 * sin(9 * a) * v + o; return V((r * cos(a), (r * .80 - .04) * sin(a) + .06 * dp * v, z))
    sheet(j, 54, 16, body, kain, thick=.06, wrap=True)
    sheet(lambda u, v: j(.13 + .30 * u, .20 + .42 * u ** 1.3 + (.05 + .03 * u) * (v - .5), .03), 18, 2, body, kain, thick=.04, line=.022)      # lipatan silang


# ------------------------------------------------------------------ benda di tangan
def pegang(nm, sisi, ob):
    """Benda (dibuat di koordinat dunia tokoh, tokoh menghadap +y di x=0) ditempel ke tangan supaya ikut bergerak."""
    bpy.context.view_layer.update(); h = bpy.data.objects[f"{nm}_hand{sisi}"]; w = ob.matrix_world.copy(); ob.parent = h; ob.matrix_parent_inverse = h.matrix_world.inverted(); ob.matrix_basis = w; return ob


BENDA = ("buku", "tasbih", "sapu", "kipas", "paket")


def titik(nm, sisi, dz=-.42, dy=.12):
    """Titik genggaman: dz ke arah ujung jari, dy ke arah telapak."""
    bpy.context.view_layer.update(); return bpy.data.objects[f"{nm}_hand{sisi}"].matrix_world @ V((0, dy, dz))


def benda(nm, sisi, nama, buat, dz=-.42, dy=.12, at=None):
    """buat(induk) menggambar benda dengan pusat genggaman di (0, 0, 0). Sembunyikan: anak-anak <nama tokoh>_<nama benda>."""
    e = piv(f"{nm}_{nama}", None, at or titik(nm, sisi, dz, dy)); buat(e); return pegang(nm, sisi, e)


def buku_kecil(warna):
    def f(e):
        box((0, 0, 0), (.70, .16, .92), mat("#F7EFDC", "#DDCDAE"), .02, e)
        for y in (-.10, .10): box((0, y, 0), (.76, .05, .98), mat(*warna), .02, e)
        box((.38, 0, 0), (.05, .24, .98), mat(*warna), .02, e)
    return f


def tasbih(e):
    for i in range(24):
        a = 2 * pi * i / 24; ball((.055, .055, .055), (.24 * cos(a), .04, -.50 + .52 * sin(a)), e, mat("#7A4F33"), line=.014)
    lock([V((0, .04, -1.0)), V((.01, .04, -1.12)), V((0, .05, -1.32))], .06, .04, e, mat("#C8896F"), line=.014)


def sapu(e):
    mesh(*capsule((0, 0, 1.75), (0, 0, -1.1), .055, .055), e, mat("#C39A66", "#9B7546"), sub=0, line=.02)
    loft([(0, 0, -.94, .10, .08), (0, 0, -1.07, .17, .13), (0, 0, -1.22, .20, .14)], e, mat("#B4553F"), line=.02)
    for i in range(9): lock([V(((i - 4) * .035, 0, -1.12)), V(((i - 4) * .075, .02 * (i % 2), -1.48)), V(((i - 4) * .115, .05 * (i % 2), -1.80 + .05 * abs(i - 4) / 4))], .075, .07, e, mat("#A98452", "#7E5F38"), taper=1.4, line=.016)


def kipas(e):
    """Kipas anyaman untuk bara sate."""
    mesh(*capsule((0, 0, -.25), (0, 0, .35), .05, .05), e, mat("#B98357"), sub=0, line=.02)
    o = sheet(lambda u, v: V(((2 * u - 1) * (.30 + .26 * v), 0, .30 + .85 * v)), 8, 8, e, mat("#D8B77C", "#B08F56"), thick=.05, line=.022, sub=0); warnai(o, 8, lambda i, j: (i + j) % 2, mat("#C29A5C", "#9A7640"))


def paket(e):
    box((0, 0, .30), (1.55, .95, .85), mat("#C39A6B", "#9C764A"), .03, e); box((0, 0, .30), (.24, .97, .87), mat("#E6D3AE", "#C4AF86"), 0, e); box((-.32, .485, .42), (.36, .02, .26), flat("#F7F0E0"), 0, e)


# ------------------------------------------------------------------ tokoh
# lengan: atas, bawah, tangan, arah telapak, lengkung jari, renggang jari
REST = (*P["rest"], 16, 6); OPEN = (*P["open"], 9, 12)
PEGANG = ((.16, .16, -1), (-.16, .92, .10), (-.30, .90, .20), (-.85, -.10, .35), 62, 2)      # memegang benda di depan perut
JINJING = ((.22, .05, -1), (.12, .40, -.92), (.05, .42, -.9), (-1, .1, 0), 68, 2)           # memegang benda di samping
TOPANG = ((.10, .25, -1), (-.10, 1, -.10), (-.10, 1, -.10), (0, .05, 1), 14, 5)              # telapak ke atas, membawa paket
DEKAP = ((.30, .85, -.80), (-.66, .50, .30), (-.95, .06, .20), (-.05, -1, .05), 20, 3)       # menahan buku di dada
KIPAS = ((.30, .20, -1), (-.10, .95, -.30), (-.20, .95, -.1), (-.85, -.10, .35), 62, 2)


def rangka(root, tilt=3): nm = root.name; b = piv(nm + "_body", root); return nm, b, K.head(nm, b, tilt)


def nayla(root, pose):
    nm, body, g = rangka(root, 4); kain = mat("#E6D8BE", "#C4B392"); b = Badan(.94, kembang=.26); b.isi(body, kain)
    kaki(nm, root, kain, "betis", "sepatu", mat("#C8896F", "#A56A52")); sarung(root, kain, None, .46, 2.7, .84, 1.6)
    sheet(lambda u, v: b.keliling(360 * u, 2.62 - .10 * v, .04), 40, 1, body, mat("#C8896F", "#A56A52"), thick=.04, wrap=True, line=.02)
    kerudung(nm, g, body, ("#C8796A", "#A45A4E"), ("#8E5147", "#6E3C34"))
    for s in (1, -1): lengan(nm, body, s, pose[s < 0], kain, "panjang", .97)
    benda(nm, "L", "buku", buku_kecil(("#8C9583", "#6B7462")), -.18, .20)


def bimo(root, pose):
    nm, body, g = rangka(root, -4); kain, dl = mat("#7E99A8", "#5E7786"), mat("#5E7786", "#465C69"); b = Badan(1.24, .16); b.isi(body, kain)
    kaki(nm, root, mat("#A98F70", "#846C50"), "tanggung", "sandal", w=1.16)
    sheet(lambda u, v: b.keliling(360 * u, 2.27 - .16 * v, .03), 44, 2, body, dl, thick=.05, wrap=True, line=.02)
    sheet(lambda u, v: b.kulit((.62 - .20 * v) * (2 * u - 1), 2.52 + .62 * v, .05), 12, 5, body, kain, thick=.05)      # saku depan
    sheet(lambda u, v: V(((r := .44 + .30 * sin(pi * v * .8)) * 1.12 * cos(a := 2 * pi * u), r * (.86 + .28 * (sin(a) < 0)) * sin(a) - .04, 4.40 - .02 * v + .16 * sin(pi * v) * (1.2 - sin(a)))), 36, 6, body, kain, thick=.08, wrap=True)      # tudung hoodie di tengkuk
    for s in (1, -1): mesh(*capsule((s * .17, b.kulit(.17, 4.05, .08).y, 4.18), (s * .19, b.kulit(.19, 3.5, .06).y, 3.55), .028, .034), body, mat("#F1E4CC", "#D4C0A0"), sub=0, line=.016)
    rambut_ikal(g); [ball((.2, .2, .18), on(th, z, .05), g, mat(K.HAIR, K.HAIR_S), line=.03) for th, z in ((50, .52), (68, .60), (88, .62), (108, .60), (128, .52))]
    for s in (1, -1): lengan(nm, body, s, pose[s < 0], kain, "panjang", 1.26)


def tegar(root, pose):
    nm, body, g = rangka(root, 6); kain, pt = mat("#B4553F", "#8C3C2B"), mat("#F1E4CC", "#D4C0A0"); b = Badan(.97, z0=2.25); o = b.isi(body, kain)
    warnai(o, 40, lambda i, j: j in (9, 10), pt); kerah_kaus(body, pt)
    kaki(nm, root, mat("#4C5870", "#363F54"), "tanggung", "sepatu", mat("#4C5870", "#363F54"))
    rambut_pendek(g, depan=((58, .34, 8, .22), (74, .40, 7, .22), (90, .42, 5, .22), (106, .38, 6, .22), (122, .32, 4, .2)))
    topi_pet(nm, g, mat("#4C5870", "#363F54"), -1, pt, 1.0)
    for s in (1, -1): lengan(nm, body, s, pose[s < 0], kain, "pendek", ujung=pt)
    sheet(lambda u, v: V((.165 * cos(a := 2 * pi * u), .165 * sin(a), -.72 + .14 * v)), 20, 1, bpy.data.objects[nm + "_elbowR"], pt, thick=.05, wrap=True, line=.02)      # gelang keringat


def galih(root, pose):
    nm, body, g = rangka(root, -2); kain, rm = mat("#F4F1E8", "#D3CDBD"), mat("#6E5A72", "#503F54"); b = Badan(.92); b.isi(body, kain, 18)
    r = Badan(.985, z0=2.42)                                 # rompi rajut leher V
    sheet(lambda u, v: r.keliling(360 * u, (4.30 - max(0, .95 - abs(((360 * u - 90 + 180) % 360) - 180) / 24) * .55) * (1 - v) + 2.42 * v, .05), 48, 14, body, rm, thick=.05, wrap=True)
    sheet(lambda u, v: r.keliling(360 * u, 2.55 - .15 * v, .075), 44, 2, body, mat("#503F54", "#3A2D3E"), thick=.04, wrap=True, line=.02); kerah_kemeja(body, kain)
    kaki(nm, root, mat("#57504C", "#3D3835"), "celana", "sepatu", mat("#7A4B3E", "#5A352B"))
    rambut_pendek(g, depan=((44, .16, 26, .24), (56, .22, 28, .26), (70, .26, 30, .28), (84, .32, 28, .28), (100, .38, 24, .26), (118, .30, 14, .24), (134, .12, 6, .2)))
    tas, tl = mat("#5F7F66", "#46614C"), mat("#A98F70", "#846C50")      # ransel
    loft([(0, -.92, z, x, y) for z, x, y in ((2.42, .45, .20), (2.48, .60, .33), (3.2, .62, .36), (3.85, .56, .32), (4.02, .38, .2))], body, tas, p=2.8)
    loft([(0, -1.24, z, x, y) for z, x, y in ((2.6, .36, .08), (2.64, .44, .14), (3.1, .44, .14), (3.16, .36, .08))], body, tas, p=2.8, line=.024); box((0, -1.40, 3.02), (.5, .04, .05), tl, .014, body)
    for s in (1, -1): sheet(lambda u, v: V((s * (.50 + .10 * sin(pi * u) + .15 * (v - .5)), (r.kulit(.5, 3.5).y + .10) * cos(pi * u * .98) + .02, 3.35 + (1.10 if u < .5 else .95) * sin(pi * min(1, u)) ** .6)), 22, 1, body, tl, thick=.05, line=.022)
    for s in (1, -1): lengan(nm, body, s, pose[s < 0], kain, "gulung", .97)


def kiki(root, pose):
    nm, body, g = rangka(root, 8); kain, pt = mat("#E2B458", "#BC8E38"), mat("#F1E4CC", "#D4C0A0"); b = Badan(.96, .07, 2.2); o = b.isi(body, kain)
    warnai(o, 40, lambda i, j: j % 5 in (1, 2) and j < 17, pt); kerah_kaus(body, mat("#8C9583", "#6B7462"))
    kaki(nm, root, mat("#5F7F66", "#46614C"), "tanggung", "sandal", mat("#B4553F", "#8C3C2B"))
    K.hair(g, [(42, .30, 6, .24), (56, .26, 8, .26), (70, .30, 8, .26), (84, .26, 8, .27), (98, .30, 8, .26), (112, .26, 8, .26), (126, .30, 6, .24)])
    for q in ((.05, .0), (-.12, .3), (.16, -.25)): lock([V((q[0], -.1, .95)), V((q[0] * 2, -.12, 1.28)), V((q[0] * 4 + .12, .02, 1.42 + .1 * q[1]))], .13, .09, g, mat(K.HAIR, K.HAIR_S))      # jambul
    for s in (1, -1): lengan(nm, body, s, pose[s < 0], kain, "pendek", ujung=pt)
    bpy.data.objects[nm + "_head"].scale = (1.16,) * 3; root.scale = (.66,) * 3


def haji(root, pose):
    nm, body, g = rangka(root, -2); kain = mat("#F3EDDF", "#CFC5B0"); b = Badan(1.06, .08); b.isi(body, kain); kerah_koko(body, b, kain, "#B9A77F"); saku(body, b, kain)
    kaki(nm, root, kain, "betis", "sandal"); sarung(root, mat("#5F7F66", "#46614C"), (mat("#D9CBA0", "#B3A578"), mat("#F3EDDF", "#CFC5B0")), lebar=.93)
    rambut_pendek(g, (UBAN, UBAN_S), turun=.62); janggut(g); kopiah_haji(nm, g, mat("#F4F1E8", "#D3CDBD"))
    for s in (1, -1): lengan(nm, body, s, pose[s < 0], kain, "panjang", 1.08)
    benda(nm, "R", "tasbih", tasbih, -.34)


def marbot(root, pose):
    nm, body, g = rangka(root, 3); kain = mat("#8E9AA0", "#6C777D"); b = Badan(.95); b.isi(body, kain); kerah_koko(body, b, kain, "#4D565B"); saku(body, b, kain)
    kaki(nm, root, mat("#57504C", "#3D3835"), "celana", "sandal", mat("#5F7F66", "#46614C"))
    rambut_pendek(g, ("#8F877C", "#6A635A"), turun=.66); peci(nm, g, mat("#3F3A44", "#2B2730"), .92)
    handuk(body, b, mat("#F1E4CC", "#D4C0A0"), mat("#5F7F66", "#46614C"), -1)
    for s in (1, -1): lengan(nm, body, s, pose[s < 0], kain, "pendek", .98)
    benda(nm, "R", "sapu", sapu, -.40)


def bakso(root, pose):
    nm, body, g = rangka(root, -5); kain = mat("#D9A05A", "#B07C3A"); b = Badan(1.14, .15, 2.2); b.isi(body, kain); kerah_kaus(body, mat("#B07C3A", "#8A5E28"))
    kaki(nm, root, mat("#6B5F58", "#4D443F"), "celana", "sandal", w=1.10); celemek(body, b, mat("#B4553F", "#8C3C2B"))
    rambut_pendek(g, turun=.66); topi_rimba(nm, g, mat("#C9B08C", "#A38C68")); handuk(body, b, mat("#F4F1E8", "#D3CDBD"), mat("#7E99A8", "#5E7786"))
    for s in (1, -1): lengan(nm, body, s, pose[s < 0], kain, "pendek", 1.16)


def sate(root, pose):
    nm, body, g = rangka(root, 4); mr, pt, ht = mat("#C4574A", "#983F34"), mat("#F4F1E8", "#D3CDBD"), mat("#3F3A44", "#2B2730"); b = Badan(1.0, z0=2.2); o = b.isi(body, mr, 18)
    warnai(o, 40, lambda i, j: (j // 2) % 2, pt); kerah_kaus(body, mr)
    r = Badan(1.07, z0=2.28)                                 # rompi hitam terbuka
    sheet(lambda u, v: r.keliling(90 + 26 + 308 * u, 4.28 - v * 2.0, .05), 50, 14, body, ht, thick=.07)
    kaki(nm, root, ht, "celana", "sandal"); rambut_pendek(g, depan=((56, .40, 6, .2), (124, .40, -6, .2)), turun=.8); peci(nm, g, ht, 1.0, (4, -4))
    for s in (1, -1):
        lengan(nm, body, s, pose[s < 0], mr, "pendek", 1.02, pt)
    benda(nm, "R", "kipas", kipas, -.36)


def warung(root, pose):
    nm, body, g = rangka(root, 4); kain = mat("#8FA38C", "#6D806A"); b = Badan(1.10, .10, kembang=.26); b.isi(body, kain)
    kaki(nm, root, kain, "betis", "sandal", mat("#7A4B3E", "#5A352B")); o = sarung(root, kain, None, .46, 2.75, .98, 1.5)
    warnai(o, 48, lambda i, j: i % 6 == (3 * ((j // 5) % 2)) and j % 5 == 2, mat("#F1E4CC", "#D4C0A0"))      # motif kembang kecil daster
    celemek(body, b, mat("#E6D8BE", "#C4B392"), 3.4, 1.45); kerudung(nm, g, body, ("#C08A95", "#99656F"), ("#8A5560", "#693E48"), 3.35)
    for s in (1, -1): lengan(nm, body, s, pose[s < 0], kain, "panjang", 1.12)


def satpam(root, pose):
    nm, body, g = rangka(root, 0); kain, bd = mat("#F4F1E8", "#D3CDBD"), mat("#4C5870", "#363F54"); b = Badan(1.06, .06, 2.32, .14); b.isi(body, kain); kerah_kemeja(body, kain)
    sheet(lambda u, v: b.kulit(-.11 + .22 * u, 4.2 - v * 1.75, .02), 3, 14, body, kain, thick=.04, line=.022)
    for z in (4.0, 3.62, 3.24, 2.86): ball((.05, .035, .05), b.kulit(0, z, .055), body, bd, line=.016)
    for x in (-.64, .26): saku(body, b, kain, x, 3.66)
    box(b.kulit(.45, 3.80, .05), (.42, .05, .11), bd, .014, body); ball((.10, .035, .12), b.kulit(-.45, 3.86, .05), body, mat("#D9B45A", "#B08E3A"), line=.018)
    kaki(nm, root, bd, "celana", "bot", mat("#3F3A44", "#2B2730"), 1.05)
    loft([(0, 0, z, .66, .50) for z in (2.06, 2.2)] + [(0, .0, 2.36, b.prof(2.36) * 1.0, b.prof(2.36) * .70)], body, bd, p=2.4)
    sheet(lambda u, v: b.keliling(360 * u, 2.44 - .17 * v, .03), 44, 2, body, mat("#2F2A2C", "#1F1B1D"), thick=.05, wrap=True, line=.02); box(b.kulit(0, 2.36, .07), (.26, .05, .20), mat("#D9B45A", "#B08E3A"), .016, body)
    for s in (1, -1): sheet(lambda u, v: V((s * (.42 + .40 * u), -.13 + .26 * v, 4.33 - .20 * u ** 2)), 5, 2, body, bd, thick=.05, line=.02)      # tanda bahu
    rambut_pendek(g, turun=.60); topi_pet(nm, g, bd, 1, lencana=mat("#D9B45A", "#B08E3A"))
    for s in (1, -1): lengan(nm, body, s, pose[s < 0], kain, "pendek", 1.08)


def kurir(root, pose):
    nm, body, g = rangka(root, 5); kain, gr = mat("#3E6A70", "#2B4D52"), mat("#E9DFC6", "#C7BA98"); b = Badan(1.06, z0=2.12); o = b.isi(body, kain)
    warnai(o, 40, lambda i, j: j in (10, 11), gr)
    sheet(lambda u, v: b.kulit(-.045 + .09 * u, 4.30 - 2.14 * v, .02), 1, 18, body, mat("#2B4D52", "#1D373B"), thick=.03, line=.014)      # ritsleting
    sheet(lambda u, v: V(((.44 - .02 * v) * cos(a := rad(90 + 10 + u * 340)), (.41 - .02 * v) * sin(a), 4.24 + .34 * v)), 30, 3, body, kain, thick=.09)
    kaki(nm, root, mat("#57504C", "#3D3835"), "celana", "sepatu", mat("#7A4B3E", "#5A352B")); rambut_pendek(g, depan=((60, .42, 8, .2), (78, .36, 8, .22), (98, .40, 8, .2)))
    helm(nm, g, mat("#F4F1E8", "#D3CDBD"), mat("#3E6A70", "#2B4D52"))
    for s in (1, -1): lengan(nm, body, s, pose[s < 0], kain, "panjang", 1.08)
    a, c = titik(nm, "R", -.20), titik(nm, "L", -.20); benda(nm, "R", "paket", paket, at=((a + c) / 2 + V((0, .02, .16))))


# ------------------------------------------------------------------ kucing
BULU = dict(oranye=(("#E0964F", "#B87236"), ("#C47634", "#9A5823"), ("#F7EAD2", "#DCC8A6")), abu=(("#A3A19C", "#7D7B77"), ("#7A7874", "#5B5956"), ("#F1ECE2", "#D0C9BB")),
            hitam=(("#4A4346", "#322D30"), ("#3B3538", "#282427"), ("#F1ECE2", "#D0C9BB")), putih=(("#F4EEE2", "#D3CAB8"), ("#E0964F", "#B87236"), ("#F4EEE2", "#D3CAB8")))


def kucing(root, sikap="berdiri", bulu="oranye"):
    """Kucing tanpa mata, hidung, dan mulut, sama seperti tokoh lain. sikap: berdiri | duduk | tidur. Sendi: _body, _head, _tail, _legFR, _legFL, _legBR, _legBL."""
    nm = root.name; w, lr, pt = [mat(*c) for c in BULU[bulu]]; body = piv(nm + "_body", root)
    def telapak(q, at, r=.165): ball((r, r * 1.35, r * .75), at, q, pt, line=.024)
    def badan(rings, induk): o = loft(rings, induk, w, n=32); return o
    if sikap == "berdiri":
        rg = [(0, y, z, rx, rz) for y, z, rx, rz in ((-.95, .92, .16, .16), (-.86, .95, .34, .34), (-.5, .95, .43, .42), (0, .92, .42, .41), (.42, .95, .41, .42), (.72, 1.02, .34, .38), (.86, 1.06, .2, .22))]
        e = piv(nm + "_torso", body); e.rotation_quaternion = M.Rotation(rad(-90), 3, "X").to_quaternion(); o = loft([(x, -z, y, rx, rz) for x, y, z, rx, rz in rg], e, w, n=32)
        warnai(o, 32, lambda i, j: j in (1, 3) and 18 <= i <= 29, lr)
        for d, x, y in (("FR", .23, .55), ("FL", -.23, .55), ("BR", .25, -.58), ("BL", -.25, -.58)):
            q = piv(f"{nm}_leg{d}", body, (x, y, .85)); loft([(0, 0, .05, .17, .2), (0, 0, -.3, .16, .18), (0, 0, -.72, .125, .13), (0, 0, -.8, .1, .1)], q, w); telapak(q, (0, .06, -.74))
        kep, ekor, naik = (0, .98, 1.62), (0, -.92, 1.02), [(0, 0, 0), (0, -.38, .16), (.04, -.58, .62), (.16, -.50, 1.10), (.34, -.40, 1.32)]
    elif sikap == "duduk":
        o = badan([(0, y, z, rx, ry) for y, z, rx, ry in ((-.22, .06, .40, .46), (-.22, .12, .54, .58), (-.18, .5, .54, .56), (-.05, .95, .43, .43), (.08, 1.32, .33, .32), (.12, 1.55, .22, .22))], body); warnai(o, 32, lambda i, j: j in (2, 4) and 17 <= i <= 30, lr)
        ball((.25, .16, .38), (0, .27, 1.02), body, pt, line=0)      # dada putih
        for d, x in (("FR", .19), ("FL", -.19)):
            q = piv(f"{nm}_leg{d}", body, (x, .30, .95)); loft([(0, 0, .1, .14, .14), (0, .06, -.4, .135, .14), (0, .1, -.82, .115, .12), (0, .1, -.88, .1, .1)], q, w); telapak(q, (0, .17, -.83))
        for d, x in (("BR", .46), ("BL", -.46)): q = piv(f"{nm}_leg{d}", body, (x, -.12, .32)); ball((.20, .40, .32), (0, 0, 0), q, w); telapak(q, (0, .38, -.20))
        kep, ekor, naik = (0, .24, 1.84), (.18, -.66, .18), [(0, 0, 0), (.34, -.16, -.04), (.72, .10, -.05), (.86, .52, -.04), (.70, .80, -.02)]
    else:                                                    # tidur melingkar
        o = badan([(0, 0, z, rx, ry) for z, rx, ry in ((.04, .62, .56), (.10, .84, .76), (.34, .86, .78), (.60, .68, .60), (.74, .40, .36))], body); warnai(o, 32, lambda i, j: j in (2, 3) and i % 8 in (1, 2) and 12 < i < 31, lr)
        kep, ekor, naik = (.34, .60, .62), (-.62, -.30, .20), [(0, 0, 0), (-.22, .38, 0), (-.12, .86, 0), (.24, 1.12, .02), (.62, 1.16, .04)]
    h = piv(nm + "_head", body, kep)
    if sikap == "tidur": h.rotation_quaternion = (M.Rotation(rad(-8), 3, "X") @ M.Rotation(rad(14), 3, "Y")).to_quaternion()
    loft([(0, 0, .56 * sin(a), .66 * cos(a) ** .82, .56 * cos(a) ** .85) for a in [rad(-88 + 176 * i / 16) for i in range(17)]], h, w, n=36, p=2.15)
    ball((.36, .16, .24), (0, .44, -.20), h, pt, line=0)      # moncong putih, tanpa hidung dan mulut
    for x, t in ((0, .30), (-.17, .24), (.17, .24)): lock([V((x, .12, .60)), V((x * .95, .36, .49)), V((x * .85, .53, .54 - t))], .065, .035, h, lr, line=0)      # belang dahi
    for s in (1, -1):
        loft([(s * (.35 + .13 * t), -.02 - .05 * t, .34 + .50 * t, .25 * (1 - t) ** .75 + .025, .13 * (1 - t) + .025) for t in (0, .15, .35, .55, .75, .9, 1)], h, w, n=20)
        sheet(lambda u, v: V((s * (.36 + .10 * v) + (u - .5) * .27 * (1 - v) ** .8, .115 - .085 * v + .02 * sin(pi * u), .47 + .25 * v)), 6, 6, h, mat("#E8B7A0", "#C98F78"), thick=.02, line=0)
    t = piv(nm + "_tail", body, ekor); c = K.catmull(naik, 6); vs, fs = [], []
    for i in range(len(c) - 1): v, f = capsule(c[i], c[i + 1], .135 - .02 * i / len(c), .135 - .02 * (i + 1) / len(c)); fs += [tuple(a + len(vs) for a in q) for q in f]; vs += v
    o = mesh(vs, fs, t, w, remesh=.03, sub=0, line=.028); ball((.15, .15, .17), c[-1], t, pt if bulu != "hitam" else w, line=.024)


# ------------------------------------------------------------------ alat dagang
def tulisan(isi, at, besar, m, induk=None, belakang=False):
    c = bpy.data.curves.new("tulisan", "FONT"); c.body, c.size, c.align_x, c.align_y, c.extrude = isi, besar, "CENTER", "CENTER", .008
    if HURUF: c.font = bpy.data.fonts.load(HURUF, check_existing=True)
    o = bpy.data.objects.new("tulisan", c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(m)
    o = bpy.data.objects.new("tulisan", me); bpy.context.collection.objects.link(o); o.parent = induk; o.location = at; o.rotation_euler = (rad(90), 0, 0 if belakang else rad(180)); return o


def taruh(nama, x, y, z, yaw): r = piv(nama, None, (x, y, z)); r.rotation_quaternion = M.Rotation(rad(yaw), 3, "Z").to_quaternion(); return r


def roda(r, at, R=.72):
    q = piv(r.name + "_roda" + str(len(r.children)), r, at); kr, ky = mat("#3F3A44", "#2B2730"), mat("#A06C45", "#7F5233")
    sheet(lambda u, v: V((R * cos(a := 2 * pi * u) * (1 - .0 * v), -.09 + .18 * v, R * sin(a))), 36, 1, q, kr, thick=.14, wrap=True)
    for i in range(4): mesh(*capsule((R * cos(i * pi / 4), 0, R * sin(i * pi / 4)), (-R * cos(i * pi / 4), 0, -R * sin(i * pi / 4)), .045, .045), q, ky, sub=0, line=.018)
    ball((.14, .16, .14), (0, 0, 0), q, ky); return q


def mangkuk(x, y, z, induk=None, isi=True):
    loft([(x, y, z + a, r, r) for a, r in ((0, .17), (.05, .18), (.08, .28), (.24, .42), (.30, .43))], induk, mat("#F4F1E8", "#D3CDBD"), line=.022)
    sheet(lambda u, v: V((x + .435 * cos(a := 2 * pi * u), y + .435 * sin(a), z + .20 + .035 * v)), 28, 1, induk, mat("#B4553F", "#8C3C2B"), thick=.02, wrap=True, line=0)
    if isi:
        loft([(x, y, z + a, r, r) for a, r in ((.24, .36), (.29, .385))], induk, mat("#D9A05A", "#B07C3A"), line=0)
        for i in range(4): ball((.13, .13, .12), (x + .17 * cos(i * 1.6 + .4) * (i > 0), y + .17 * sin(i * 1.6 + .4) * (i > 0), z + .32), induk, mat("#A5816A", "#7F5F4B"), line=.016)
        for i in range(5): box((x + .26 * cos(i * 1.3), y + .24 * sin(i * 1.3), z + .315), (.06, .06, .02), mat("#7F9A6C", "#5F7850"), 0, induk)


def gerobak_bakso(x=0, y=0, z=0, yaw=0, nama="gerobak_bakso"):
    """Lebar 4,4, tinggi 6,3. Sisi pembeli menghadap +y. Penjual berdiri di belakangnya (y - 1.9) atau di samping."""
    r = taruh(nama, x, y, z, yaw); kr, mr, hj, ky, gelas = mat("#EFE3C8", "#CDBE9C"), mat("#B4553F", "#8C3C2B"), mat("#5F7F66", "#46614C"), mat("#A06C45", "#7F5233"), G.trans("#DCE7E2", .16)
    box((0, 0, 1.75), (4.0, 1.7, 1.7), kr, .03, r); box((0, .86, 1.75), (3.6, .05, 1.3), mr, .02, r); tulisan("BAKSO", (0, .90, 1.74), .98, flat("#F7EFDC"), r)
    box((0, 0, 2.68), (4.4, 2.0, .16), ky, .03, r); box((0, 0, .86), (4.1, 1.8, .14), ky, .03, r)
    for s in (-1, 1): roda(r, (s * 1.35, .98, .72)); box((s * 2.35, -.7, 2.3), (.9, .10, .10), ky, .02, r); box((s * 1.2, -.75, .42), (.14, .14, .84), ky, .02, r)
    for sx in (-1, 1):
        for sy in (-1, 1): box((sx * 2.05, sy * .85, 4.2), (.13, .13, 3.0), ky, .02, r)
    # etalase kaca di kiri layar, dandang di kanan layar
    for z1 in (3.45, 4.15): box((1.05, 0, z1), (1.8, 1.5, .06), ky, .016, r)
    box((1.05, .80, 3.5), (1.85, .03, 1.45), gelas, 0, r)
    for i in range(6): ball((.15, .15, .14), (.42 + .25 * i, .45 + .1 * (i % 2), 2.90), r, mat("#A5816A", "#7F5F4B"), line=.016)
    for i in range(5): ball((.17, .22, .13), (.46 + .29 * i, .42, 3.61), r, mat("#E9D9A8", "#C6B27A"), line=.016)      # mi kuning
    for i in range(5): lock([V((.46 + .29 * i, .2, 4.18)), V((.46 + .29 * i, .45, 4.42)), V((.50 + .29 * i, .72, 4.40))], .15, .06, r, mat("#7F9A6C", "#5F7850"), line=.016)      # sawi
    lg = mat("#B9BDBB", "#8C918F"); loft([(-1.05, 0, 2.76 + a, b, b) for a, b in ((0, .60), (.04, .68), (.95, .68), (1.0, .72), (1.05, .72))], r, lg); loft([(-1.05, 0, 3.80 + a, b, b) for a, b in ((0, .70), (.06, .70), (.22, .42), (.28, .12), (.42, .11), (.46, .05))], r, lg)
    for i in range(3): mangkuk(-.12, .55, 2.76 + .13 * i, r, i == 2)
    # atap dan kain bergaris
    box((0, 0, 5.78), (4.7, 2.3, .16), ky, .03, r); o = sheet(lambda u, v: V((-2.4 + 4.8 * u, 1.16 + .16 * v, 5.80 - .62 * v - .10 * abs(sin(pi * 8 * u)) * v)), 32, 5, r, mr, thick=.05); warnai(o, 32, lambda i, j: (i // 4) % 2, kr)
    box((0, 0, 6.02), (4.3, 1.9, .34), hj, .03, r); return r


def panggangan_sate(x=0, y=0, z=0, yaw=0, nama="panggangan_sate"):
    """Panggangan arang panjang dengan sate, lebar 3,8 dan tinggi 2,5. Penjual berdiri di belakangnya (y - 1.7)."""
    r = taruh(nama, x, y, z, yaw); bs, ky, bara = mat("#6B6663", "#4A4644"), mat("#A06C45", "#7F5233"), flat("#F08A3C")
    for sx in (-1, 1):
        for sy in (-1, 1): box((sx * 1.6, sy * .45, .9), (.13, .13, 1.8), ky, .02, r)
    box((0, 0, .75), (3.3, 1.0, .10), ky, .02, r); box((0, 0, 1.95), (3.6, 1.1, .12), bs, .03, r)
    for sy in (-1, 1): box((0, sy * .55, 2.15), (3.7, .10, .52), bs, .03, r)
    for sx in (-1, 1): box((sx * 1.82, 0, 2.15), (.10, 1.1, .52), bs, .03, r)
    box((0, 0, 2.04), (3.4, .95, .10), flat("#C4502A"), 0, r)
    for i in range(34): a = i * 2.4; ball((.15, .13, .10), (-1.6 + 3.2 * ((i * .618) % 1), .36 * sin(a), 2.14), r, bara if i % 3 else mat("#4A4346", "#322D30"), line=.012)
    for i in range(9):
        X = -1.45 + .36 * i; mesh(*capsule((X, -.70, 2.47), (X, 1.15, 2.47), .022, .022), r, mat("#D8B77C", "#B08F56"), sub=0, line=.012)
        for k in range(4): box((X, -.42 + .27 * k, 2.48), (.19, .23, .16), mat("#9A5F38" if (i + k) % 3 else "#7A4526", "#5F3820"), .016, r)
    for i in range(3): box((-1.0 + .32 * i, -.1, .98), (.28, .7, .36), mat("#D9CBA0", "#B3A578"), .02, r)      # lontong di rak bawah
    loft([(.9, 0, .80 + a, b, b) for a, b in ((0, .22), (.05, .30), (.34, .36), (.40, .36))], r, mat("#7A4B3E", "#5A352B")); return r


# ------------------------------------------------------------------ daftar dan cara memunculkan
# nama: (fungsi, (lengan kanan, lengan kiri))
PEMERAN = {
    "nayla": (nayla, (REST, DEKAP)), "bimo": (bimo, (REST, REST)), "tegar": (tegar, (REST, REST)), "galih": (galih, (REST, REST)), "kiki": (kiki, (REST, REST)),
    "haji": (haji, (PEGANG, REST)), "marbot": (marbot, (JINJING, REST)), "bakso": (bakso, (REST, REST)), "sate": (sate, (KIPAS, REST)), "warung": (warung, (REST, REST)),
    "satpam": (satpam, (REST, REST)), "kurir": (kurir, (TOPANG, TOPANG))}
K.WHO.update(PEMERAN)
G.TOKOH = tuple(dict.fromkeys((*G.TOKOH, *PEMERAN, "kucing")))      # supaya gaya.build memberi bahan karakter, bukan bahan ruangan


def hadir(siapa, x=0, y=0, yaw=0, tag="", pose=None, z=0, **kw):
    """Munculkan satu tokoh. pose = (lengan kanan, lengan kiri), masing-masing 6 nilai. Untuk kucing: sikap="duduk", bulu="abu". Mengembalikan empty akarnya."""
    r = piv(siapa + tag); luas = 1.35
    if siapa == "kucing": kucing(r, **kw); r.scale = (.85,) * 3; luas = .80
    else: K.WHO[siapa][0](r, pose or K.WHO[siapa][1]); luas *= r.scale.x
    r.location = (x, y, z); r.rotation_quaternion = M.Rotation(rad(yaw), 3, "Z").to_quaternion()
    n = 40; b = mesh([(luas / r.scale.x * cos(2 * pi * i / n), luas * (.9 if siapa == "kucing" else .46) / r.scale.x * sin(2 * pi * i / n), .004) for i in range(n)], [tuple(range(n))], r, flat("#CDBDA2"), line=0, sub=0); b.name = r.name + "_bayang"
    return r
