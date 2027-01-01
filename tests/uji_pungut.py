"""Uji gerak di Blender: memungut dari lantai dengan pungut() tanpa lean harus sampai, dan yang tidak sampai harus dilaporkan. Dijalankan di CI: python tests/uji_pungut.py episode/uji"""
import os
import re
import subprocess
import sys
from pathlib import Path

e = Path(sys.argv[1]).resolve(); t = Path(__file__).resolve().parent.parent / "skill/fiqh-in-motion/template"; a = e / "adegan.py"; asli = a.read_text(encoding="utf-8")


def awas(lean):
    isi = f"""
GERAK = {{"dua2": {{"dika": (dict(R="rest"), pungut(.3, (2.15, 1.1, .25){lean}))}}}}
def benda(): S.pisang("pisang0")
LETAK = {{"pisang0": [("dua1", 0, (2.15, 1.1, .25)), ("dua2", .9, ("dika", "R"))]}}
S.siap("""
    a.write_text(re.sub(r"\nS\.siap\(", lambda _: "\nfrom panggung import pungut" + isi, asli, count=1), encoding="utf-8")
    r = subprocess.run([sys.executable, "buat.py", str(e), "awas"], cwd=t, capture_output=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}); print(r.stdout[-900:], r.stderr[-600:]); assert not r.returncode; return r.stdout


try: assert "belum sampai" not in awas(""); assert "Jarak terdekatnya" in awas(", lean=17")
finally: a.write_text(asli, encoding="utf-8")
print("pungut: cocok")
