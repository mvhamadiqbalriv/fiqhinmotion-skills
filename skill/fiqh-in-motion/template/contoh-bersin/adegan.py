"""Adegan 3D episode "Kok nggak didoain?": gerak tubuh, kamera, buku. Dijalankan Blender lewat ../buat.py (30 gambar/detik).
Yang diganti untuk episode lain: TR dan ADD (gerak tubuh), C (kamera per shot), HK (kamera selama hadis), FLIP (halaman dibalik), bagian kupluk di tubuh()."""
import bpy, sys, os, time
from math import sin, cos, pi, radians as rad, exp
from mathutils import Vector as V, Matrix as M
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "mesin")]
import ruang as A, gaya as G, waktu as T
from ruang import P, X, BK, TABLE, RX, RY, RZ, ease, track, set_arm
FPS = 30
S1, S2 = T.SN1, T.SN2
SH = {n: t for n, t, _ in T.SHOTS}
beats = {c: [T.T[k] + w[1] for k in T.T if k[0] == c for w in T.W[k]["words"] if k not in ("d1",)] for c in "dr"}
D2, R1, N3 = T.T["d2"], T.T["r1"], T.T["n3"]
p = lambda n: P[n]
TR = {
 "dika": dict(
    R=[(0, 0, p("rest")), (0, .7, p("back")), (S1 - .1, .16, p("brace")), (S1 + .7, .5, p("rest")), (D2 - .05, .35, p("shrug"), 1.2), (SH["dua2"], 0.01, p("shrug")),
       (SH["dua2"] + .1, .3, p("face"), 1), (SH["dika2"], .01, p("rest")), (N3 + .05, .4, p("chest")), (SH["dua3"], .01, p("rest")), (SH["dua3"] + .1, .4, p("back")),
       (S2 - .06, .16, p("hold")), (S2 + 1.0, .4, p("dua")), (T.S9, .01, p("chest"))],
    L=[(0, 0, p("rest")), (0, .7, p("back")), (S1 - .1, .16, p("brace")), (S1 + .7, .5, p("rest")), (D2 - .05, .35, p("shrug"), 1.2), (SH["dua2"] + .1, .3, p("rest")),
       (SH["dua3"] + .1, .4, p("back")), (S2 - .25, .22, p("mulut")), (S2 + 1.0, .4, p("dua")), (T.S9, .01, p("rest")), (T.T["d4"], .4, p("open"), 1), (T.T["n4"] - .1, .5, p("rest"))],
    lean=[(0, 0, 0), (0, .6, -4), (T.HA - .05, .7, -9), (S1 - .80, .65, -16), (S1 - .08, .14, 27), (S1 + .35, .6, 0, 1.4), (SH["dua2"] + .1, .3, 6), (SH["dika2"], .01, 0), (N3 + .1, .5, 4), (SH["dua3"], .01, 0),
          (SH["dua3"] + .1, S2 - SH["dua3"] - .2, -12), (S2 - .08, .14, 19), (S2 + .4, .5, 0, 1.4), (T.T["n4"], .6, 5)],
    nod=[(0, 0, 0), (0, .6, -6), (T.HA - .05, .7, -11), (S1 - .80, .65, -20), (S1 - .08, .12, 24), (S1 + .45, .5, 0), (S1 + 1.2, .3, -4), (SH["dua2"] + .15, .3, 16), (SH["dika2"], .01, 0), (N3 + .1, .5, 9), (SH["dua3"], .01, 0),
         (SH["dua3"] + .1, S2 - SH["dua3"] - .2, -15), (S2 - .08, .12, 13), (S2 + .45, .5, 0), (S2 + 1.1, .4, -8), (T.S9, .01, 0), (T.T["n4"], .6, 12)],
    yaw=[(0, 0, 22), (S1 + .9, .4, 34), (SH["dika1"], .01, 10), (SH["rafi1"], .01, 30), (SH["dika2"], .01, 8), (SH["dua3"], .01, 22), (SH["rafi3"], .01, 34), (T.S9, .01, 12), (SH["dua4"], .01, 28)],
    turn=[(0, 0, 0), (S1 + 1.1, .35, 26), (SH["dika1"], .01, 12), (SH["dua2"] + .1, .3, 0), (SH["dika2"], .01, 0), (T.S9, .01, -6), (SH["dua4"], .01, 14), (T.T["n4"], .5, 4)],
    tilt=[(0, 0, 5), (S1 + 1.4, .3, 12, 1), (SH["dika1"], .01, 4), (D2 + .1, .4, 11), (SH["dua2"], .01, 3)],
    hop=[(0, 0, 0), (S1 - .05, .1, .28), (S1 + .06, .12, 0), (S2 - .05, .1, .22), (S2 + .06, .12, 0)]),
 "rafi": dict(
    R=[(0, 0, p("rest")), (S1, .2, p("brace"), 1), (S1 + 1.1, .5, p("rest")), (R1 + .05, .4, p("open"), 1.2), (SH["dua2"], .4, p("rest")), (N3 + 1.55, .4, p("dua")), (SH["dua3"], .01, p("rest")),
       (S2, .2, p("brace"), 1), (S2 + .8, .4, p("rest")), (T.T["r2"] - .1, .4, p("open"), 1.2), (T.S9 + .5, .6, p("chest"))],
    L=[(0, 0, p("rest")), (N3 + 1.55, .4, p("dua")), (SH["dua3"], .01, p("rest")), (T.T["r2"] - .1, .4, p("chest")), (T.S9 + .5, .5, p("rest"))],
    lean=[(0, 0, 0), (S1, .16, -11, 1), (S1 + .7, .5, 0), (S2, .16, -8, 1), (S2 + .7, .5, 0), (T.T["r2"], .4, 5), (T.S9, .01, 0), (T.T["n4"], .6, 5)],
    nod=[(0, 0, 0), (S1, .16, -8), (S1 + .92, .07, 13), (S1 + 1.0, .3, 0, 1.5), (N3 + 1.5, .5, 8), (SH["dua3"], .01, 0), (T.T["r2"], .4, 6), (T.T["n4"], .6, 12)],
    yaw=[(0, 0, -22), (SH["rafi1"], .01, -10), (SH["dua2"], .01, -26), (SH["rafi2"], .01, -8), (SH["dua3"], .01, -22), (SH["rafi3"], .01, -10), (T.S9, .01, -26)],
    turn=[(0, 0, 0), (T.HA + .3, .4, -14), (S1, .15, 0), (S1 + 1.35, .35, 18), (SH["rafi1"], .01, -20), (R1 + .5, .4, -8), (SH["dua2"], .01, -8), (SH["rafi2"], .01, 0), (SH["dua3"] + .3, .3, -14), (SH["rafi3"], .01, -12), (T.S9, .01, -12), (T.T["n4"], .5, -4)],
    tilt=[(0, 0, -3), (S1 + 1.4, .3, -8), (SH["rafi1"], .01, -2), (R1 + .55, .3, -8), (SH["dua2"], .01, -3)],
    hop=[(0, 0, 0), (S1 + .02, .1, .12), (S1 + .14, .12, 0)])}

# gerak selama narator membacakan hadis: karakter memperagakan isinya
N2 = T.T["n2"]
w2 = lambda i: N2 + T.W["n2"]["words"][i][1]                 # kapan tiap kata hadis dibacakan
BR, UC, SD, MG = w2(5), w2(6), w2(8), w2(13)                 # bersin, ucapkanlah, dan hendaklah saudaranya, mengucapkan
P["dengar"] = ((.30, .30, -.9), (-.45, .72, .10), (-.80, .45, .15), (-.1, -.9, .5))      # tangan bertumpu tenang di depan
RSH, HD = SH["rasul"], SH["hadis"]
ADD = {
 "dika": dict(
    R=[(RSH, .01, p("dengar")), (BR - .75, .5, p("back")), (BR - .06, .16, p("hold")), (UC - .1, .4, p("dua")), (SD + .2, .5, p("chest"))],
    L=[(RSH, .01, p("dengar")), (BR - .75, .5, p("back")), (BR - .22, .2, p("mulut")), (UC - .1, .4, p("dua")), (SD + .2, .5, p("rest"))],
    lean=[(RSH, .01, 6), (BR - .85, .7, -13), (BR - .08, .14, 20), (BR + .35, .5, 0, 1.4), (MG + 1.1, .5, 6)],
    nod=[(RSH, .01, 14), (BR - .85, .7, -15), (BR - .08, .12, 14), (BR + .4, .4, 0), (UC + .5, .4, -7), (SD + .2, .4, 0), (MG + 1.1, .5, 10)],
    yaw=[(RSH, .01, 14), (UC, .4, 6), (SD + .2, .5, 30)], turn=[(RSH, .01, 0), (SD + .2, .4, 12)], tilt=[(RSH, .01, 4)],
    hop=[(BR - .05, .1, .20), (BR + .06, .12, 0)]),
 "rafi": dict(
    R=[(RSH, .01, p("dengar")), (BR, .2, p("brace"), 1), (BR + .7, .4, p("rest")), (SD + .1, .45, p("open"), 1.2), (MG - .1, .45, p("dua"))],
    L=[(RSH, .01, p("dengar")), (BR + .7, .4, p("rest")), (MG - .1, .45, p("dua"))],
    lean=[(RSH, .01, 6), (BR, .16, -8, 1), (BR + .6, .4, 0), (SD, .4, 5)],
    nod=[(RSH, .01, 14), (BR, .16, -6), (BR + .6, .4, 0), (MG, .4, 9)],
    yaw=[(RSH, .01, -14), (SD, .45, -34)], turn=[(RSH, .01, 0), (BR - .5, .3, -14), (UC, .4, -16), (SD, .4, -6)], tilt=[(RSH, .01, -4), (UC, .4, -8), (SD, .3, -2)], hop=[])}
for c in ADD:
    for k, v in ADD[c].items(): TR[c][k] = sorted(TR[c][k] + v, key=lambda q: q[0])
# rafi dan dika kembali ke sikap semula sesudah hadis
D2_, D3_ = SH["dika2"], SH["dua3"]
for c, z in (("dika", dict(hop=0)), ("rafi", dict(R=p("rest"), L=p("rest"), lean=0, nod=0, tilt=-2))):
    for k, v in z.items(): TR[c][k] = sorted(TR[c][k] + [(D2_, .01, v)], key=lambda q: q[0])

# kamera: (lokasi, sasaran, lebar, roll, fstop) awal -> akhir
C = {
 "dua1": (((.7, 22, 5.6), (-.12, 0, 6.05), 8.1, -2, .33), ((.7, 22, 5.6), (-.12, 0, 6.05), 7.7, -3, .33)),
 "dika1": (((1.2, 18, 6.0), (1.95, 0, 5.80), 5.4, 1.0, .33), ((1.2, 18, 6.0), (1.95, 0, 5.75), 5.0, 2.0, .33)),
 "rafi1": (((-1.0, 18, 6.0), (-1.95, 0, 6.15), 5.5, -1.0, .33), ((-1.4, 18, 6.0), (-1.95, 0, 6.10), 5.1, -1.8, .33)),
 "dua2": (((.4, 22, 5.8), (.45, 0, 5.3), 7.2, 0, .33), ((.4, 22, 5.8), (1.2, 0, 5.1), 5.7, 2, .33)),
 "buku": (((BK + 1.6, 11, 10.5), (BK, 0, 2.5), 6.6, 2.5, .8), ((BK + .5, 11, 9.6), (BK, 0, 2.2), 5.5, 0, .8)),
 "nomor": (((BK - .9, 10, 11), (BK, 0, 2.35), 5.3, -2.5, .8), ((BK - .2, 10, 11), (BK, 0, 2.15), 4.7, -1, .8)),
 "rasul": (((0, 24, 8.8), (0, 0, 5.95), 7.3, 0, .9), ((0, 24, 7.4), (0, 0, 6.72), 8.1, 0, .9)),
 "dika2": (((1.2, 18, 6.0), (1.95, 0, 5.05), 5.4, 0, .33), ((1.4, 18, 6.0), (1.95, 0, 5.05), 5.0, 1, .33)),
 "rafi2": (((-1.2, 18, 6.0), (-1.95, 0, 5.2), 5.4, 0, .33), ((-1.4, 18, 6.0), (-1.95, 0, 5.2), 5.0, -1, .33)),
 "dua3": (((.5, 22, 5.8), (.1, 0, 5.85), 7.9, 1.5, .33), ((.5, 22, 5.8), (.35, 0, 5.85), 7.2, 0, .33)),
 "rafi3": (((-1.0, 18, 6.0), (-1.95, 0, 5.95), 5.5, -1, .33), ((-1.4, 18, 6.0), (-1.95, 0, 5.95), 5.1, -2, .33)),
 "dika3": (((1.0, 18, 6.0), (1.95, 0, 5.95), 5.6, 1, .33), ((1.4, 18, 6.0), (1.95, 0, 5.95), 5.1, 2, .33)),
 "dua4": (((0, 23, 6.0), (0, 0, 5.55), 7.2, 0, .4), ((0, 23, 6.2), (0, 0, 5.65), 7.6, 0, .4))}
HK = [(HD, .01, ((0, 24, 7.4), (0, 0, 6.72), 8.1, 0, .9)), (HD + .1, 2.2, ((0, 24, 7.4), (0, 0, 6.72), 7.7, 0, .9)), (UC - .15, .7, ((.9, 22, 7.2), (1.25, 0, 6.82), 6.1, 1, .9)),
      (SD - .1, .8, ((-.9, 22, 7.2), (-1.25, 0, 6.82), 6.1, -1, .9)), (MG - .1, .8, ((-.2, 24, 7.4), (-.12, 0, 6.72), 7.7, 0, .9))]
flat5 = lambda c: tuple(c[0]) + tuple(c[1]) + tuple(c[2:])


def kamera(t):
    s, t0, _ = shot(t); i = [q[0] for q in T.SHOTS].index(s); t1 = T.SHOTS[i + 1][1] if i + 1 < len(T.SHOTS) else T.END
    if s == "hadis":
        v = flat5(HK[0][2])
        for a, d, k in HK[1:]:
            if t < a: break
            q = ease((t - a) / d); v = tuple(x + (y - x) * q for x, y in zip(v, flat5(k)))
        v = tuple(v[:6]) + (v[6] * (1 - .006 * min(t - t0, 9)),) + v[7:]
    else:
        q = min(1, (t - t0) / max(.8, t1 - t0)); q = 1 - (1 - q) ** 2                      # cepat di awal, melambat
        v = tuple(x + (y - x) * q for x, y in zip(flat5(C[s][0]), flat5(C[s][1])))
    loc, at, wide, roll, f = V(v[:3]), V(v[3:6]), v[6], v[7], v[8]
    for b, k in ((S1, 1.0), (S2, .8), (BR, .55)):              # hentakan kamera saat bersin
        d = t - b
        if 0 <= d < .9 and s in ("dua1", "dua3", "hadis"):
            wide *= 1 - .11 * k * min(1, d / .05) * exp(-d * 5); at.z += .13 * k * sin(d * 42) * exp(-d * 8); at.x += .08 * k * sin(d * 35 + 1) * exp(-d * 8); roll += 1.6 * k * sin(d * 30) * exp(-d * 7)
    G.cam(loc, at, wide, roll, fokus=(BK, .4, 1.6) if s in ("buku", "nomor") else None)
    bpy.context.scene.camera.data.dof.aperture_fstop = f


def shot(t):
    return [s for s in T.SHOTS if t >= s[1] - 1e-6][-1]


def tubuh(t):
    """Tubuh, kepala, lengan, dan kupluk pada detik t."""
    ob = bpy.data.objects
    for nm, s0, bt in (("dika", 1, beats["d"]), ("rafi", -1, beats["r"])):
        k = TR[nm]; g = lambda c: track(t, k[c])
        talk = sum(exp(-((t - b - .1) / .09) ** 2) for b in bt)
        br = sin(t * 2.1 + s0)
        if nm == "dika" and t < S1 - .08: br += .9 * sin(t * 47) * max(0, 1 - (S1 - .08 - t) / .8)      # gemetar menahan bersin
        r, b, h = ob[nm], ob[nm + "_body"], ob[nm + "_head"]
        away = 5 if shot(t)[0][:4] in ("dika", "rafi") and shot(t)[0][:4] != nm else 0       # close-up: the other one is parked
        r.location = (s0 * (X + away), 0, g("hop")); r.rotation_quaternion = RZ(g("yaw")).to_quaternion()
        m = RX(-g("lean") - 1.2 * talk) @ RY(.8 * br); b.rotation_quaternion = m.to_quaternion()
        hip = V((0, 0, 2.3)); b.location = hip - m @ hip; b.scale = (1, 1, 1 + .006 * br)
        h.rotation_quaternion = (RZ(g("turn")) @ RY(g("tilt") + 1.0 * br) @ RX(-g("nod") - 4.5 * talk)).to_quaternion()
        set_arm(nm, 1, g("R")); set_arm(nm, -1, g("L"))
    bpy.context.view_layer.update()
    # the kufi: on Dika, through the air, on top of Rafi's peci, and back on Dika after the source
    ht = ob["dika_hat"]
    a = ob["dika_skull"].matrix_world @ A.REST
    b = ob["rafi_skull"].matrix_world @ (M.Translation((.05, -.02, 1.10)) @ (RY(-7) @ RX(4)).to_4x4())
    if t < S1 or t >= SH["buku"]:
        w = a
        if S2 - .02 < t < S2 + .5: w = a @ M.Translation((0, 0, .22 * sin(pi * (t - S2) / .5)))       # almost flies again; he holds it
    elif t < S1 + .92:
        q = (t - S1) / .92
        w = M.LocRotScale(a.to_translation().lerp(b.to_translation(), q) + V((0, .5 * sin(pi * q), 4 * 1.5 * q * (1 - q))),
                          a.to_quaternion().slerp(b.to_quaternion(), q) @ RY(-360 * q).to_quaternion(), None)
    else:
        d = t - S1 - .92
        w = b @ M.Translation((0, 0, .12 * abs(sin(d * 11)) * exp(-d * 5)))
    ht.matrix_world = w


FLIP = [(SH["buku"] + .15, .75), (SH["buku"] + .72, .75), (SH["nomor"] + .25, .8), (RSH + .7, .9)]


def pose(t):
    tubuh(t); s = shot(t)[0]; ob = bpy.data.objects; r = ob["bukudepan"]; depan = s in ("rasul", "hadis")
    r.scale, r.location = ((.74,) * 3, (0, 5.05, 1.62)) if depan else ((1, 1, 1), (BK, 0, 0))
    for i, o in enumerate(TABLE): o.hide_render = s[:4] in ("dika", "rafi") or (depan and i >= 5)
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
