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
LANGKAH, LOMPAT, DIAM = .1, .65, 3.0                         # detik antar contoh; satuan per 1/30 detik; detik
GENGGAM, MULUT_DI = Vector((.05, .17, -.56)), Vector((0, .75, .75))


def turunan(o):
    while o: yield o; o = o.parent


def akar(o): return list(turunan(o))[-1]


def rentang(titik):
    """[(mulai, selesai)] dari daftar detik contoh yang berurutan."""
    r = []
    for t in titik:
        if r and t - r[-1][1] < LANGKAH * 1.5: r[-1][1] = t
        else: r.append([t, t])
    return r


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
    ts = [round(i * LANGKAH, 3) for i in range(int(T.END / LANGKAH))]; semua = []
    for t in ts:
        p = potret(t); semua.append(p); buku = bpy.context.scene.camera.location.x > 30; tangan = genggaman()
        for nm in jejak:
            h = ob[nm + "_head"].matrix_world; badan = ob[nm].matrix_world.inverted(); letak = [badan @ (h @ Vector(v)) for v in ((0, 1, 1), (0, 0, 1))]
            for d in "RL":
                g = tangan[nm, d]; letak.append(badan @ g)
                if (g - h @ MULUT_DI).length < .62 and not buku: mulut.setdefault((nm, d), []).append(t)
            jejak[nm].append((t, buku, shot_di(t), [ob[nm].matrix_world.translation.copy()] + letak))
        semua[-1]["@"] = tangan; sc = bpy.context.scene; nama = set(); ada = set()
        for o in bernama:
            if not o.hide_render and (n := akar(o)).name not in ada:
                ada.add(n.name)
                x, y, z = world_to_camera_view(sc, sc.camera, n.matrix_world.translation)
                if -.04 < x < 1.04 and -.04 < y < 1.04 and z > 0: nama.add(n.name)
        TERLIHAT.append((t, sorted(nama))); ADA.append((t, sorted(ada))); PEGANG_T.append((t, S.dipegang(t) if PUNYA_LETAK else {}))
    # benda yang pernah pindah atau hilang
    ikut = [o for o in benda if len({p[o.name][1] for p in semua}) > 1 or max((p[o.name][0] - semua[0][o.name][0]).length for p in semua) > .05]
    dekat = lambda p, n: next((k for k, g in p["@"].items() if (p[n][0] - g).length < .75), None); lompat = {}; ganti = {}
    for (t0, p), (t1, r) in zip(zip(ts, semua), zip(ts[1:], semua[1:])):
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
    hasil += [f"detik {t:.1f}: {nama} melompat ke tempat lain; perlihatkan tangan yang memindahkannya" for t, nama in nyata if jenis(nama) not in sering]
    for (nama, apa), t in ganti.items():
        if jenis(nama) not in sering: kumpul.setdefault((round(t, 1), apa), []).append(nama)
    for (t, apa), nama in kumpul.items(): hasil.append(f"detik {t:.1f}: {', '.join(nama)} {apa} {'' if 'tengah' in apa else 'saat gambar berganti'}".rstrip() + "; pastikan penonton melihat sebabnya")
    for (nm, d), titik in mulut.items():
        for x, y in rentang(titik):
            ada = any((semua[i][o.name][0] - semua[i]["@"][nm, d]).length < .9 and semua[i][o.name][1] for i, t in enumerate(ts) if x <= t <= y for o in benda)
            if ada and y - x >= .2 and PUNYA_LETAK and nm in {v for t, p in PEGANG_T if x - .15 <= t <= y for v in p.values()}: MOMEN.append((round(x + .15, 2), nm, "makan"))
            if not ada and y - x >= .2: hasil.append(f"detik {x:.1f}-{y:.1f}: tangan {nm} di mulut tanpa benda; kalau sedang makan atau minum, bendanya tidak kelihatan")
    # momen yang harus ikut dipotret dan dicocokkan dengan naskah: mengambil, melepas, mengusap
    for (t0, p), (t1, r) in zip(PEGANG_T, PEGANG_T[1:]):
        if shot_di(t0) != shot_di(t1): continue
        for n in {*p, *r}:
            if p.get(n) != r.get(n): MOMEN.append((round(t1 + (.05 if n in r else .15), 2), r.get(n) or p[n], "ambil" if n in r else "lepas"))
    for nm in jejak if PUNYA_LETAK else ():
        jarak = lambda i: semua[i]["@"][nm, "R"] - semua[i]["@"][nm, "L"]
        for x, y in rentang([t for i, t in enumerate(ts) if nm in PEGANG_T[i][1].values() and jarak(i).length < 1.0]):
            i, j = round(x / LANGKAH), round(y / LANGKAH); jalan = sum((jarak(k + 1) - jarak(k)).length for k in range(i, j))
            if y - x >= .6 and jalan > .8: MOMEN.append((round((x + y) / 2, 2), nm, "usap"))
    # diam: tangan, kepala, dan badan hampir tidak bergerak
    diam = []; i = 0
    beda = lambda p, r: max((a - b).length for a, b in zip(p[3], r[3]))
    while i < len(ts):
        if jejak["dika"][i][1]: i += 1; continue                 # gambar buku: tokohnya tidak terlihat
        j = i
        while j + 1 < len(ts) and not jejak["dika"][j + 1][1] and all(beda(jejak[n][i], jejak[n][j + 1]) < .22 for n in jejak): j += 1
        if ts[j] - ts[i] >= DIAM: diam.append(f"detik {ts[i]:.1f}-{ts[j]:.1f} (shot {shot_di(ts[i])}): Dika dan Rafi hampir diam; beri gerak yang memperagakan ucapannya")
        i = j + 1
    return hasil + diam


mulai = time.time(); r = awasi()
with open(a[1][:-4] + ".json", "w", encoding="utf-8") as f: json.dump({"benda": list(LETAK) if PUNYA_LETAK else [], "terlihat": TERLIHAT, "ada": ADA, "pegang": PEGANG_T, "momen": sorted(MOMEN)}, f)
with open(a[1], "w", encoding="utf-8", newline="\n") as f: f.write("\n".join(r) + "\n" if r else "")
print("SELESAI pengawas gerak;", len(r), "catatan;", round(time.time() - mulai, 1), "detik")
