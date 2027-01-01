"""Uji gerak di Blender: memungut dari lantai dengan pungut() tanpa lean harus sampai, dan yang tidak sampai harus dilaporkan. Di putaran kedua juga: kotak besar yang menutupi tangan pemegangnya, kepala yang bersentuhan, kepala yang menutupi kepala lain, pergelangan yang menekuk terlalu tajam, dan siku yang naik setinggi bahu waktu memegang benda. Di putaran pertama telapak yang diminta menunduk di depan dada harus tetap menyambung ke lengan, kotak yang diambil dari sisinya tidak memunculkan catatan, dan siku tinggi tidak dicatat kalau bendanya masih setinggi tempat menaruhnya (didorong di meja). Dijalankan di CI: python tests/uji_pungut.py episode/uji"""
import os
import re
import subprocess
import sys
from pathlib import Path

e = Path(sys.argv[1]).resolve(); t = Path(__file__).resolve().parent.parent / "skill/fiqh-in-motion/template"; a = e / "adegan.py"; asli = a.read_text(encoding="utf-8")


def awas(lean, gerak="", letak=""):
    isi = f"""
S.P["patah"] = ((.4, .3, -.8), (-.3, .6, .7), (0, .2, -1), (0, 1, 0))
GERAK = {{"dua2": {{"dika": (dict(R="rest"), pungut(.3, (2.15, 1.1, .25){lean}))}}{gerak}}}
def benda(): S.pisang("pisang0"); S.pisang("pisang1"); S.kotak("kado", (.8, .5, .6), "#6F9F8F"); S.sisi("kado", (.4, 0, .3)); S.kotak("kardus", (1.5, .5, 1.5), "#C8896F")
LETAK = {{"pisang0": [("dua1", 0, (2.15, 1.1, .25)), ("dua2", .9, ("dika", "R"))]{letak}}}
S.siap("""
    a.write_text(re.sub(r"\nS\.siap\(", lambda _: "\nfrom panggung import pungut" + isi, asli, count=1), encoding="utf-8")
    r = subprocess.run([sys.executable, "buat.py", str(e), "awas"], cwd=t, capture_output=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}); print(r.stdout[-1800:], r.stderr[-600:]); assert not r.returncode; return r.stdout


try:
    r = awas("", ', "dika1": {"dika": (dict(R=RUANG((1.25, 1.48, 3.92), (0, .8, -.55), (0, -.1, -1)), yaw=32), ())}, "dua1": {"dika": (dict(R=RUANG((2.3, 1.5, 4.3))), ())}, "dua3": {"rafi": (dict(yaw=-10), ambil_samping(.2, (-1.5, 1.6, 2.6), (.4, 0, .3), "L"))}', ', "kado": [("dua1", 0, None), ("dua3", 0, (-1.5, 1.6, 2.6)), ("dua3", .8, ("rafi", "L"))], "pisang1": [("dua1", 0, ("dika", "R")), ("dua1", 1.5, (2.3, 1.38, 4.1)), ("rafi1", 0, None)]')
    for q in ("belum sampai", "terlalu tajam", "kado", "naik setinggi bahu"): assert q not in r, q
    r = awas(", lean=17", ', "dua1": {"rafi": (dict(y=3, x=1.5), ())}, "rafi1": {"rafi": (dict(R=PEGANG), ())}, "dika1": {"dika": (dict(R=RUANG((2.3, 1.5, 4.3))), ())}, "dua3": {"dika": (dict(x=1.3, L="patah"), ()), "rafi": (dict(x=-1.3), ())}', ', "kardus": [("rafi1", 0, ("rafi", "R")), ("dua2", 0, None)], "pisang1": [("dika1", 0, ("dika", "R")), ("rafi2", 0, None)]')
    for q in ("Jarak terdekatnya", "kardus menutupi hampir seluruh tangan rafi", "kepala rafi menutupi kepala dika", "hampir bersentuhan", "pergelangan tangan kiri dika menekuk terlalu tajam", "siku kanan dika naik setinggi bahu"): assert q in r, q
finally: a.write_text(asli, encoding="utf-8")
print("pungut: cocok")
