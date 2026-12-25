"""Ruang tamu, meja, buku di atas rehal, pustaka pose lengan, dan alat gerak. Dipakai gaya.py dan adegan.py tiap episode.
Arah: karakter menghadap +y, kiri layar = +x (Dika di +X, Rafi di -X), lantai z=0, tinggi karakter sekitar 7,1."""
import bpy, os
from math import sin, cos, pi, radians as rad, exp
from mathutils import Vector as V, Matrix as M, Quaternion as Q
import karakter as K
from karakter import mesh, sheet, loft, ball, mat, flat, piv, lock, on, capsule
RX = lambda a: M.Rotation(rad(a), 3, "X"); RY = lambda a: M.Rotation(rad(a), 3, "Y"); RZ = lambda a: M.Rotation(rad(a), 3, "Z")


def box(c, s, m, line=.02, parent=None):
    x, y, z = [q / 2 for q in s]
    v = [(c[0] + i * x, c[1] + j * y, c[2] + k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    ob = mesh(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], parent, m, line=line, sub=0)
    for p in ob.data.polygons: p.use_smooth = False
    return ob


def room():
    wood, wood2, wall = mat("#B98357", "#94643F"), mat("#A06C45", "#7F5233"), flat("#EAD6B4")
    box((0, -6.2, 10), (40, .2, 24), wall, 0)
    for i in range(-9, 10): box((i * 1.5, -6.08, 10.5), (.5, .02, 18), flat("#E6D0AB"), 0)      # quiet wallpaper stripes
    for i in range(-12, 13):                                 # floor boards
        box((i * 1.6, 5, -.06), (1.57, 23, .1), flat("#C99A6E" if i % 2 else "#C39367"), 0)
    box((0, -6.0, .75), (40, .2, 1.5), mat("#C79A70", "#A67A52"), .02); box((0, -5.95, 1.55), (40, .3, .14), wood2, .02)
    sheet(lambda u, v: V((-4.6 + 9.2 * u, -2.6 + 9.4 * v, .012)), 2, 2, None, flat("#C98F70"), thick=.02, line=.02, sub=0)      # rug
    sheet(lambda u, v: V((-4.3 + 8.6 * u, -2.3 + 8.8 * v, .03)), 2, 2, None, flat("#E3CDAA"), thick=.02, line=0, sub=0)
    sheet(lambda u, v: V((-4.0 + 8.0 * u, -2.0 + 8.2 * v, .045)), 2, 2, None, flat("#B87F63"), thick=.02, line=0, sub=0)
    # window, right of the screen
    wx = -3.5
    box((wx, -6.05, 5.7), (4.3, .1, 4.5), flat("#F6F0D2"), 0)
    for x, z, r, c in ((-1.4, 4.3, .95, "#A9B98A"), (-.2, 4.0, 1.0, "#93A877"), (1.2, 4.4, 1.05, "#A9B98A"), (.5, 5.2, .7, "#BCC99B"), (-1.5, 5.5, .6, "#BCC99B")):
        sheet(lambda u, v, x=x, z=z, r=r: V((max(wx - 2.1, min(wx + 2.1, wx + x + r * v * cos(2 * pi * u))), -5.97 + .012 * (x + 2), max(3.5, z + r * v * sin(2 * pi * u)))), 24, 2, None, flat(c), thick=.01, line=0, sub=0, wrap=True)
    for x, z, sx, sz in ((0, 7.95, 4.7, .3), (0, 3.45, 4.7, .3), (-2.2, 5.7, .3, 4.6), (2.2, 5.7, .3, 4.6), (0, 5.7, .18, 4.4), (0, 6.3, 4.3, .16)):
        box((wx + x, -5.85, z), (sx, .25, sz), wood)
    cur = mat("#F3E6CF", "#D9C4A2")
    for s in (-1, 1):
        sheet(lambda u, v, s=s: V((wx + s * (2.05 + .95 * u - .25 * sin(pi * v) * (1 - u)), -5.5 + .13 * sin(u * 5 * pi), 8.5 - 6.0 * v)), 30, 8, None, cur, thick=.03, line=.02)
    box((wx, -5.45, 8.55), (6.6, .12, .12), wood2)
    # shelf, left of the screen
    sx = 4.6
    box((sx, -5.7, 4.4), (3.6, .8, 8.8), wood2)
    for z in (1.4, 3.3, 5.0, 6.6):
        box((sx, -5.25, z + .75), (3.2, .1, 1.45), flat("#7A4F33"), 0); box((sx, -5.05, z), (3.4, .7, .12), wood)
    cols = ("#8C9583", "#C8896F", "#EAE0CD", "#66695E", "#C5AD95", "#B9744F")
    for r, z in enumerate((3.36, 5.06)):
        x = sx - 1.45
        for i in range(8):
            h, w = .85 + .3 * ((i * 7 + r * 3) % 5) / 5, .26 + .1 * ((i * 3 + r) % 3) / 2
            box((x + w / 2, -5.0, z + h / 2), (w - .02, .5, h), mat(cols[(i + r * 2) % 6])); x += w + .02
    for i in range(3):
        loft([(sx - .9 + .9 * i, -4.95, 6.67 + a, b, b) for a, b in ((0, .12), (.02, .2), (.3, .3), (.42, .3))], None, mat("#EAE0CD", "#C9B797"), line=.02)
    box((sx, -5.2, 1.0), (3.4, .1, 1.5), wood)
    # picture with a simple eight-point star
    box((1.05, -5.95, 6.9), (1.9, .12, 1.9), wood2); box((1.05, -5.87, 6.9), (1.55, .1, 1.55), flat("#F3E8D2"), 0)
    for a in (0, 45):
        o = box((0, 0, 0), (.8, .04, .8), flat("#8C9583" if a else "#C8896F"), 0); o.location = (1.05, -5.78 + a * .0006, 6.9); o.rotation_euler = (0, rad(a), 0)
    ball((.2, .03, .2), (1.05, -5.73, 6.9), None, flat("#F3E8D2"), line=0)
    # plant
    loft([(-5.6, -3.9, z, r, r) for z, r in ((0, .5), (.05, .6), (.9, .75), (1.1, .78))], None, mat("#C8896F", "#A56A52"))
    for i in range(11):
        a, L = i * 2.4, 1.5 + .35 * (i % 3)
        P = [V((-5.6, -3.9, 1.0)), V((-5.6 + .4 * cos(a), -3.9 + .3 * sin(a), 1 + L * .7)), V((-5.6 + 1.1 * cos(a), -3.9 + .7 * sin(a), 1 + L)), V((-5.6 + 1.6 * cos(a), -3.9 + 1.0 * sin(a), .7 + L))]
        lock(P, .3, .05, None, mat("#93A877", "#728858"), line=.02)
    TY = 4.9; before = set(bpy.data.objects)
    # low table with two glasses of tea and a plate
    box((0, TY, 1.55), (4.4, 1.6, .18), wood, .03)
    for x in (-1.75, 1.75):
        for y in (TY - .6, TY + .6): box((x, y, .73), (.2, .2, 1.46), wood2, .03)
    for x in (-1.25, 1.25):
        loft([(x, TY, 1.65 + a, b, b) for a, b in ((0, .17), (.03, .2), (.42, .24))], None, mat("#B9743F", "#96582B"), line=.022)
        loft([(x, TY, 2.07 + a, b, b) for a, b in ((0, .24), (.12, .25))], None, mat("#F4EDDF", "#DCCFB6"), line=.022)
    loft([(0, TY, 1.65 + a, b, b * .8) for a, b in ((0, .3), (.04, .5), (.09, .56))], None, mat("#EFE4CF", "#CDBB9B"), line=.022)
    for x, y, z in ((-.2, TY, 1.82), (.18, TY - .1, 1.82), (0, TY + .15, 1.82), (.02, TY + .03, 2.0)):
        box((x, y, z), (.3, .24, .17), mat("#C98A45", "#A2682D"), .02)


    TABLE.extend(o for o in bpy.data.objects if o not in before)


TABLE = []
BK = 60                                                      # the generic open book stands far to the side
def book():
    wood, pg = mat("#A06C45", "#7F5233"), mat("#F7EFDC", "#DDCDAE")
    box((BK, -4, 3), (30, .2, 16), flat("#E6D3B2"), 0)
    box((BK, 4, -.1), (30, 16, .2), mat("#B98357", "#94643F"), 0)
    for i in range(-9, 10): box((BK + i * 1.1, -3.88, 6), (.4, .02, 14), flat("#E0CCA8"), 0)
    for i in range(-3, 4): box((BK, i * 1.9 + 3, .003), (30, .03, .004), flat("#A06C45"), 0)      # table boards
    for i, (w, c) in enumerate(((2.3, "#8C9583"), (2.0, "#C8896F"), (2.1, "#66695E"), (1.7, "#C5AD95"))):      # books behind
        o = box((0, 0, 0), (w, 1.3, .36), mat(c), .025); o.location = (BK - 1.75, -2.6, .19 + .37 * i); o.rotation_euler = (0, 0, rad((-6, 5, -3, 9)[i]))
    loft([(BK - 1.75, -2.6, 1.5 + a, b, b) for a, b in ((0, .2), (.03, .26), (.4, .33))], None, mat("#EAE0CD", "#C9B797"), line=.02)
    for i in range(30):                                  # prayer beads
        a = 2 * pi * i / 30; ball((.095, .095, .09), (BK + 1.75 + .62 * cos(a), 3.0 + .42 * sin(a), .1), None, mat("#7A4F33"), line=.015)
    for i in range(4): ball((.07, .07, .07), (BK + 1.22 - .13 * i, 3.32 + .09 * i, .08), None, mat("#C8896F"), line=.015)
    loft([(BK - 1.9, 3.0, z, r, r) for z, r in ((0, .5), (.03, .62), (.08, .66))], None, mat("#EFE4CF", "#CDBB9B"), line=.022)      # tea
    loft([(BK - 1.9, 3.0, .1 + z, r, r) for z, r in ((0, .3), (.03, .34), (.55, .42))], None, mat("#B9743F", "#96582B"), line=.022)
    loft([(BK - 1.9, 3.0, .65 + z, r, r) for z, r in ((0, .42), (.12, .44))], None, mat("#F4EDDF", "#DCCFB6"), line=.022)
    for s in (-1, 1):
        o = box((0, 0, 0), (2.6, 1.9, .12), wood, .03); o.location = (BK + s * 1.02, 0, .95); o.rotation_euler = (rad(-30), rad(-s * 24), 0)
        o = box((0, 0, 0), (.16, 1.5, 1.5), wood, .03); o.location = (BK + s * .45, -.2, .4); o.rotation_euler = (rad(-14), rad(s * 38), 0)
    b = piv("book", None, (BK, .05, 1.0)); b.rotation_quaternion = RX(-30).to_quaternion()
    for s in (-1, 1):
        f = lambda u, v, s=s, d=0: V((s * 2.15 * u, -.98 + 1.96 * v, .02 + .95 * u + .26 * sin(pi * min(1, u * 1.15)) - d))
        sheet(lambda u, v, s=s: f(u * 1.05, v * 1.06 - .03, s, .16), 12, 4, b, mat("#8C9583", "#6B7462"), thick=.08, line=.03)
        sheet(lambda u, v, s=s: f(u, v, s, .06), 12, 4, b, pg, thick=.14, line=.02)
        sheet(lambda u, v, s=s: f(u, v, s, -.02), 12, 4, b, pg, thick=.01, line=.02)
        for i in range(9):                                   # lines that only suggest text: not readable, not a manuscript
            w = (.72 if i % 4 == 3 else .86)
            a, e = (.96 - w, .9) if s < 0 else (.12, .1 + w * .92)
            sheet(lambda u, v, s=s, i=i, a=a, e=e: f(a + (e - a) * u, .87 - i * .092 + .018 * v, s, -.045), 14, 1, b, flat("#B8A183"), thick=.004, line=0, sub=0)
    for x, r, h in ((2.0, .5, .9),):                       # a small plant beside it
        loft([(BK + x, -2.7, z, q, q) for z, q in ((0, r * .75), (h, r))], None, mat("#C8896F", "#A56A52"))
        for i in range(9):
            a = i * 2.4
            lock([V((BK + x, -2.7, h)), V((BK + x + .3 * cos(a), -2.7 + .3 * sin(a), h + .8)), V((BK + x + 1.0 * cos(a), -2.7 + .6 * sin(a), h + 1.3 + .2 * (i % 3)))], .24, .05, None, mat("#93A877", "#728858"), line=.02)


# ---------------------------------------------------------------- poses: upper, forearm, hand, palm normal
P = dict(
    rest=((.20, .02, -1), (.10, .22, -1), (.04, .22, -1), (-1, .35, 0)),
    open=((.42, .15, -.85), (.60, .45, .66), (.75, .40, .52), (-.10, .75, .65)),
    shrug=((.38, .10, -.9), (.75, .55, .22), (.85, .50, .15), (.0, .35, 1)),
    chest=((.55, .30, -.8), (-.62, .62, .42), (-.90, .25, .28), (-.1, -1, .1)),
    dua=((.22, .42, -.85), (-.12, .72, .66), (-.05, .35, .9), (-.15, -.85, .4)),
    face=((.35, .75, -.35), (-.42, .42, .85), (-.55, .05, .8), (-.2, -1, 0)),
    mulut=((.30, .95, .02), (-.62, .62, .52), (-.95, .02, .22), (-.1, -1, -.1)),
    hold=((.75, .20, .62), (-.18, .16, 1), (-.75, -.12, .55), (-.55, -.2, -.8)),
    back=((.55, -.45, -.75), (.45, .10, -.9), (.45, .2, -.85), (-.6, .6, 0)),
    brace=((.35, .35, -.9), (.05, .75, -.55), (.05, .8, -.5), (-.6, .1, -.8)))


def ease(x, over=0):
    x = max(0, min(1, x))
    if not over: return x * x * (3 - 2 * x)
    y = x - 1
    return 1 + (over + 1) * y ** 3 + over * y * y


def track(t, keys, z=0.0):
    """keys: (start, duration, value[, overshoot]); each one glides from wherever the value is by then."""
    v = keys[0][2] if keys and keys[0][1] == 0 else z
    for k in keys:
        if t < k[0]: break
        q = ease((t - k[0]) / k[1], k[3] if len(k) > 3 else 0) if k[1] else 1
        v = v + (k[2] - v) * q if not isinstance(v, tuple) else tuple(tuple(a + (b - a) * q for a, b in zip(p, r)) for p, r in zip(v, k[2]))
    return v


def set_arm(nm, s, p):
    o = lambda v: V((v[0] * s, v[1], v[2])); d = "LR"[s > 0]
    u, f, h, n = p
    qu, qf, qh = K.aim(o(u), (0, 1, 0)), K.aim(o(f), (0, 1, .5) if abs(f[1]) < .7 else (0, .3, 1)), K.aim(o(h), o(n))
    ob = bpy.data.objects
    ob[nm + "_arm" + d].rotation_quaternion = qu
    ob[nm + "_elbow" + d].rotation_quaternion = qu.inverted() @ qf
    ob[nm + "_hand" + d].rotation_quaternion = qf.inverted() @ qh


X = 1.95


def build():
    """Karakter, ruangan, dan buku dalam satu scene; modifier dibekukan supaya render per gambar cepat."""
    global REST
    K.fresh()
    hands = (*P["rest"], 14, 7)
    K.put("dika", X, pose=(hands, hands)); K.put("rafi", -X, pose=(hands, hands))
    room(); book()
    K.stage("#EAD6B4", 1080, 1920, 10, 4, int(os.environ.get("SKALA", 100)))
    sc = bpy.context.scene
    sc.camera.data.type = "PERSP"; sc.eevee.taa_render_samples = 16
    ht = bpy.data.objects["dika_hat"]; bpy.context.view_layer.update()
    REST = ht.matrix_local.copy(); ht.parent = None
    # freeze modifiers so nothing is recomputed per frame
    dg = bpy.context.evaluated_depsgraph_get(); new = []
    for o in [o for o in bpy.data.objects if o.type == "MESH" and o.modifiers]:
        new.append((o, bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)))
    for o, me in new:
        o.modifiers.clear(); o.data = me


# ------------------------------------------------------------ halaman yang dibalik (kitab Arab: dari kiri layar ke kanan layar)
NU = 22
BAR = sorted(.87 - i * .092 for i in range(9)); VG = [0, .012] + [x for b in BAR for x in (b, b + .018)] + [.988, 1]; NV = len(VG) - 1
def halaman():
    v = [(0, 0, 0)] * ((NU + 1) * (NV + 1)); f = [(j * (NU + 1) + i, j * (NU + 1) + i + 1, (j + 1) * (NU + 1) + i + 1, (j + 1) * (NU + 1) + i) for j in range(NV) for i in range(NU)]
    me = bpy.data.meshes.new("halaman"); me.from_pydata(v, [], f); me.materials.append(K.mat("#F6EEDA", "#F0E2C4")); me.materials.append(K.flat(K.LINE)); me.materials.append(K.flat("#B8A183"))
    o = bpy.data.objects.new("halaman", me); bpy.context.collection.objects.link(o); o.parent = bpy.data.objects["book"]
    for q in me.polygons:
        i, j = q.index % NU, q.index // NU; q.use_smooth = True; q.material_index = 1 if i == NU - 1 or j in (0, NV - 1) else 2 if j % 2 == 0 and 2 < i < (16 if j % 8 == 0 else 19) else 0
    return o


UG = [0] + [.965 * i / (NU - 1) for i in range(1, NU)] + [.985]
def balik(o, q):
    """q 0..1: halaman bergerak dari sisi +x (kiri layar) ke -x."""
    o.hide_render = not 0 < q < 1
    if o.hide_render: return
    rest = lambda u, s: (s * 2.15 * u, .05 + .95 * u + .26 * sin(pi * min(1, u * 1.15)))
    th = rad(24 + 132 * q); arc, x, z = [(0, .05)], 0, .05
    for a, b in zip(UG, UG[1:]):
        h = th + rad(62) * sin(pi * q) * (.5 - (a + b) / 2) * (1 if q < .5 else 1); x += cos(h) * 2.40 * (b - a); z += sin(h) * 2.40 * (b - a); arc.append((x, z))
    w0, w1 = ease(1 - q / .28), ease((q - .72) / .28); co = []
    for v in VG:
        for u, (x, z) in zip(UG, arc):
            a, b = rest(u, 1), rest(u, -1); w = 1 - w0 - w1; co += [x * w + a[0] * w0 + b[0] * w1, -.98 + 1.96 * v, z * w + a[1] * w0 + b[1] * w1 + .03]
    o.data.vertices.foreach_set("co", co); o.data.update()
