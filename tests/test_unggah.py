"""Uji jadwal unggah tanpa jaringan: isi yang salah atau berubah sejak disetujui menahan jadwal, review fikih yang kosong tidak."""
import json
import shutil
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR / "unggah"))
sys.modules.setdefault("requests", types.ModuleType("requests"))
import satuklip as S


class Jadwal(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); self.akar = Path(tmp.name)
        shutil.copytree(AKAR / "episode/satu", self.akar / "episode/satu", ignore=shutil.ignore_patterns("hasil", "__pycache__"))
        self.v = {"tayang": "2999-01-01T20:00:00+07:00", "review_fikih": True}; self.kirim = []
        def panggil(metode, jalur, **kw): self.kirim.append(metode); return {"scheduled_at": self.v["tayang"]}
        for nama, isi in (("panggil", panggil), ("SINI", self.akar / "unggah")): p = mock.patch.object(S, nama, isi); p.start(); self.addCleanup(p.stop)

    def jadwal(self, slug): S.jadwal({"video": {slug: self.v}}, [slug], {slug: 1})
    def test_berlaku(self): self.jadwal("satu"); self.assertEqual(self.kirim, ["PATCH", "GET"])
    def test_tanpa_folder(self): self.jadwal("siapa"); self.assertEqual(self.kirim, ["PATCH", "GET"])

    def test_isi_berubah(self):
        p = self.akar / "episode/satu/episode.json"; q = json.loads(p.read_text(encoding="utf-8")); q["balon"][0]["pusat"] = [341, 621]; p.write_text(json.dumps(q), encoding="utf-8")
        with self.assertRaises(SystemExit) as x: self.jadwal("satu")
        self.assertIn("gambar: isinya berubah", str(x.exception)); self.assertEqual(self.kirim, [])

    def test_isi_salah(self):
        p = self.akar / "episode/satu/episode.json"; q = json.loads(p.read_text(encoding="utf-8")); q["sumber"]["label"] = "Sahih al-Bukhari no. 1"; p.write_text(json.dumps(q), encoding="utf-8")
        with mock.patch.object(S.gerbang, "status", return_value=None), self.assertRaises(SystemExit): self.jadwal("satu")
        self.assertEqual(self.kirim, [])

    def test_review_opsional(self):
        p = self.akar / "episode/satu/persetujuan.json"; q = json.loads(p.read_text(encoding="utf-8")); q.pop("fikih"); p.write_text(json.dumps(q), encoding="utf-8")
        self.v["review_fikih"] = False; self.jadwal("satu"); self.jadwal("siapa"); self.assertEqual(self.kirim, ["PATCH", "GET"] * 2)
        r = S.gerbang.periksa(self.akar / "episode/satu"); self.assertFalse(any("disetujui" in x for x in r["warnings"])); self.assertIn("review fikih (opsional): belum disetujui", r["info"])


if __name__ == "__main__": unittest.main()
