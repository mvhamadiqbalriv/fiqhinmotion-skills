"""Pratinjau gerak kasar: beberapa gambar per detik tanpa cahaya dan bahan, supaya gerak di antara gambar diam ikut terlihat. Dijalankan Blender lewat buat.py gerak."""
import os
import sys
import time

a = sys.argv[sys.argv.index("--") + 1:]; __file__ = a[0] + "/adegan.py"; s = open(__file__, encoding="utf-8").read()
__name__ = "adegan"; exec(compile(s, __file__, "exec"))      # bukan __main__, jadi bagian render di akhir adegan.py tidak ikut jalan
G.siapkan(); sc = bpy.context.scene; r = sc.render; mulai = time.time()
r.engine = "BLENDER_WORKBENCH"; r.resolution_percentage = 20; r.use_compositing = False; r.film_transparent = False
sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"; sc.display.render_aa = "OFF"
ts = [float(t) for t in a[2].split(",")]
for t in ts: pose(t); r.filepath = os.path.join(a[1], "g%06.2f.png" % t); bpy.ops.render.render(write_still=True)
print("SELESAI", len(ts), "gambar;", round(time.time() - mulai, 1), "detik")
