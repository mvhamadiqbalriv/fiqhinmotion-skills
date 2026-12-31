"""Teks di atas gambar. Semua isinya diambil dari episode.json; berkas ini hanya diubah kalau ada efek khusus (lihat contoh-bersin/susun.py)."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); MESIN = next(p for p in (H + "/../mesin", H + "/../../skill/fiqh-in-motion/template/mesin") if os.path.isdir(p)); sys.path[:0] = [H, MESIN]
import waktu as T, layar as Y, susunan
baris_arab = susunan.pasang(T)
if __name__ == "__main__": Y.utama(baris_arab)
