"""Adegan 3D episode "Siapa yang naruh?": gerak tubuh, langkah, dahan berduri, bungkusan, kamera, buku. Dijalankan lewat buat.py.
GERAK: per shot, per karakter: nilai saat shot dimulai, lalu perubahan di tengah shot (jeda dari awal shot, lama, nama, nilai).
Berangkat = ke kiri layar (yaw negatif), pulang = ke kanan layar (yaw positif). kR kL: kaki terangkat ke depan (+) atau ke belakang (-), derajat.
Tangan yang menyentuh sesuatu ditulis sebagai titik tujuan, W(...) = titik di ruangan, B(...) = titik terhadap badan; sikunya dihitung sendiri."""
import bpy, sys, os, time
from math import sin, cos, pi, radians as rad, exp, acos
H = os.path.dirname(os.path.abspath(__file__)); MESIN = next(p for p in (H + "/../mesin", H + "/../../skill/fiqh-in-motion/template/mesin") if os.path.isdir(p)); sys.path[:0] = [H, MESIN]
from mathutils import Vector as V, Matrix as M
import jalan as S
S.pasang()
import ruang as A, gaya as G, waktu as T, karakter as K
from ruang import P, BK, RX, RY, RZ, ease, track, set_arm
FPS = 30; X = S.X
SH = {n: t for n, t, _ in T.SHOTS}
beats = {c: [T.T[k] + w[1] for k in T.T if k[0] == c for w in T.W[k]["words"]] for c in "dr"}
W = lambda at, h=(0, .2, -1), n=(0, 0, -1): ("W", tuple(at), h, n)
B = lambda at, h, n: ("B", tuple(at), h, n)
P.update(simak_kanan=((.25, .28, -.92), (-.66, .55, -.52), (-.70, .05, -.72), (0, -1, 0)), simak_kiri=((.25, .12, -.95), (-.68, .48, -.52), (-.70, 0, -.72), (0, -1, 0)),
         pinggang=((.80, -.28, -.55), (-.62, .42, -.60), (-.70, .45, -.45), (-.45, -.75, -.3)),          # berkacak pinggang
         imbang=((.85, .10, -.30), (.95, .15, .10), (.95, .2, .05), (0, .1, 1)),                        # menjaga keseimbangan
         oleng=((.80, .30, .10), (.75, .30, .60), (.70, .35, .60), (0, .8, .4)),
         sekitar=((.50, .42, -.70), (.62, .62, .42), (.70, .50, .50), (-.1, .5, .85)),                  # menunjukkan keadaan sekitar
         ayun_depan=((.22, .42, -.88), (.10, .62, -.70), (.02, .55, -.80), (-1, .25, 0)), ayun_belakang=((.25, -.40, -.88), (.12, -.05, -1), (.05, .1, -1), (-1, .2, 0)),
         jinjing=((.24, .12, -.96), (.16, .40, -.90), (.06, .10, -1), (-1, .1, 0)))
hd = SH["hadis"]; f2 = [a - hd for _, a, _ in T.phrases("n2")]
PANGKAL = V((-1.3, 1.25, .15))                                # pangkal dahan di aspal, di sisi Rafi; ujungnya di depan kaki Dika
RUMPUT = V((-1.55, -3.05, .36))                               # tempat baru: rumput di bawah pohon
RANTING, RANTING2 = V((.35, .75, .09)), V((.55, -3.05, .34))
PEGANG = W(PANGKAL + V((.25, 0, .16)), (.35, .25, -.9), (-.3, -.3, -.9))
SANDAR = B((.28, 1.22, 2.80), (-.10, .75, -.60), (-1, .1, .1))      # pangkal dahan dipegang, ujungnya masih di aspal
ANGKAT = B((.28, 1.28, 3.25), (-.15, .95, .10), (-1, .1, .2))     # dahan dipegang di depan badan, jauh dari baju
diri = dict(R="rest", L="rest", lean=0, kR=0, kL=0)
AWAL = dict(x=0, y=0, z=0, R="rest", L="rest", lean=0, nod=0, yaw=0, turn=0, tilt=0, ayun=0, irama=1.1, kR=0, kL=0)
jongkok = dict(lean=62, nod=-22, z=-.32, kR=34, kL=-26)
def ubah(mulai, lama, **k): return [(mulai, lama, n, v) for n, v in k.items()]
d1 = T.T["d1"]; mundur = T.T["r2"] - SH["ambil"]; takut = T.phrases("d3")[1][1] - SH["jaga"]
GERAK = {
 "dika": {
  "sandung": (dict(x=.15, y=.7, yaw=-58, turn=20, nod=2, R="ayun_belakang", L="ayun_depan", ayun=18, irama=1.6),
              ubah(0, .42, x=1.25) + ubah(.32, .26, ayun=0, lean=27, kL=-34, R="oleng", L="oleng", nod=-10, tilt=8) + ubah(1.1, .4, lean=6, kL=0, R="imbang", L="imbang", nod=8, tilt=0) + ubah(1.55, .4, R="pinggang", L="pinggang", lean=0, nod=15, yaw=-20, turn=16)),
  "rafi1": (dict(x=9), []),
  "dika1": (dict(x=X, R="pinggang", L="pinggang", yaw=-8, turn=-34, nod=-2, tilt=-5, lean=3), ubah(.55, .3, turn=36, tilt=6) + ubah(1.15, .3, turn=-20, tilt=-6)),
  "ambil": (dict(x=2.35, y=.35, R="pinggang", L="pinggang", yaw=-42, turn=-34, nod=-3, tilt=-4), ubah(.6, .4, turn=4) + ubah(mundur + 1.2, .5, yaw=20, turn=22, nod=14, tilt=6)),
  "rasul": (dict(x=2.25, y=.2, R="simak_kanan", L="simak_kiri", yaw=26, turn=14, nod=13, tilt=5, lean=3), []),
  "hadis": (dict(x=2.25, y=.2, R="simak_kanan", L="simak_kiri", yaw=26, turn=14, nod=13, tilt=5, lean=3),
            ubah(f2[1], .5, turn=24, nod=6) + ubah(f2[2], .5, turn=12, nod=15) + ubah(f2[3] - .8, .4, x=2.45, lean=-3) + ubah(f2[3], .5, nod=2, R="rest", L="rest", turn=20) + ubah(f2[4] - .2, .6, lean=0) + ubah(f2[4] - .2, .6, yaw=78, turn=34, nod=4, tilt=3) + ubah(f2[5], .5, yaw=8, turn=20, nod=4, tilt=8, R="chest", L="rest")),
  "lanjut": (dict(x=1.35, y=.7, yaw=-20, turn=14, nod=16, tilt=4), ubah(2.0, .5, yaw=-62, turn=30, nod=0, ayun=16, irama=1.0, L="ayun_depan", R="ayun_belakang") + ubah(2.0, 3.4, x=2.7)),
  "pulang": (dict(x=2.5, y=.9, yaw=58, turn=-12, nod=12, R="imbang", L="imbang", lean=-6), ubah(0, 1.5, x=1.75) + ubah(.15, .5, kR=62) + ubah(1.0, .4, kR=0) + ubah(1.35, .5, kL=66) + ubah(1.9, 9, x=1.55)),
  "jaga": (dict(x=1.6, y=.9, yaw=52, turn=-22, nod=4, tilt=5, R="imbang", L="imbang", lean=-6, kL=66), ubah(takut - .1, .4, nod=-14, turn=6, tilt=-5) + ubah(takut + .9, .4, nod=3, turn=-24, tilt=4)),
  "tutup": (dict(x=2.45, y=.25, yaw=-300, nod=14),
            ubah(.2, .5, lean=62, nod=-20, z=-.32, kR=-26, kL=34, R=W(RANTING + V((.25, 0, .14)), (-.3, .2, -.9), (.3, -.3, -.9))) + ubah(.95, .4, lean=8, nod=8, z=0, kR=0, kL=0, yaw=-225, ayun=16, irama=1.6, R=B((.25, 1.2, 3.0), (-.1, .9, -.2), (-1, .1, .2)))
            + ubah(1.0, .7, x=1.75, y=-1.35) + ubah(1.6, .1, ayun=0) + ubah(1.6, .4, lean=54, nod=-14, z=-.26, kR=24, kL=-20, R=W(RANTING2 + V((.25, .1, .16)), (-.1, -.4, -.9), (0, .4, -.9))) + ubah(2.3, .5, lean=0, nod=4, z=0, kR=0, kL=0, yaw=-335, turn=-12, R="rest"))},
 "rafi": {
  "sandung": (dict(x=-2.75, y=.2, yaw=-52, turn=16, R="ayun_depan", L="ayun_belakang", ayun=15, irama=1.4), ubah(0, .9, x=-1.95) + ubah(.6, .3, ayun=0, R="rest", L="rest") + ubah(.6, .3, nod=6, turn=0, tilt=-5)),
  "rafi1": (dict(x=-X, L="sekitar", yaw=-6, turn=-16, tilt=-7, nod=-7), ubah(.4, .16, nod=5, lean=5) + ubah(.6, .16, nod=-4, lean=1) + ubah(.8, .16, nod=5, lean=5) + ubah(1.0, .35, nod=-3, lean=0) + ubah(1.75, .4, turn=14, nod=2)),
  "dika1": (dict(x=-9), []),
  "ambil": (dict(x=-2.65, y=.55, yaw=-62, turn=-6, nod=12, tilt=-3), ubah(mundur - .1, .6, R=PEGANG, x=-2.6, **jongkok)),
  "rasul": (dict(x=-2.35, y=.55, yaw=-50, turn=-8, R=SANDAR, nod=11, tilt=-4), []),
  "hadis": (dict(x=-2.35, y=.55, yaw=-50, turn=-8, R=SANDAR, nod=11, tilt=-4),
            ubah(f2[1], .5, turn=-16, nod=3) + ubah(f2[2], .5, turn=2, nod=15) + ubah(f2[3] - .45, .5, yaw=-126, turn=42) + ubah(f2[3], .5, R=ANGKAT, nod=2)
            + ubah(f2[4] - .55, .8, x=-2.3, y=-1.35, yaw=-142, turn=0, ayun=16) + ubah(f2[4] + .2, .1, ayun=0) + ubah(f2[4] + .2, .5, R=W(RUMPUT + V((0, 0, .16)), (.2, -.4, -.9), (-.3, .3, -.9)), lean=54, nod=-14, z=-.26, kR=28, kL=-22)
            + ubah(f2[5] - .1, .5, R="rest", lean=0, nod=4, z=0, kR=0, kL=0, yaw=-20, turn=-10, y=-.4, x=-2.2)),
  "lanjut": (dict(x=-2.1, y=.1, yaw=-48, turn=4, nod=5, tilt=-4), ubah(2.0, .5, yaw=-62, turn=16, ayun=16, irama=1.0, R="ayun_depan", L="ayun_belakang") + ubah(2.0, 3.4, x=-1.35)),
  "pulang": (dict(x=-1.75, y=.3, yaw=62, turn=-10, R="jinjing", ayun=15, irama=1.0), ubah(0, 1.0, x=-2.15) + ubah(1.0, .3, ayun=0) + ubah(1.05, .5, yaw=6, turn=-46, tilt=-6, nod=6)),
  "jaga": (dict(x=-9), []),
  "tutup": (dict(x=-2.45, y=-.2, yaw=-8, turn=-36, nod=9, tilt=-5, R="jinjing"), ubah(2.5, .3, nod=17) + ubah(2.85, .3, nod=5))}}
for c in GERAK:                                              # shot buku memakai sikap shot sesudahnya
    for n in ("buku", "nomor"): GERAK[c][n] = GERAK[c]["rasul"]

# dahan: [(detik, tempat)]; tempat = (titik pangkal, putar, tegak) | "R" = di tangan Rafi | None = tidak terlihat
JATUH = (PANGKAL, 3, 0); TARUH = (RUMPUT, 8, 0)
DAHAN = [(0, JATUH), (SH["buku"], "R"), (hd + f2[4] + .75, TARUH)]
TEGAK = [(0, 0, 42), (hd + f2[3] + .08, .5, -46), (hd + f2[4] + .2, .5, 0)]      # kemiringan dahan di tangan Rafi: positif = ujungnya turun
RT = SH["tutup"]; RANT = [(0, None), (SH["lanjut"], None), (RT, (RANTING, 25, 0)), (RT + .75, "R"), (RT + 2.05, (RANTING2, 10, 0))]
PINDAH = .15; UKUR = {"rafi": (1.3,) * 3, "dika": (1.6,) * 3}      # dahan dan ranting sedikit dibesarkan supaya terbaca di HP

# kamera: (lokasi, sasaran, lebar, roll, fstop) awal -> akhir
C = {
 "sandung": (((.5, 23, 7.2), (.1, 0, 5.3), 8.9, -2, .5), ((.5, 23, 7.2), (.05, 0, 5.3), 8.5, 0, .5)),
 "rafi1": (((-1.0, 18, 5.8), (-X + .25, 0, 5.75), 6.2, -1.0, .4), ((-1.4, 18, 5.8), (-X + .25, 0, 5.75), 5.8, -1.8, .4)),
 "dika1": (((1.2, 18, 5.8), (X, 0, 5.6), 5.9, 1.0, .33), ((1.2, 18, 5.8), (X, 0, 5.6), 5.4, 1.8, .33)),
 "ambil": (((.4, 23, 7.2), (.0, 0, 4.7), 8.9, 1, .5), ((.4, 23, 7.2), (.0, 0, 4.6), 8.6, 0, .5)),
 "buku": (((BK + 1.6, 11, 10.5), (BK, 0, 2.5), 6.6, 2.5, .8), ((BK + .5, 11, 9.6), (BK, 0, 2.2), 5.5, 0, .8)),
 "nomor": (((BK - .9, 10, 11), (BK, 0, 2.35), 5.3, -2.5, .8), ((BK - .2, 10, 11), (BK, 0, 2.15), 4.7, -1, .8)),
 "rasul": (((.3, 24, 8.6), (.15, 0, 5.3), 8.0, 0, .9), ((.3, 24, 8.2), (.15, 0, 5.5), 8.4, 0, .9)),
 "lanjut": (((.4, 23, 7.0), (.2, 0, 4.2), 8.6, 0, .5), ((.4, 23, 7.0), (.5, 0, 4.2), 8.2, 0, .5)),
 "pulang": (((.3, 23, 6.8), (0, 0, 4.7), 8.7, 1, .5), ((.3, 23, 6.8), (-.1, 0, 4.65), 8.2, 0, .5)),
 "jaga": (((1.0, 19, 5.6), (1.35, 0, 4.9), 6.9, 1, .4), ((1.0, 19, 5.6), (1.35, 0, 4.9), 6.4, 2, .4)),
 "tutup": (((.3, 23, 7.4), (0, 0, 4.9), 8.8, 0, .5), ((.3, 23, 7.4), (0, 0, 5.1), 9.0, 0, .5))}
HK = [(hd, .01, ((.3, 24, 8.2), (.15, 0, 5.5), 8.4, 0, .9)), (hd + f2[2] - .1, .8, ((.1, 23, 8.2), (0, 0, 5.6), 8.0, 1, .9)), (hd + f2[4] - .4, .8, ((.1, 23, 8.6), (0, 0, 5.6), 8.2, -.5, .9)), (hd + f2[5] - .1, .8, ((.2, 24, 8.2), (0, 0, 5.5), 8.1, 0, .9))]
flat5 = lambda c: tuple(c[0]) + tuple(c[1]) + tuple(c[2:])


def shot(t): return [s for s in T.SHOTS if t >= s[1] - 1e-6][-1]


def kamera(t):
    s, t0, _ = shot(t); i = [q[0] for q in T.SHOTS].index(s); t1 = T.SHOTS[i + 1][1] if i + 1 < len(T.SHOTS) else T.END
    if s == "hadis":
        v = flat5(HK[0][2])
        for a, d, k in HK[1:]:
            if t < a: break
            q = ease((t - a) / d); v = tuple(x + (y - x) * q for x, y in zip(v, flat5(k)))
    else:
        q = min(1, (t - t0) / max(.8, t1 - t0)); q = 1 - (1 - q) ** 2
        v = tuple(x + (y - x) * q for x, y in zip(flat5(C[s][0]), flat5(C[s][1])))
    G.cam(V(v[:3]), V(v[3:6]), v[6], v[7], fokus=(BK, .4, 1.6) if s in ("buku", "nomor") else (v[0], .5, v[5]))
    bpy.context.scene.camera.data.dof.aperture_fstop = v[8]


GRIP = V((.05, .17, -.56))


def raih(nm, s, spek, akar, badan):
    """Titik tujuan -> pose lengan (lengan atas, lengan bawah, tangan, telapak) dalam arah badan; sikunya jatuh ke luar-bawah."""
    jenis, at, h, n = spek; ke = badan.inverted(); arah = lambda v: V((v[0] * s, v[1], v[2]))
    if jenis == "W": at, h, n = ke @ V(at), (ke.to_3x3() @ V(h)).normalized(), (ke.to_3x3() @ V(n)).normalized()
    else: at, h, n = arah(at), arah(h).normalized(), arah(n).normalized()
    q = K.aim(h, n); w = at - q @ V((s * GRIP.x, GRIP.y, GRIP.z)); b = V((s * .60, 0, 3.98)); a1, a2 = .72, .77 if nm == "dika" else .93
    d = w - b; L = max(.25, min(a1 + a2 - .01, d.length)); d.normalize(); c = max(-1, min(1, (a1 * a1 + L * L - a2 * a2) / (2 * a1 * L)))
    pole = V((s * .75, -.35, -.75)); pole = (pole - d * pole.dot(d)).normalized(); u = d * c + pole * (1 - c * c) ** .5; f = (d * L - u * a1).normalized()
    return tuple(tuple(arah(v)) for v in (u, f, h, n))


def sikap(nm, t):
    s, t0, _ = shot(t); a, ub = GERAK[nm][s]; a = {**AWAL, **a}; u = t - t0; g = {}
    kunci = lambda k, f: [(0, 0, f(a[k]))] + [(p, d, f(w)) for p, d, n, w in sorted(ub, key=lambda q: q[0]) if n == k]
    for k in AWAL:
        if k not in "RL": g[k] = track(u, kunci(k, float))
    talk = sum(exp(-((t - b - .1) / .09) ** 2) for b in beats[nm[0]]); br = sin(t * 2.1 + (1 if nm == "dika" else -1))
    m = RX(-g["lean"] - 1.2 * talk) @ RY(.8 * br); hip = V((0, 0, 2.3)); f = pi * g["irama"] * u + (.6 if nm == "dika" else 1.7); a1 = g["ayun"] * sin(f)
    g.update(talk=talk, br=br, m=m, kakiR=g["kR"] + a1, kakiL=g["kL"] - a1); g["z"] -= 2.2 * (1 - cos(rad(a1)))
    akar = M.Translation((g["x"], g["y"], g["z"])) @ RZ(g["yaw"]).to_4x4()
    g["badan"] = badan = akar @ (M.Translation(hip) @ m.to_4x4() @ M.Translation(-hip))
    for k, q in (("R", 1), ("L", -1)): g[k] = track(u, kunci(k, lambda v: P[v] if isinstance(v, str) else raih(nm, q, v, akar, badan)))
    return g


def letak(di, siapa):
    """Tempat dahan atau ranting sekarang. Di tangan: pangkalnya ikut tangan kanan, ujungnya menjauh dari badan."""
    if di == "R":
        c = bpy.data.objects[siapa + "_handR"].matrix_world @ GRIP
        r = bpy.data.objects[siapa].matrix_world.to_3x3(); d = r @ V((0, 1, 0)); y = acos(max(-1, min(1, d.x))) * (1 if d.y > 0 else -1)
        return M.LocRotScale(c, (M.Rotation(y - rad(12), 3, "Z") @ RY(track(T_KINI[0], TEGAK) if siapa == "rafi" else -10)).to_quaternion(), UKUR[siapa]) @ M.Translation((-.3, 0, 0))
    at, yaw, tegak = di; return M.LocRotScale(V(at), (RZ(yaw) @ RY(-tegak)).to_quaternion(), UKUR[siapa])


T_KINI = [0]
def benda(o, daftar, siapa, t):
    i = [j for j, (a, _) in enumerate(daftar) if t >= a - 1e-6][-1]; a, di = daftar[i]
    for c in o.children: c.hide_render = di is None
    if di is None: return
    m = letak(di, siapa); q = (t - a) / PINDAH; dari = daftar[i - 1][1] if i else None
    if dari is not None and q < 1 and a not in SH.values(): m = letak(dari, siapa).lerp(m, ease(q))
    o.matrix_world = m


def tubuh(t):
    ob = bpy.data.objects; s = shot(t)[0]; T_KINI[0] = t
    for nm in ("dika", "rafi"):
        g = sikap(nm, t); r, b, h = ob[nm], ob[nm + "_body"], ob[nm + "_head"]; hip = V((0, 0, 2.3))
        r.location = (g["x"], g["y"], g["z"]); r.rotation_quaternion = RZ(g["yaw"]).to_quaternion()
        for d in "RL": l = ob[f"{nm}_leg{d}"]; l.rotation_mode = "QUATERNION"; l.rotation_quaternion = RX(g["kaki" + d]).to_quaternion()
        b.rotation_quaternion = g["m"].to_quaternion(); b.location = hip - g["m"] @ hip
        h.rotation_quaternion = (RZ(g["turn"]) @ RY(g["tilt"] + g["br"]) @ RX(-g["nod"] - 4.5 * g["talk"])).to_quaternion()
        ob["bayang_" + nm].location = (g["x"], g["y"] - .05, .002)
        set_arm(nm, 1, g["R"]); set_arm(nm, -1, g["L"])
    bpy.context.view_layer.update()
    ob["dika_hat"].matrix_world = ob["dika_skull"].matrix_world @ A.REST
    benda(ob["dika_dahan"], DAHAN, "rafi", t); benda(ob["dika_ranting"], RANT, "dika", t)
    p = ob["rafi_bungkus"]; ada = s in ("pulang", "tutup")
    for c in p.children: c.hide_render = not ada
    if ada: p.matrix_world = M.LocRotScale(ob["rafi_handR"].matrix_world @ GRIP + V((0, 0, .06)), (RZ(sikap("rafi", t)["yaw"] * .4) @ RY(3 * sin(t * 3))).to_quaternion(), None)
    for i in range(5):                                       # beberapa daun masih jatuh pelan
        q = ((t * .16 + i * .37) % 1); x = 3.6 - i * 1.75 + .5 * sin(t * 1.3 + i * 2); ob[f"dika_melayang{i}"].matrix_world = M.LocRotScale(V((x, -3.0 + .3 * (i % 3), 10.5 * (1 - q))), (RZ(80 * t + 70 * i) @ RX(50 * sin(t * 2 + i))).to_quaternion(), None)


FLIP = [(SH["buku"] + .15, .75), (SH["buku"] + .72, .75), (SH["nomor"] + .25, .8), (SH["rasul"] - .4, .9)]


def pose(t):
    tubuh(t); ob = bpy.data.objects; r = ob["bukudepan"]; r.scale, r.location = (1, 1, 1), (BK, 0, 0)          # buku hanya di shot buku dan nomor
    q = [(t - a) / d for a, d in FLIP if 0 < (t - a) / d < 1]; A.balik(ob["halaman"], q[0] if q else 0)
    ob["halaman"].data.update_tag(); kamera(t); bpy.context.view_layer.update()


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out = os.path.abspath(a[0]); os.makedirs(out, exist_ok=True); t0 = time.time(); G.siapkan(); sc = bpy.context.scene; t1 = time.time()
    if a[1] == "still": fr = [(float(q), "s%05.2f.png" % float(q)) for q in a[2].split(",")]
    else:
        fr = [(f / FPS, "%04d.png" % f) for f in range(int(T.END * FPS) + 1)]
        n = int(a[3]); L = len(fr); i = int(a[2]); fr = [q for q in fr[L * i // n:L * (i + 1) // n] if not os.path.exists(os.path.join(out, q[1]))]
        sc.render.image_settings.compression = 15
    for t, n in fr:
        pose(t); sc.render.filepath = os.path.join(out, n); bpy.ops.render.render(write_still=True)
    print("SELESAI", len(fr), "gambar; bangun", round(t1 - t0, 1), "render", round(time.time() - t1, 1), "detik")
