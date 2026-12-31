"""Menggambar satu kotak kecil tanpa episode apa pun. Kalau ini gagal, yang bermasalah komputernya atau mode amannya, bukan adegannya. Dijalankan Blender lewat buat.py."""
import os
import sys

import bpy

bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; f = sys.argv[sys.argv.index("--") + 1]
sc.camera = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(sc.camera)
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x = sc.render.resolution_y = 16; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
if not os.path.exists(f): sys.exit("gambar tidak jadi")
print("SELESAI uji alat")
