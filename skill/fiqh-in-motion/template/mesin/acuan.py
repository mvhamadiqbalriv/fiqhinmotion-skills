"""Gambar acuan semua tokoh, dengan bahan dan cahaya yang sama seperti di video. Jalankan lagi setiap kali modelnya berubah:
    blender -b -P mesin/acuan.py -- <folder hasil> [nama,nama,...|semua] [lebar piksel] [depan,serong,...]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import gaya as G
import karakter as K
import pemeran as C
import ruang as A
from mathutils import Vector as V

a = sys.argv[sys.argv.index("--") + 1:]; out = os.path.abspath(a[0]); os.makedirs(out, exist_ok=True)
SEMUA = ["dika", "rafi", *C.PEMERAN, "kucing", "gerobak_bakso", "panggangan_sate"]
minta = SEMUA if len(a) < 2 or a[1] == "semua" else a[1].split(",")
lebar = int(a[2]) if len(a) > 2 else 720
arah = dict(depan=0, serong=40, samping=90, belakang=180, bicara=15)
pilih = [d for d in a[3].split(",") if d in arah] if len(a) > 3 else list(arah)      # "barisan" = tanpa potret satu-satu
KUCING = (("kucing", "berdiri", "oranye"), ("kucing2", "duduk", "oranye"), ("kucing3", "tidur", "oranye"), ("kucing4", "duduk", "abu"), ("kucing5", "duduk", "hitam"))


def tokoh():
    for n in minta:
        if n in C.PEMERAN: C.hadir(n)
        elif n == "gerobak_bakso": C.gerobak_bakso()
        elif n == "panggangan_sate": C.panggangan_sate()
        elif n == "kucing":
            for k, s, b in KUCING: C.hadir("kucing", tag=k[6:], sikap=s, bulu=b)


A.room, A.book, G.extras, G.sinar = tokoh, lambda: None, lambda: None, lambda: None
G.build(); ob, sc = bpy.data.objects, bpy.context.scene
polos = K.flat("#E9DCC3"); latar = [A.box(c, s, polos, 0) for c, s in (((0, -7, 10), (90, .2, 60)), ((0, 5, -.12), (90, 24, .2)))]
ob["dika_hat"].parent = ob["dika_skull"]; ob["dika_hat"].matrix_parent_inverse.identity(); ob["dika_hat"].matrix_local = A.REST
sc.eevee.taa_render_samples = int(os.environ.get("SAMPEL", 16))


def foto(nama, daftar, lihat, bidang, rasio=1.5, px=lebar, kosong=False, jarak=24):
    """daftar: {akar: (x, y, yaw)}; bidang = lebar gambar dalam satuan adegan; kosong = tanpa benda di tangan."""
    tampil = set(latar)
    for n, (x, y, yaw) in daftar.items():
        ob[n].location = (x, y, 0); ob[n].rotation_quaternion = A.RZ(yaw).to_quaternion(); tampil |= set(ob[n].children_recursive)
        if kosong:
            for b in C.BENDA: tampil -= set(ob[f"{n}_{b}"].children_recursive) if f"{n}_{b}" in ob else set()
    for o in ob:
        if o.type == "MESH": o.hide_render = o not in tampil
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = px, round(px * rasio), 100
    G.cam(V((lihat[0], jarak, lihat[1] + jarak * .058)), V((lihat[0], 0, lihat[1])), bidang, 0, fokus=(0, .5, 4)); sc.camera.data.dof.use_dof = False
    sc.render.filepath = f"{out}/{nama}.png"; bpy.ops.render.render(write_still=True)


for n in minta:
    if n == "kucing":
        for k, s, b in KUCING: foto(f"{k}_{s}", {k: (0, 0, 40 if s != "tidur" else 15)}, (0, 1.2), 3.6, 1)
    elif n in ("gerobak_bakso", "panggangan_sate"):          # bersama penjualnya kalau ikut diminta
        p = {"gerobak_bakso": ("bakso", (-3.3, .4, 12), 1.3), "panggangan_sate": ("sate", (0, -1.6, 0), 0)}[n]
        foto(n, {n: (p[2], 0, -12)} | ({p[0]: p[1]} if p[0] in minta else {}), (-.75 if p[2] else 0, 3.5), 9.4 if p[2] else 8.0, 1)
    else:
        kecil = n == "kiki"
        for d in pilih:
            if d == "bicara":
                for s in (1, -1): A.set_arm(n, s, A.P["open"])
            foto(f"{n}_{d}", {n: (0, 0, arah[d])}, (0, 3.75) if not kecil else (0, 2.7), 5.2 if not kecil else 3.8, kosong=d == "bicara")
        for s in (1, -1): A.set_arm(n, s, K.WHO[n][1][s < 0][:4])
if set(SEMUA) <= set(minta):                                # satu barisan
    urut = ["bimo", "tegar", "galih", "nayla", "kiki", "dika", "rafi", "haji", "marbot", "warung", "bakso", "sate", "satpam", "kurir"]
    for n in ("dika", "rafi"):
        for s in (1, -1): A.set_arm(n, s, A.P["rest"])
    foto("semua", {n: ((6.5 - i) * 2.75, 0, 0) for i, n in enumerate(urut)} | {"kucing2": (-20.4, .5, 25)}, (-1.0, 3.6), 42, .22, 3200, jarak=130)
print("SELESAI")
