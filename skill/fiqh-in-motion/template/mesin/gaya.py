"""Gaya visual Fiqh in Motion di atas ruang.py: tekstur, cahaya jendela, garis cahaya tepi, bayangan sudut, latar kabur."""
import bpy, os
from math import sin, cos, pi, radians as rad
from mathutils import Vector as V
import ruang as A, karakter as K

WOOD = ("#B98357", "#A06C45", "#7A4F33", "#C79A70", "#C99A6E", "#C39367")
KAIN = {"#C99760": "twill", "#9BA383": "garis", "#6F6C55": "twill", "#CFAE8C": "twill", "#F1E4CC": "halus", "#B49A84": "rajut", "#97806C": "rajut", "#94705A": "halus", "#5A4133": "beludru", "#F3E6CF": "garis"}
LUAR = ("#F6F0D2", "#A9B98A", "#93A877", "#BCC99B")                 # langit dan pohon di jendela tetap menyala
SUN = V((.52, -.95, -.40))                                  # cahaya utama datang dari sisi jendela (kanan layar)
TOKOH = ("dika", "rafi")                                    # awalan nama yang mendapat bahan karakter; pemeran.py menambah isinya
RIM = V((-.72, -.42, .55)).normalized()


def grade(m, base, shade, kind, room, axis="X"):
    """Bangun ulang satu material: tiga nada, tepi bayangan seperti kuas, tekstur, bayangan sudut, garis cahaya."""
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    N = lambda t: n.new("ShaderNode" + t)
    def math(op, a, b=None, clamp=False):
        q = N("Math"); q.operation, q.use_clamp = op, clamp
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): q.inputs[i].default_value = x
            else: l.new(x, q.inputs[i])
        return q.outputs[0]
    def rng(x, a, b, c=0.0, d=1.0):
        q = N("MapRange"); q.interpolation_type = "SMOOTHSTEP"; l.new(x, q.inputs[0])
        for i, v in enumerate((a, b, c, d)): q.inputs[i + 1].default_value = v
        return q.outputs[0]
    co = N("TexCoord").outputs["Object"]
    def noise(sc, stretch=(1, 1, 1), det=3, dist=0):
        mp = N("Mapping"); l.new(co, mp.inputs[0]); mp.inputs["Scale"].default_value = stretch
        q = N("TexNoise"); l.new(mp.outputs[0], q.inputs["Vector"]); q.inputs["Scale"].default_value = sc; q.inputs["Detail"].default_value = det; q.inputs["Distortion"].default_value = dist
        return q.outputs[0]
    def wave(sc, rot=(0, 0, 0), dist=0.0, prof="SIN"):
        mp = N("Mapping"); l.new(co, mp.inputs[0]); mp.inputs["Rotation"].default_value = [rad(a) for a in rot]
        q = N("TexWave"); q.wave_profile = prof; l.new(mp.outputs[0], q.inputs["Vector"]); q.inputs["Scale"].default_value = sc; q.inputs["Distortion"].default_value = dist; q.inputs["Detail Scale"].default_value = 2
        return q.outputs["Fac"]
    dev = lambda x, k: math("MULTIPLY", math("SUBTRACT", x, .5), k)              # simpangan sekitar nol
    # --- tekstur: 1 + simpangan
    tx = dev(noise(1.1 if room else 2.2, det=5), .22 if room else .16)            # sapuan cat air
    add = lambda x: math("ADD", tx, x)
    if kind == "kayu":
        s = {"X": (.10, 1.6, 1.6), "Y": (1.6, .10, 1.6), "Z": (1.6, 1.6, .10)}[axis]
        tx = add(dev(noise(7, s, 6, .6), .42)); tx = add(math("MULTIPLY", rng(noise(3.2, s, 2, 1.2), .60, .66), -.10))
    elif kind == "twill": tx = add(dev(wave(9, (0, 38, 0), .4), .075)); tx = add(dev(noise(26, det=2), .16))
    elif kind == "garis": tx = add(dev(wave(4.6, (0, 0, 0), .25), .07)); tx = add(dev(noise(24, (1, 1, .25), 2), .14))
    elif kind == "rajut": tx = add(dev(wave(5.5, (0, 90, 0), 1.6), .16)); tx = add(dev(noise(30, det=2), .26))
    elif kind == "beludru": tx = add(dev(noise(34, det=2), .22))
    elif kind == "halus": tx = add(dev(noise(20, det=2), .10))
    elif kind == "rambut": tx = add(dev(noise(4.0, (2.4, 2.4, .2), 1), .34))
    elif kind == "karpet": tx = add(dev(noise(22, det=2), .30)); tx = add(math("MULTIPLY", rng(wave(1.15, (0, 0, 90)), .80, .88), .12))
    elif kind == "dinding": tx = add(dev(noise(11, det=4), .07))
    if kind == "kulit": tx = dev(noise(1.6, det=2), .05)
    tex = math("ADD", tx, 1.0)
    # --- cahaya: garis batas bayangan dibuat tidak rata
    d, s2r, bw = N("BsdfDiffuse"), N("ShaderToRGB"), N("RGBToBW")
    d.inputs[0].default_value = (1, 1, 1, 1); l.new(d.outputs[0], s2r.inputs[0]); l.new(s2r.outputs[0], bw.inputs[0])
    lit = math("ADD", bw.outputs[0], dev(noise(4.5, det=4), .10 if kind == "kulit" else .20))
    r = N("ValToRGB"); e = r.color_ramp.elements; b = K.lin(base); f = (.77, .73, .71) if room else (1, 1, 1)
    sh = K.lin(shade) if shade else [x * k for x, k in zip(b, (.62, .54, .52, 1))]
    dark = .86 if not room else .90
    e[0].position, e[0].color = .30, [min(1, x * k * dark) for x, k in zip(sh[:3], f)] + [1]
    e[1].position, e[1].color = .46, [x * k for x, k in zip(b[:3], f)] + [1]
    h = e.new(1.0); h.color = [min(1, x * k * q) for x, k, q in zip(b[:3], f, (1.0, 1.05, 1.12) if kind == "kulit" else (1.20, 1.13, 1.0))] + [1]
    h = e.new(.74); h.color = [min(1, x * k * q) for x, k, q in zip(b[:3], f, (1.03, 1.01, .97))] + [1]
    l.new(lit, r.inputs[0])
    ao = N("AmbientOcclusion"); ao.inputs["Distance"].default_value = .9 if room else .45; ao.samples = 8
    ab = N("RGBToBW"); l.new(ao.outputs["Color"], ab.inputs[0])
    k = math("MULTIPLY", tex, rng(ab.outputs[0], .25, .95, .70, 1.0))
    mul = N("VectorMath"); mul.operation = "SCALE"; l.new(r.outputs[0], mul.inputs[0]); l.new(k, mul.inputs["Scale"])
    out = mul.outputs[0]
    def glow(x, col):
        nonlocal out
        q, w = N("VectorMath"), N("VectorMath"); q.operation, w.operation = "SCALE", "ADD"
        q.inputs[0].default_value = col; l.new(x, q.inputs["Scale"]); l.new(out, w.inputs[0]); l.new(q.outputs[0], w.inputs[1]); out = w.outputs[0]
    g = N("NewGeometry")
    def dot(v):
        q = N("VectorMath"); q.operation = "DOT_PRODUCT"; l.new(g.outputs["Normal"], q.inputs[0]); q.inputs[1].default_value = v; return q.outputs["Value"]
    if not room:
        lw = N("LayerWeight"); lw.inputs[0].default_value = .5
        glow(math("MULTIPLY", rng(lw.outputs["Facing"], .52, .70), rng(dot(RIM), .02, .30)), (.62, .47, .24) if kind != "beludru" else (.16, .12, .07))
    if kind == "rambut":                                     # pita kilap rambut
        band = math("ADD", dot(V((-.25, .55, .80)).normalized()), dev(noise(3, (2.4, 2.4, .12), 0), .16))
        glow(math("MULTIPLY", rng(band, .82, .90), rng(band, 1.03, .95)), (.085, .050, .030))
    em, o = N("Emission"), N("OutputMaterial"); l.new(out, em.inputs[0]); l.new(em.outputs[0], o.inputs[0])


def trans(col, a):
    """Lembar cahaya tembus pandang."""
    m = bpy.data.materials.new("cahaya"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    t, e, x, o = (n.new("ShaderNode" + q) for q in ("BsdfTransparent", "Emission", "MixShader", "OutputMaterial"))
    e.inputs[0].default_value = K.lin(col); x.inputs[0].default_value = a
    l.new(t.outputs[0], x.inputs[1]); l.new(e.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"
    return m


def extras():
    """Detail ruangan tambahan."""
    # tanaman menjuntai dan kotak di atas rak
    K.loft([(5.1, -4.9, 8.8 + z, r, r) for z, r in ((0, .42), (.05, .5), (.7, .62), (.85, .64))], None, K.mat("#C8896F", "#A56A52"))
    for i in range(13):
        a, q = i * 2.4, .8 + .5 * (i % 3)
        K.lock([V((5.1, -4.9, 9.6)), V((5.1 + .7 * cos(a), -4.7 + .4 * sin(a), 10.1 + .15 * (i % 4))), V((5.1 + 1.15 * cos(a), -4.4 + .5 * sin(a), 9.6 - .3 * q)), V((5.1 + 1.3 * cos(a), -4.3 + .5 * sin(a), 9.2 - q))], .30, .05, None, K.mat("#8FA374", "#6C8156"), line=.02)
    for i, (w, c) in enumerate(((1.5, "#B9744F"), (1.3, "#8C9583"))): A.box((3.6, -5.0, 8.98 + i * .3), (w, .8, .28), K.mat(c), .02)
    # motif karpet: deret wajik
    for x in range(-6, 7):
        for y, c in ((-.9, "#E3CDAA"), (.9, "#D9A27F"), (5.4, "#E3CDAA")):
            K.sheet(lambda u, v, x=x, y=y: V((x * .62 + .22 * (u + v - 1), y + .5 * (u - v), .058)), 1, 1, None, K.flat(c), thick=.01, line=0, sub=0)


def sinar():
    m = trans("#FFE7AE", .62)                                # bentuk jendela jatuh di dinding
    for i in (0, 1):
        for j in (0, 1, 2):
            x0, z0 = 2.75 - i * 1.3, 7.6 + j * 1.5 + i * .5
            K.sheet(lambda u, v, x0=x0, z0=z0: V((x0 - 1.1 * u, -6.04, z0 + 1.38 * v + .42 * u)), 1, 1, None, m, thick=0, line=0, sub=0)


def build():
    A.room, r0 = (lambda: (r0(), extras())), A.room
    A.build()
    who = lambda o: (o.name if not o.parent else who(o.parent))
    tokoh = lambda o: who(o).startswith(TOKOH) and not o.name.endswith("_bayang")      # bayangan di lantai ikut bahan ruangan
    char, room = set(), set()
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        for m in o.data.materials: (char if tokoh(o) else room).add(m)
    # kayu dipisah menurut arah serat
    for o in [o for o in bpy.data.objects if o.type == "MESH" and not tokoh(o)]:
        m = o.data.materials[0]
        if any(m.name.startswith(p + c) for c in WOOD for p in ("", "flat")):
            d = [max(v.co[i] for v in o.data.vertices) - min(v.co[i] for v in o.data.vertices) for i in range(3)]; ax = "XYZ"[d.index(max(d))]
            key = m.name.split("|")[0] + "|" + ax
            o.data.materials[0] = bpy.data.materials.get(key) or cp(m, key)
    for m in list(bpy.data.materials):
        if not m.users: continue
        nm = m.name.split("|")[0]; fl = nm.startswith("flat"); base = nm.replace("flat", "")[:7]; ax = m.name.split("|")[1][0] if "|" in m.name else "X"
        if base == K.LINE or base in LUAR and fl or not base.startswith("#"): continue
        inroom = m not in char and (m in room or "|" in m.name)
        shade = next((k[1] for k, q in K._m.items() if len(k) == 2 and q.name.split("|")[0] == nm), None)
        kind = "kayu" if base in WOOD else KAIN.get(base) or ("kulit" if base in (K.SKIN, K.SKIN_S) else "rambut" if base == K.HAIR else "karpet" if base in ("#C98F70", "#B87F63") else "dinding" if fl else "polos")
        if base in ("#F7EFDC", "#F6EEDA"): inroom, shade = False, "#E9D5AE" if base == "#F7EFDC" else "#F0E2C4"                # halaman buku tetap terang
        grade(m, base, shade, kind, inroom, ax)
    sinar()
    sc = bpy.context.scene; sc.eevee.taa_render_samples = 64; sc.eevee.use_shadows = True
    s = bpy.data.objects["sun"]; s.rotation_quaternion = SUN.to_track_quat("-Z", "Y"); s.data.energy = 2.7; s.data.angle = rad(3)
    c = sc.camera.data; c.dof.use_dof = True; c.dof.aperture_fstop = .33


def cp(m, name):
    q = m.copy(); q.name = name; return q


def cam(loc, at, wide, roll=0, fokus=None):
    c = bpy.context.scene.camera; d = V(at) - V(loc); c.location = loc
    q = d.to_track_quat("-Z", "Y"); q.rotate(A.Q(d.normalized(), rad(roll))); c.rotation_quaternion = q
    c.data.sensor_fit = "HORIZONTAL"; c.data.lens = 36 * d.length / wide; c.data.dof.focus_distance = (V(fokus or (loc[0], 0, at[2])) - V(loc)).length


def buku_depan():
    """Buku terbuka dan penyangganya dipindah ke meja, di depan Dika dan Rafi."""
    r = K.piv("bukudepan"); r.location = (0, 0, 0)
    bk = bpy.data.objects["book"]
    st = [o for o in bpy.data.objects if o.type == "MESH" and not o.parent and abs(abs(o.location.x - A.BK) - .735) < .30 and abs(o.location.y) < .25 and o.location.z > .3]
    for o in [bk, *st]: o.parent = r; o.location.x -= A.BK
    r.scale = (.74,) * 3; r.location = (0, 5.05, 1.62)
    print("penyangga", len(st))


def siapkan():
    """Scene lengkap siap dianimasikan: karakter, ruangan, buku + halaman, bahan, cahaya. SAMPEL = kehalusan render."""
    r = A.book; A.book = lambda: (r(), A.halaman())
    build(); buku_depan()
    for o in A.TABLE: o.hide_render = False
    bpy.context.scene.eevee.taa_render_samples = int(os.environ.get("SAMPEL", 16))
