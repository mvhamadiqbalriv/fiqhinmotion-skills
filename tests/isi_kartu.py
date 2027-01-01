"""Untuk uji dan CI: isi tabel Kartu hadis di naskah.md dari episode.json contoh. Episode sungguhan mengisinya dari kartu sumber: python tests/isi_kartu.py episode/uji"""
import json
import re
import sys
from pathlib import Path


def isi(e):
    e = Path(e); f = e / "naskah.md"; h = json.loads((e / "episode.json").read_text(encoding="utf-8"))["hadis"]
    baris = "".join(f"| {i} | {re.sub('</?b>', '', x['ar'])} | {' '.join(x['arti']).replace('*', '')} |\n" for i, x in enumerate(h, 1))
    f.write_text(f.read_text(encoding="utf-8").replace("| 1 | | |\n", baris), encoding="utf-8")


if __name__ == "__main__": isi(sys.argv[1])
