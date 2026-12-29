"""Cover seragam dari video jadi, untuk episode yang gambar 3D tanpa teksnya sudah tidak ada.

  python unggah/cover_video.py VIDEO DETIK KELUARAN.jpg [BARIS_JUDUL ...]

Gambar digeser turun 135 px supaya pil seri dan judul besar jatuh di tempat yang sama dengan cover.py,
jadi tetap utuh saat Instagram memotong cover jadi 3:4 (y 240-1680). Celah di atas diisi pantulan gambarnya.
Pilih detik yang judul besarnya sudah penuh. Kalau di detik itu judulnya kecil, tulis baris judulnya
(*kata* = warna aksen): judul kecil dihapus lalu judul besar digambar ulang (butuh opencv).
"""
import io
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skill/fiqh-in-motion/template/mesin"))
import teks as G

TURUN, BERSIH = 135, 108  # BERSIH = baris di atas pil seri yang bebas teks

video, detik, keluar, *judul = sys.argv[1:]
png = subprocess.run(["ffmpeg", "-v", "error", "-ss", detik, "-i", video, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"],
                     check=True, capture_output=True).stdout
im = Image.open(io.BytesIO(png)).convert("RGB")
if im.size != (G.W, G.HH):
    sys.exit(f"{video}: ukuran {im.size}, harus 1080x1920")
if judul:
    import cv2
    import numpy as np
    topeng = np.zeros((G.HH, G.W), np.uint8)
    topeng[108:288, 100:980] = 255  # pil seri dan judul kecil
    im = Image.fromarray(cv2.inpaint(np.asarray(im), topeng, 5, cv2.INPAINT_TELEA))
o = Image.new("RGB", im.size)
o.paste(ImageOps.flip(im.crop((0, 0, G.W, BERSIH))).resize((G.W, TURUN), Image.LANCZOS), (0, 0))
o.paste(im.crop((0, 0, G.W, G.HH - TURUN)), (0, TURUN))
lapis = G.blank()
if judul:
    f = G.F(*G.FN["A"][:2], 176)
    lebar = max(f.getlength(b.replace("*", "")) for b in judul)
    besar = G.judul_besar("A", judul, min(176, int(176 * 970 / lebar)))
    lapis.alpha_composite(besar.crop((0, 0, G.W, G.HH - TURUN)), (0, TURUN))
    G.seri(ImageDraw.Draw(lapis), 540, 252, "m")
Image.alpha_composite(o.convert("RGBA"), G.tanda(lapis)).convert("RGB").save(keluar, quality=93)
