#!/usr/bin/env python3
"""Periksa satu atau beberapa folder episode tanpa Blender. Aturannya ada di mesin/periksa.py, sama dengan yang dipakai buat.py.

  python3 tools/validate_episode.py episode/* skill/fiqh-in-motion/template/contoh-bersin

Kode keluar 1 kalau ada error. Episode tanpa adegan.py dianggap draf."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skill/fiqh-in-motion/template/mesin"))
import periksa as P


def main():
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("episode", type=Path, nargs="+"); a.add_argument("--json", action="store_true", help="cetak laporan JSON"); a = a.parse_args()
    hasil = [P.periksa(p) for p in a.episode]
    if a.json: print(json.dumps(hasil, ensure_ascii=False, indent=2))
    else:
        for r in hasil: P.cetak(r)
    return 0 if all(r["ok"] for r in hasil) else 1


if __name__ == "__main__": raise SystemExit(main())
