"""Adegan 3D episode "Satu-satu, dong!": gerak tubuh, tangan yang mengambil kurma, kurma, kamera, buku. Dijalankan lewat buat.py.
GERAK: per shot, per karakter: nilai saat shot dimulai, lalu perubahan di tengah shot (jeda dari awal shot, lama, nama, nilai).
Tangan yang menyentuh sesuatu ditulis sebagai titik tujuan, W(...) = titik di ruangan, B(...) = titik terhadap badan; sikunya dihitung sendiri."""
import bpy, sys, os, time
from math import sin, cos, pi, radians as rad, exp, acos
H = os.path.dirname(os.path.abspath(__file__)); MESIN = next(p for p in (H + "/../mesin", H + "/../../skill/fiqh-in-motion/template/mesin") if os.path.isdir(p)); sys.path[:0] = [H, MESIN]
from mathutils import Vector as V, Matrix as M
import balkon as S
S.pasang()
import ruang as A, gaya as G, waktu as T, karakter as K
from ruang import P, BK, RX, RY, RZ, ease, track, set_arm
FPS = 30; X = S.X
SH = {n: t for n, t, _ in T.SHOTS}
beats = {c: [T.T[k] + w[1] for k in T.T if k[0] == c for w in T.W[k]["words"]] for c in "dr"}
W = lambda at, h=(0, .2, -1), n=(0, 0, -1): ("W", tuple(at), h, n)
B = lambda at, h, n: ("B", tuple(at), h, n)
SINI = V((0, 0, .10))                                        # ujung jari sedikit di atas kurma
P.update(paha=((.42, .30, -.86), (-.36, .74, -.55), (-.30, .82, -.45), (0, -.45, -.9)),         # tangan di atas paha
         tahan=((.34, .52, -.70), (.12, .72, .62), (.05, .25, .95), (0, 1, -.15)),              # telapak ke depan: tunggu dulu
         tunjuk_piring=((.10, .55, -.80), (-.62, .62, -.42), (-.80, .35, -.50), (0, -.3, -1)),
         pangku=((.30, .10, -.95), (-.80, .46, -.38), (-.88, .38, -.30), (0, -.4, -.9)),         # tangan kiri di pangkuan saat tangan kanan menjangkau
         silakan=((.20, .50, -.85), (-.30, .85, .05), (-.55, .75, -.05), (0, .15, 1)))          # telapak terbuka ke arah piring
PEGANG = B((.12, 1.16, 3.42), (-.86, .30, .20), (0, .12, .97))                                 # kurma di atas jari di depan dada
PAMER = B((.55, 1.30, 3.72), (-.92, .22, .16), (0, .30, .95))                                   # dua kurma di telapak
MULUT = B((.02, 1.16, 4.92), (-.85, -.25, .32), (.1, -.15, .95))                                 # telapak ke atas, kurma di ujung jari tepat di depan mulut
TAPAK = lambda x: B((x, 1.18, 3.50), (-.62, .62, .30), (0, -.25, .95))                        # telapak ke atas di depan dada, dipakai kedua tangan
hd = SH["hadis"]; f2 = [a - hd for _, a, _ in T.phrases("n2")]
k0, k1, k2 = S.KURMA
rel = lambda k, i, s: T.T[k] + T.W[k]["words"][i][1] - SH[s]
melarang = rel("n2", 3, "hadis"); lihat = rel("r2", 2, "dua1") ; kembali = T.T["r2"] + T.end("r2") - SH["dua1"] + .15
AWAL = dict(x=0, y=-.18, R="paha", L="paha", lean=0, nod=0, yaw=0, turn=0, tilt=0)
hover = W((.06, .70, 2.98), (-.45, .3, -.85))
GERAK = {
 "dika": {
  "sambar": (dict(x=X, R=W(k0 + V((-.2, .06, .55)), (-.5, .3, -.8)), L="pangku", lean=17, yaw=40, turn=-22, nod=1, tilt=5),
             [(0, .30, "R", W((k0 + k1) / 2 + SINI, (-.5, .3, -.8))), (.46, .42, "R", PAMER), (.46, .45, "lean", 2), (.46, .5, "yaw", 14), (.46, .5, "nod", 1), (.5, .5, "turn", -4), (.9, .5, "tilt", 9)]),
  "rafi1": (dict(x=X, R=MULUT, yaw=18, nod=2), []),
  "dika1": (dict(x=X, R=PAMER, yaw=20, turn=2, nod=4, tilt=9), []),
  "dua1": (dict(x=X, L="pangku", R=PAMER, yaw=22, turn=8, tilt=6, nod=2),
           [(lihat, .45, "nod", 15), (lihat, .45, "turn", 14), (lihat, .45, "tilt", 1), (kembali, .45, "nod", 3), (kembali, .45, "lean", 16), (kembali, .45, "yaw", 38), (kembali, .45, "R", W(k1 + SINI, (-.5, .3, -.8))),
            (kembali + .72, .45, "R", PAMER), (kembali + .72, .45, "lean", 2), (kembali + .72, .45, "yaw", 20), (kembali + .8, .4, "nod", 4)]),
  "ibnu": (dict(x=X, R=PEGANG, lean=3, nod=10, yaw=14, tilt=4), []),
  "hadis": (dict(x=X, R=PEGANG, lean=3, nod=10, yaw=14, tilt=4),
            [(melarang, .35, "nod", 3), (melarang, .35, "turn", 8),
             (f2[1] - .05, .5, "R", hover), (f2[1] - .05, .5, "L", "pangku"), (f2[1] - .05, .5, "lean", 13), (f2[1] - .05, .5, "yaw", 36), (f2[1] - .05, .5, "nod", 3), (f2[1] - .05, .5, "turn", -6),
             (f2[2] + .25, .35, "R", W((.04, .68, 2.76), (-.45, .3, -.85))), (f2[2] + .85, .4, "R", hover),
             (f2[3] - .1, .45, "R", PEGANG), (f2[3] - .1, .45, "lean", 1), (f2[3] - .1, .45, "yaw", 26), (f2[3] - .1, .45, "nod", 4), (f2[3] - .1, .45, "turn", 22), (f2[3] + .1, .45, "L", "silakan"), (f2[3] + .1, .4, "tilt", 9)]),
  "makan": (dict(x=X, R=PEGANG, yaw=14, nod=4, tilt=3), [(.75, .5, "R", MULUT), (.75, .5, "nod", 8), (1.75, .5, "R", "paha"), (1.8, .4, "nod", 2), (3.0, .5, "nod", 15), (3.0, .5, "turn", 12), (3.0, .5, "yaw", 20)]),
  "izin": (dict(x=X, R="paha", L="pangku", yaw=22, turn=6, nod=14), [(.1, .45, "R", W((.16, .70, 2.86), (-.5, .3, -.8))), (.1, .45, "lean", 13), (.1, .45, "yaw", 36), (T.T["d3"] - SH["izin"] + .1, .4, "nod", -9), (T.T["d3"] - SH["izin"] + .1, .4, "turn", 24), (T.T["d3"] - SH["izin"] + .1, .4, "tilt", 10)]),
  "rafi2": (dict(x=X, L="pangku", R=W((.16, .70, 2.86), (-.5, .3, -.8)), lean=13, yaw=36, turn=24, nod=-3, tilt=10), []),
  "bagi": (dict(x=X, R=TAPAK(.10), L=TAPAK(.10), yaw=14, nod=11, lean=2),
           [(.65, .22, "R", TAPAK(.40)), (.65, .22, "L", TAPAK(.40)), (.95, .4, "nod", 2),
            (1.15, .55, "R", W((.02, 1.25, 3.34), (-.80, .30, -.45), (0, -.1, -1))), (1.15, .55, "yaw", 38), (1.15, .55, "lean", 11), (1.15, .5, "turn", 14), (1.15, .5, "tilt", 7), (1.15, .5, "nod", -4),
            (3.0, .4, "R", "paha"), (3.0, .4, "lean", 3), (3.0, .4, "yaw", 24)]),
  "tutup": (dict(x=X, R=PEGANG, yaw=14, turn=10, nod=2, tilt=6), [(.7, .5, "R", MULUT), (.7, .5, "nod", 7), (1.7, .5, "R", "paha"), (1.7, .5, "nod", 2)])},
 "rafi": {
  "sambar": (dict(x=-X, yaw=-16, turn=2, nod=2), [(.55, .4, "turn", -16), (.55, .4, "nod", 9), (1.1, .4, "nod", 0), (1.1, .4, "tilt", -5)]),
  "rafi1": (dict(x=-X, L="tahan", yaw=-14, turn=-12, tilt=-6, nod=3), []),
  "dika1": (dict(x=-X, yaw=-18), []),
  "dua1": (dict(x=-X, L="paha", R="paha", yaw=-20, turn=-10, tilt=-4, nod=2), [(.25, .45, "R", "silakan"), (.25, .45, "nod", 12), (kembali + .3, .5, "R", "paha"), (kembali + .3, .5, "nod", 5), (kembali + .75, .4, "tilt", 2)]),
  "ibnu": (dict(x=-X, lean=3, nod=10, yaw=-14, tilt=-4), []),
  "hadis": (dict(x=-X, lean=3, nod=10, yaw=-14, tilt=-4),
            [(melarang, .35, "nod", 3), (f2[1] + .1, .4, "turn", -16), (f2[1] + .1, .4, "nod", 8), (f2[2] + .3, .4, "L", "tahan"), (f2[2] + .3, .4, "nod", 4),
             (f2[3] + .1, .4, "L", "paha"), (f2[3] + .1, .4, "yaw", -24), (f2[3] + 1.0, .25, "nod", 13), (f2[3] + 1.3, .3, "nod", 2)]),
  "makan": (dict(x=-X, R=W(k2 + SINI, (.35, .35, -.85)), lean=11, yaw=-22, turn=-6, nod=13), [(.25, .5, "R", PEGANG), (.25, .5, "lean", 2), (.25, .5, "nod", 3), (1.25, .5, "R", MULUT), (1.25, .5, "nod", 8), (2.25, .5, "R", "paha"), (2.25, .5, "nod", 2)]),
  "izin": (dict(x=-X, yaw=-16, turn=-6, nod=3), [(.7, .5, "turn", -18), (.7, .5, "tilt", -5)]),
  "rafi2": (dict(x=-X, R="silakan", yaw=-16, turn=-14, tilt=-6, nod=2), [(T.T["r3"] - SH["rafi2"], .25, "nod", 13), (T.T["r3"] - SH["rafi2"] + .3, .3, "nod", 2)]),
  "bagi": (dict(x=-X, yaw=-18, turn=-14, nod=5, tilt=-3), [(1.35, .5, "L", W((-2.12, 1.14, 2.14), (.43, .78, -.46), (-.1, -.47, -.88))), (3.0, .5, "L", "paha"), (1.35, .5, "R", W((.14, 1.28, 2.98), (.75, .45, .05), (0, .1, 1))), (1.35, .5, "lean", 13), (1.35, .5, "yaw", 2), (3.0, .5, "R", PEGANG), (3.0, .5, "lean", 2), (2.95, .3, "nod", 13), (3.3, .3, "nod", 3)]),
  "tutup": (dict(x=-X, R=PEGANG, yaw=-14, turn=-10, nod=2, tilt=-4), [(.9, .5, "R", MULUT), (.9, .5, "nod", 7), (1.9, .5, "R", "paha"), (1.9, .5, "nod", 2)])}}
for c in GERAK:                                              # shot buku memakai sikap akhir shot sebelumnya
    for n in ("buku", "nomor"): GERAK[c][n] = GERAK[c]["ibnu"]

# di mana tiap kurma berada: [(detik, tempat)]; tempat = nomor di piring | (siapa, tangan, letak di tangan) | None = sudah dimakan
MK, BG, TT = SH["makan"], SH["bagi"], SH["tutup"]; KB = SH["dua1"] + kembali + .55
ISI = {
 "kurma0": [(0, 0), (.36, ("dika", "R", "tapak0")), (SH["ibnu"], ("dika", "R", 0)), (MK + 1.5, None)],
 "kurma1": [(0, 1), (.36, ("dika", "R", "tapak1")), (KB, 1), (BG, ("dika", "R", "utuh")), (BG + .68, None)],
 "kurma2": [(0, 2), (MK + .12, ("rafi", "R", 0)), (MK + 2.0, None)],
 "belah0": [(0, None), (BG + .68, ("dika", "R", "belah")), (BG + 2.45, ("rafi", "R", "terima")), (TT, ("rafi", "R", 0)), (TT + 1.5, None)],
 "belah1": [(0, None), (BG + .68, ("dika", "L", "belah")), (TT, ("dika", "R", 0)), (TT + 1.3, None)]}
GRIP = V((.05, .17, -.56))
LETAK = {0: ((.05, .17, -.58), (0, 78, 0)), "tapak0": ((.16, .20, -.24), (0, 90, 0)), "tapak1": ((.13, .21, -.54), (0, 90, 0)),
         "utuh": ((-.02, .20, -.66), (0, 0, 0)), "belah": ((.0, .20, -.50), (0, 0, 0)), "terima": ((.05, .21, -.36), (0, 90, 0))}

# kamera: (lokasi, sasaran, lebar, roll, fstop) awal -> akhir
C = {
 "sambar": (((.5, 22, 9.6), (.05, 0, 5.05), 7.9, -1.5, .5), ((.5, 22, 9.2), (.05, 0, 5.1), 7.4, 0, .5)),
 "rafi1": (((-1.0, 18, 6.2), (-X, 0, 5.35), 5.4, -1.0, .33), ((-1.4, 18, 6.2), (-X, 0, 5.35), 5.0, -1.8, .33)),
 "dika1": (((1.2, 18, 6.2), (X, 0, 5.35), 5.4, 1.0, .33), ((1.2, 18, 6.2), (X, 0, 5.35), 5.0, 1.8, .33)),
 "dua1": (((.4, 22, 9.2), (0, 0, 4.95), 7.7, 1, .5), ((.4, 22, 9.2), (0, 0, 4.85), 7.3, 0, .5)),
 "buku": (((BK + 1.6, 11, 10.5), (BK, 0, 2.5), 6.6, 2.5, .8), ((BK + .5, 11, 9.6), (BK, 0, 2.2), 5.5, 0, .8)),
 "nomor": (((BK - .9, 10, 11), (BK, 0, 2.35), 5.3, -2.5, .8), ((BK - .2, 10, 11), (BK, 0, 2.15), 4.7, -1, .8)),
 "ibnu": (((0, 24, 9.4), (0, 0, 5.75), 7.3, 0, .9), ((0, 24, 8.6), (0, 0, 6.35), 7.9, 0, .9)),
 "makan": (((.4, 22, 8.2), (0, 0, 3.95), 7.9, 0, .5), ((.4, 22, 8.2), (0, 0, 3.85), 7.4, 0, .5)),
 "izin": (((.4, 21, 9.2), (.15, 0, 4.55), 7.3, 1.0, .5), ((.4, 21, 9.2), (.1, 0, 4.45), 6.9, 0, .5)),
 "rafi2": (((-1.0, 18, 6.2), (-X, 0, 5.35), 5.5, -1, .33), ((-1.4, 18, 6.2), (-X, 0, 5.35), 5.1, -2, .33)),
 "bagi": (((.4, 22, 7.6), (.1, 0, 4.85), 7.4, 1, .5), ((.4, 22, 7.6), (0, 0, 4.75), 6.8, 0, .5)),
 "tutup": (((.3, 23, 8.0), (0, 0, 4.9), 7.8, 0, .5), ((.3, 23, 8.0), (0, 0, 5.0), 8.6, 0, .5))}
HK = [(hd, .01, ((0, 24, 8.6), (0, 0, 6.35), 7.9, 0, .9)), (hd + f2[1] - .1, .8, ((.3, 22, 9.0), (.12, 0, 6.1), 7.3, 1, .9)), (hd + f2[3] - .1, .8, ((0, 24, 8.4), (0, 0, 6.35), 7.6, 0, .9))]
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
    s, t0, _ = shot(t); a, ubah = GERAK[nm][s]; a = {**AWAL, **a}; u = t - t0; g = {}
    kunci = lambda k, f: [(0, 0, f(a[k]))] + [(p, d, f(w)) for p, d, n, w in sorted(ubah, key=lambda q: q[0]) if n == k]
    for k in AWAL:
        if k not in "RL": g[k] = track(u, kunci(k, float))
    talk = sum(exp(-((t - b - .1) / .09) ** 2) for b in beats[nm[0]]); br = sin(t * 2.1 + (1 if nm == "dika" else -1))
    m = RX(-g["lean"] - 1.2 * talk) @ RY(.8 * br); hip = V((0, 0, 2.3)); g.update(talk=talk, br=br, m=m, off=hip - m @ hip)
    akar = M.Translation((g["x"], g["y"], -S.TURUN)) @ RZ(g["yaw"] * .45).to_4x4()                      # kaki ikut berputar setengahnya, sisanya di pinggang
    g["badan"] = badan = akar @ (M.Translation(hip) @ (RZ(g["yaw"] * .55) @ m).to_4x4() @ M.Translation(-hip))
    for k, q in (("R", 1), ("L", -1)): g[k] = track(u, kunci(k, lambda v: P[v] if isinstance(v, str) else raih(nm, q, v, akar, badan)))
    return g


PINDAH = .2                                                  # lama kurma berpindah tempat (detik)


def letak(di):
    """Tempat kurma sekarang: di piring atau di tangan (tangannya sudah di posisi waktu itu)."""
    if isinstance(di, int): return M.LocRotScale(S.KURMA[di], (RZ((-14, 6, 16)[di]) @ RY(90)).to_quaternion(), (S.BESAR,) * 3)
    s = 1 if di[1] == "R" else -1; (x, y, z), (a, b, c) = LETAK[di[2]]
    return bpy.data.objects[f"{di[0]}_hand{di[1]}"].matrix_world @ M.LocRotScale(V((s * x, y, z)), (RZ(c) @ RY(s * b) @ RX(a)).to_quaternion(), (S.BESAR,) * 3)


def tubuh(t):
    ob = bpy.data.objects
    for nm in ("dika", "rafi"):
        g = sikap(nm, t); r, b, h = ob[nm], ob[nm + "_body"], ob[nm + "_head"]; hip = V((0, 0, 2.3))
        r.location = (g["x"], g["y"], -S.TURUN); r.rotation_quaternion = RZ(g["yaw"] * .45).to_quaternion()
        m = RZ(g["yaw"] * .55) @ g["m"]; b.rotation_quaternion = m.to_quaternion(); b.location = hip - m @ hip
        h.rotation_quaternion = (RZ(g["turn"]) @ RY(g["tilt"] + g["br"]) @ RX(-g["nod"] - 4.5 * g["talk"])).to_quaternion()
        set_arm(nm, 1, g["R"]); set_arm(nm, -1, g["L"])
    bpy.context.view_layer.update()
    ob["dika_hat"].matrix_world = ob["dika_skull"].matrix_world @ A.REST
    for n, daftar in ISI.items():
        o = ob["dika_" + n]; i = [j for j, (a, _) in enumerate(daftar) if t >= a - 1e-6][-1]; a, di = daftar[i]
        for c in o.children: c.hide_render = di is None
        if di is None: continue
        m = letak(di); dari = daftar[i - 1][1] if i else None; q = (t - a) / PINDAH
        if dari is not None and q < 1 and a not in SH.values(): m = letak(dari).lerp(m, ease(q))            # berpindah halus, kecuali tepat di awal shot
        o.matrix_world = m


FLIP = [(SH["buku"] + .15, .75), (SH["buku"] + .72, .75), (SH["nomor"] + .25, .8), (SH["ibnu"] - .4, .9)]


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
