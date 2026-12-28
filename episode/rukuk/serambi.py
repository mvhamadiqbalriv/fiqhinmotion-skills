"""Latar serambi masjid menjelang Magrib: halaman, undakan, serambi berlengkung, pintu ruang salat di kiri layar, langit senja di kanan layar.
Dipasang lewat pasang() sebelum gaya.siapkan(). Dika memakai sandal; sandal kanannya lepas sendiri (dika_sandal)."""
import bpy, glob, os
from math import sin, cos, pi, radians as rad
import karakter as K, ruang as A, gaya as G
from karakter import V, M, mat, flat, sheet, loft, ball, piv, lock, capsule, join, mesh
box = A.box
SAF = -27                                                    # letak saf jamaah, jauh di dalam masjid
PORCH = .62                                                  # tinggi lantai serambi
HURUF = next(iter(glob.glob(os.path.dirname(os.path.abspath(A.__file__)) + "/../font/baloo*-latin-800-normal.woff")))
SENJA = ("#FFF8E6", "#6F6A8E", "#9A7B93", "#C98C84", "#E9A46F", "#F6C27A", "#FFE0A0", "#5E6B52", "#4C5A48", "#7A5E63", "#FFD98A", "#FFEFC4", "#F3C777")      # warna menyala, tidak diberi bayangan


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
    krem, sage, marmer = mat("#F0DDB8", "#CDB48C"), mat("#A9B08F", "#7F8868"), mat("#F6F0E2", "#D8CCB4")
    for i in range(-8, 9):                                    # ubin halaman
        for j in range(10): box((i * 2.2, -1.9 + j * 2.2, -.06), (2.16, 2.16, .1), flat("#D9B78E" if (i + j) % 2 else "#D0AB80"), 0)
    box((0, -30, -.12), (120, 56, .1), flat("#C6A57E"), 0)
    box((0, -7.4, PORCH / 2), (40, 7.5, PORCH), marmer, .02)          # lantai serambi: bersih, beda warna dari halaman
    for i in range(-9, 10): box((i * 2.0, -7.4, PORCH + .006), (.05, 7.4, .012), flat("#D8CCB4"), 0)
    # deretan tiang dan lengkung; satu lengkung tepat di tengah supaya jamaah kelihatan di antara Dika dan Rafi
    y, z0, h, top, W = -6.3, 6.4, 2.7, 15, 4.9
    for c in range(-3, 4):
        x = c * W; w = W - .9
        o = sheet(lambda u, v: V((x + (u - .5) * W, y, (a := lengkung((u - .5) * W, w, z0, h) if abs(u - .5) * W < w / 2 else z0) + (top - a) * v)), 44, 6, None, krem, thick=.5, line=.03, sub=0)
        o.visible_shadow = False                              # supaya ruang salat di belakangnya tidak gelap
        sheet(lambda u, v: V((x + (u - .5) * w * (1 + .10 * v), y + .3, lengkung((u - .5) * w, w, z0, h) + .02 + .24 * v)), 44, 2, None, sage, thick=.10, line=.02, sub=0)
        lampu(x, y - 1.0, 7.3)
    for c in range(-4, 4):
        x = (c + .5) * W; box((x, y, PORCH + 2.95), (.8, .8, 5.9), krem, .03)
        box((x, y, PORCH + .3), (1.05, 1.05, .6), sage, .03); box((x, y, 6.45), (1.08, 1.0, .3), sage, .03)
    # ruang salat di balik lengkung, memanjang ke depan sampai mihrab. Isinya sama dengan ruang_salat(): karpet, garis saf, jendela, tiang
    Yk = SAF - 12.8
    box((0, (Yk - 11.1) / 2, PORCH / 2 + .03), (60, -11.1 - Yk, PORCH), flat("#7F9A6C"), 0); box((0, Yk, 9), (60, .3, 20), krem, 0); box((0, Yk + .2, PORCH + .8), (60, .2, 1.6), sage, .02)
    for a in (6.6, 0, -6.6):
        box((0, SAF + a + .95, PORCH + .06), (60, .22, .03), flat("#F3E3B8"), 0); box((0, SAF + a + 1.35, PORCH + .06), (60, .10, .03), flat("#C98F70"), 0)
    for c in (-3, -2, -1, 1, 2, 3):
        x = c * 6.2; Yj = Yk + .25
        sheet(lambda u, v: V((x + (u - .5) * 3.0, Yj, 3.6 + (lengkung((u - .5) * 3.0, 3.0, 7.6, 1.8) - 3.6) * v)), 30, 2, None, flat("#C98C84" if c % 2 else "#E9A46F"), thick=.02, line=.03, sub=0)
        sheet(lambda u, v: V((x + (u - .5) * 3.0 * (1 + .14 * v), Yj + .1, lengkung((u - .5) * 3.0, 3.0, 7.6, 1.8) + .3 * v)), 30, 2, None, sage, thick=.1, line=.02, sub=0)
        for dx in (-1.55, 0, 1.55): box((x + dx, Yj + .1, 5.6), (.16, .14, 4.1), sage, .02)
        box((x, Yj + .1, 5.8), (3.1, .14, .14), sage, .02)
    sheet(lambda u, v: V(((u - .5) * 3.6, Yk + .25, PORCH + (lengkung((u - .5) * 3.6, 3.6, 6.4, 2.2) - PORCH) * v)), 30, 2, None, flat("#D9BE8A"), thick=.02, line=.03, sub=0)          # mihrab
    sheet(lambda u, v: V(((u - .5) * 3.6 * (1 + .16 * v), Yk + .4, lengkung((u - .5) * 3.6, 3.6, 6.4, 2.2) + .4 * v)), 30, 2, None, sage, thick=.1, line=.02, sub=0)
    for q in (-1, 1): box((q * 1.95, Yk + .4, PORCH + 2.9), (.34, .2, 5.8), sage, .02)
    kabut = G.trans("#F6DFAE", .10); sheet(lambda u, v: V((-30 + 60 * u, -11.3, PORCH + 14 * v)), 1, 1, None, kabut, thick=0, line=0, sub=0)      # sedikit udara hangat, supaya terasa jauh
    # rak sandal dan tanaman
    kayu = mat("#A06C45", "#7F5233")
    for z in (.42, 1.12): box((-4.35, -2.55, z), (2.2, .75, .09), kayu, .02)
    for x in (-5.4, -3.3): box((x, -2.55, .62), (.1, .75, 1.25), kayu, .02)
    for i, (x, z, c) in enumerate(((-5.0, .47, "#8C9583"), (-4.55, .47, "#8C9583"), (-3.95, 1.17, "#C8896F"), (-3.6, 1.17, "#C8896F"))): loft([(x, -2.5, z + a, .16, .30) for a in (0, .02, .1, .12)], None, mat(c), line=.015)
    pot(5.9, -1.9, 0, .95); pot(-6.6, -2.2, 0, .9)
    batas_suci(); ruang_salat(); gerbang()


def tulisan(isi, at, besar, m):
    """Tulisan 3D tegak menghadap kamera (+y)."""
    c = bpy.data.curves.new("tulisan", "FONT"); c.body, c.size, c.align_x, c.align_y, c.extrude = isi, besar, "CENTER", "CENTER", .008
    c.font = bpy.data.fonts.load(HURUF, check_existing=True); c.space_line = .82
    o = bpy.data.objects.new("tulisan", c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.materials.clear(); me.materials.append(m); o = bpy.data.objects.new("tulisan", me); bpy.context.collection.objects.link(o)
    o.location = at; o.rotation_euler = (rad(90), 0, rad(180)); return o


def batas_suci():
    """Tepi serambi hijau bertulisan, papan di atasnya, dan sandal jamaah yang ditinggal di luar batas."""
    hijau, putih = mat("#4F7F5F", "#3A6248"), flat("#FFF8E6")
    box((0, -3.60, PORCH / 2), (40, .12, PORCH), hijau, .02); box((0, -3.72, PORCH + .02), (40, .36, .05), putih, .02)
    for x in (-10, -5, 0, 5, 10): tulisan("BATAS SUCI", (x, -3.52, PORCH / 2 - .02), .46, putih)
    for x in (-.6, .6): box((x, -4.1, PORCH + .3), (.1, .1, .6), mat("#7A4F33"), .02)          # papan pendek, tidak menutupi jamaah
    box((0, -4.0, 1.66), (2.1, .10, 1.16), putih, .03); box((0, -3.95, 1.66), (1.96, .08, 1.02), hijau, 0)
    tulisan("BATAS SUCI", (0, -3.89, 1.84), .44, putih); tulisan("lepas alas kaki", (0, -3.89, 1.40), .27, putih)
    for i, (x, y, a) in enumerate(((-3.3, -2.95, 176), (5.5, -3.0, 172), (-6.2, -3.0, 190), (6.6, -2.9, 181))):
        for s in (-1, 1): p = piv("sandal_jamaah", None, (x + s * .37, y + .06 * s, .49)); p.rotation_quaternion = M.Rotation(rad(a - 5 * s), 3, "Z").to_quaternion(); alas(p, s, p)


JAMAAH = ((("#F4EEDF", "#D3C8B0"), ("#3F3A44", "#2B2730"), ("#7C6A8C", "#5E4F6D")),              # koko, peci, sarung (None = celana)
          (("#9DB4C0", "#768E9B"), ("#F4EEDF", "#D3C8B0"), None),
          (("#E3C48E", "#BF9D68"), ("#5A4133", "#3F2C22"), ("#6E8B74", "#516B57")),
          (("#F4EEDF", "#D3C8B0"), ("#F4EEDF", "#D3C8B0"), ("#A4604A", "#7E4534")),
          (("#B7C2A0", "#8F9B78"), ("#3F3A44", "#2B2730"), None))
RUKUK = dict(badan=-86, kepala=3, lengan=((.35, -.30, -1), (-.20, -.80, -.55), (-.10, -.30, -.9), (-.1, -1, -.2)))      # arah lengan dalam ruang dunia
DUDUK = 1.42; TAHIYAT = ((.12, .40, -.9), (.02, .85, -.42), (0, .95, -.2), (-.1, -.2, -1))      # badan turun; tangan di atas paha
IX = -60                                                     # ruang salat berdiri jauh di samping, seperti buku


def cetak(i, duduk=False):
    """Model Rafi dalam sikapnya sekarang, dibekukan dengan baju jamaah ke-i. Hasil: [(mesh, matriks)] untuk ditempel berkali-kali."""
    ob, (koko, peci, sarung) = bpy.data.objects, JAMAAH[i % len(JAMAAH)]; asal = ob["rafi"].matrix_world.inverted(); dg = bpy.context.evaluated_depsgraph_get(); isi = []
    ganti = {"#9BA383": mat(*koko), "#5A4133": mat(*peci), "#CFAE8C": mat("#8A7F78", "#6A605B")}
    def ambil(o, m):
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        for k, q in enumerate(me.materials):
            if q and q.name in ganti: me.materials[k] = ganti[q.name]
        isi.append((me, m))
    for o in list(ob["rafi"].children_recursive):
        if o.type != "MESH" or o.parent.name.startswith("rafi_sandal") or o.data.materials[0].name == "flat" + K.LINE: continue
        if (sarung or duduk) and o.parent.name.startswith("rafi_leg"): continue             # celana tertutup sarung, atau diganti kaki terlipat
        if duduk and o.parent.name.startswith("rafi_foot"): continue
        ambil(o, asal @ o.matrix_world)
    if duduk:                                                 # duduk tahiyat: paha ke depan, telapak kaki di belakang
        kain = mat(*(sarung or ("#8A7F78", "#6A605B")))
        O = [loft([(0, .35 - .1 * z, z, a, b) for z, a, b in ((0, .85, 1.05), (.06, 1.02, 1.22), (.5, 1.04, 1.22), (.85, .92, 1.0), (1.05, .7, .6))], None, kain, p=2.5)]
        O += [ball((.19, .34, .20), (q * .42, -1.0, .2), None, mat(K.SKIN, K.SKIN_S)) for q in (-1, 1)]
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        for o in O: ambil(o, o.matrix_world.copy())
        for o in O: bpy.data.objects.remove(o)
    elif sarung:
        o = loft([(0, .02, z, a, b) for z, a, b in ((.34, .80, .52), (.38, .84, .56), (1.2, .80, .55), (2.0, .76, .52), (2.4, .70, .46), (2.6, .5, .35))], None, mat(*sarung), p=2.4)
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ambil(o, M.Identity(4)); bpy.data.objects.remove(o)
    return isi


def ringkas(isi, rasio=.22):
    """Salinan mesh yang lebih ringan untuk orang di kejauhan, supaya render tidak lambat. isi: daftar hasil cetak()."""
    O = []
    for me in {me for q in isi for me, _ in q if len(me.polygons) >= 400}:
        o = bpy.data.objects.new("r", me); bpy.context.collection.objects.link(o); o.modifiers.new("d", "DECIMATE").ratio = rasio; O.append((me, o))
    dg = bpy.context.evaluated_depsgraph_get(); baru = {me: bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg) for me, o in O}
    for _, o in O: bpy.data.objects.remove(o)
    return [[(baru.get(me, me), m) for me, m in q] for q in isi]


def jamaah(nama, isi, x, y, z=0, hadap=-90):
    """Satu orang. hadap -90 = ke kiri layar (gambar rukuk dari samping), 180 = ke dalam masjid (dilihat dari halaman)."""
    r = piv("rafi_" + nama, None, (x, y, z)); r.rotation_quaternion = M.Rotation(rad(hadap), 3, "Z").to_quaternion()
    for me, m in isi: c = bpy.data.objects.new("j", me); bpy.context.collection.objects.link(c); c.parent = r; c.matrix_basis = m


def ruang_salat():
    """Dalam masjid: satu saf jamaah sedang rukuk. Orang biasa, dari samping belakang; imam tidak masuk gambar."""
    ob = bpy.data.objects; q = M.Rotation(rad(RUKUK["badan"]), 3, "X"); b = ob["rafi_body"]; hip = V((0, 0, 2.3))
    b.rotation_quaternion = q.to_quaternion(); b.location = hip - q @ hip; ob["rafi_head"].rotation_quaternion = M.Rotation(rad(RUKUK["kepala"]), 3, "X").to_quaternion()
    for s in (1, -1): A.set_arm("rafi", s, tuple(tuple(q.inverted() @ V(v)) for v in RUKUK["lengan"]))
    bpy.context.view_layer.update(); n = len(JAMAAH); R = [cetak(i) for i in range(n)]
    for i in range(5): jamaah(f"dalam{i}", R[i], IX, 1.0 - i * 2.05)
    b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, -DUDUK); ob["rafi_head"].rotation_quaternion = M.Rotation(rad(-14), 3, "X").to_quaternion()
    for s in (1, -1): A.set_arm("rafi", s, TAHIYAT)
    bpy.context.view_layer.update(); B = [cetak(i, duduk=True) for i in range(n)]; R, B = ringkas(R), ringkas(B)
    # saf yang sama dilihat dari halaman: orang ke-0..4 berurutan dari kiri layar, seperti di gambar rukuk; ujung kanan masih kosong
    for a in range(-3, 5):
        x = 3.1 - a * 2.05; jamaah(f"rukuk{a}", R[a % n], x, SAF, PORCH + .06, 180); jamaah(f"duduk{a}", B[a % n], x, SAF - .3, PORCH + .06, 180)
    krem, sage = mat("#F0DDB8", "#CDB48C"), mat("#A9B08F", "#7F8868")
    box((IX, -4, -.06), (44, 26, .1), flat("#7F9A6C"), 0)      # karpet dan garis saf
    for x in (-13.2, -6.6, 0, 6.6): box((IX + x - .95, -4, .0), (.22, 26, .03), flat("#F3E3B8"), 0); box((IX + x - 1.35, -4, .0), (.10, 26, .03), flat("#C98F70"), 0)
    box((IX, -13, 8), (44, .3, 16), krem, 0); box((IX, -12.8, .8), (44, .2, 1.6), sage, .02)
    for k in range(-3, 4):
        x = IX + k * 6.2
        sheet(lambda u, v: V((x + (u - .5) * 3.0, -12.8, 3.0 + (lengkung((u - .5) * 3.0, 3.0, 7.0, 1.8) - 3.0) * v)), 30, 2, None, flat("#E9A46F" if k % 2 else "#C98C84"), thick=.02, line=.03, sub=0)
        sheet(lambda u, v: V((x + (u - .5) * 3.0 * (1 + .14 * v), -12.7, lengkung((u - .5) * 3.0, 3.0, 7.0, 1.8) + .3 * v)), 30, 2, None, sage, thick=.1, line=.02, sub=0)
        for dx in (-1.55, 0, 1.55): box((x + dx, -12.7, 5.0), (.16, .14, 4.1), sage, .02)
        box((x, -12.7, 5.2), (3.1, .14, .14), sage, .02); box((x + 3.1, -11.8, 6), (.9, .9, 12), krem, .03); box((x + 3.1, -11.8, .5), (1.2, 1.2, 1.0), sage, .03)
        lampu(x, -9.0, 9.2)
    box((IX + 13, -4, 8), (.3, 26, 16), krem, 0); box((IX + 12.8, -4, .8), (.2, 26, 1.6), sage, .02)


GX = 130                                                     # halaman sisi gerbang berdiri jauh di samping


def gerbang():
    """Halaman dilihat DARI serambi masjid: di belakang karakter ada gerbang dan jalan, jadi yang berjalan ke arah kamera sedang masuk."""
    krem, sage, besi, putih = mat("#F0DDB8", "#CDB48C"), mat("#A9B08F", "#7F8868"), mat("#5E5A52", "#45423C"), flat("#FFF8E6")
    for i in range(-8, 9):
        for j in range(8): box((GX + i * 2.2, -8.0 + j * 2.2, -.06), (2.16, 2.16, .1), flat("#D9B78E" if (i + j) % 2 else "#D0AB80"), 0)
    box((GX, -16, -.14), (80, 14, .1), flat("#9C8F88"), 0); box((GX, -9.9, .02), (80, .5, .2), mat("#CDBDA2", "#A99A80"), .02)      # jalan dan trotoar
    for i in range(-6, 7): box((GX + i * 3.4, -14.6, -.08), (1.7, .22, .02), putih, 0)
    # tepi serambi di depan kamera: lantai putih dan garis hijau batas suci
    box((GX, 8.2, PORCH / 2), (40, 9, PORCH), mat("#F6F0E2", "#D8CCB4"), .02); box((GX, 3.95, PORCH + .02), (40, .55, .05), mat("#4F7F5F", "#3A6248"), .02)
    # gerbang lengkung
    y, W, w, z0, h, top = -8.4, 7.2, 5.6, 6.3, 2.3, 9.7
    sheet(lambda u, v: V((GX + (u - .5) * W, y, (a := lengkung((u - .5) * W, w, z0, h) if abs(u - .5) * W < w / 2 else z0) + (top + .5 * (1 - (2 * u - 1) ** 2) - a) * v)), 44, 6, None, krem, thick=.7, line=.03, sub=0)
    sheet(lambda u, v: V((GX + (u - .5) * w * (1 + .10 * v), y + .4, lengkung((u - .5) * w, w, z0, h) + .02 + .24 * v)), 44, 2, None, sage, thick=.10, line=.02, sub=0)
    for s in (-1, 1):
        x = GX + s * (W + w) / 4
        box((x, y, z0 / 2), (.85, .85, z0), krem, .03); box((x, y, .35), (1.15, 1.15, .7), sage, .03); box((x, y, z0 + .02), (1.1, 1.05, .3), sage, .03)
        ball((.34, .34, .36), (x, y, top + .55), None, flat("#FFEFC4"), line=.02); box((x, y, top + .12), (.5, .5, .24), mat("#7A4F33"), .02)
        # pagar: tembok rendah dan jeruji
        box((GX + s * 12.0, y, .8), (16.6, .5, 1.6), krem, .03); box((GX + s * 12.0, y, 1.68), (16.8, .7, .18), sage, .02); box((GX + s * 12.0, y, 3.7), (16.6, .12, .12), besi, .015)
        for i in range(20): box((GX + s * (4.2 + i * .62), y, 2.8), (.09, .09, 2.1), besi, .012)
        # daun gerbang terbuka ke dalam
        for i in range(5): box((GX + s * (2.72 + .02 * i), y + .5 + i * .42, 2.0), (.10, .10, 3.6 - .12 * i), besi, .012)
        for z in (.5, 3.2): box((GX + s * 2.76, y + 1.35, z), (.10, 1.9, .10), besi, .012)
        pot(GX + s * 4.6, -6.6, 0, .85)
    # langit senja sisi timur: lebih redup, tanpa matahari; pohon dan rumah di seberang jalan
    for i, c in enumerate(("#9A7B93", "#C98C84", "#E9A46F", "#F6C27A")):
        b = 16.5 - i * 3.6; sheet(lambda u, v: V((GX - 40 + 80 * u, -27 + i * .05, b - 4.2 + (22 if i == 0 else 5.2) * v + .3 * sin(u * 22 + i))), 40, 1, None, flat(c), thick=.01, line=0, sub=0)
    box((GX, -25, 1.2), (80, .1, 2.8), flat("#4C5A48"), 0)
    for x, z, r, c in ((-9.5, 3.4, 2.6, "#5E6B52"), (-6.2, 2.8, 2.0, "#4C5A48"), (.2, 2.6, 1.7, "#5E6B52"), (6.4, 3.0, 2.3, "#4C5A48"), (9.8, 3.6, 2.8, "#5E6B52")): ball((r, .2, r), (GX + x, -23, z), None, flat(c), line=0)
    for x, w1, z in ((-3.0, 4.0, 3.2), (3.3, 3.6, 2.9), (-12, 4.4, 3.4), (12.5, 4.2, 3.2)):
        box((GX + x, -21, z / 2), (w1, .2, z), flat("#7A5E63"), 0); mesh([(GX + x - w1 * .6, -20.9, z), (GX + x + w1 * .6, -20.9, z), (GX + x, -20.9, z + 1.4)], [(0, 1, 2)], None, flat("#4C5A48"), line=0, sub=0)
        for k in (-.25, .25): box((GX + x + k * w1, -20.8, z * .55), (.55, .05, .7), flat("#FFD98A"), 0)


def pasang():
    panggung = K.stage
    def stage(*a, **k):                                      # layar polos bawaan mesin (y=-30) dimundurkan, karena masjidnya lebih dalam dari itu
        m = set(bpy.data.objects); panggung(*a, **k)
        for o in set(bpy.data.objects) - m:
            if o.type == "MESH": o.location.y -= 45
    K.stage = stage
    A.room = serambi; G.extras = lambda: None; G.sinar = lambda: None; G.LUAR = tuple(G.LUAR) + SENJA
