"""Gerak dan kamera. Tanpa diubah pun sudah jalan: yang bicara membuka tangan, yang mendengar mengangguk, selama hadis bergantian. Tulis di bawah hanya yang harus beda untuk cerita ini.
Penjelasan lengkap dan contoh: references/adegan.md, bagian "Episode dari dasar". Mesinnya di mesin/panggung.py, tidak perlu diubah."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); MESIN = next(p for p in (H + "/../mesin", H + "/../../skill/fiqh-in-motion/template/mesin") if os.path.isdir(p)); sys.path[:0] = [H, MESIN]
import bpy, gaya as G, panggung as S
from panggung import BADAN, RUANG, PEGANG, SAMPING, TELAPAK, ambil_samping, bersihkan, frasa, kata, langkah, pungut, suap, ubah

LATAR = next((n for n in ("teras", "jalan", "balkon") if os.path.isfile(f"{H}/{n}.py")), None)      # None = ruang tamu

# {shot: {"dika" atau "rafi": (nilai saat shot mulai, perubahan di tengah shot)}}
GERAK = {
}

# {shot: (awal, akhir)}, masing-masing (tempat kamera, sasaran, lebar, putaran, fstop). Yang tidak ditulis memakai kamera bawaan.
KAMERA = {
}


def benda():
    """Benda cerita ini, misalnya S.gelas("gelas"), S.sandal("sandalR"), S.piring("piring"), S.kurma("kurma"), S.pisang("pisang0"), S.kotak("kado", (.8, .8, .6), "#C8896F")."""


# {nama benda: [(shot, detik sejak shot mulai, tempat)]}; tempat = (x, y, z) | ("dika", "R") di tangan | ("dika", "kakiR") di kaki | None = tidak terlihat
LETAK = {
}

S.siap(LATAR, GERAK, KAMERA, LETAK, benda); pose = S.pose
if __name__ == "__main__": S.utama()
