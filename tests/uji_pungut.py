"""Uji gerak di Blender: memungut dari lantai dengan pungut() tanpa lean harus sampai, dan yang tidak sampai harus dilaporkan. Di putaran kedua juga: kotak besar yang menutupi tangan pemegangnya, kepala yang bersentuhan, dan kepala yang menutupi kepala lain. Dijalankan di CI: python tests/uji_pungut.py episode/uji"""
import os
import re
import subprocess
import sys
from pathlib import Path

e = Path(sys.argv[1]).resolve(); t = Path(__file__).resolve().parent.parent / "skill/fiqh-in-motion/template"; a = e / "adegan.py"; asli = a.read_text(encoding="utf-8")


def awas(lean, gerak="", letak=""):
    isi = f"""
GERAK = {{"dua2": {{"dika": (dict(R="rest"), pungut(.3, (2.15, 1.1, .25){lean}))}}{gerak}}}
def benda(): S.pisang("pisang0"); S.kotak("kardus", (1.5, .5, 1.5), "#C8896F")
LETAK = {{"pisang0": [("dua1", 0, (2.15, 1.1, .25)), ("dua2", .9, ("dika", "R"))]{letak}}}
S.siap("""
    a.write_text(re.sub(r"\nS\.siap\(", lambda _: "\nfrom panggung import pungut" + isi, asli, count=1), encoding="utf-8")
    r = subprocess.run([sys.executable, "buat.py", str(e), "awas"], cwd=t, capture_output=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}); print(r.stdout[-1800:], r.stderr[-600:]); assert not r.returncode; return r.stdout


try:
    assert "belum sampai" not in awas("")
    r = awas(", lean=17", ', "dua1": {"rafi": (dict(y=3, x=1.5), ())}, "rafi1": {"rafi": (dict(R=PEGANG), ())}, "dua3": {"dika": (dict(x=1.3), ()), "rafi": (dict(x=-1.3), ())}', ', "kardus": [("rafi1", 0, ("rafi", "R")), ("dua2", 0, None)]')
    for q in ("Jarak terdekatnya", "kardus menutupi hampir seluruh tangan rafi", "kepala rafi menutupi kepala dika", "hampir bersentuhan"): assert q in r, q
finally: a.write_text(asli, encoding="utf-8")
print("pungut: cocok")
