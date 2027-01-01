"""Pengawas gerak: menjalankan seluruh gerak episode tanpa menggambar, lalu melaporkan yang sering luput di gambar diam: benda yang melompat atau hilang,
tangan ke mulut tanpa benda, dan tokoh yang diam terlalu lama. Dijalankan Blender lewat buat.py; hasilnya catatan untuk diperiksa mata, bukan vonis."""
import json
import os
import re
import sys
import time

a = sys.argv[sys.argv.index("--") + 1:]; __file__ = a[0] + "/adegan.py"; s = open(__file__, encoding="utf-8").read()
__name__ = "adegan"; exec(compile(s, __file__, "exec"))      # bukan __main__, jadi bagian render di akhir adegan.py tidak ikut jalan
import waktu as T
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree
LANGKAH, LOMPAT, DIAM = .1, .65, 3.0                         # detik antar contoh; satuan per 1/30 detik; detik
GENGGAM, MULUT_DI = Vector((.05, .17, -.56)), Vector((0, .75, .75))


def turunan(o):
    while o: yield o; o = o.parent


def akar(o): return list(turunan(o))[-1]


def rentang(titik, jeda=LANGKAH):
    """[(mulai, selesai)] dari daftar detik contoh yang berurutan."""
    r = []
    for t in titik:
        if r and t - r[-1][1] < jeda * 1.5: r[-1][1] = t
        else: r.append([t, t])
    return r


AMBANG_BAJU = .55                                            # bagian tangan yang boleh tertutup baju
TERLIHAT, ADA, PEGANG_T, MOMEN = [], [], [], []
PUNYA_LETAK = "panggung" in sys.modules and isinstance(globals().get("LETAK"), dict)


def awasi():
    G.siapkan(); ob = bpy.data.objects; tokoh = {"dika", "rafi", "dika_hat", "bayang_dika", "bayang_rafi", "bukudepan", "book", "halaman"}
    benda = [o for o in ob if o.type == "MESH" and not {p.name for p in turunan(o)} & tokoh and not o.name.startswith("bayang") and not re.match(r"m(\.|$)", akar(o).name)]      # m, m.001: bagian ruangan tanpa nama
    shot_di = lambda t: [x for x in T.SHOTS if t >= x[1] - 1e-6][-1][0]; hasil, lalu, gerak, mulut = [], {}, set(), {}; jejak = {n: [] for n in ("dika", "rafi")}
    def potret(t):
        pose(t); return {o.name: (o.matrix_world.translation.copy(), not o.hide_render) for o in benda}
    bernama = [o for o in benda if o.parent]
    genggaman = lambda: {(nm, d): ob[f"{nm}_hand{d}"].matrix_world @ Vector((z * GENGGAM.x, GENGGAM.y, GENGGAM.z)) for nm in jejak for d, z in (("R", 1), ("L", -1))}
    baju = {}; badan_bvh = {}; titik_tangan = {}
    for nm in jejak:
        akr = ob[nm + "_body"]; v, f = [], []; stop = {ob[f"{nm}_{b}{d}"] for b in ("arm", "elbow", "hand") for d in "RL"} | {ob[nm + "_head"]}; ke = akr.matrix_world.inverted()
        for o in akr.children_recursive:
            if o.type == "MESH" and not set(turunan(o)) & stop and max(o.dimensions) > 1.2: n0 = len(v); m = ke @ o.matrix_world; v += [m @ x.co for x in o.data.vertices]; f += [[n0 + i for i in p.vertices] for p in o.data.polygons]
        badan_bvh[nm] = BVHTree.FromPolygons(v, f)
        for d in "RL":
            h = ob[f"{nm}_hand{d}"]; ke = h.matrix_world.inverted(); q = [ke @ o.matrix_world @ x.co for o in h.children_recursive if o.type == "MESH" and max(o.dimensions) < 1.5 for x in o.data.vertices]; titik_tangan[nm, d] = q[::max(1, len(q) // 40)]
    def terbenam(nm, d):
        """Bagian tangan (0-1) yang tertutup baju karena masuk ke dalamnya."""
        m = ob[nm + "_body"].matrix_world.inverted() @ ob[f"{nm}_hand{d}"].matrix_world; q = titik_tangan[nm, d]; n = 0
        for x in q:
            p = m @ x; k = badan_bvh[nm].ray_cast(Vector((p.x, 3, p.z)), Vector((0, -1, 0)))[0]      # permukaan depan baju di titik itu
            n += k is not None and k.y > .25 and .05 < p.y < k.y - .02
        return n / max(1, len(q))
    isi_benda = {}                                            # {nama: (titik tengah terhadap akarnya, garis tengah)}
    for n in {akar(o) for o in bernama}:
        ke = n.matrix_world.inverted(); q = [ke @ o.matrix_world @ Vector(c) for o in n.children_recursive if o.type == "MESH" for c in o.bound_box]
        if q: a, b = (Vector(f(p[i] for p in q) for i in range(3)) for f in (min, max)); isi_benda[n.name] = (a + b) / 2, sum(b - a) / 3
    def contoh(o, n, paling):                                 # titik-titik permukaan bagian tubuh, terhadap bagian itu sendiri
        ke = o.matrix_world.inverted(); q = [ke @ c.matrix_world @ x.co for c in o.children_recursive if c.type == "MESH" and not c.hide_render and max(c.dimensions) < paling for x in c.data.vertices]; return q[::max(1, len(q) // n)]
    titik_kepala = {nm: contoh(ob[nm + "_head"], 150, 9) for nm in jejak}; kepala_bvh = {}
    for nm in jejak:
        v, f = [], []; ke = ob[nm + "_head"].matrix_world.inverted()
        for o in ob[nm + "_head"].children_recursive:
            if o.type == "MESH" and not o.hide_render: n0 = len(v); m = ke @ o.matrix_world; v += [m @ x.co for x in o.data.vertices]; f += [[n0 + i for i in p.vertices] for p in o.data.polygons]
        kepala_bvh[nm] = BVHTree.FromPolygons(v, f)
    def jarak_kepala():
        m = ob["rafi_head"].matrix_world.inverted() @ ob["dika_head"].matrix_world; return min(kepala_bvh["rafi"].find_nearest(m @ p)[3] for p in titik_kepala["dika"])
    def tertutup(m, titik, sendiri, lain):
        """Bagian (0-1) dari sesuatu yang di kamera tertutup benda bernama lain; None kalau hampir tidak ada yang bisa dinilai."""
        sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); mata = sc.camera.matrix_world.translation; a = b = 0
        for p in titik:
            d = m @ p - mata; k = sc.ray_cast(dg, mata, d.normalized(), distance=d.length + .5)
            if k[0]: q = {x.name for x in turunan(k[4])}; a += lain in q; b += sendiri in q and lain not in q
        return a / (a + b) if a + b > 7 else None
    tutup, kosong, potong, hilang_tangan, timpa, sentuh, patah, siku = {}, {}, {}, {}, {}, [], {}, {}
    arah_sendi = lambda n: ob[n].matrix_world.to_3x3() @ Vector((0, 0, -1))
    def layar(v): return world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, v)
    def tepi_kosong():
        """Bagian gambar yang tidak berisi apa pun: sinar dari kamera tidak mengenai latar."""
        sc = bpy.context.scene; c = sc.camera; dg = bpy.context.evaluated_depsgraph_get(); k = c.data.view_frame(scene=sc); m = c.matrix_world; x0, x1 = min(v.x for v in k), max(v.x for v in k); y0, y1 = min(v.y for v in k), max(v.y for v in k); n = 0
        def kena(u, v): return sc.ray_cast(dg, m.translation, (m.to_3x3() @ Vector((x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, k[0].z))).normalized())[0]
        for i in range(7):                                    # celah tipis (nat ubin, sela papan) bukan tepi latar: di sekelilingnya masih ada yang kena
            for j in range(11): u, v = .02 + .16 * i, .02 + .096 * j; n += not any(kena(u + a, v + b) for a, b in ((0, 0), (.015, 0), (-.015, 0), (0, .01), (0, -.01)))
        return n / 77
    ts = [round(i * LANGKAH, 3) for i in range(int(T.END / LANGKAH))]; semua = []
    for t in ts:
        p = potret(t); semua.append(p); buku = bpy.context.scene.camera.location.x > 30; tangan = genggaman()
        for nm in jejak:
            h = ob[nm + "_head"].matrix_world; badan = ob[nm].matrix_world.inverted(); letak = [badan @ (h @ Vector(v)) for v in ((0, 1, 1), (0, 0, 1))]
            for d in "RL":
                g = tangan[nm, d]; letak.append(badan @ g)
                if (g - h @ MULUT_DI).length < .62 and not buku: mulut.setdefault((nm, d), []).append(t)
            jejak[nm].append((t, buku, shot_di(t), [ob[nm].matrix_world.translation.copy()] + letak))
            for d in "RL":
                lain = "L" if d == "R" else "R"                        # dua tangan bertumpuk di depan perut: yang di belakang wajar tertutup
                if not buku and terbenam(nm, d) > AMBANG_BAJU and ((tangan[nm, d] - tangan[nm, lain]).length > .8 or terbenam(nm, lain) > AMBANG_BAJU): baju.setdefault((nm, d), []).append(t)
        semua[-1]["@"] = tangan; sc = bpy.context.scene; nama = set(); ada = set()
        for o in bernama:
            if not o.hide_render and (n := akar(o)).name not in ada:
                ada.add(n.name)
                x, y, z = layar(n.matrix_world @ isi_benda[n.name][0] if n.name in isi_benda else n.matrix_world.translation)
                if 0 < x < 1 and 0 < y < 1 and z > 0: nama.add(n.name)
        if not buku:
            if round(t * 10) % 5 == 0 and (k := tepi_kosong()) > .02: kosong.setdefault(shot_di(t), []).append((t, k))
            if jarak_kepala() < .15: sentuh.append(t)
            for nm, d in tangan:
                if arah_sendi(f"{nm}_elbow{d}").angle(arah_sendi(f"{nm}_hand{d}")) > 1.48: patah.setdefault((nm, d), []).append(t)      # 85 derajat
            if round(t * 10) % 5 == 0:
                for nm, lain in (("dika", "rafi"), ("rafi", "dika")):
                    h = ob[lain + "_head"].matrix_world; balik = (h.to_3x3() @ Vector((0, 1, 0))).dot(sc.camera.matrix_world.translation - h.translation) < 0      # dari balik bahu: memang sengaja
                    if not balik and (tertutup(ob[nm + "_head"].matrix_world, titik_kepala[nm], nm + "_head", lain + "_head") or 0) > .1: timpa.setdefault((lain, nm), []).append(t)
                for n, nm in (S.dipegang(t) if PUNYA_LETAK else {}).items():
                    if n not in nama or n not in isi_benda: continue
                    dkt = sorted((((tangan[nm, d] - ob[n].matrix_world @ isi_benda[n][0]).length, d) for d in "RL")); pakai = [d for j, d in dkt if j < 1.2] or [dkt[0][1]]
                    if (ob[f"{nm}_head"].matrix_world @ MULUT_DI - tangan[nm, dkt[0][1]]).length > .9 and (ob[nm + "_body"].matrix_world.to_3x3().inverted() @ arah_sendi(f"{nm}_arm{dkt[0][1]}")).normalized().z > -.25 and not any(w and not isinstance(w[0], str) and abs(w[2] - ob[n].matrix_world.translation.z) < .15 for _s, _a, w in LETAK[n]): siku.setdefault((nm, dkt[0][1]), []).append(t)
                    k = [x for d in pakai if (x := tertutup(ob[f"{nm}_hand{d}"].matrix_world, titik_tangan[nm, d], f"{nm}_hand{d}", n)) is not None]
                    if k and min(k) > .8: hilang_tangan.setdefault((n, nm), []).append(t)
            if PUNYA_LETAK:
                bebas = [n for n in sorted(nama) if n in LETAK and n in isi_benda and n not in S.dipegang(t)]; jn = lambda n: re.sub(r"[\d.]+$", "", n)
                for i, n in enumerate(bebas):
                    for m in bebas[i + 1:]:
                        if jn(n) != jn(m): continue
                        a, b = (ob[q].matrix_world @ isi_benda[q][0] for q in (n, m)); kanan = sc.camera.matrix_world.to_3x3() @ Vector((1, 0, 0)); p0, p1, p2 = layar(a), layar(b), layar(a + kanan * isi_benda[n][1])
                        if ((p0.x - p1.x) ** 2 + ((p0.y - p1.y) * 16 / 9) ** 2) ** .5 < .7 * abs(p2.x - p0.x): tutup.setdefault((n, m), []).append(t)
            for (nm, d), g in tangan.items():
                x, y, z = layar(g); kx, ky, _z = layar(ob[nm + "_head"].matrix_world @ Vector((0, 0, 1)))
                if (ob[nm + "_body"].matrix_world.inverted() @ g).z > 3.2 and 0 < kx < 1 and 0 < ky < 1 and (-.15 < y < .03 or -.15 < x < .02 or .98 < x < 1.15): potong.setdefault((nm, d), []).append(t)
        TERLIHAT.append((t, sorted(nama))); ADA.append((t, sorted(ada))); PEGANG_T.append((t, S.dipegang(t) if PUNYA_LETAK else {}))
    # benda yang pernah pindah atau hilang
    ikut = [o for o in benda if len({p[o.name][1] for p in semua}) > 1 or max((p[o.name][0] - semua[0][o.name][0]).length for p in semua) > .05]
    dekat = lambda p, n: next((k for k, g in p["@"].items() if (p[n][0] - g).length < .75), None); lompat = {}; ganti = {}
    tampak = [(t, p) for t, p, q in zip(ts, semua, jejak["dika"]) if not q[1] and q[2] not in ("buku", "nomor", "rasul", "hadis")]      # sisipan hadis dilewati: yang dibandingkan gambar sebelum dan sesudahnya
    for (t0, p), (t1, r) in zip(tampak, tampak[1:]):
        for o in ikut:
            n = o.name; nama = akar(o).name; (x, lihat), (y, lihat1) = p[n], r[n]; sama = shot_di(t0) == shot_di(t1)
            if not sama:
                if lihat and not lihat1: ganti.setdefault((nama, "hilang"), t1)
                elif lihat and lihat1 and (x - y).length > 1 and not (dekat(p, n) and dekat(p, n) == dekat(r, n)): ganti.setdefault((nama, "pindah tempat"), t1)
            elif lihat and lihat1 and (x - y).length > LOMPAT: lompat.setdefault((nama, t0, t1), o)
            elif lihat and not lihat1 and not dekat(p, n): ganti.setdefault((nama, "hilang di tengah gambar"), t1)
    nyata = []
    for (nama, t0, t1), o in lompat.items():                  # diperiksa per gambar video, supaya gerak tangan yang cepat tidak ikut dilaporkan
        x = z = None
        for i in range(int(t0 * 30), int(t1 * 30) + 2):
            y = potret(i / 30)[o.name][0]; dipegang = next((k for k, g in genggaman().items() if (y - g).length < .75), None)
            if x and (x - y).length > LOMPAT * .7 and not (z and z == dipegang): nyata.append((i / 30, nama)); break
            x, z = y, dipegang
    jenis = lambda n: re.sub(r"[\d.]+$", "", n); sering = {jenis(n) for _, n in nyata if sum(jenis(m) == jenis(n) for _, m in nyata) > 3}; kumpul = {}      # daun terbang, gelembung: memang berputar terus
    pindah = []                                               # (detik persis, benda, tokoh, "ambil"/"lepas", sampai)
    if PUNYA_LETAK:
        SH = {n: a for n, a, _ in T.SHOTS}
        for n, d in LETAK.items():
            for (s0, a0, dari), (s1, a1, ke) in zip(d, d[1:]):
                k = SH[s1] + a1; di = lambda w: w and isinstance(w[0], str) and not w[1].startswith("kaki") and (w[0], w[1][-1])
                if k <= SH[shot_di(k)] + .01 or bool(di(dari)) == bool(di(ke)): continue
                siapa = di(ke) or di(dari)
                if (not ke or not dari) and any(abs(SH[s] + x - k) < .02 and di(w) == siapa for m, q in LETAK.items() if m != n for s, x, w in q): continue      # utuh diganti terkupas di tangan yang sama
                lepas = not di(ke); jarak = []
                if dari and not di(dari) and (q := ob[n].get("sisi")): dari = (dari[0] + q[0] * (1 if siapa[1] == "R" else -1), dari[1] + q[1], dari[2] + q[2])      # dipegang dari sisinya
                if lepas or not dari: pindah.append((k, n, siapa[0], "lepas" if lepas else "ambil", True)); continue
                for i in range(max(0, int((k - 1) * 30)), int((k + .6) * 30)): pose(i / 30); jarak.append(((genggaman()[siapa] - Vector(dari[:3])).length, i / 30))
                pose(k); kini = (genggaman()[siapa] - Vector(dari[:3])).length; dkt, saat = min(jarak); pindah.append((k, n, siapa[0], "ambil", kini < .75))
                if kini >= .75: hasil.append(f"detik {k:.1f}: {n} pindah ke tangan {siapa[0]} padahal tangannya belum sampai. " + (f"Tangannya baru sampai di detik {saat:.2f}; samakan waktu di LETAK" if dkt < .7 else
                    f"Jarak terdekatnya {dkt:.1f}, harus di bawah 0,7. Yang salah jangkauannya, bukan waktunya: " + ("terlalu jauh untuk dijangkau, jadi dekatkan bendanya ke tokohnya (atau tokohnya, dengan x dan y), lalu pakai pungut(mulai, titik)" if dkt > 2.2 else "pakai pungut(mulai, titik) tanpa lean, supaya badannya membungkuk secukupnya")))
    hasil += [f"detik {t:.1f}: {nama} melompat ke tempat lain; perlihatkan tangan yang memindahkannya" for t, nama in nyata if jenis(nama) not in sering and not any(n == nama and abs(k - t) < .3 and a == "ambil" for k, n, _, a, _ in pindah)]
    for (nama, apa), t in ganti.items():
        if jenis(nama) not in sering: kumpul.setdefault((round(t, 1), apa), []).append(nama)
    for (t, apa), nama in kumpul.items(): hasil.append(f"detik {t:.1f}: {', '.join(nama)} {apa} {'' if 'tengah' in apa else 'saat gambar berganti'}".rstrip() + "; pastikan penonton melihat sebabnya")
    for (nm, d), titik in mulut.items():
        for x, y in rentang(titik):
            ada = any((semua[i][o.name][0] - semua[i]["@"][nm, d]).length < .9 and semua[i][o.name][1] for i, t in enumerate(ts) if x <= t <= y for o in benda)
            if ada and y - x >= .2 and PUNYA_LETAK and nm in {v for t, p in PEGANG_T if x - .15 <= t <= y for v in p.values()}: MOMEN.append((round(x + .15, 2), nm, "makan"))
            if not ada and y - x >= .2: hasil.append(f"detik {x:.1f}-{y:.1f}: tangan {nm} di mulut tanpa benda; kalau sedang makan atau minum, bendanya tidak kelihatan")
    # momen yang harus ikut dipotret dan dicocokkan dengan naskah: mengambil (tepat saat tangan menyentuh), melepas, mengusap
    for k, n, siapa, apa, sampai in pindah:
        if sampai: MOMEN.append((round(k - .03 if apa == "ambil" else k + .15, 2), siapa, apa))
        i = min(range(len(ts)), key=lambda i: abs(ts[i] - k + .05))
        if apa == "ambil" and sampai and n in ADA[i][1] and n not in TERLIHAT[i][1]: hasil.append(f"detik {k:.1f}: {siapa} mengambil {n} di luar gambar (shot {shot_di(k)}); pindahkan ke shot dua..., atau rendahkan dan lebarkan KAMERA shot itu")
    sisa = lambda w: w[2] if w and isinstance(w[0], str) and len(w) > 2 else 1
    for x, siapa, apa in MOMEN:
        if apa != "makan": continue
        for n, d in LETAK.items():                            # digigit tapi tetap utuh
            w = [(SH[s] + a, v) for s, a, v in d]; kini = [v for t, v in w if t <= x + .01]
            if kini and kini[-1] and kini[-1][0] == siapa and not any(x - .3 < t < x + 1.5 and (v is None or sisa(v) < sisa(kini[-1])) for t, v in w): hasil.append(f'detik {x:.1f}: {siapa} menggigit {n}, tapi bendanya tetap utuh; tulis di LETAK ("{siapa}", "{kini[-1][1]}", .6) saat di mulut, ganti dengan S.pisang(..., kupas=True, sisa=.62) kalau pisang, atau None kalau habis')
    for n, d in LETAK.items() if PUNYA_LETAK else ():
        habis = None
        for s, a, w in d:
            if w is None: habis = next((SH[s] + a for x, _, apa in MOMEN if apa == "makan" and -.3 < SH[s] + a - x < 1.5), None)
            elif habis: hasil.append(f"detik {SH[s] + a:.1f}: {n} sudah habis dimakan di detik {habis:.1f}, lalu muncul lagi; pakai benda lain, atau biarkan tersisa di tangan dan makan habis di akhir"); habis = None
    for nm in jejak if PUNYA_LETAK else ():
        jarak = lambda i: semua[i]["@"][nm, "R"] - semua[i]["@"][nm, "L"]
        for x, y in rentang([t for i, t in enumerate(ts) if nm in PEGANG_T[i][1].values() and jarak(i).length < 1.0]):
            i, j = round(x / LANGKAH), round(y / LANGKAH); jalan = sum((jarak(k + 1) - jarak(k)).length for k in range(i, j))
            if y - x >= .6 and jalan > .8: MOMEN.append((round((x + y) / 2, 2), nm, "usap"))
    for (nm, d), titik in baju.items():
        for x, y in rentang(titik):
            if y - x >= .3: hasil.append(f"detik {x:.1f}-{y:.1f}: tangan {'kanan' if d == 'R' else 'kiri'} {nm} masuk ke badan atau bajunya; pakai pose rest atau pose lain, atau jauhkan titik tangannya ke depan")
    lama = lambda titik, batas: [(x, y) for x, y in rentang(titik) if y - x >= batas]
    for (n, m), titik in tutup.items():
        if kali := lama(titik, 1): hasil.append(f"detik {', '.join(f'{x:.1f}-{y:.1f}' for x, y in kali)}: {n} dan {m} saling menutupi, dari kamera terlihat seperti satu benda; jajarkan ke samping, bukan ke belakang")
    for (n, nm), titik in hilang_tangan.items():
        for x, y in rentang(titik, .5):
            if y - x >= .9: hasil.append(f"detik {x:.1f}-{y:.1f}: {n} menutupi hampir seluruh tangan {nm} yang memegangnya, jadi bendanya terlihat melayang; kecilkan atau putar bendanya, pegang dari samping atau bawah sampai jarinya terlihat, atau pindahkan kamera")
    for (nm, d), titik in siku.items():
        for x, y in rentang(titik, .5):
            if y - x >= .4: hasil.append(f"detik {x:.1f}-{y:.1f}: siku {'kanan' if d == 'R' else 'kiri'} {nm} naik setinggi bahu waktu memegang benda, kelihatan kaku; turunkan bendanya ke depan perut (pose PEGANG untuk benda kecil, S.TELAPAK untuk benda besar) dan jauhkan sedikit dari badan")
    for (nm, d), titik in patah.items():
        for x, y in lama(titik, .3): hasil.append(f"detik {x:.1f}-{y:.1f}: pergelangan tangan {'kanan' if d == 'R' else 'kiri'} {nm} menekuk terlalu tajam, tangannya terlihat lepas dari lengan; pakai RUANG, BADAN, atau pose bawaan, atau searahkan telapak dengan lengan bawahnya")
    for (lain, nm), titik in timpa.items():
        for x, y in rentang(titik, .5):
            if y - x >= .9: hasil.append(f"detik {x:.1f}-{y:.1f}: kepala {lain} menutupi kepala {nm}; jauhkan dengan x, kurangi lean, atau putar kameranya")
    for x, y in rentang(sentuh): hasil.append(f"detik {x:.1f}-{y:.1f}: kepala dika dan rafi bersentuhan atau hampir bersentuhan; kurangi lean atau jauhkan dengan x")
    for s, v in kosong.items(): hasil.append(f"detik {v[0][0]:.1f}-{v[-1][0]:.1f} (shot {s}): {max(k for _, k in v):.0%} gambar kosong tanpa latar, kameranya melewati tepi latar; kurangi putarannya atau dekatkan")
    for (nm, d), titik in potong.items():
        for x, y in lama(titik, .5): hasil.append(f"detik {x:.1f}-{y:.1f}: tangan {'kanan' if d == 'R' else 'kiri'} {nm} terpotong tepi gambar padahal sedang bergerak; turunkan kamera, lebarkan, atau naikkan tangannya")
    # diam: tangan, kepala, dan badan hampir tidak bergerak
    diam = []; i = 0
    beda = lambda p, r: max((a - b).length for a, b in zip(p[3], r[3]))
    while i < len(ts):
        if jejak["dika"][i][1]: i += 1; continue                 # gambar buku: tokohnya tidak terlihat
        j = i
        while j + 1 < len(ts) and not jejak["dika"][j + 1][1] and all(beda(jejak[n][i], jejak[n][j + 1]) < .22 for n in jejak): j += 1
        if ts[j] - ts[i] >= DIAM: diam.append(f"detik {ts[i]:.1f}-{ts[j]:.1f} (shot {shot_di(ts[i])}): Dika dan Rafi hampir diam; beri gerak yang memperagakan ucapannya. Mengulang pose yang sama tidak terlihat sebagai gerak" + (". Mulai geraknya di frasa(i): detik " + ", ".join(f"{p[1]:.1f}" for p in T.phrases("n2")) if shot_di(ts[i]) == "hadis" else ""))
        i = j + 1
    return hasil + diam


mulai = time.time(); r = awasi()
with open(a[1][:-4] + ".json", "w", encoding="utf-8") as f: json.dump({"benda": list(LETAK) if PUNYA_LETAK else [], "terlihat": TERLIHAT, "ada": ADA, "pegang": PEGANG_T, "momen": sorted(MOMEN)}, f)
with open(a[1], "w", encoding="utf-8", newline="\n") as f: f.write("\n".join(r) + "\n" if r else "")
print("SELESAI pengawas gerak;", len(r), "catatan;", round(time.time() - mulai, 1), "detik")
