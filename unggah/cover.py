"""Cover 1080x1920 yang seragam untuk semua episode, dari satu gambar 3D tanpa teks.

  python unggah/cover.py SLUG GAMBAR.png DETIK KELUARAN.jpg

Gambar tanpa teks dibuat dengan `adegan.py -- FOLDER still DETIK` (SKALA=100).
Pil seri dan judul ada di y 252-625, supaya utuh saat Instagram memotong cover jadi 3:4 (y 240-1680).
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR / "skill/fiqh-in-motion/template/mesin"))
import teks as G
from layar import suasana

TURUN = 135  # judul_besar berpusat di y 330

slug, gambar, detik, keluar = sys.argv[1:]
judul = json.loads((AKAR / "episode" / slug / "episode.json").read_text(encoding="utf-8"))["judul"]
im = suasana(Image.open(gambar).convert("RGB").resize((G.W, G.HH), Image.LANCZOS), float(detik)).convert("RGBA")
lapis = G.blank()
lapis.alpha_composite(G.judul_besar("A", judul).crop((0, 0, G.W, G.HH - TURUN)), (0, TURUN))
G.seri(ImageDraw.Draw(lapis), 540, 252, "m")
Image.alpha_composite(im, G.tanda(lapis)).convert("RGB").save(keluar, quality=93)
