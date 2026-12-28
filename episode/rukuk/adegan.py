"""Adegan 3D episode "Buruan, udah rukuk!": gerak tubuh, langkah kaki, sandal, kamera, buku. Dijalankan lewat buat.py.
GERAK: per shot, per karakter: nilai saat shot dimulai, lalu perubahan di tengah shot (jeda dari awal shot, lama, nilai)."""
import bpy, sys, os, time
from math import sin, cos, pi, radians as rad, exp
H = os.path.dirname(os.path.abspath(__file__)); MESIN = next(p for p in (H + "/../mesin", H + "/../../skill/fiqh-in-motion/template/mesin") if os.path.isdir(p)); sys.path[:0] = [H, MESIN]
from mathutils import Vector as V, Matrix as M
import ruang as A, gaya as G, waktu as T, serambi as S
from ruang import P, X, BK, TABLE, RX, RY, RZ, ease, track, set_arm
S.pasang(); FPS = 30
SH = {n: t for n, t, _ in T.SHOTS}
beats = {c: [T.T[k] + w[1] for k in T.T if k[0] == c for w in T.W[k]["words"]] for c in "dr"}
P.update(tenang=((.45, .55, -.70), (.25, .80, .50), (.25, .55, .80), (-.2, .8, -.4)),
         ajak=((.30, .75, -.45), (.10, .95, .35), (.05, .95, .30), (-1, .1, .3)),             # menunjuk ke depan badan, ke arah masjid
         langkah=((.22, .42, -.88), (.10, .62, -.70), (.02, .55, -.80), (-1, .25, 0)),            # ayunan jalan biasa
         simak_kanan=((.25, .28, -.92), (-.66, .55, -.52), (-.70, .05, -.72), (0, -1, 0)),      # menyimak: kedua tangan di depan perut bawah, kanan di atas kiri
         simak_kiri=((.25, .12, -.95), (-.68, .48, -.52), (-.70, 0, -.72), (0, -1, 0)),
         depan=((.32, .62, -.62), (-.18, .75, .62), (-.12, .45, .85), (-1, .1, .2)),            # ayunan lari ke depan
         belakang=((.42, -.78, -.42), (.18, .10, -1), (.10, .3, -.95), (-1, .2, 0)),            # ayunan lari ke belakang
         tahan=((.34, .52, -.70), (.12, .72, .62), (.05, .25, .95), (0, 1, -.15)),              # telapak ke depan: pelan dulu
         tunjuk=((.80, .10, -.45), (.92, .12, .38), (.96, .10, .28), (-.1, .9, .3)),            # menunjuk ke samping
         telinga=((.62, .30, -.40), (.02, .10, 1), (-.35, .0, .9), (-.7, .6, .1)),              # tangan di dekat telinga
         sedekap_kanan=((.50, .32, -.80), (-.70, .70, .06), (-.95, -.05, -.30), (0, -1, 0)),    # sikap berdiri salat: telapak kanan di atas pergelangan kiri
         sedekap_kiri=((.55, .12, -.83), (-.80, .60, .10), (-.93, -.10, -.36), (0, -1, 0)),     # lebih dekat ke badan, supaya kedua tangan tidak saling menembus
         imbang=((.85, .10, -.30), (.95, .15, .10), (.95, .2, .05), (0, .1, 1)))                # menjaga keseimbangan
rest = "rest"; HD = SH["hadis"]; f2 = [a - HD for _, a, _ in T.phrases("n2")]; rs = T.T["r1"] - SH["rafi1"]
AWAL = dict(x=0, y=0, z=0, R=rest, L=rest, lean=0, nod=0, yaw=0, turn=0, tilt=0, ayun=0, irama=1.1)
# x y z: posisi; ayun: ayunan kaki (derajat); irama: langkah per detik
GERAK = {
 "dika": {
  "lari": (dict(x=1.2, y=1.0, R="depan", L="belakang", lean=15, nod=-2, yaw=-116, turn=30, tilt=4, ayun=40, irama=2.6), [(0, 2.4, "x", 2.1), (0, 2.4, "y", -1.2)]),
  "rukuk": (dict(x=9), []),
  "rafi1": (dict(x=9), []),
  "dika1": (dict(x=X, y=-1.0, R=rest, L="ajak", lean=5, nod=-2, yaw=-112, turn=72, tilt=6, ayun=13, irama=2.6), []),
  "dua1": (dict(x=X - .1, y=-.8, R=rest, L="ajak", yaw=-118, turn=74, tilt=3, nod=2), [(.7, .5, "L", rest), (.9, .5, "nod", 9), (.9, .5, "tilt", 7)]),
  "rasul": (dict(x=X, R="simak_kanan", L="simak_kiri", lean=6, nod=14, yaw=14, tilt=4), []),
  "hadis": (dict(x=X, R="simak_kanan", L="simak_kiri", lean=6, nod=14, yaw=14, tilt=4),
            [(f2[0] + .5, .4, "L", "telinga"), (f2[0] + .5, .4, "nod", -4), (f2[0] + .5, .4, "lean", 0), (f2[0] + .5, .4, "yaw", -8), (f2[0] + .5, .4, "tilt", 10),
             (f2[1], .3, "L", "langkah"), (f2[1], .3, "R", rest), (f2[1], .3, "yaw", -30), (f2[1], .3, "tilt", 0), (f2[1], .3, "ayun", 16),
             (f2[2], .4, "L", rest), (f2[2], .4, "R", "chest"), (f2[2], .4, "yaw", 8), (f2[2], .4, "ayun", 0), (f2[2], .4, "nod", 6),
             (f2[3] - .1, .3, "R", "depan"), (f2[3] - .1, .3, "L", "belakang"), (f2[3] - .1, .3, "lean", 14), (f2[3] - .1, .3, "yaw", -26), (f2[3] - .1, .3, "nod", -4),
             (f2[4] - .1, .4, "R", "sedekap_kanan"), (f2[4] - .1, .4, "L", "sedekap_kiri"), (f2[4] - .1, .4, "lean", 0), (f2[4] - .1, .4, "yaw", 6), (f2[4] - .1, .4, "nod", 13),
             (f2[5], .4, "R", "open"), (f2[5], .4, "L", rest), (f2[5], .4, "yaw", 26), (f2[5], .4, "nod", 5), (f2[5], .4, "tilt", 7)]),
  "rapi": (dict(x=1.9, y=.6, R=rest, L=rest, yaw=-168, turn=10, nod=2, ayun=17, irama=.9), [(0, 3.6, "y", -.9)]),
  "pelan": (dict(x=1.35, y=1.0, R="imbang", L="imbang", lean=-4, nod=12, yaw=-34, turn=20, tilt=4, ayun=30, irama=.42), []),
  "rafi2": (dict(x=9), []),
  "masuk": (dict(x=1.8, y=-4.9, z=S.PORCH, yaw=178, turn=-12, nod=2, ayun=14, irama=.9), [])},
 "rafi": {
  "lari": (dict(x=-2.1, y=1.3, R=rest, L=rest, lean=0, yaw=-160, turn=8, tilt=-3, ayun=16, irama=1.0), [(0, 2.7, "y", .6)]),
  "rukuk": (dict(x=-9), []),
  "rafi1": (dict(x=-X, R="tahan", L=rest, yaw=-14, turn=-14, tilt=-4, nod=4, ayun=8, irama=1.0), []),
  "dika1": (dict(x=-9), []),
  "dua1": (dict(x=-X + .1, y=.3, R=rest, L="tenang", yaw=-84, turn=26, tilt=-4, nod=3, ayun=10, irama=1.0), []),
  "rasul": (dict(x=-X, R="simak_kanan", L="simak_kiri", lean=6, nod=14, yaw=-14, tilt=-4), []),
  "hadis": (dict(x=-X, R="simak_kanan", L="simak_kiri", lean=6, nod=14, yaw=-14, tilt=-4),
            [(f2[0] + .7, .4, "nod", 0), (f2[0] + .7, .4, "turn", -14), (f2[0] + .7, .4, "lean", 0),
             (f2[1], .3, "R", rest), (f2[1], .3, "L", "langkah"), (f2[1], .3, "yaw", -36), (f2[1], .3, "turn", 0), (f2[1], .3, "ayun", 14),
             (f2[2], .4, "L", rest), (f2[2], .4, "R", "chest"), (f2[2], .4, "yaw", -8), (f2[2], .4, "ayun", 0), (f2[2], .4, "nod", 6),
             (f2[3] + .1, .3, "R", rest), (f2[3] + .1, .3, "L", "tahan"), (f2[3] + .1, .3, "yaw", -28), (f2[3] + .1, .3, "nod", 2),
             (f2[4] - .1, .4, "R", "sedekap_kanan"), (f2[4] - .1, .4, "L", "sedekap_kiri"), (f2[4] - .1, .4, "yaw", -6), (f2[4] - .1, .4, "nod", 13),
             (f2[5], .4, "R", rest), (f2[5], .4, "L", "open"), (f2[5], .4, "yaw", -26), (f2[5], .4, "nod", 4)]),
  "rapi": (dict(x=-1.7, y=.5, yaw=-166, turn=-26, nod=2, tilt=-3, ayun=17, irama=.9), [(0, 3.6, "y", -1.0)]),
  "pelan": (dict(x=-2.65, y=-1.6, R=rest, L=rest, yaw=-20, turn=-16, tilt=-7), []),
  "rafi2": (dict(x=-X, R=rest, L="open", yaw=-12, turn=-14, tilt=-9, nod=4), []),
  "masuk": (dict(x=-1.8, y=-4.8, z=S.PORCH, yaw=182, turn=10, nod=2, ayun=14, irama=.9), [])}}
for c in GERAK:                                              # shot buku memakai sikap shot sebelumnya
    for n in ("buku", "nomor"): GERAK[c][n] = GERAK[c]["dua1"]
DEPAN = ("rafi1", "rasul", "hadis", "pelan", "rafi2")          # menghadap kamera = berjalan ke masjid; latarnya gerbang dan jalan
nilai = lambda v: P[v] if isinstance(v, str) else v

# kamera: (lokasi, sasaran, lebar, roll, fstop) awal -> akhir
C = {
 "lari": (((.6, 24, 5.4), (0, 0, 6.15), 8.8, -2, .5), ((.6, 24, 5.4), (.25, 0, 6.1), 8.3, -3, .5)),
 "rukuk": (((S.IX - 11, 24, 11.5), (S.IX + 1.6, -2.2, 5.2), 10.0, -1, .5), ((S.IX - 10, 24, 11.5), (S.IX + 1.8, -2.2, 5.0), 9.2, 0, .5)),
 "rafi1": (((-1.0, 18, 6.0), (-X, 0, 5.95), 5.5, -1.0, .33), ((-1.4, 18, 6.0), (-X, 0, 5.90), 5.1, -1.8, .33)),
 "dika1": (((1.2, 18, 6.0), (X + .25, 0, 5.90), 5.9, 1.0, .33), ((1.2, 18, 6.0), (X + .25, 0, 5.85), 5.5, 2.0, .33)),
 "dua1": (((.5, 22, 5.8), (-.05, 0, 5.85), 8.0, 1, .4), ((.5, 22, 5.8), (-.15, 0, 5.85), 7.5, 0, .4)),
 "buku": (((BK + 1.6, 11, 10.5), (BK, 0, 2.5), 6.6, 2.5, .8), ((BK + .5, 11, 9.6), (BK, 0, 2.2), 5.5, 0, .8)),
 "nomor": (((BK - .9, 10, 11), (BK, 0, 2.35), 5.3, -2.5, .8), ((BK - .2, 10, 11), (BK, 0, 2.15), 4.7, -1, .8)),
 "rasul": (((0, 24, 8.8), (0, 0, 5.95), 7.3, 0, .9), ((0, 24, 7.4), (0, 0, 6.72), 8.1, 0, .9)),
 "rapi": (((.4, 22, 5.6), (.15, 0, 4.6), 7.8, 0, .4), ((.4, 22, 5.6), (.2, 0, 4.55), 7.4, 0, .4)),
 "pelan": (((.7, 24, 5.0), (-.1, 0, 4.9), 8.4, 1.5, .5), ((.7, 24, 5.0), (.0, 0, 4.9), 8.0, 0, .5)),
 "rafi2": (((-1.0, 18, 6.0), (-X, 0, 5.9), 5.6, -1, .33), ((-1.4, 18, 6.0), (-X, 0, 5.9), 5.2, -2, .33)),
 "masuk": (((.4, 22, 6.4), (0, -4.6, 5.5), 9.1, 0, .35), ((.4, 22, 6.4), (0, -4.6, 5.4), 8.6, 0, .35))}
HK = [(HD, .01, ((0, 24, 7.4), (0, 0, 6.72), 8.1, 0, .9)), (HD + f2[0] + .3, .8, ((.9, 22, 7.2), (1.1, 0, 6.82), 6.5, 1, .9)), (HD + f2[1] - .1, .8, ((0, 24, 7.4), (0, 0, 6.72), 7.9, 0, .9)),
      (HD + f2[3] - .1, .6, ((.4, 23, 7.3), (.35, 0, 6.75), 7.4, 1.5, .9)), (HD + f2[4] - .1, .8, ((-.2, 24, 7.4), (-.1, 0, 6.72), 7.7, 0, .9))]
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
    if s in DEPAN: v = (v[0] + S.GX, *v[1:3], v[3] + S.GX, *v[4:])
    G.cam(V(v[:3]), V(v[3:6]), v[6], v[7], fokus=(BK, .4, 1.6) if s in ("buku", "nomor") else (v[0], -4.6, v[5]) if s == "masuk" else (S.IX + 1, .6, 2) if s == "rukuk" else None)
    bpy.context.scene.camera.data.dof.aperture_fstop = v[8]


def sikap(nm, t):
    s, t0, _ = shot(t); a, ubah = GERAK[nm][s]; g = {}
    a = {**a, "x": a.get("x", 0) + S.GX} if s in DEPAN else a
    for k, v in {**AWAL, **a}.items(): g[k] = track(t - t0, [(0, 0, nilai(v))] + [(u, d, nilai(w)) for u, d, n, w in ubah if n == k])
    return g


LEPAS = .50                                                  # sandal kanan Dika mulai terbang
def tubuh(t):
    ob = bpy.data.objects; s = shot(t)[0]
    for nm, s0, bt in (("dika", 1, beats["d"]), ("rafi", -1, beats["r"])):
        g = sikap(nm, t); talk = sum(exp(-((t - b - .1) / .09) ** 2) for b in bt); br = sin(t * 2.1 + s0)
        f = 2 * pi * g["irama"] / 2 * t + (.6 if s0 > 0 else 1.7); f = f if s != "pelan" else .2 + 1.25 * (t - SH["pelan"]); a = g["ayun"] * sin(f)
        lari = max(0, min(1, (g["ayun"] - 34) / 6)); naik = lari * .30 * abs(cos(f))
        r, b, h = ob[nm], ob[nm + "_body"], ob[nm + "_head"]
        r.location = (g["x"], g["y"], g["z"] - 2.2 * (1 - cos(rad(a))) * (1 - lari) + naik); r.rotation_quaternion = RZ(g["yaw"]).to_quaternion()
        for d, k in (("R", 1), ("L", -1)):
            q = a * k if s != "pelan" else max(0, a * k) * 1.5
            ob[f"{nm}_leg{d}"].rotation_mode = "QUATERNION"; ob[f"{nm}_leg{d}"].rotation_quaternion = RX(q).to_quaternion()
        if s == "pelan" and nm == "dika": r.location.z = g["z"]
        m = RX(-g["lean"] - 1.2 * talk) @ RY(.8 * br); b.rotation_quaternion = m.to_quaternion()
        hip = V((0, 0, 2.3)); b.location = hip - m @ hip; b.scale = (1, 1, 1 + .006 * br)
        h.rotation_quaternion = (RZ(g["turn"]) @ RY(g["tilt"] + br) @ RX(-g["nod"] - 4.5 * talk)).to_quaternion()
        R, L = g["R"], g["L"]
        if lari:                                             # lengan berlawanan dengan kaki
            q = (sin(f) + 1) / 2; mix = lambda x, y, w: tuple(tuple(i + (j - i) * w for i, j in zip(u, v)) for u, v in zip(x, y)); R, L = mix(P["depan"], P["belakang"], q), mix(P["belakang"], P["depan"], q)
        ob["bayang_" + nm].location = (g["x"], g["y"] - .05, g["z"] + .012)
        set_arm(nm, 1, R); set_arm(nm, -1, L)
        for d in "RL": ob[f"{nm}_sandal{d}"].hide_render = False
    bpy.context.view_layer.update()
    # sandal kanan Dika: terbang saat lari, tergeletak sampai kartu hadis selesai; sesudah itu dipakai lagi
    p = ob["dika_sandalR"]
    if t < LEPAS or t >= SH["rasul"] and s != "masuk": p.matrix_world = ob["dika_footR"].matrix_world
    elif s == "masuk": taruh(p, (2.15, -2.6, .49), 176)
    else:
        q = min(1, (t - LEPAS) / 1.5); w = V((.9, .2, .8)).lerp(V((-.15, 1.9, .5)), q) + V((0, 0, 4 * 3.0 * q * (1 - q)))
        p.matrix_world = M.LocRotScale(w, (RZ(60 + 160 * q) @ RX(-520 * (1 - q)) @ RY(150 * (1 - q))).to_quaternion(), None)
    for n, (x, y, z) in (("dika_sandalL", (1.45, -2.6, .49)), ("rafi_sandalR", (-1.45, -2.6, .49)), ("rafi_sandalL", (-2.15, -2.6, .49))):
        if s == "masuk": taruh(ob[n], (x, y, z), 180)
        else: ob[n].matrix_world = ob[n.replace("sandal", "foot")].matrix_world
    ob["dika_hat"].matrix_world = ob["dika_skull"].matrix_world @ A.REST


def taruh(o, at, yaw): o.matrix_world = M.LocRotScale(V(at), RZ(yaw).to_quaternion(), None)


FLIP = [(SH["buku"] + .15, .75), (SH["buku"] + .72, .75), (SH["nomor"] + .25, .8), (SH["rasul"] + .7, .9)]


def tampak(s):
    """Jamaah di balik lengkung: rukuk sampai Dika berhenti, duduk tahiyat saat keduanya jalan masuk. Yang tidak masuk gambar dimatikan supaya render cepat."""
    ada = "rafi_dalam" if s == "rukuk" else "rafi_duduk" if s in ("rapi", "masuk") else "rafi_rukuk" if s in ("lari", "dika1", "dua1") else "-"
    for o in bpy.data.objects:
        if o.name.startswith(("rafi_dalam", "rafi_rukuk", "rafi_duduk")):
            for c in o.children: c.hide_render = not o.name.startswith(ada)


def pose(t):
    tubuh(t); s = shot(t)[0]; tampak(s); ob = bpy.data.objects; r = ob["bukudepan"]; r.scale, r.location = (1, 1, 1), (BK, 0, 0)          # buku hanya di shot buku dan nomor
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
