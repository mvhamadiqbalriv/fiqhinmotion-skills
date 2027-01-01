"""Penggerak adegan untuk episode dari dasar/. adegan.py cukup berisi data (LATAR, GERAK, KAMERA, LETAK) dan fungsi benda(); yang tidak ditulis di sana
memakai gerak otomatis: yang bicara membuka tangan, yang mendengar menengok dan mengangguk, selama hadis bergantian membuka tangan."""
import os
import sys
import time
from math import atan2, cos, degrees, exp, pi, sin
from math import radians as rad

import bpy
import gaya as G
import karakter as K
import ruang as A
import waktu as T
from mathutils import Matrix as M
from mathutils import Quaternion
from mathutils import Vector as V
from ruang import BK, P, RX, RY, RZ, ease, set_arm, track

FPS, X, TURUN, DEKAT = 30, A.X, 0, .7                       # TURUN: turunnya badan saat duduk, diisi latarnya. DEKAT: benda yang pindah lebih jauh dari ini dalam satu shot melompat dan dilaporkan awas.py
SH = {n: t for n, t, _ in T.SHOTS}; NAMA = [n for n, _, _ in T.SHOTS]; SUMBER = ("buku", "nomor", "rasul", "hadis")
AWAL = dict(x=0, y=0, z=0, R="rest", L="rest", lean=0, nod=0, yaw=0, turn=0, tilt=0, ayun=0, irama=1.1, kR=0, kL=0)
P.update(simak_kanan=((.25, .28, -.92), (-.66, .55, -.52), (-.70, .05, -.72), (0, -1, 0)), simak_kiri=((.25, .12, -.95), (-.68, .48, -.52), (-.70, 0, -.72), (0, -1, 0)),
         stop=((.34, .62, -.60), (.08, .90, .40), (.05, .30, .95), (0, 1, -.15)), ajak=((.40, .45, -.75), (.55, .75, .10), (.60, .75, .15), (-.1, .45, .9)),
         paha=((.42, .30, -.86), (-.36, .74, -.55), (-.30, .82, -.45), (0, -.45, -.9)), pangku=((.30, .10, -.95), (-.80, .46, -.38), (-.88, .38, -.30), (0, -.4, -.9)),
         kaget=((.70, .25, -.45), (.60, .45, .65), (.55, .30, .80), (0, .9, .2)), tunjuk_bawah=((.30, .55, -.78), (.05, .62, -.78), (.05, .60, -.80), (-1, .2, 0)))
RUANG = lambda at, arah=(0, .2, -1), telapak=(0, 0, -1): ("W", tuple(at), arah, telapak)      # tangan menuju satu titik di ruangan
BADAN = lambda at, arah, telapak: ("B", tuple(at), arah, telapak)                              # tangan menuju satu titik terhadap badan: x ke luar, y ke depan, z tinggi
GRIP = V((.05, .17, -.56)); PROPERTI = ("dika_kurma", "dika_belah", "dika_piring", "dika_sikat", "dika_busa", "dika_gelembung", "sandal_dika", "dika_dahan", "dika_ranting", "dika_melayang", "rafi_bungkus")
_ = {"GERAK": {}, "KAMERA": {}, "LETAK": {}}; JADI = {}


def ubah(mulai, lama, **k):
    """Perubahan di tengah shot: mulai (detik sejak shot dimulai), lama, lalu nilai barunya."""
    return [(mulai, lama, n, v) for n, v in k.items()]


def kata(baris, ke=0, shot=None):
    """Detik sejak shot dimulai saat kata nomor ke- (dari 0) diucapkan. shot bisa dikosongkan kalau barisnya mulai di shot itu juga."""
    t = T.T[baris] + T.W[baris]["words"][ke][1]; return t - (SH[shot] if shot else max(a for a in SH.values() if a <= t))


PEGANG = BADAN((.12, 1.16, 3.42), (-.86, .30, .20), (0, .12, .97))                             # benda kecil di atas jari, di depan dada
TELAPAK = BADAN((-.05, 1.35, 3.25), (-.82, .55, .08), (0, -.1, 1))                             # telapak terbuka di depan perut; benda yang didaftarkan dengan sisi() berdiri di atasnya
SAMPING = ("S", (.42, 1.35, 3.70), (-.12, .95, .15), (-1, 0, .1))                              # telapak menempel di sisi benda, siku turun, bendanya menghadap kamera walau badannya serong sampai 35 derajat; bendanya harus didaftarkan dengan sisi()
MULUT = BADAN((.02, 1.16, 4.92), (-.85, -.25, .32), (.1, -.15, .95))                            # benda di ujung jari tepat di depan mulut


def samping(titik, sisi, tangan="R"):
    """Tangan di sisi benda yang titik nolnya di `titik`. sisi = (setengah lebar, maju, tinggi) tempat telapaknya, sama dengan yang dipakai S.sisi()."""
    s = 1 if tangan == "R" else -1; return RUANG((titik[0] + s * sisi[0], titik[1] + sisi[1], titik[2] + sisi[2]), (-.15 * s, .9, -.2), (-s, 0, .1))


def ambil_samping(mulai, titik, sisi, tangan="R", lean=9):
    """Ambil benda besar (mobil mainan, kotak) dari sisinya, lalu pegang di depan perut. Bendanya di LETAK pindah ke tangan di mulai + 0,6."""
    return ubah(mulai, .5, **{tangan: samping(titik, sisi, tangan), "lean": lean, "nod": 14}) + ubah(mulai + .75, .55, **{tangan: SAMPING, "lean": 0, "nod": 6})


def suap(mulai, tangan="R", lama=1.0):
    """Tangan dari dada ke mulut lalu turun. Bendanya ditulis di LETAK: di tangan sebelum mulai, lalu di mulai + 0,75: None kalau habis, atau (tokoh, tangan, .6) kalau baru digigit."""
    return ubah(mulai, .5, **{tangan: MULUT, "nod": 8}) + ubah(mulai + lama, .5, **{tangan: "rest", "nod": 2})


def pungut(mulai, titik, tangan="R", lean=None, yaw=None):
    """Tangan menuju titik di ruangan, mengambil, lalu kembali ke depan dada. Bendanya di LETAK pindah ke tangan di mulai + 0,6.
    lean dan yaw dikosongkan: badan membungkuk, berputar, dan (kalau berdiri) menekuk lutut secukupnya sampai tangannya sampai."""
    if lean is None: return [(mulai, .5, "jangkau", (tuple(titik), tangan, yaw)), *ubah(mulai, .5, **{tangan: RUANG(titik, (-.3, .3, -.9))}), *ubah(mulai + .75, .55, **{tangan: PEGANG})]
    if yaw is None: yaw = 38
    return ubah(mulai, .5, **{tangan: RUANG(titik, (-.3, .3, -.9)), "lean": lean, "yaw": yaw}) + ubah(mulai + .75, .55, **{tangan: PEGANG, "lean": 0, "yaw": 14})


def bersihkan(mulai, lama=1.6):
    """Benda di tangan kanan diusap tangan kiri di depan dada, bolak-balik, sambil menunduk melihatnya."""
    a, b = (BADAN((-.18 + x, 1.22, 3.78), (-.80, .45, -.10), (0, .1, -1)) for x in (-.16, .22)); n = max(2, round(lama / .4))
    return ubah(mulai, .35, R=PEGANG, L=a, nod=17) + [k for i in range(n) for k in ubah(mulai + .35 + i * .3, .28, L=b if i % 2 == 0 else a)] + ubah(mulai + .4 + n * .3, .4, L="rest", nod=4)


def kurang(nm, tangan, titik, at, lean, yaw):
    """Sisa jarak (satuan) antara tangan yang sudah lurus dan titiknya; 0 kalau sampai. at = letak badan (x, y, z)."""
    s = 1 if tangan == "R" else -1; hip = V((0, 0, 2.3)); m = RX(-lean); k = .45 if TURUN else 1
    if TURUN: m = RZ(yaw * (1 - k)) @ m
    badan = M.Translation((at[0], at[1], at[2] - TURUN)) @ RZ(yaw * k).to_4x4() @ (M.Translation(hip) @ m.to_4x4() @ M.Translation(-hip)); h = V((-.3, .3, -.9)).normalized()
    ke = badan.inverted(); q = K.aim((ke.to_3x3() @ h).normalized(), (ke.to_3x3() @ V((0, 0, -1))).normalized()); w = ke @ V(titik) - q @ V((s * GRIP.x, GRIP.y, GRIP.z))
    return max(0, (w - V((s * .60, 0, 3.98))).length - (.71 + (.77 if nm == "dika" else .93)))


def bungkuk(nm, a, r):
    """Ganti tiap 'jangkau' dari pungut() dengan lean, yaw, dan tekuk lutut yang paling kecil tapi sampai."""
    hasil = [x for x in r if x[2] != "jangkau"]
    for mulai, lama, _n, (titik, tangan, yaw) in [x for x in r if x[2] == "jangkau"]:
        kini = lambda k: track(mulai, [(0, 0, float(a.get(k, AWAL[k])))] + sorted((p, d, float(v)) for p, d, n, v in hasil if n == k)); at = [kini(k) for k in "xyz"]; dari = kini("yaw")
        coba = [(kurang(nm, tangan, titik, (*at[:2], at[2] + z), l, y) > .1, z, l + .25 * abs(y - dari), l, y) for z in ((0,) if TURUN else (0, -.32)) for l in range(0, 87, 3) if z == 0 and (TURUN or l <= 45) or z and l >= 40 for y in ([yaw] if yaw is not None else [dari, *range(-60, 61, 10)])]
        _k, z, _b, l, y = min(coba) if not all(c[0] for c in coba) else min(coba, key=lambda c: kurang(nm, tangan, titik, (*at[:2], at[2] + c[1]), c[3], c[4])); turun = dict(z=at[2] + z, **(dict(kR=-26, kL=34) if tangan == "R" else dict(kR=34, kL=-26))) if z else {}
        hasil += ubah(mulai, lama, lean=l, yaw=y, nod=-18 if l > 40 else 12, **turun) + ubah(mulai + .75, .55, lean=0, yaw=dari, nod=6, **({"z": at[2], "kR": 0, "kL": 0} if z else {}))
    return hasil


def frasa(i): return T.phrases("n2")[i][1] - SH["hadis"]


def langkah(mulai, dari, ke, n, lama=.42, jeda=.55, sumbu="x"):
    """n langkah dari satu posisi ke posisi lain; kakinya bergantian."""
    r = []
    for i in range(n): a = mulai + i * jeda; c = "kR" if i % 2 else "kL"; r += ubah(a, lama, **{sumbu: dari + (ke - dari) * (i + 1) / n}) + ubah(a, lama * .5, **{c: 24}) + ubah(a + lama * .55, lama * .45, **{c: 0})
    return r


def TANGAN_R(): return "paha" if TURUN else "simak_kanan"


def TANGAN_L(): return "pangku" if TURUN else "simak_kiri"


def otomatis(s, nm):
    """Gerak bawaan satu tokoh di satu shot."""
    q = 1 if nm == "dika" else -1; dekat = s.startswith(("dika", "rafi")); mulai = SH[s]; i = NAMA.index(s); habis = T.SHOTS[i + 1][1] if i + 1 < len(NAMA) else T.END
    if s in SUMBER:
        r = []
        if s in ("nomor", "rasul"): r += ubah(.1, .45, turn=q * 16, tilt=q * 5) + ubah(.7 + .2 * (q < 0), .25, nod=16) + ubah(1.0 + .2 * (q < 0), .3, nod=7) + ubah(1.5, .5, turn=q * 4, tilt=q * 2)      # saling pandang, mengangguk, lalu menyimak
        if s == "hadis":
            for j, (_f, a, z) in enumerate(T.phrases("n2")):       # tiap frasa satu orang membuka tangan, yang lain menoleh dan mengangguk
                a -= mulai; z -= mulai; giliran = (j % 2 == 0) == (q > 0); dalam = "L" if q > 0 else "R"; diam = TANGAN_L() if q > 0 else TANGAN_R()
                if giliran: r += ubah(a, .45, **{dalam: ("open", "ajak")[j // 2 % 2]}, turn=q * 15, tilt=q * 7, nod=2, yaw=q * 22, lean=5) + ubah(max(a + 1.0, z - .1), .45, **{dalam: diam}, nod=8, lean=2) + ([] if q > 0 or TURUN else ubah(a, .45, L="rest") + ubah(max(a + 1.0, z - .1), .45, L=TANGAN_L()))
                else: r += ubah(a + .1, .45, turn=q * 20, tilt=q * 3, yaw=q * 12) + ubah(a + .6, .25, nod=17) + ubah(a + .95, .3, nod=7) + ubah(max(a + 1.6, z - .5), .25, nod=15) + ubah(max(a + 1.9, z - .2), .3, nod=8)
        return dict(x=q * X, R=TANGAN_R(), L=TANGAN_L(), yaw=q * 14, turn=q * 4, nod=9, tilt=q * 3, lean=3), r
    a, r = dict(x=q * X, yaw=q * (10 if dekat else 24), turn=q * (4 if dekat else 6), nod=1, tilt=q * 3), []
    for j, k in enumerate(k for k in T.T if mulai - .01 <= T.T[k] < habis):
        b, e = T.T[k] - mulai, T.T[k] + T.end(k) - mulai
        if k[0] == nm[0]: r += ubah(max(0, b - .1), .4, R=("open", "ajak")[j % 2], lean=4, nod=-3, tilt=q * 6) + ubah(e + .1, .4, R=AWAL["R"], lean=0, nod=1)
        elif k[0] in "dr": r += ubah(b + .2, .35, tilt=q * 7, nod=4) + ubah(max(b + .6, e - .15), .22, nod=13) + ubah(max(b + .85, e + .1), .28, nod=2)
        else:                                                      # narator: bergantian saling pandang, membuka tangan, mengangguk
            c = b + .2 + (q < 0) * max(.9, (e - b) * .45); r += ubah(b + .1, .45, turn=q * 14, tilt=q * 6) + ubah(c, .4, **{"L" if q > 0 else "R": "open"}, lean=4, nod=3) + ubah(c + 1.1, .45, **{"L" if q > 0 else "R": "rest"}, lean=0, nod=12) + ubah(c + 1.6, .35, nod=3)
    return a, r


def siap(LATAR, GERAK, KAMERA, LETAK, benda=None):
    """Dipanggil adegan.py sesudah semua datanya ditulis."""
    global X, TURUN
    _.update(GERAK=GERAK, KAMERA=KAMERA, LETAK=LETAK)
    if LATAR: L = __import__(LATAR); L.pasang(); X, TURUN = A.X, getattr(L, "TURUN", 0)
    if TURUN: AWAL.update(R="paha", L="paha")
    for apa, d in (("GERAK", GERAK), ("KAMERA", KAMERA)):
        for s in d:
            if s not in SH: sys.exit(f'{apa}: shot "{s}" tidak ada di waktu.py. Yang ada: {", ".join(NAMA)}')
    for s in SH:
        for nm in ("dika", "rafi"):
            a, r = otomatis(s, nm); g = GERAK.get(s, {}).get(nm)
            if g: a, r = {**a, **g[0]}, bungkuk(nm, {**a, **g[0]}, g[1])
            if TURUN: a = {k: "paha" if v == "rest" else v for k, v in a.items()}; r = [(*x[:3], "paha" if x[3] == "rest" else x[3]) for x in r]
            for k in {*a, *(x[2] for x in r)} - set(AWAL): sys.exit(f"GERAK {s} {nm}: tidak mengenal {k}. Pilihan: {', '.join(AWAL)}")
            for v in [a.get("R"), a.get("L"), *(x[3] for x in r if x[2] in "RL")]:
                if isinstance(v, str) and v not in P: sys.exit(f'GERAK {s} {nm}: pose tangan "{v}" tidak ada. Pilihan: {", ".join(P)}')
            JADI[s, nm] = {**AWAL, **a}, r
            if TURUN and any(k in ("ayun", "kR", "kL") for k in [*(g[0] if g else {}), *(x[2] for x in r)]): sys.exit(f"GERAK {s} {nm}: di latar ini mereka duduk, jadi ayun, kR, kL, dan langkah() tidak bisa dipakai")
    asli = A.room

    def room():
        asli()
        for o in list(bpy.data.objects):
            if o.name.startswith(PROPERTI): [setattr(c, "hide_render", True) for c in o.children_recursive]; o.hide_render = True      # benda cerita asal latar ini
            elif o.type == "MESH" and not o.parent and o.data.materials and o.data.materials[0].name == "flat#CDBDA2": o.name = "bayang_dika" if o.location.x > 0 else "bayang_rafi"
            elif TURUN and not o.parent and o.type == "MESH" and all(abs(v.co.x) < .9 and -.1 < v.co.y < 1.1 and 1.45 < v.co.z < 2.4 for v in o.data.vertices) or o.name.startswith("tulisan"): o.hide_render = True      # kotak oleh-oleh di balkon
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
    if TURUN and s in ("rasul", "hadis"): return ((0, 24, 9.4), (0, 0, 5.75), 7.4 if s == "rasul" else 7.9, 0, .9), ((0, 24, 8.6), (0, 0, 6.35), 7.9 if s == "rasul" else 7.6, 0, .9)
    if TURUN and s.startswith("dua"): return ((.4, 22, 9.2), (0, 0, 5.05), 7.8, r, .5), ((.4, 22, 9.2), (0, 0, 4.95), 7.4, 0, .5)
    if s in ("rasul", "hadis"): return ((0, 24, 8.4), (0, 0, 6.5), 7.7 if s == "rasul" else 8.1, 0, .9), ((0, 24, 7.6), (0, 0, 6.72), 8.1 if s == "rasul" else 7.6, 0, .9)
    if s.startswith("dua"): return ((.5, 22, 5.8), (.05, 0, 5.75), 8.0, r, .4), ((.5, 22, 5.8), (.05, 0, 5.75), 7.5, 0, .4)
    q = 1 if s.startswith("dika") else -1
    if TURUN: return ((q * 1.1, 18, 6.2), (q * X, 0, 5.45), 5.5, r, .33), ((q * 1.4, 18, 6.2), (q * X, 0, 5.45), 5.1, r * 1.5, .33)
    return ((q * 1.1, 18, 6.0), (q * X, 0, 5.95), 5.6, r, .33), ((q * 1.4, 18, 6.0), (q * X, 0, 5.95), 5.2, r * 1.5, .33)


def kamera(t):
    s, t0, _x = shot(t); i = NAMA.index(s); t1 = T.SHOTS[i + 1][1] if i + 1 < len(NAMA) else T.END; a, b = _["KAMERA"].get(s) or bawaan_kamera(s)
    rata = lambda c: tuple(c[0]) + tuple(c[1]) + tuple(c[2:]); q = min(1, (t - t0) / max(.8, t1 - t0)); q = 1 - (1 - q) ** 2; v = [x + (y - x) * q for x, y in zip(rata(a), rata(b))]
    if s == "hadis" and s not in _["KAMERA"]:                     # bergeser sedikit tiap frasa supaya tidak diam
        for j, (_f, m, _e) in enumerate(T.phrases("n2")): v[3] += (.28 if j % 2 else -.28) * (ease((t - m) / .7) if t > m else 0) * (1 if j in (0, len(T.phrases("n2"))) else 2 if j else 1)
    G.cam(V(v[:3]), V(v[3:6]), v[6], v[7], fokus=(BK, .4, 1.6) if s in ("buku", "nomor") else (v[0], .5, v[5])); bpy.context.scene.camera.data.dof.aperture_fstop = v[8]


TEKUK = 55                                                     # derajat paling tajam antara lengan bawah dan telapak


def raih(nm, s, spek, badan):
    """Titik tujuan -> pose lengan dalam arah badan; sikunya jatuh ke luar-bawah."""
    jenis, at, h, n = spek; ke = badan.inverted(); arah = lambda v: V((v[0] * s, v[1], v[2]))
    if jenis == "W": at, h, n = ke @ V(at), (ke.to_3x3() @ V(h)).normalized(), (ke.to_3x3() @ V(n)).normalized()
    else:
        at, h, n = arah(at), arah(h).normalized(), arah(n).normalized()
        if jenis == "S": maju = badan.to_3x3() @ V((0, 1, 0)); y = degrees(atan2(-maju.x, maju.y)); r = ke.to_3x3() @ RZ(y - max(-35, min(35, y))).to_3x3(); h, n = (r @ h).normalized(), (r @ n).normalized()
    b = V((s * .60, 0, 3.98)); a1, a2 = .72, .77 if nm == "dika" else .93
    def lengan(h, n):
        d = at - K.aim(h, n) @ V((s * GRIP.x, GRIP.y, GRIP.z)) - b; L = max(.25, min(a1 + a2 - .01, d.length)); d.normalize(); c = max(-1, min(1, (a1 * a1 + L * L - a2 * a2) / (2 * a1 * L)))
        pole = V((s * .75, -.35, -.75)); pole = (pole - d * pole.dot(d)).normalized(); u = d * c + pole * (1 - c * c) ** .5; return u, (d * L - u * a1).normalized()
    batas = rad(75 if spek == MULUT else TEKUK)                # pergelangan yang menekuk terlalu tajam terlihat putus dari lengan: telapaknya disearahkan dengan lengan bawah, sikunya tetap turun
    asli = K.aim(h, n)
    for _i in range(12):
        f = lengan(h, n)[1]; lebih = f.angle(h) - batas
        if lebih < .01 or (poros := h.cross(f)).length < 1e-4: break
        r = M.Rotation(lebih * .7, 3, poros); h, n = r @ h, r @ n
    u, f = lengan(h, n)
    c = K.aim(h, n).inverted() @ asli; c = -c if c.w < 0 else c; return (*(tuple(arah(v)) for v in (u, f, h, n)), tuple(c))      # c: bendanya tetap tegak walau telapaknya diputar


def sikap(nm, t):
    s, t0, _x = shot(t); a, ub = JADI[s, nm]; u = t - t0; g = {}; q = 1 if nm == "dika" else -1
    kunci = lambda k, f: [(0, 0, f(a[k]))] + [(p, d, f(w)) for p, d, n, w in sorted(ub, key=lambda z: z[0]) if n == k]
    for k in AWAL:
        if k not in "RL": g[k] = track(u, kunci(k, float))
    if s.startswith(("dika", "rafi")) and not s.startswith(nm) and nm not in _["GERAK"].get(s, {}): g["x"] += q * 5      # tokoh lain disingkirkan dari gambar dekat
    talk = sum(exp(-((t - T.T[k] - w[1] - .1) / .09) ** 2) for k in T.T if k[0] == nm[0] for w in T.W[k]["words"]); br = sin(t * 2.1 + q)
    m = RX(-g["lean"] - 1.2 * talk) @ RY(.8 * br); kaki = .45 if TURUN else 1; g["kaki"] = g["yaw"] * kaki; m = RZ(g["yaw"] * (1 - kaki)) @ m; g["z"] -= TURUN; hip = V((0, 0, 2.3)); a1 = g["ayun"] * sin(pi * g["irama"] * u + (.6 if q > 0 else 1.7)); g["z"] -= 2.2 * (1 - cos(rad(a1)))
    g.update(talk=talk, br=br, m=m, kakiR=g["kR"] + a1, kakiL=g["kL"] - a1)
    badan = M.Translation((g["x"], g["y"], g["z"])) @ RZ(g["kaki"]).to_4x4() @ (M.Translation(hip) @ m.to_4x4() @ M.Translation(-hip))
    for k, z in (("R", 1), ("L", -1)): g[k] = track(u, kunci(k, lambda v: (*P[v], (1, 0, 0, 0)) if isinstance(v, str) else raih(nm, z, v, badan)))
    return g


def tempat(di, n=None):
    if n and isinstance(di[0], str) and not di[1].startswith("kaki") and (q := bpy.data.objects[n].get("sisi")):      # dipegang dari sisinya, atau berdiri di telapak yang terbuka; selalu tegak
        h = tempat(di[:2]); s = 1 if di[1][-1] == "R" else -1; x = h.to_3x3() @ V((0, -s, 0)); x.z = 0; z = di[2] if len(di) > 2 else 1
        if x.length < .6: q = (0, 0, 0); x = bpy.data.objects[di[0]].matrix_world.to_3x3() @ V((1, 0, 0))
        x.normalize(); r = M((x, V((0, 0, 1)).cross(x), (0, 0, 1))).transposed()
        return M.Translation(h.translation - r @ V((s * q[0] * z, q[1] * z, q[2] * z))) @ r.to_4x4() @ M.Diagonal((z, z, z, 1))
    if n and isinstance(di[0], str) and (q := bpy.data.objects[n].get("genggam")): return tempat(di[:2]) @ M((q[:4], q[4:8], q[8:12], (0, 0, 0, 1))) @ M.Diagonal((di[2] if len(di) > 2 else 1, 1, 1, 1))      # cara benda itu dipegang
    if not isinstance(di[0], str): return M.Translation(di[:3]) @ RZ(di[3] if len(di) > 3 else 0).to_4x4()
    kaki = di[1].startswith("kaki"); return bpy.data.objects[f"{di[0]}_{'foot' if kaki else 'hand'}{di[1][-1]}"].matrix_world @ (M() if kaki else M.Translation(GRIP) @ PUTAR.get((di[0], di[1][-1]), M())) @ M.Diagonal((di[2] if len(di) > 2 else 1, 1, 1, 1))


def dipegang(t):
    """{benda: tokoh yang memegangnya} menurut LETAK."""
    r = {}
    for n, d in _["LETAK"].items():
        di = None
        for s, a, w in d:
            if t >= SH[s] + a - 1e-6: di = w
        if di and isinstance(di[0], str) and not di[1].startswith("kaki"): r[n] = di[0]
    return r


def jatuh(l, m):
    """Lama jatuh (detik) kalau tempat barunya kira-kira tepat di bawah tempat lama; kalau tidak, 0 dan bendanya melompat."""
    d = l.translation - m.translation; return .16 + .26 * d.z ** .5 if d.z > DEKAT and d.xy.length < 1.6 else 0


LEPAS = {}; PUTAR = {}                                       # PUTAR: {(tokoh, tangan): putaran benda terhadap telapak}


def saat_lepas(n, dari, kapan, t):
    """Letak benda tepat saat dilepas. Tangannya bergerak lagi sesudah itu, jadi jalur jatuhnya tidak boleh ikut tangan."""
    if (n, kapan) not in LEPAS: anggota(kapan); LEPAS[n, kapan] = tempat(dari, n).copy(); anggota(t)
    return LEPAS[n, kapan]


def taruh(t):
    """Benda di LETAK: {nama: [(shot, detik sejak shot, tempat)]}; tempat = (x, y, z) | (x, y, z, putar) | ("dika", "R") | ("dika", "R", .6) setelah digigit, tinggal 60% | ("dika", "kakiR") | None."""
    ob = bpy.data.objects; awal = shot(t)[1]
    for n, d in _["LETAK"].items():
        di = dari = None; kapan = 0
        for s, a, w in d:
            if t >= SH[s] + a - 1e-6: dari, di, kapan = di, w, SH[s] + a
        o = ob[n]
        for c in o.children_recursive: c.hide_render = di is None
        if di is None: continue
        m = tempat(di, n); q = (t - kapan) / .2
        if dari and q < 7 and kapan > awal + .01:                  # diambil atau ditaruh: meluncur kalau tangannya memang sudah di sana
            l = tempat(dari, n) if isinstance(di[0], str) else saat_lepas(n, dari, kapan, t)
            if (l.translation - m.translation).length < DEKAT: m = m if q > 1 else l.lerp(m, ease(q))
            elif not isinstance(di[0], str) and (lama := jatuh(l, m)):      # jatuh sambil berputar, memantul sekali, lalu diam
                z = (t - kapan) / lama; h = (t - kapan - lama) / .28; a, b = l.translation, m.translation; c = a.lerp(b, .72)
                if z < 1: m = M.LocRotScale((a.x + (c.x - a.x) * z, a.y + (c.y - a.y) * z, a.z + (b.z - a.z) * z * z), l.to_quaternion().slerp(m.to_quaternion(), z) @ RY(330 * z).to_quaternion(), None)
                elif h < 1: m = M.Translation(c.lerp(b, h) + V((0, 0, .34 * sin(pi * h)))) @ m.to_3x3().to_4x4() @ RY(330 + 30 * h).to_4x4()
        o.matrix_world = m


def anggota(t):
    ob = bpy.data.objects; hip = V((0, 0, 2.3))
    for nm in ("dika", "rafi"):
        g = sikap(nm, t); r, b, h = ob[nm], ob[nm + "_body"], ob[nm + "_head"]; r.location = (g["x"], g["y"], g["z"]); r.rotation_quaternion = RZ(g["kaki"]).to_quaternion()
        for d in "RL" * (not TURUN): l = ob[f"{nm}_leg{d}"]; l.rotation_mode = "QUATERNION"; l.rotation_quaternion = RX(g["kaki" + d]).to_quaternion()
        b.rotation_quaternion = g["m"].to_quaternion(); b.location = hip - g["m"] @ hip
        h.rotation_quaternion = (RZ(g["turn"]) @ RY(g["tilt"] + g["br"]) @ RX(-g["nod"] - 4.5 * g["talk"])).to_quaternion()
        if not TURUN: ob["bayang_" + nm].location = (g["x"], g["y"] - .05, .06 if A.TABLE else .002)
        for z, d in ((1, "R"), (-1, "L")): set_arm(nm, z, g[d][:4]); PUTAR[nm, d] = Quaternion(g[d][4]).normalized().to_matrix().to_4x4()
    bpy.context.view_layer.update()


def tubuh(t):
    anggota(t); ob = bpy.data.objects; ob["dika_hat"].matrix_world = ob["dika_skull"].matrix_world @ A.REST; taruh(t)


def pose(t):
    tubuh(t); ob = bpy.data.objects; r = ob["bukudepan"]; r.scale, r.location = (1, 1, 1), (BK, 0, 0)
    for o in A.TABLE: o.hide_render = True
    B, N = SH["buku"], SH["nomor"]; q = [(t - a) / d for a, d in ((B + .15, .75), (B + .72, .75), (N + .25, .8), (SH["rasul"] - .4, .9)) if 0 < (t - a) / d < 1]
    A.balik(ob["halaman"], q[0] if q else 0); ob["halaman"].data.update_tag(); kamera(t); bpy.context.view_layer.update()


# ------------------------------------------------------------ benda siap pakai, dipanggil di dalam benda()
def kotak(nama, ukuran, warna, warna_gelap=None):
    """Kotak; titik nolnya di tengah alas."""
    p = K.piv(nama); A.box((0, 0, ukuran[2] / 2), ukuran, K.mat(warna, warna_gelap), .025, p); return p


def sisi(nama, letak):
    """Benda ini dipegang dari sisinya. letak = (setengah lebar, maju, tinggi) tempat telapak, dihitung dari titik nol bendanya. Kotak (.8, .5, .6): (.4, 0, .3)."""
    bpy.data.objects[nama]["sisi"] = list(letak)


def piring(nama, warna="#F6F0E2", warna_gelap="#D8CCB4"):
    p = K.piv(nama); K.loft([(0, 0, a, r, r) for a, r in ((0, .40), (.02, .55), (.05, .62), (.12, .86), (.145, .87), (.13, .80), (.075, .60), (.07, .3))], p, K.mat(warna, warna_gelap), n=40, line=.026); return p


def kurma(nama):
    """Kurma. Titik nolnya di bawah."""
    p = K.piv(nama); K.ball((.30, .16, .16), (0, 0, .16), p, K.mat("#8A4B2A", "#5E2F1B"), line=.022); return p


def pisang_goreng(nama):
    """Pisang goreng: melengkung, berbalut tepung keemasan. Titik nolnya di bawah."""
    p = K.piv(nama); k = [K.capsule((x0, y0, .15), (x1, y1, .15), .15, .15) for x0, y0, x1, y1 in ((-.34, .10, -.13, 0), (-.13, 0, .13, 0), (.13, 0, .34, .10))]
    v, f = K.join(k); K.mesh(v, f, p, K.mat("#D99A45", "#B4702A"), remesh=.035, sub=0, line=.022); return p


def pisang(nama, kupas=False, sisa=1):
    """Pisang berkulit kuning, melengkung ke atas. kupas=True: kulitnya sudah terbuka di separuh atas; sisa = bagian daging yang belum digigit (1 utuh, .6, .25).
    Titik nolnya di bawah. Di tangan berdiri dengan tangkai di atas; ganti utuh -> kupas -> digigit dengan benda terpisah di LETAK."""
    p = K.piv(nama); R, W = .74, rad(48); kulit = K.mat("#F6C42C", "#D08F1E"); daging = K.mat("#FFF1C6", "#E8CC8C")
    titik = lambda a, d=0: V(((R - d) * sin(a), 0, R + .17 - (R - d) * cos(a)))
    def tabung(r, bahan, n=10, line=.024):                         # r = [(sudut, jari-jari)]
        v, f = [], []
        for a, j in r: q = titik(a); k = V((-sin(a), 0, cos(a))); v += [q + k * j * cos(2 * pi * i / n) + V((0, 1, 0)) * j * sin(2 * pi * i / n) for i in range(n)]
        for m in range(len(r) - 1): f += [(m * n + i, m * n + (i + 1) % n, (m + 1) * n + (i + 1) % n, (m + 1) * n + i) for i in range(n)]
        K.mesh(v, f + [tuple(range(n)), tuple(range(len(v) - n, len(v)))], p, bahan, line=line)
    tebal = lambda u: .17 * (1 - abs(u) ** 3.2 * .62)              # u dari -1 (pucuk bawah) sampai 1 (tangkai)
    atas = 1 if not kupas else .05
    tabung([(W * u, tebal(u)) for u in [-1 + (atas + 1) * i / 12 for i in range(13)]], kulit)
    tabung([(-W * 1.10, .035), (-W * 1.07, .052), (-W * .97, .068)], K.mat("#4A3524", "#33241A"), line=.016)
    if not kupas: tabung([(W * .97, .068), (W * 1.14, .05), (W * 1.30, .055), (W * 1.33, .045)], K.mat("#9C8A36", "#6F6428"), line=.018)
    else:
        u1 = .05 + .92 * sisa; tabung([(W * u, tebal(u) * .84 * c) for u, c in [(-.05 + (u1 + .05) * i / 8, 1) for i in range(8)] + [(u1, .9), (u1 + .04, .62 if sisa == 1 else .8)]], daging, line=.02)
        a0 = W * .05; q0 = titik(a0); naik = V((cos(a0), 0, sin(a0))); luar0 = V((-sin(a0), 0, cos(a0)))
        for i in range(4):                                         # empat helai kulit menjuntai
            h = pi / 4 + i * pi / 2; ke = luar0 * cos(h) + V((0, 1, 0)) * sin(h); sisi = ke.cross(naik)
            for dalam, bahan in ((0, kulit), (.022, K.mat("#FBE7A6", "#DDBB6A"))):
                K.sheet(lambda u, v, ke=ke, sisi=sisi, dalam=dalam: q0 + ke * (.13 + .30 * sin(v * pi * .62)) + naik * (.16 * sin(v * pi) - .30 * v * v + dalam) + sisi * ((u - .5) * .24 * (1 - v ** 2.2)), 3, 8, p, bahan, thick=.02, line=.016 if not dalam else 0)
    p["genggam"] = [0, -1, 0, 0, 1, 0, 0, .16, 0, 0, 1, -.17]; return p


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
