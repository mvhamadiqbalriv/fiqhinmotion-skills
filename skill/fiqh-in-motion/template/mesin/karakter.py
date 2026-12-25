"""Dika & Rafi, chibi 3D faceless. blender -b -P karakter.py -- <out dir> <percent> [pair,turn,hands]
Facing +y, feet at z=0, about 7.1 units tall. Screen left = +x. s=+1 is the character's own right side.
Every limb hangs on a named empty, so the same model can be animated."""
import bpy, sys, os
from math import sin, cos, pi, radians as rad
from mathutils import Vector as V, Matrix as M

ESP, LINEN, SAGE, OLIVE, TERA, SAND = "#5B4732", "#EAE0CD", "#8C9583", "#66695E", "#C8896F", "#C5AD95"
SKIN, SKIN_S = "#FFD0B0", "#F0AE8C"
HAIR, HAIR_S = "#4F382C", "#38261E"
LINE = "#4A3024"
_m = {}


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


def mat(base, shade=None):
    """Two-tone cel shading with a soft edge; the shade colour is chosen, not just darker."""
    if (base, shade) in _m:
        return _m[base, shade]
    m = bpy.data.materials.new(base)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    b = lin(base)
    sh = lin(shade) if shade else tuple(x * k for x, k in zip(b[:3], (.66, .60, .56))) + (1,)
    d, r, c, e, o = [n.new("ShaderNode" + t) for t in ("BsdfDiffuse", "ShaderToRGB", "ValToRGB", "Emission", "OutputMaterial")]
    d.inputs[0].default_value = (1, 1, 1, 1)
    c.color_ramp.elements[0].position, c.color_ramp.elements[0].color = .30, sh
    c.color_ramp.elements[1].position, c.color_ramp.elements[1].color = .48, b
    l.new(d.outputs[0], r.inputs[0]); l.new(r.outputs[0], c.inputs[0])
    l.new(c.outputs[0], e.inputs[0]); l.new(e.outputs[0], o.inputs[0])
    _m[base, shade] = m
    return m


def flat(col, cull=False):
    key = (col, "flat", cull)
    if key not in _m:
        m = bpy.data.materials.new("flat" + col)
        m.use_nodes = True
        n = m.node_tree.nodes
        n.clear()
        e, o = n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial")
        e.inputs[0].default_value = lin(col)
        m.node_tree.links.new(e.outputs[0], o.inputs[0])
        m.use_backface_culling = m.use_backface_culling_shadow = cull
        _m[key] = m
    return _m[key]


def piv(name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    e.parent, e.location = parent, loc
    e.rotation_mode = "QUATERNION"
    return e


def mesh(verts, faces, parent, m, thick=0, line=.034, sub=1, remesh=0):
    me = bpy.data.meshes.new("m")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    if not thick:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("m", me)
    bpy.context.collection.objects.link(ob)
    ob.parent = parent
    me.materials.append(m)
    me.materials.append(flat(LINE, True))
    if remesh:
        r = ob.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = remesh; r.use_smooth_shade = True
        s = ob.modifiers.new("s", "SMOOTH"); s.iterations = 3 if remesh < .02 else 5; s.factor = .5
    if thick:
        t = ob.modifiers.new("t", "SOLIDIFY"); t.thickness = thick; t.offset = 0
    if sub:
        s = ob.modifiers.new("sub", "SUBSURF"); s.levels = s.render_levels = sub
    if line:
        t = ob.modifiers.new("line", "SOLIDIFY")
        t.thickness, t.offset, t.use_flip_normals, t.material_offset = line, 1, True, 1
        t.use_rim = False
    for p in me.polygons:
        p.use_smooth = True
    return ob


def sheet(fn, nu, nv, parent, m, thick=.05, wrap=False, **kw):
    """Grid surface fn(u, v), u and v from 0 to 1."""
    vs = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu if wrap else nu + 1)]
    w = nu if wrap else nu + 1
    fs = [(j * w + i, j * w + (i + 1) % w, (j + 1) * w + (i + 1) % w, (j + 1) * w + i) for j in range(nv) for i in range(nu)]
    return mesh(vs, fs, parent, m, thick=thick, **kw)


def loft(rings, parent, m, n=28, p=2.0, **kw):
    """Closed tube through rings (x, y, z, rx, ry). p > 2 = squarer."""
    vs, fs = [], []
    f = lambda c: (abs(c) ** (2 / p)) * (1 if c >= 0 else -1)
    for x, y, z, rx, ry in rings:
        vs += [(x + rx * f(cos(2 * pi * i / n)), y + ry * f(sin(2 * pi * i / n)), z) for i in range(n)]
    for j in range(len(rings) - 1):
        fs += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    for j, r in ((0, rings[0]), (len(rings) - 1, rings[-1])):
        vs.append(r[:3])
        fs += [(len(vs) - 1, j * n + i, j * n + (i + 1) % n) for i in range(n)]
    return mesh(vs, fs, parent, m, **kw)


def ball(r, c, parent, m, **kw):
    r = (r,) * 3 if not hasattr(r, "__len__") else r
    rings = [(c[0], c[1], c[2] + r[2] * sin(a), r[0] * cos(a), r[1] * cos(a)) for a in [rad(-88 + 176 * i / 14) for i in range(15)]]
    return loft(rings, parent, m, **kw)


def catmull(pts, k):
    out, P = [], [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        a, b, c, d = [V(q) for q in P[i - 1:i + 3]]
        for j in range(k):
            t = j / k
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [V(pts[-1])]


def lock(pts, w, th, parent, m, taper=1.0, **kw):
    """A pointed strand of hair along pts, flattened against the head (centre = origin)."""
    c = catmull(pts, 5)
    n, vs, fs = 10, [], []
    for i, q in enumerate(c):
        t = i / (len(c) - 1)
        d = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized()
        out = V((q.x, q.y, q.z * .2)); out = (out - d * out.dot(d)).normalized()
        side = d.cross(out)
        k = max(.015, (1 - t ** 1.7) * taper * (.8 + .2 * sin(pi * t)))
        vs += [q + side * (w * k * cos(2 * pi * j / n)) + out * (th * k * sin(2 * pi * j / n)) for j in range(n)]
    for i in range(len(c) - 1):
        fs += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    fs += [tuple(range(n)), tuple(range(len(vs) - n, len(vs)))]
    return mesh(vs, fs, parent, m, **kw)


def capsule(a, b, r0, r1, n=10):
    a, b = V(a), V(b)
    d = (b - a).normalized()
    x = d.orthogonal().normalized(); y = d.cross(x)
    vs, fs, R = [], [], []
    for i in range(5):
        t = -pi / 2 + i * pi / 8
        R.append((a + d * r0 * sin(t), max(.002, r0 * cos(t))))
    for i in range(5):
        t = i * pi / 8
        R.append((b + d * r1 * sin(t), max(.002, r1 * cos(t))))
    for c, r in R:
        vs += [c + x * r * cos(2 * pi * j / n) + y * r * sin(2 * pi * j / n) for j in range(n)]
    for i in range(len(R) - 1):
        fs += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    fs += [tuple(range(n)), tuple(range(len(vs) - n, len(vs)))]
    return vs, fs


def join(parts):
    vs, fs = [], []
    for v, f in parts:
        fs += [tuple(i + len(vs) for i in q) for q in f]
        vs += v
    return vs, fs


def hand(parent, s, curl=20, spread=9):
    """Fingers along -z, palm faces +y, thumb on the s side: four fingers and a thumb, one skin."""
    P = [capsule((x, 0, -.08), (x * 1.12, 0, -.27), .105, .088) for x in (-.125, -.042, .042, .125)]
    P.append(capsule((0, 0, .12), (0, 0, -.1), .125, .13))                       # wrist
    for i, (ln, r) in enumerate(((.27, .060), (.32, .062), (.29, .061), (.21, .054))):   # index .. little
        x = s * (.174 - .116 * i)
        a, p = rad(spread * (1.4 - i) * s), V((x, 0, -.31 - .02 * (i in (1, 2))))
        for k in range(2):
            c = rad(curl * (.6 + k))
            d = V((sin(a) * cos(c), sin(c), -cos(a) * cos(c)))
            q = p + d * ln * (.56 if k == 0 else .44)
            P.append(capsule(p, q, r, r * .94))
            p = q
    t0, t1, t2 = V((s * .13, .03, -.10)), V((s * .30, .07, -.17)), V((s * .40, .10, -.30))
    P += [capsule(t0, t1, .085, .068), capsule(t1, t2, .068, .058)]
    v, f = join(P)
    return mesh(v, f, parent, mat(SKIN, SKIN_S), remesh=.0135, sub=0, line=.024)


def aim(d, nrm):
    """Local -z along d, local +y towards nrm."""
    z = -V(d).normalized(); y = V(nrm); y = (y - z * y.dot(z)).normalized(); x = y.cross(z)
    return M((x, y, z)).transposed().to_quaternion()


def arm(nm, body, s, pose, cloth, cuff):
    """pose = (upper dir, forearm dir, hand dir, palm normal, curl, spread), x given as 'outwards'."""
    o = lambda v: V((v[0] * s, v[1], v[2]))
    u, f, h, pn, curl, spread = pose
    side = "R" if s > 0 else "L"
    sh = piv(nm + "_arm" + side, body, (s * .60, 0, 3.98))
    qu, qf, qh = aim(o(u), (0, 1, 0)), aim(o(f), (0, 1, .5)), aim(o(h), o(pn))
    sh.rotation_quaternion = qu
    loft([(0, 0, .26, .10, .10), (0, 0, .2, .21, .21), (0, 0, .04, .285, .285), (0, 0, -.35, .30, .30), (0, 0, -.72, .305, .305),
          (0, 0, -.92, .26, .26), (0, 0, -1.0, .1, .1)], sh, cloth)
    el = piv(nm + "_elbow" + side, sh, (0, 0, -.72))
    el.rotation_quaternion = qu.inverted() @ qf
    L = .5 if cuff == "roll" else .66
    loft([(0, 0, .3, .1, .1), (0, 0, .22, .25, .25), (0, 0, 0, .305, .305), (0, 0, -L * .6, .31, .31), (0, 0, -L, .28, .28), (0, 0, -L - .02, .2, .2)], el, cloth)
    if cuff == "roll":
        for z, r in ((-L + .10, .335), (-L - .06, .32)):
            loft([(0, 0, z + .1, r - .06, r - .06), (0, 0, z + .06, r, r), (0, 0, z - .06, r, r), (0, 0, z - .1, r - .06, r - .06)], el, cloth)
    else:
        loft([(0, 0, -L + .1, .27, .27), (0, 0, -L + .07, .315, .315), (0, 0, -L - .07, .315, .315), (0, 0, -L - .1, .25, .25)], el, cloth)
    loft([(0, 0, -.2, .15, .15), (0, 0, -L - .1, .15, .15), (0, 0, -L - .24, .135, .135)], el, mat(SKIN, SKIN_S))
    wr = piv(nm + "_hand" + side, el, (0, 0, -L - .27))
    wr.rotation_quaternion = qf.inverted() @ qh
    hand(wr, s, curl, spread)


# ------------------------------------------------------------------ head
HR = V((1.02, .96, 1.06))


def on(th, z, off=0.0):
    """Point on the head: th in degrees, 90 = the face, 0 = the character's right (+x)."""
    k = max(0, 1 - (z / HR.z) ** 2) ** .5
    a = rad(th)
    return V(((HR.x * k + off) * cos(a), (HR.y * k + off) * sin(a), z))


def head(nm, body, tilt):
    h = piv(nm + "_head", body, (0, 0, 4.42))
    h.rotation_quaternion = M.Rotation(rad(tilt), 3, "Y").to_quaternion()
    loft([(0, 0, -.35, .3, .3), (0, 0, .3, .3, .3)], h, mat(SKIN, SKIN_S))
    g = piv(nm + "_skull", h, (0, .04, 1.06))
    # softly squared chibi head, a little wider at the cheeks
    ring = []
    for i in range(19):
        a = rad(-88 + 176 * i / 18)
        w = 1 + (.05 if a < 0 else 0) * sin(-2 * a if a < 0 else 0)
        ring.append((0, 0, HR.z * sin(a), HR.x * cos(a) ** .86 * w, HR.y * cos(a) ** .9))
    loft(ring, g, mat(SKIN, SKIN_S), n=40, p=2.15)
    for s in (1, -1):
        e = ball((.15, .21, .27), (s * 1.08, -.05, -.26), g, mat(SKIN, SKIN_S))
        ball((.06, .10, .15), (s * 1.18, .03, -.26), g, mat(SKIN_S, SKIN_S), line=0)
    return g


def hair(g, front):
    m = mat(HAIR, HAIR_S)

    def cap(u, v):                                       # back and top shell, open in front of the face
        th = 90 + 62 + u * (360 - 124)
        z = .98 - v * (.55 + 1.07 * min(1, min(u, 1 - u) * 5.5) ** .8)
        return on(th, z, .10 + .05 * sin(pi * v))
    sheet(cap, 40, 14, g, m, thick=.10)
    ball((1.09, 1.03, .62), (0, -.02, .52), g, m)
    # sides and nape: two staggered rows of strands with flicked ends
    for i, th in enumerate(range(172, 370, 18)):
        side = min(abs(th - 180), abs(th - 360)) < 22
        z1 = (-.56 if side else -.88) + .07 * (i % 2)
        fl = .13 if i % 2 else .2
        lock([on(th, .55, .1), on(th + 2, .1, .16), on(th + 3, z1 + .28, .14), on(th + (9 if i % 2 else -7), z1, fl)], .27, .12, g, m)
    for i, th in enumerate(range(181, 362, 20)):
        lock([on(th, .6, .16), on(th, .15, .23), on(th + 6, -.38, .30 + .06 * (i % 2))], .25, .10, g, m)
    for s in (1, -1):                                    # hair in front of the ears + a flick that stands out
        a = lambda d: 90 - s * d
        lock([on(a(60), .62, .08), on(a(66), .2, .13), on(a(66), -.10, .14), on(a(55), -.46, .08)], .27, .11, g, m)
        lock([on(a(72), .62, .1), on(a(77), .2, .16), on(a(80), -.1, .16), on(a(72), -.52, .12)], .22, .10, g, m)
        lock([on(a(76), .6, .1), on(a(82), .2, .17), on(a(84), -.12, .22), on(a(80), -.3, .36)], .24, .11, g, m)
        lock([on(a(90), .5, .12), on(a(96), .18, .24), on(a(94), .02, .46)], .2, .10, g, m)
    for th, z1, dth, w in front:
        lock([on(th, .80, .07), on(th + dth * .35, .5 + z1 * .3, .13), on(th + dth, z1, .07)], w, .09, g, m)


def rafi(root, pose):
    nm = root.name
    sage, sand = mat("#9BA383", "#76805F"), mat("#CFAE8C", "#B08D6C")
    body = piv(nm + "_body", root)
    prof = lambda z: .66 + .22 * (1 - (z - 2.15) / 2.2) - .38 * max(0, (z - 3.95) / .5) ** 2   # half width of the koko
    tor = [(0, 0, z, prof(z), prof(z) * .70 + .02) for z in (2.15, 2.2, 2.5, 2.9, 3.3, 3.7, 3.95, 4.15, 4.3, 4.42)]
    loft([(0, 0, 2.13, .85, .6)] + tor, body, sage, n=40, p=2.3)
    f = lambda c: (abs(c) ** (2 / 2.3)) * (1 if c >= 0 else -1)

    def skin(x, z, off):                                 # a point on the front of the koko
        rx, ry = prof(z) + 0, prof(z) * .70 + .02
        return V((x, ry * max(0, 1 - (abs(x) / rx) ** 2.3) ** (1 / 2.3) + off, z))
    sheet(lambda u, v: skin(-.13 + .26 * u, 4.27 - v * 2.09, .02), 4, 16, body, sage, thick=.04, line=.022)
    for z in (4.12, 3.74, 3.36, 2.98):
        ball((.06, .035, .06), skin(0, z, .055), body, mat("#6E7656"), line=.018)
    sheet(lambda u, v: skin(-.60 + .38 * u, 3.72 - v * (.44 + .06 * (1 - abs(2 * u - 1))), .02), 6, 6, body, sage, thick=.04, line=.022)
    sheet(lambda u, v: skin(-.60 + .38 * u, 3.72 - v * .07, .045), 6, 2, body, sage, thick=.03, line=.02)
    for s in (1, -1):                                    # side slits
        sheet(lambda u, v: V((s * (prof(2.15 + v * .4) + .012), -.03 + .06 * u, 2.13 + v * .4)), 1, 4, body, flat(LINE), thick=.01, line=0, sub=0)
    # stand collar, open at the throat
    sheet(lambda u, v: V(((.37 - .01 * v) * cos(a := rad(90 + 11 + u * 338)), (.36 - .01 * v) * sin(a), 4.28 + .25 * v)), 30, 3, body, sage, thick=.07)
    for s in (1, -1):
        lg = piv(nm + "_leg" + "LR"[s > 0], root, (s * .37, 0, 2.3))
        loft([(0, 0, .1, .40, .42), (0, 0, -.3, .41, .46), (0, 0, -.9, .39, .43), (0, 0, -1.4, .41, .44), (0, 0, -1.68, .36, .38),
              (0, 0, -1.78, .30, .32)], lg, sand, p=2.2)
        sheet(lambda u, v: V((.365 * cos(a := 2 * pi * u), .385 * sin(a), -1.62 - .13 * v)), 24, 2, lg, sand, thick=.05, wrap=True)
        ft = piv(nm + "_foot" + "LR"[s > 0], lg, (0, 0, -1.8))
        ft.rotation_quaternion = M.Rotation(rad(-s * 10), 3, "Z").to_quaternion()
        dk = mat("#6B4A38", "#4B3226")
        P = [capsule((0, -.2, -.12), (0, .3, -.2), .23, .2)]
        P += [capsule((-s * (-.17 + .087 * i), .36, -.26), (-s * (-.17 + .087 * i), .56 - .035 * i, -.27), .085, .095 - .009 * i) for i in range(5)]
        v, q = join(P)
        mesh(v, q, ft, mat(SKIN, SKIN_S), remesh=.025, sub=0, line=.026)
        ol = lambda z, k: (0, .13, z, .34 * k, .62 * k)
        loft([ol(-.49, .9), ol(-.47, 1), ol(-.38, 1), ol(-.36, .93)], ft, dk, p=2.6)
        for y, r in ((.27, .285), (-.02, .30)):          # two straps
            sheet(lambda u, v: V((r * 1.02 * cos(a := pi * u), y - .11 + .22 * v, -.38 + (r + .07) * sin(a) ** .8)), 14, 3, ft, dk, thick=.06)
    g = head(nm, body, -3)
    hair(g, [(46, .10, 9, .22), (59, .30, 8, .20), (71, .44, 6, .16), (134, .10, -9, .22), (121, .30, -8, .20), (109, .44, -6, .16)])
    ht = piv(nm + "_hat", g, (0, -.02, .5))
    ht.rotation_quaternion = (M.Rotation(rad(5), 3, "X") @ M.Rotation(rad(3), 3, "Y")).to_quaternion()
    loft([(0, 0, -.06, 1.0, .96), (0, 0, -.05, 1.19, 1.13), (0, 0, .1, 1.2, 1.14), (0, 0, .45, 1.13, 1.08), (0, 0, .76, 1.05, 1.0),
          (0, 0, .85, 1.0, .95), (0, 0, .905, .85, .8), (0, 0, .92, .4, .4)], ht, mat("#5A4133", "#3F2C22"), n=44, p=2.1)
    for s in (1, -1):
        arm(nm, body, s, pose[0 if s > 0 else 1], sage, "band")


def dika(root, pose):
    nm = root.name
    camel, oliv, tee = mat("#C99760", "#A37243"), mat("#6F6C55", "#524F3D"), mat("#F1E4CC", "#D4C0A0")
    body = piv(nm + "_body", root)
    prof = lambda z: .61 + .10 * (1 - (z - 2.4) / 2) - .32 * max(0, (z - 3.95) / .5) ** 2
    loft([(0, 0, 2.38, .6, .42)] + [(0, 0, z, prof(z), prof(z) * .68) for z in (2.4, 2.5, 2.9, 3.3, 3.7, 3.95, 4.15, 4.3, 4.42)], body, tee, n=40, p=2.3)
    p = 2.3
    f = lambda c: (abs(c) ** (2 / p)) * (1 if c >= 0 else -1)

    def coat(th, z, off=0.0):
        k = prof(z) + .10 + .10 * max(0, 3.4 - z) + off
        return V((k * f(cos(rad(th))), (k * .72 + .02) * f(sin(rad(th))), z))
    gap = lambda z: 11 + 15 * min(1, max(0, (4.35 - z) / 2.1))
    Z = lambda v: 4.36 - v * 2.10
    sheet(lambda u, v: coat(90 + gap(Z(v)) + u * (360 - 2 * gap(Z(v))), Z(v)), 60, 16, body, camel, thick=.08)
    for s in (1, -1):                                    # front edges, collar flaps
        e = lambda u, v: coat(90 - s * (gap(Z(v)) + 1 + 9 * u), Z(v), .05)
        sheet(e, 3, 16, body, camel, thick=.03, line=.022)
        def fl(u, v, s=s):
            th = 90 - s * (12 + 168 * u)
            tip = max(0, 1 - u * 3.2)
            r0, r1 = .40, .60 + .10 * tip
            r = r0 + (r1 - r0) * v
            return V((r * cos(rad(th)) * 1.04, r * .86 * sin(rad(th)) + .05 * v * tip, 4.52 - v * (.22 + .30 * tip) + .05 * sin(pi * v)))
        sheet(fl, 20, 4, body, camel, thick=.06)
    for z in (3.75, 3.35, 2.95, 2.55):
        ball((.055, .035, .055), coat(90 - (gap(z) + 6), z, .08), body, mat("#7C5632"), line=.018)
    pk = lambda u, v: coat(116 + 22 * u + 0, 3.70 - v * (.46 + .06 * (1 - abs(2 * u - 1))), .05)
    sheet(pk, 6, 6, body, camel, thick=.04, line=.022)
    sheet(lambda u, v: coat(115 + 24 * u, 3.72 - v * .13, .08), 6, 2, body, camel, thick=.03, line=.02)
    for s in (1, -1):
        lg = piv(nm + "_leg" + "LR"[s > 0], root, (s * .37, 0, 2.4))
        loft([(0, 0, .15, .38, .42), (0, 0, -.3, .40, .45), (0, 0, -.9, .38, .42), (0, 0, -1.45, .38, .41), (0, 0, -1.72, .34, .36),
              (0, 0, -1.8, .28, .3)], lg, oliv, p=2.2)
        sheet(lambda u, v: V((.345 * cos(a := 2 * pi * u), .365 * sin(a), -1.66 - .14 * v)), 24, 2, lg, oliv, thick=.05, wrap=True)
        ft = piv(nm + "_foot" + "LR"[s > 0], lg, (0, 0, -1.9))
        ft.rotation_quaternion = M.Rotation(rad(-s * 12), 3, "Z").to_quaternion()
        up, cr = mat("#94705A", "#6F503E"), mat("#F3E9D6", "#D6C6A8")
        ol = lambda z, k, y=.14: (0, y, z, .345 * k, .64 * k)
        loft([ol(-.49, .92), ol(-.47, 1), ol(-.36, 1), ol(-.33, .94)], ft, cr, p=2.5)
        loft([(0, .13, -.36, .31, .58), (0, .10, -.24, .32, .56), (0, .0, -.08, .29, .42), (0, -.12, .06, .25, .28), (0, -.13, .12, .2, .22)], ft, up, p=2.3)
        ball((.275, .24, .17), (0, .53, -.26), ft, cr)
        for i in range(3):
            y, z = .40 - .12 * i, -.075 + .07 * i
            v, q = capsule((-.14, y, z), (.14, y, z), .032, .032)
            mesh(v, q, ft, cr, sub=0, line=.018)
    g = head(nm, body, 7)
    hair(g, [(38, -.02, 8, .24), (52, .06, 13, .26), (67, .08, 14, .27), (83, .17, 14, .27), (99, .22, 12, .25), (113, .10, 12, .26), (127, -.02, 10, .25), (140, -.05, 4, .22)])
    ht = piv(nm + "_hat", g, (0, -.10, .46))
    ht.rotation_quaternion = (M.Rotation(rad(13), 3, "X") @ M.Rotation(rad(5), 3, "Y")).to_quaternion()
    kn = mat("#B49A84", "#8F7663")

    def dome(u, v):                                      # ribbed knit
        a, b = 2 * pi * u, v * pi / 2 * .9999
        r = cos(b) ** .8 * (1.2 + .014 * cos(48 * a) * (1 - v * .7))
        return V((r * cos(a), r * .95 * sin(a), .06 + 1.02 * sin(b)))
    o1 = sheet(dome, 192, 30, ht, kn, thick=.03, wrap=True, sub=0)
    o2 = sheet(lambda u, v: V(((r := 1.245 + .016 * cos(96 * pi * u) + .02 * sin(pi * v)) * cos(2 * pi * u), r * .95 * sin(2 * pi * u), -.06 + .27 * v)),
          192, 4, ht, kn, thick=.07, wrap=True, sub=0)
    ball((.13, .13, .05), (0, 0, 1.075), ht, kn, line=0)
    for ob, w, rows in ((o1, 6, 27), (o2, 4, 9)):        # darker stitches between the ribs
        ob.data.materials.append(mat("#97806C", "#7B6555")); ob.data.materials.append(flat(LINE, True))
        for q in ob.data.polygons:
            i, j = q.index % 192, q.index // 192
            if i % w == 0 and j < rows and (ob is o2 or j % 3):
                q.material_index = 2
    for s in (1, -1):
        arm(nm, body, s, pose[0 if s > 0 else 1], camel, "roll")


# pose: upper, forearm, hand, palm normal, curl, spread
REST = ((.20, .02, -1), (.10, .14, -1), (.04, .16, -1), (-1, .35, 0), 24, 3)
OPEN = ((.42, .12, -.85), (.62, .42, .66), (.80, .22, .56), (-.10, .92, .30), 7, 13)
POCKET = ((.62, -.12, -.8), (-.42, .16, -.9), (-.85, -.12, -.5), (-.3, -.9, 0), 80, 0)
WHO = {"rafi": (rafi, (OPEN, REST)), "dika": (dika, (POCKET, OPEN))}


def put(who, x, yaw=0, tag="", pose=None):
    r = piv(who + tag, None, (x, 0, 0))
    r.rotation_quaternion = M.Rotation(rad(yaw), 3, "Z").to_quaternion()
    WHO[who][0](r, pose or WHO[who][1])
    v = [(1.35 * cos(2 * pi * i / 40), .62 * sin(2 * pi * i / 40), 0) for i in range(40)]
    sh = mesh(v, [tuple(range(40))], None, flat("#CDBDA2"), line=0, sub=0)
    sh.location = (x, -.05, -.0)
    return r


def stage(bg, w, h, scale, z, pct, cam=(0, 40, 6.5), aimz=None):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, pct
    sc.eevee.taa_render_samples = 48
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    # flat backdrop far behind; the world only gives a little fill light
    b = sc.world.node_tree.nodes.get("Background") or sc.world.node_tree.nodes.new("ShaderNodeBackground")
    b.inputs[0].default_value, b.inputs[1].default_value = (1, 1, 1, 1), .30
    mesh([(-90, -30, -60), (90, -30, -60), (90, -30, 60), (-90, -30, 60)], [(0, 1, 2, 3)], None, flat(bg), line=0, sub=0)
    l = bpy.data.lights.new("sun", "SUN"); l.energy, l.angle = 2.6, rad(6)
    o = bpy.data.objects.new("sun", l); bpy.context.collection.objects.link(o)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = V((-.45, -.85, -.75)).to_track_quat("-Z", "Y")
    c = bpy.data.cameras.new("c"); c.type, c.ortho_scale = "ORTHO", scale
    co = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(co)
    co.location = cam; co.rotation_mode = "QUATERNION"
    co.rotation_quaternion = (V((cam[0], 0, z)) - V(cam)).to_track_quat("-Z", "Y")
    sc.camera = co


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _m.clear()


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    out, pct = os.path.abspath(a[0]), int(a[1])
    what = a[2].split(",") if len(a) > 2 else ["pair", "rafi", "dika", "hands"]
    os.makedirs(out, exist_ok=True)
    for w in what:
        fresh()
        if w == "pair":
            put("dika", 2.1); put("rafi", -2.1)
            stage("#EFE6D5", 1920, 1440, 10.8, 3.55, pct)
        elif w in WHO:
            for i, yaw in enumerate((0, 40, 90, 180)):
                put(w, 6.0 - 4.0 * i, yaw, str(i))
            stage("#DCE0D2" if w == "rafi" else "#E6DAC6", 2400, 1200, 16.6, 3.55, pct)
        elif w == "hands":
            put("dika", 2.1); put("rafi", -2.1)
            stage("#EFE6D5", 1920, 960, 4.2, 3.95, pct)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, w + ".blend"), compress=True) if w == "pair" else None
        bpy.context.scene.render.filepath = os.path.join(out, w + ".png")
        bpy.ops.render.render(write_still=True)
