"""Penggerak adegan untuk episode dari dasar/. adegan.py cukup berisi data (LATAR, GERAK, KAMERA, LETAK) dan fungsi benda(); yang tidak ditulis di sana
memakai gerak otomatis: yang bicara membuka tangan, yang mendengar menengok dan mengangguk, keduanya menyimak selama hadis."""
import os
import sys
import time
from math import cos, exp, pi, sin
from math import radians as rad

import bpy
import gaya as G
import karakter as K
import ruang as A
import waktu as T
from mathutils import Matrix as M
from mathutils import Vector as V
from ruang import BK, P, RX, RY, RZ, ease, set_arm, track

FPS, X = 30, A.X
SH = {n: t for n, t, _ in T.SHOTS}; NAMA = [n for n, _, _ in T.SHOTS]; SUMBER = ("buku", "nomor", "rasul", "hadis")
AWAL = dict(x=0, y=0, z=0, R="rest", L="rest", lean=0, nod=0, yaw=0, turn=0, tilt=0, ayun=0, irama=1.1, kR=0, kL=0)
P.update(simak_kanan=((.25, .28, -.92), (-.66, .55, -.52), (-.70, .05, -.72), (0, -1, 0)), simak_kiri=((.25, .12, -.95), (-.68, .48, -.52), (-.70, 0, -.72), (0, -1, 0)),
         stop=((.34, .62, -.60), (.08, .90, .40), (.05, .30, .95), (0, 1, -.15)), ajak=((.40, .45, -.75), (.55, .75, .10), (.60, .75, .15), (-.1, .45, .9)),
         kaget=((.70, .25, -.45), (.60, .45, .65), (.55, .30, .80), (0, .9, .2)), tunjuk_bawah=((.30, .55, -.78), (.05, .62, -.78), (.05, .60, -.80), (-1, .2, 0)))
RUANG = lambda at, arah=(0, .2, -1), telapak=(0, 0, -1): ("W", tuple(at), arah, telapak)      # tangan menuju satu titik di ruangan
BADAN = lambda at, arah, telapak: ("B", tuple(at), arah, telapak)                              # tangan menuju satu titik terhadap badan: x ke luar, y ke depan, z tinggi
GRIP = V((.05, .17, -.56)); PROPERTI = ("dika_sikat", "dika_busa", "dika_gelembung", "sandal_dika", "dika_dahan", "dika_ranting", "dika_melayang", "rafi_bungkus")
_ = {"GERAK": {}, "KAMERA": {}, "LETAK": {}}; JADI = {}


def ubah(mulai, lama, **k):
    """Perubahan di tengah shot: mulai (detik sejak shot dimulai), lama, lalu nilai barunya."""
    return [(mulai, lama, n, v) for n, v in k.items()]


def kata(baris, ke=0, shot=None):
    """Detik sejak shot dimulai saat kata nomor ke- (dari 0) diucapkan. shot bisa dikosongkan kalau barisnya mulai di shot itu juga."""
    t = T.T[baris] + T.W[baris]["words"][ke][1]; return t - (SH[shot] if shot else max(a for a in SH.values() if a <= t))


def frasa(i): return T.phrases("n2")[i][1] - SH["hadis"]


def langkah(mulai, dari, ke, n, lama=.42, jeda=.55, sumbu="x"):
    """n langkah dari satu posisi ke posisi lain; kakinya bergantian."""
    r = []
    for i in range(n): a = mulai + i * jeda; c = "kR" if i % 2 else "kL"; r += ubah(a, lama, **{sumbu: dari + (ke - dari) * (i + 1) / n}) + ubah(a, lama * .5, **{c: 24}) + ubah(a + lama * .55, lama * .45, **{c: 0})
    return r


def otomatis(s, nm):
    """Gerak bawaan satu tokoh di satu shot."""
    q = 1 if nm == "dika" else -1; dekat = s.startswith(("dika", "rafi")); mulai = SH[s]; i = NAMA.index(s); habis = T.SHOTS[i + 1][1] if i + 1 < len(NAMA) else T.END
    if s in SUMBER:
        r = []
        if s == "hadis":
            for j, (_f, a, _b) in enumerate(T.phrases("n2")): a -= mulai; r += ubah(a, .4, turn=q * (14 if j % 2 else 4), tilt=q * (6 if j % 2 else 2)) + ubah(a + .5 + .15 * (q < 0), .25, nod=15) + ubah(a + .85 + .15 * (q < 0), .3, nod=8)
        return dict(x=q * X, R="simak_kanan", L="simak_kiri", yaw=q * 14, turn=q * 4, nod=9, tilt=q * 3, lean=3), r
    a, r = dict(x=q * X, yaw=q * (10 if dekat else 24), turn=q * (4 if dekat else 6), nod=1, tilt=q * 3), []
    for j, k in enumerate(k for k in T.T if mulai - .01 <= T.T[k] < habis):
        b, e = T.T[k] - mulai, T.T[k] + T.end(k) - mulai
        if k[0] == nm[0]: r += ubah(max(0, b - .1), .4, R=("open", "ajak")[j % 2], lean=4, nod=-3, tilt=q * 6) + ubah(e + .1, .4, R="rest", lean=0, nod=1)
        elif k[0] in "dr": r += ubah(b + .2, .35, tilt=q * 7, nod=4) + ubah(max(b + .6, e - .15), .22, nod=13) + ubah(max(b + .85, e + .1), .28, nod=2)
    return a, r


def siap(LATAR, GERAK, KAMERA, LETAK, benda=None):
    """Dipanggil adegan.py sesudah semua datanya ditulis."""
    _.update(GERAK=GERAK, KAMERA=KAMERA, LETAK=LETAK)
    for apa, d in (("GERAK", GERAK), ("KAMERA", KAMERA)):
        for s in d:
            if s not in SH: sys.exit(f'{apa}: shot "{s}" tidak ada di waktu.py. Yang ada: {", ".join(NAMA)}')
    for s in SH:
        for nm in ("dika", "rafi"):
            a, r = otomatis(s, nm); g = GERAK.get(s, {}).get(nm)
            if g: a, r = {**a, **g[0]}, g[1]
            for k in {*a, *(x[2] for x in r)} - set(AWAL): sys.exit(f"GERAK {s} {nm}: tidak mengenal {k}. Pilihan: {', '.join(AWAL)}")
            for v in [a.get("R"), a.get("L"), *(x[3] for x in r if x[2] in "RL")]:
                if isinstance(v, str) and v not in P: sys.exit(f'GERAK {s} {nm}: pose tangan "{v}" tidak ada. Pilihan: {", ".join(P)}')
            JADI[s, nm] = {**AWAL, **a}, r
    if LATAR: __import__(LATAR).pasang()
    asli = A.room

    def room():
        asli()
        for o in list(bpy.data.objects):
            if o.name.startswith(PROPERTI): [setattr(c, "hide_render", True) for c in o.children_recursive]; o.hide_render = True      # benda cerita asal latar ini
            elif o.type == "MESH" and not o.parent and o.data.materials and o.data.materials[0].name == "flat#CDBDA2": o.name = "bayang_dika" if o.location.x > 0 else "bayang_rafi"
        if benda: benda()
        for n in LETAK:
            if n not in bpy.data.objects: sys.exit(f'LETAK: benda "{n}" tidak dibuat di benda()')
    A.room = room


def shot(t): return [s for s in T.SHOTS if t >= s[1] - 1e-6][-1]


def bawaan_kamera(s):
    """(lokasi, sasaran, lebar, putaran, fstop) awal dan akhir."""
    i = NAMA.index(s); r = 1.2 if i % 2 else -1.2
    if s == "buku": return ((BK + 1.6, 11, 10.5), (BK, 0, 2.5), 6.6, 2.5, .8), ((BK + .5, 11, 9.6), (BK, 0, 2.2), 5.5, 0, .8)
    if s == "nomor": return ((BK - .9, 10, 11), (BK, 0, 2.35), 5.3, -2.5, .8), ((BK - .2, 10, 11), (BK, 0, 2.15), 4.7, -1, .8)
    if s in ("rasul", "hadis"): return ((0, 24, 8.4), (0, 0, 6.5), 7.7 if s == "rasul" else 8.1, 0, .9), ((0, 24, 7.6), (0, 0, 6.72), 8.1 if s == "rasul" else 7.6, 0, .9)
    if s.startswith("dua"): return ((.5, 22, 5.8), (.05, 0, 5.75), 8.0, r, .4), ((.5, 22, 5.8), (.05, 0, 5.75), 7.5, 0, .4)
    q = 1 if s.startswith("dika") else -1; return ((q * 1.1, 18, 6.0), (q * X, 0, 5.95), 5.6, r, .33), ((q * 1.4, 18, 6.0), (q * X, 0, 5.95), 5.2, r * 1.5, .33)


def kamera(t):
    s, t0, _x = shot(t); i = NAMA.index(s); t1 = T.SHOTS[i + 1][1] if i + 1 < len(NAMA) else T.END; a, b = _["KAMERA"].get(s) or bawaan_kamera(s)
    rata = lambda c: tuple(c[0]) + tuple(c[1]) + tuple(c[2:]); q = min(1, (t - t0) / max(.8, t1 - t0)); q = 1 - (1 - q) ** 2; v = [x + (y - x) * q for x, y in zip(rata(a), rata(b))]
    if s == "hadis" and s not in _["KAMERA"]:                     # bergeser sedikit tiap frasa supaya tidak diam
        for j, (_f, m, _e) in enumerate(T.phrases("n2")): v[3] += (.28 if j % 2 else -.28) * (ease((t - m) / .7) if t > m else 0) * (1 if j in (0, len(T.phrases("n2"))) else 2 if j else 1)
    G.cam(V(v[:3]), V(v[3:6]), v[6], v[7], fokus=(BK, .4, 1.6) if s in ("buku", "nomor") else (v[0], .5, v[5])); bpy.context.scene.camera.data.dof.aperture_fstop = v[8]


def raih(nm, s, spek, badan):
    """Titik tujuan -> pose lengan dalam arah badan; sikunya jatuh ke luar-bawah."""
    jenis, at, h, n = spek; ke = badan.inverted(); arah = lambda v: V((v[0] * s, v[1], v[2]))
    if jenis == "W": at, h, n = ke @ V(at), (ke.to_3x3() @ V(h)).normalized(), (ke.to_3x3() @ V(n)).normalized()
    else: at, h, n = arah(at), arah(h).normalized(), arah(n).normalized()
    q = K.aim(h, n); w = at - q @ V((s * GRIP.x, GRIP.y, GRIP.z)); b = V((s * .60, 0, 3.98)); a1, a2 = .72, .77 if nm == "dika" else .93
    d = w - b; L = max(.25, min(a1 + a2 - .01, d.length)); d.normalize(); c = max(-1, min(1, (a1 * a1 + L * L - a2 * a2) / (2 * a1 * L)))
    pole = V((s * .75, -.35, -.75)); pole = (pole - d * pole.dot(d)).normalized(); u = d * c + pole * (1 - c * c) ** .5; f = (d * L - u * a1).normalized()
    return tuple(tuple(arah(v)) for v in (u, f, h, n))


def sikap(nm, t):
    s, t0, _x = shot(t); a, ub = JADI[s, nm]; u = t - t0; g = {}; q = 1 if nm == "dika" else -1
    kunci = lambda k, f: [(0, 0, f(a[k]))] + [(p, d, f(w)) for p, d, n, w in sorted(ub, key=lambda z: z[0]) if n == k]
    for k in AWAL:
        if k not in "RL": g[k] = track(u, kunci(k, float))
    if s.startswith(("dika", "rafi")) and not s.startswith(nm) and nm not in _["GERAK"].get(s, {}): g["x"] += q * 5      # tokoh lain disingkirkan dari gambar dekat
    talk = sum(exp(-((t - T.T[k] - w[1] - .1) / .09) ** 2) for k in T.T if k[0] == nm[0] for w in T.W[k]["words"]); br = sin(t * 2.1 + q)
    m = RX(-g["lean"] - 1.2 * talk) @ RY(.8 * br); hip = V((0, 0, 2.3)); a1 = g["ayun"] * sin(pi * g["irama"] * u + (.6 if q > 0 else 1.7)); g["z"] -= 2.2 * (1 - cos(rad(a1)))
    g.update(talk=talk, br=br, m=m, kakiR=g["kR"] + a1, kakiL=g["kL"] - a1)
    badan = M.Translation((g["x"], g["y"], g["z"])) @ RZ(g["yaw"]).to_4x4() @ (M.Translation(hip) @ m.to_4x4() @ M.Translation(-hip))
    for k, z in (("R", 1), ("L", -1)): g[k] = track(u, kunci(k, lambda v: P[v] if isinstance(v, str) else raih(nm, z, v, badan)))
    return g


def taruh(t):
    """Benda di LETAK: {nama: [(shot, detik sejak shot, tempat)]}; tempat = (x, y, z) | (x, y, z, putar) | ("dika", "R") | ("dika", "kakiR") | None."""
    ob = bpy.data.objects
    for n, d in _["LETAK"].items():
        di = None
        for s, a, w in d:
            if t >= SH[s] + a - 1e-6: di = w
        o = ob[n]
        for c in o.children_recursive: c.hide_render = di is None
        if di is None: continue
        if isinstance(di[0], str):
            kaki = di[1].startswith("kaki"); o.matrix_world = ob[f"{di[0]}_{'foot' if kaki else 'hand'}{di[1][-1]}"].matrix_world @ M.Translation((0, 0, 0) if kaki else GRIP)
        else: o.matrix_world = M.Translation(di[:3]) @ RZ(di[3] if len(di) > 3 else 0).to_4x4()


def tubuh(t):
    ob = bpy.data.objects; hip = V((0, 0, 2.3))
    for nm in ("dika", "rafi"):
        g = sikap(nm, t); r, b, h = ob[nm], ob[nm + "_body"], ob[nm + "_head"]; r.location = (g["x"], g["y"], g["z"]); r.rotation_quaternion = RZ(g["yaw"]).to_quaternion()
        for d in "RL": l = ob[f"{nm}_leg{d}"]; l.rotation_mode = "QUATERNION"; l.rotation_quaternion = RX(g["kaki" + d]).to_quaternion()
        b.rotation_quaternion = g["m"].to_quaternion(); b.location = hip - g["m"] @ hip
        h.rotation_quaternion = (RZ(g["turn"]) @ RY(g["tilt"] + g["br"]) @ RX(-g["nod"] - 4.5 * g["talk"])).to_quaternion()
        ob["bayang_" + nm].location = (g["x"], g["y"] - .05, .06 if A.TABLE else .002); set_arm(nm, 1, g["R"]); set_arm(nm, -1, g["L"])
    bpy.context.view_layer.update(); ob["dika_hat"].matrix_world = ob["dika_skull"].matrix_world @ A.REST; taruh(t)


def pose(t):
    tubuh(t); ob = bpy.data.objects; r = ob["bukudepan"]; r.scale, r.location = (1, 1, 1), (BK, 0, 0)
    for o in A.TABLE: o.hide_render = True
    B, N = SH["buku"], SH["nomor"]; q = [(t - a) / d for a, d in ((B + .15, .75), (B + .72, .75), (N + .25, .8), (SH["rasul"] - .4, .9)) if 0 < (t - a) / d < 1]
    A.balik(ob["halaman"], q[0] if q else 0); ob["halaman"].data.update_tag(); kamera(t); bpy.context.view_layer.update()


# ------------------------------------------------------------ benda siap pakai, dipanggil di dalam benda()
def kotak(nama, ukuran, warna, warna_gelap=None):
    """Kotak; titik nolnya di tengah alas."""
    p = K.piv(nama); A.box((0, 0, ukuran[2] / 2), ukuran, K.mat(warna, warna_gelap), .025, p); return p


def bola(nama, jari, warna, warna_gelap=None): p = K.piv(nama); K.ball((jari,) * 3, (0, 0, jari), p, K.mat(warna, warna_gelap)); return p


def gelas(nama, warna="#CFE3E0", warna_gelap="#9DB8B4"):
    p = K.piv(nama); K.loft([(0, 0, z, r, r) for z, r in ((0, .16), (.03, .19), (.55, .24), (.58, .24), (.54, .20), (.10, .16), (.08, .05))], p, K.mat(warna, warna_gelap), line=.02); return p


def sandal(nama, warna="#7A4F3A", warna_gelap="#553526"):
    """Satu sandal jepit. Titik nolnya di pergelangan kaki: di lantai pakai z = .49, di kaki pakai ("dika", "kakiR")."""
    p = K.piv(nama); dk = K.mat(warna, warna_gelap); ol = lambda z, k: (0, .13, z, .34 * k, .62 * k); K.loft([ol(-.49, .9), ol(-.47, 1), ol(-.38, 1), ol(-.36, .93)], p, dk, p=2.6)
    for y, r in ((.27, .285), (-.02, .30)): K.sheet(lambda u, v, y=y, r=r: V((r * 1.02 * cos(pi * u), y - .11 + .22 * v, -.38 + (r + .07) * sin(pi * u) ** .8)), 14, 3, p, dk, thick=.06)
    return p


def telanjang_kaki(nm="dika"):
    """Ganti sepatu Dika dengan kaki, supaya bisa memakai sandal."""
    for s in (1, -1):
        ft = bpy.data.objects[nm + "_foot" + "LR"[s > 0]]
        for o in list(ft.children): bpy.data.objects.remove(o)
        q = [K.capsule((0, -.2, -.12), (0, .3, -.2), .23, .2)] + [K.capsule((-s * (-.17 + .087 * i), .36, -.26), (-s * (-.17 + .087 * i), .56 - .035 * i, -.27), .085, .095 - .009 * i) for i in range(5)]
        v, f = K.join(q); K.mesh(v, f, ft, K.mat(K.SKIN, K.SKIN_S), remesh=.025, sub=0, line=.026)


def utama():
    a = sys.argv[sys.argv.index("--") + 1:]; out = os.path.abspath(a[0]); os.makedirs(out, exist_ok=True); t0 = time.time(); G.siapkan(); sc = bpy.context.scene; t1 = time.time()
    if a[1] == "still": fr = [(float(q), "s%05.2f.png" % float(q)) for q in a[2].split(",")]
    else:
        fr = [(f / FPS, "%04d.png" % f) for f in range(int(T.END * FPS) + 1)]; n = int(a[3]); L = len(fr); i = int(a[2]); fr = [q for q in fr[L * i // n:L * (i + 1) // n] if not os.path.exists(os.path.join(out, q[1]))]
        sc.render.image_settings.compression = 15
    for t, n in fr: pose(t); sc.render.filepath = os.path.join(out, n); bpy.ops.render.render(write_still=True)
    print("SELESAI", len(fr), "gambar; bangun", round(t1 - t0, 1), "render", round(time.time() - t1, 1), "detik")
