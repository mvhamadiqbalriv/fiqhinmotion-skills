"""Urutan shot. Yang diubah hanya ALUR dan JEDA; detiknya dihitung dari suara/waktu.json.
ALUR: (nama shot, [baris yang diucapkan di shot itu]). Nama shot diawali siapa yang terlihat: dua, dika, atau rafi, lalu angka supaya tidak kembar.
Shot tanpa baris boleh: ("dua3", []), lamanya diatur di JEDA. "sumber" selalu berisi n1 dan n2, dan menjadi empat shot: buku, nomor, rasul, hadis.
JEDA: detik diam sebelum satu baris (bawaan 0,25), atau lama shot tanpa baris (bawaan 1,5)."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); MESIN = next(p for p in (H + "/../mesin", H + "/../../skill/fiqh-in-motion/template/mesin") if os.path.isdir(p)); sys.path[:0] = [H, MESIN]
import alur

ALUR = [("dua1", ["d1"]), ("rafi1", ["r1"]), ("sumber", ["n1", "n2"]), ("dua2", ["n3"]), ("dika1", ["d2"]), ("rafi2", ["r2"]), ("dua3", ["n4"])]
JEDA = {"d2": .4, "n4": .5}

globals().update(alur.hitung(H, ALUR, JEDA))
if __name__ == "__main__": alur.cetak(globals())
