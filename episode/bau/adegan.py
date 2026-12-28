"""Adegan 3D episode "Bau apaan, nih?": gerak tubuh, langkah, sikat gigi, kamera, buku. Dijalankan lewat buat.py.
GERAK: per shot, per karakter: nilai saat shot dimulai, lalu perubahan di tengah shot (jeda dari awal shot, lama, nama, nilai).
Rumah ada di kiri layar, pagar di kanan. Dika menghadap Rafi = yaw positif, Rafi menghadap Dika = yaw negatif. kR kL: kaki terangkat ke depan (+) atau ke belakang (-), derajat.
Tangan yang menyentuh sesuatu ditulis sebagai titik tujuan, W(...) = titik di ruangan, B(...) = titik terhadap badan; sikunya dihitung sendiri."""
import bpy, sys, os, time
from math import sin, cos, pi, radians as rad, exp, acos
H = os.path.dirname(os.path.abspath(__file__)); MESIN = next(p for p in (H + "/../mesin", H + "/../../skill/fiqh-in-motion/template/mesin") if os.path.isdir(p)); sys.path[:0] = [H, MESIN]
from mathutils import Vector as V, Matrix as M
import teras as S
S.pasang()
import ruang as A, gaya as G, waktu as T, karakter as K
from ruang import P, BK, RX, RY, RZ, ease, track, set_arm
FPS = 30; X = S.X
SH = {n: t for n, t, _ in T.SHOTS}
beats = {c: [T.T[k] + w[1] for k in T.T if k[0] == c for w in T.W[k]["words"]] for c in "dr"}
W = lambda at, h=(0, .2, -1), n=(0, 0, -1): ("W", tuple(at), h, n)
B = lambda at, h, n: ("B", tuple(at), h, n)
P.update(simak_kanan=((.25, .28, -.92), (-.66, .55, -.52), (-.70, .05, -.72), (0, -1, 0)), simak_kiri=((.25, .12, -.95), (-.68, .48, -.52), (-.70, 0, -.72), (0, -1, 0)),
         ayun_depan=((.22, .42, -.88), (.10, .62, -.70), (.02, .55, -.80), (-1, .25, 0)), ayun_belakang=((.25, -.40, -.88), (.12, -.05, -1), (.05, .1, -1), (-1, .2, 0)),
         stop=((.34, .62, -.60), (.08, .90, .40), (.05, .30, .95), (0, 1, -.15)),                      # telapak ke depan: berhenti
         nempel=((.62, -.35, -.70), (.45, -.30, -.85), (.5, -.35, -.8), (.2, -.9, .2)),                 # tangan menempel ke tiang di belakang
         arah=((.75, .30, -.30), (.92, .30, .22), (.92, .25, .28), (-.1, .6, .75)),                     # menunjuk jalan ke luar pagar
         ajak=((.40, .45, -.75), (.55, .75, .10), (.60, .75, .15), (-.1, .45, .9)), kaget=((.70, .25, -.45), (.60, .45, .65), (.55, .30, .80), (0, .9, .2)))
HIDUNG = B((.02, 1.24, 5.00), (-.60, -.15, .55), (0, -1, .1))     # menutup hidung
EMBUS = B((.03, 1.50, 5.02), (-.55, .10, .75), (0, -1, .15))      # telapak di depan mulut, meniup lalu mencium napas sendiri
SIKAT = B((.74, 1.36, 4.86), (-.45, .35, .75), (-.35, -.85, .2))   # tangan memegang sikat gigi di depan mulut
hd = SH["hadis"]; f2 = [a - hd for _, a, _ in T.phrases("n2")]
AWAL = dict(x=0, y=0, z=0, R="rest", L="rest", lean=0, nod=0, yaw=0, turn=0, tilt=0, ayun=0, irama=1.1, kR=0, kL=0)
def ubah(mulai, lama, **k): return [(mulai, lama, n, v) for n, v in k.items()]
def langkah(mulai, x, ke, n, lama=.42, jeda=.55, **k):
    """n langkah dari x sampai ke; kakinya bergantian maju lalu kembali."""
    r = []
    for i in range(n):
        a = mulai + i * jeda; r += ubah(a, lama, x=x + (ke - x) * (i + 1) / n, **k); c = "kR" if i % 2 else "kL"; r += ubah(a, lama * .5, **{c: 24 if ke > x or k.get("mundur") else 24}) + ubah(a + lama * .55, lama * .45, **{c: 0})
    return [q for q in r if q[2] != "mundur"]
mj = SH["maju"]; aj = T.phrases("d2")[1][1] - mj; TT = SH["tutup"]
PX0, MENTOK = .35, -3.78                                      # Dika berhenti di sini; Rafi mentok di tiang pagar
PUNDAK = W((.94, .10, 4.22), (.90, -.05, -.25), (-.25, .10, -.95))
GERAK = {
 "dika": {
  "bau": (dict(x=X, yaw=-22, turn=-30, nod=-10, tilt=-8), ubah(.30, .12, nod=-14) + ubah(.45, .12, nod=-8) + ubah(.72, .35, turn=28, tilt=8, yaw=10) + ubah(1.10, .12, nod=-14) + ubah(1.25, .12, nod=-6) + ubah(1.5, .4, R="shrug", L="shrug", turn=20, nod=0)),
  "rafi1": (dict(x=1.55, yaw=30, turn=10, nod=2), ubah(.4, .5, tilt=8)),
  "maju": (dict(x=1.75, yaw=48, turn=0, nod=2, tilt=4), ubah(.15, .35, R="open", nod=-3) + langkah(.45, 1.75, 1.1, 2) + ubah(aj - .15, .35, R="ajak", L="ayun_belakang", nod=3, tilt=-4) + langkah(aj + .05, 1.1, PX0, 2)),
  "stop": (dict(x=PX0, yaw=50, turn=0, nod=2, tilt=4, R="ajak"), ubah(.45, .3, lean=-6, nod=-6, R="kaget", L="kaget") + ubah(1.5, .5, lean=0, nod=4, tilt=12, R="rest", L="rest")),
  "rasul": (dict(x=2.0, R="simak_kanan", L="simak_kiri", yaw=16, turn=8, nod=11, tilt=5, lean=3), []),
  "hadis": (dict(x=2.0, R="simak_kanan", L="simak_kiri", yaw=16, turn=8, nod=11, tilt=5, lean=3),
            ubah(f2[0] + .2, .5, yaw=74, turn=52, nod=15, R="rest", L="rest", lean=5) + ubah(f2[1] + .5, .5, yaw=14, turn=6, nod=6, lean=0)
            + ubah(f2[2] - .1, .4, R=EMBUS, nod=6, tilt=0) + ubah(f2[2] + .5, .2, nod=12) + ubah(f2[2] + .9, .3, nod=0)
            + ubah(f2[3] - .05, .22, lean=-9, nod=-12, R="kaget", L="kaget") + ubah(f2[3] + .75, .4, lean=0, nod=8)
            + ubah(f2[4] - .1, .5, yaw=34, turn=14, nod=4, R="rest", L="chest", tilt=6) + ubah(f2[4] + .55, .2, nod=16) + ubah(f2[4] + .8, .25, nod=2)
            + ubah(f2[5] - .1, .5, yaw=-150, turn=0, tilt=0, L="rest") + ubah(f2[5] + .2, 2.0, x=S.PX - .1, y=S.TB + .7, ayun=17, irama=1.7) + ubah(f2[5] + 2.0, .2, ayun=0)),
  "sikat": (dict(x=.12, y=S.TB - 1.35, yaw=-8, turn=-8, nod=-3, tilt=-6, R=SIKAT, L="rest"), ubah(1.6, .6, tilt=7, turn=10) + ubah(3.4, .6, tilt=-7, turn=-12) + ubah(5.2, .5, tilt=5, turn=0)),
  "gimana": (dict(x=2.7, y=-1.2, yaw=40, turn=4, nod=2, ayun=14, irama=1.5), ubah(0, .75, x=1.45, y=0) + ubah(.62, .15, ayun=0) + ubah(.75, .4, R="open", L="open", nod=-7, tilt=5)),
  "lega": (dict(x=1.6, yaw=46, turn=0, nod=-3, tilt=5), ubah(1.0, .4, R="chest", tilt=9, nod=5)),
  "berangkat": (dict(x=1.6, yaw=46, turn=0, nod=0, tilt=4), ubah(.55, .25, nod=13) + ubah(.8, .25, nod=1) + ubah(.95, .4, yaw=64, turn=-8, ayun=16, irama=1.2) + ubah(.95, 2.4, x=.85)),
  "lagi": (dict(x=.95, yaw=62, turn=-22, nod=0, tilt=4), ubah(.2, .35, R="ajak", nod=-5, tilt=-6) + ubah(1.5, .4, L="chest", nod=3, tilt=6)),
  "tutup": (dict(x=.75, y=.1, yaw=64, turn=-14, nod=1, ayun=17, irama=1.15), ubah(0, 3.6, x=-1.35))},
 "rafi": {
  "bau": (dict(x=-X, yaw=-24, turn=-8, nod=2, tilt=-4, L="rest"), ubah(.55, .35, R=HIDUNG) + ubah(.9, .3, lean=-7, nod=-4, turn=-2, tilt=4)),
  "rafi1": (dict(x=-X, yaw=-26, turn=-6, R=HIDUNG, lean=-5), langkah(.55, -X, -2.35, 1) + ubah(.35, .3, nod=6, tilt=-6) + ubah(1.3, .4, nod=0, tilt=4)),
  "maju": (dict(x=-2.1, yaw=-44, turn=0, R=HIDUNG, lean=-5, nod=0), langkah(.62, -2.1, -2.95, 2) + langkah(aj + .22, -2.95, MENTOK, 2) + ubah(aj + 1.25, .15, lean=-9, nod=-9, L="nempel") + ubah(aj + 1.45, .3, nod=0)),
  "stop": (dict(x=MENTOK, yaw=-46, turn=4, R=HIDUNG, L="nempel", lean=-8, nod=-2), ubah(.2, .3, R="stop", nod=3) + ubah(1.45, .3, nod=9) + ubah(1.8, .3, nod=1)),
  "rasul": (dict(x=-2.35, lean=3, nod=10, yaw=-14, tilt=-4), []),
  "hadis": (dict(x=-2.35, lean=3, nod=10, yaw=-14, tilt=-4),
            ubah(f2[0] + .5, .4, turn=-14, nod=4) + ubah(f2[2], .5, turn=-20, tilt=-7, nod=6) + ubah(f2[3], .3, nod=-2, lean=-2, tilt=2) + ubah(f2[4] - .1, .5, lean=0, nod=5, turn=-12, R="open", yaw=-24) + ubah(f2[4] + 1.2, .4, R="rest") + ubah(f2[5] + .3, .6, yaw=-70, turn=-28, nod=2)),
  "sikat": (dict(x=-2.85, y=-2.6, yaw=-112, turn=-24, nod=-2, tilt=-4, R="rest", L="rest"), ubah(1.8, .5, tilt=6, nod=5) + ubah(3.6, .5, tilt=-5, nod=0, yaw=-100)),
  "gimana": (dict(x=-X, yaw=-48, turn=0, nod=2), ubah(T.phrases("d3")[0][2] - SH["gimana"], .85, lean=17, x=-1.5, nod=-6, kR=12, R="nempel", L="nempel")),
  "lega": (dict(x=-1.35, yaw=-52, turn=0, nod=2, lean=8), ubah(.15, .5, x=-1.12, R=PUNDAK, nod=8, lean=5) + ubah(.8, .3, nod=0, tilt=-6)),
  "berangkat": (dict(x=-1.12, yaw=-20, turn=-20, nod=2, tilt=-4), ubah(.12, .4, L="arah", yaw=22, turn=-46) + ubah(.75, .4, yaw=60, turn=-34, ayun=14, irama=1.2) + ubah(.75, 2.4, x=-1.9)),
  "lagi": (dict(x=-1.8, yaw=38, turn=-46, nod=2, ayun=12, irama=1.1), ubah(0, .8, x=-2.05) + ubah(.8, .2, ayun=0) + ubah(1.55, .35, yaw=-40, turn=0, nod=-8, lean=-8, R=HIDUNG) + langkah(1.75, -2.05, -3.05, 2, .34, .42)),
  "tutup": (dict(x=-2.65, y=.35, yaw=64, turn=-6, nod=2, ayun=15, irama=1.0), ubah(0, 3.6, x=-4.1) + ubah(.8, .5, turn=-40, tilt=-5) + ubah(2.0, .5, turn=-4, tilt=0))}}
for c in GERAK:                                              # shot buku memakai sikap shot sesudahnya
    for n in ("buku", "nomor"): GERAK[c][n] = GERAK[c]["rasul"]

# kamera: (lokasi, sasaran, lebar, roll, fstop) awal -> akhir
C = {
 "bau": (((.4, 23, 7.2), (0, 0, 5.4), 8.8, -1.5, .5), ((.4, 23, 7.2), (0, 0, 5.4), 8.2, 0, .5)),
 "rafi1": (((-1.4, 18, 5.8), (-X - .1, 0, 5.75), 6.2, -1.0, .4), ((-1.8, 18, 5.8), (-X - .25, 0, 5.75), 5.8, -1.8, .4)),
 "maju": (((-.4, 23, 7.0), (-.3, 0, 5.1), 8.6, 1, .5), ((-1.4, 23, 7.0), (-1.95, 0, 5.1), 8.6, 0, .5)),
 "stop": (((-1.6, 22, 6.6), (-1.75, 0, 5.2), 8.5, 0, .45), ((-1.7, 22, 6.6), (-1.75, 0, 5.2), 8.2, -.8, .45)),
 "buku": (((BK + 1.6, 11, 10.5), (BK, 0, 2.5), 6.6, 2.5, .8), ((BK + .5, 11, 9.6), (BK, 0, 2.2), 5.5, 0, .8)),
 "nomor": (((BK - .9, 10, 11), (BK, 0, 2.35), 5.3, -2.5, .8), ((BK - .2, 10, 11), (BK, 0, 2.15), 4.7, -1, .8)),
 "rasul": (((.2, 24, 8.4), (-.05, 0, 5.4), 8.0, 0, .9), ((.2, 24, 8.2), (-.05, 0, 5.5), 8.3, 0, .9)),
 "sikat": (((-1.3, 23, 6.6), (-.95, -4, 4.4), 7.9, 0, .6), ((-1.2, 23, 6.4), (-.85, -4, 4.5), 7.2, .8, .6)),
 "gimana": (((.3, 22, 6.4), (0, 0, 5.3), 8.0, 1, .45), ((.3, 22, 6.4), (0, 0, 5.3), 7.2, 0, .45)),
 "lega": (((-.4, 19, 5.9), (.05, 0, 5.4), 6.8, -1, .4), ((-.4, 19, 5.9), (.05, 0, 5.4), 6.4, 0, .4)),
 "berangkat": (((-.8, 23, 6.8), (-.5, 0, 5.1), 8.2, 0, .5), ((-.9, 23, 6.8), (-1.0, 0, 5.1), 8.5, 0, .5)),
 "lagi": (((-1.0, 23, 6.8), (-1.1, 0, 5.1), 8.0, 0, .5), ((-1.0, 23, 6.8), (-1.3, 0, 5.1), 8.3, 1, .5)),
 "tutup": (((-1.2, 23, 7.4), (-1.3, 0, 5.2), 8.9, 0, .5), ((-1.6, 23, 7.4), (-2.4, 0, 5.3), 9.2, 0, .5))}
HK = [(hd, .01, ((.2, 24, 8.2), (-.05, 0, 5.5), 8.3, 0, .9)), (hd + f2[2] - .1, .8, ((.3, 23, 8.2), (.05, 0, 5.6), 8.0, 1, .9)), (hd + f2[4] - .1, .8, ((.2, 23, 8.4), (0, 0, 5.6), 8.2, -.5, .9)), (hd + f2[5] - .1, .8, ((.3, 24, 8.2), (.4, 0, 5.5), 8.5, 0, .9))]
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
    G.cam(V(v[:3]), V(v[3:6]), v[6], v[7], fokus=(BK, .4, 1.6) if s in ("buku", "nomor") else (v[0], S.TB + .4 if s == "sikat" else .5, v[5]))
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


def tubuh(t):
    ob = bpy.data.objects; s = shot(t)[0]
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
    di = s == "sikat"                                        # sikat gigi, busa, dan sandal di keset hanya saat Dika di dalam
    for n in ("dika_sikat", "dika_busa", "dika_gelembung0", "dika_gelembung1", "dika_gelembung2", "sandal_dikaL", "sandal_dikaR"):
        for c in ob[n].children: c.hide_render = not di
    if di:
        u = t - SH[s]; g = .13 * sin(u * 17) * (1 if u % 2.6 < 2.1 else 0); k = ob["dika_skull"].matrix_world
        p = k.inverted() @ (ob["dika_handR"].matrix_world @ GRIP); ob["dika_sikat"].matrix_world = k @ M.LocRotScale(V((p.x + g, 1.12, -.60)), (RZ(180) @ RY(4)).to_quaternion(), None)
        for i in range(3): q = (u * .42 + i * .34) % 1; ob[f"dika_gelembung{i}"].matrix_world = M.LocRotScale(k @ V((-.35 + .4 * i + .12 * sin(u * 2 + i), .95, -.5 + 2.2 * q)), None, (min(1, q * 5) * (1 if q < .92 else .01),) * 3)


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
