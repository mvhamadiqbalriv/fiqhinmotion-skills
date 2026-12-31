"""Uji pemeriksa dan gerbang: tiap kerusakan di salinan episode harus ketahuan. Jalankan: python3 -m unittest discover tests"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
TEMPLATE = AKAR / "skill/fiqh-in-motion/template"
sys.path.insert(0, str(TEMPLATE / "mesin"))
import cocok as C
import periksa as P


class Dasar(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.e = Path(self.tmp.name) / "satu"; shutil.copytree(AKAR / "episode/satu", self.e, ignore=shutil.ignore_patterns("hasil", "__pycache__"))

    def ubah(self, nama, fn):
        p = self.e / nama; d = json.loads(p.read_text(encoding="utf-8")); fn(d); p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")

    def gagal(self, potongan):
        r = P.periksa(self.e); self.assertFalse(r["ok"]); self.assertIn(potongan, " | ".join(r["errors"]))


class Isi(Dasar):
    def test_asli_lolos(self):
        for p in [*(AKAR / "episode").iterdir(), TEMPLATE / "contoh-bersin"]:
            with self.subTest(p.name): self.assertEqual(P.periksa(p)["errors"], [])

    def test_nomor_label(self): self.ubah("episode.json", lambda q: q["sumber"].update(label="Sahih al-Bukhari no. 9999")); self.gagal("nomor di label")
    def test_nomor_semua(self): self.ubah("episode.json", lambda q: q["sumber"].update(label="Sahih al-Bukhari no. 9999", angka="9999")); self.gagal("9999 tidak ada di kartu")
    def test_kitab(self): self.ubah("episode.json", lambda q: q["sumber"].update(label="Sahih Muslim no. 2489", pita="Sahih Muslim")); self.gagal("tidak menyebut")
    def test_arab_lain(self): self.ubah("episode.json", lambda q: q["hadis"][0].update(ar="هذا نص غلط")); self.gagal("teks Arab frasa 1")
    def test_satu_harakat(self): self.ubah("episode.json", lambda q: q["hadis"][1].update(ar=q["hadis"][1]["ar"].replace("يَقْرُنَ", "يَقْرِنَ"))); self.gagal("teks Arab frasa 2")
    def test_frasa_ditukar(self): self.ubah("episode.json", lambda q: q["hadis"].reverse()); self.gagal("urutan frasa Arab")
    def test_frasa_hilang(self): self.ubah("episode.json", lambda q: q["hadis"].pop()); self.gagal("n2 punya 4 frasa")
    def test_arti(self): self.ubah("episode.json", lambda q: q["hadis"][2].update(arti=["*tiga kurma* sekaligus,"])); self.gagal("arti di kartu hadis frasa 3")
    def test_balon_teks(self): self.ubah("episode.json", lambda q: q["balon"][0].update(teks=["teks lain"])); self.gagal("beda dari ucapan")
    def test_balon_kata(self): self.ubah("episode.json", lambda q: q["balon"][0].update(mulai=["d1", 99])); self.gagal("menunjuk kata yang tidak ada")
    def test_balon_shot(self): self.ubah("episode.json", lambda q: q["balon"][0].update(selesai="entah")); self.gagal("tidak ada di waktu.py")
    def test_balon_luar(self): self.ubah("episode.json", lambda q: q["balon"][0].update(pusat=[2000, 3000])); self.gagal("di luar layar")
    def test_balon_lebar(self): self.ubah("episode.json", lambda q: q["balon"][0].update(pusat=[150, 510])); self.gagal("tepinya keluar dari layar")
    def test_episode_kosong(self): self.ubah("episode.json", lambda q: [q.pop(k) for k in list(q) if k != "sumber"]); self.gagal("isi JSON tidak lengkap")
    def test_kartu_kosong(self): (self.e / "kartu-sumber.md").write_text("Keputusan reviewer: ok", encoding="utf-8"); self.gagal("teks Arab")
    def test_adegan_kosong(self): (self.e / "adegan.py").write_text("pass"); self.gagal("adegan.py tidak punya fungsi")
    def test_suara(self): self.ubah("lines.json", lambda q: q["voices"]["d"].update(id="SALAH")); self.gagal("suara Dika")
    def test_dialog(self): self.ubah("lines.json", lambda q: q["lines"].update(d2="Kan gede-gede.")); self.gagal("kata d2 beda")
    def test_waktu_mundur(self): self.ubah("suara/waktu.json", lambda q: q["d1"]["words"][1].__setitem__(1, 0)); self.gagal("tidak berurutan")

    def test_terbilang(self):
        for n, t in ((855, "delapan ratus lima puluh lima"), (1146, "seribu seratus empat puluh enam"), (2012, "dua ribu dua belas"), (110, "seratus sepuluh")): self.assertEqual(P.terbilang(n), t)


class Cocok(Dasar):
    """Naskah dan gambar dicocokkan baris per baris sebelum gambar bisa disetujui."""
    def setUp(self):
        super().setUp(); (self.e / "hasil/cek").mkdir(parents=True); g = P.garis_waktu(self.e)
        self.tulis([[round(i / 10, 1), ["pisang0", "pisang1"] if i < 30 else ["pisang0"]] for i in range(int(g["END"] * 10))])
        (self.e / "naskah.md").write_text("| Shot | Baris | Gambar | Benda |\n|---|---|---|---|\n| 1 | d1 | makan | 3 pisang, piring |\n| 2 | r1 | diam | pisang |\n", encoding="utf-8")

    def tulis(self, t): (self.e / "hasil/awas.json").write_text(json.dumps({"benda": ["pisang0", "pisang1"], "terlihat": t}), encoding="utf-8")

    def test_benda(self):
        self.assertEqual(C.benda("3 pisang goreng, piring; 2x gelas"), [(3, "pisang_goreng"), (None, "piring"), (2, "gelas")]); self.assertEqual(C.benda("-"), [])

    def test_beda_dan_isi(self):
        b = C.lembar(self.e, [1.0]); self.assertEqual(len(b), 2); self.assertIn("3 pisang, di gambar paling banyak 2", b[0]); self.assertIn("piring", b[1])
        self.assertIn("belum diisi", C.periksa(self.e)[0]); f = self.e / C.BERKAS; s = P.baca(f)
        f.write_text(s.replace("| |\n", "| tidak, cuma dua |\n", 1).replace("| |\n", "| ya, satu |\n", 1), encoding="utf-8"); self.assertEqual(C.periksa(self.e), (None, ["d1: tidak, cuma dua"]))
        C.lembar(self.e, [1.0]); self.assertIsNone(C.periksa(self.e)[0])                                    # gambar sama: isian tidak hilang
        (self.e / "adegan.py").write_text(P.baca(self.e / "adegan.py") + "# ubah\n", encoding="utf-8"); self.assertIn("belum dibuat", C.periksa(self.e)[0])


class Gerbang(Dasar):
    def buat(self, *a): return subprocess.run([sys.executable, str(TEMPLATE / "buat.py"), str(self.e), *a], capture_output=True, encoding="utf-8", env={**os.environ, "BLENDER": "", "PYTHONIOENCODING": "utf-8"})

    def test_berlaku(self): self.assertEqual([P.status(self.e, t) for t in P.TAHAP], [None] * 3)

    def test_dialog_berubah(self):
        self.ubah("lines.json", lambda q: q["lines"].update(d2="Kan gede-gede.")); self.assertTrue(all("berubah sejak disetujui" in P.status(self.e, t) for t in P.TAHAP))

    def test_letak_balon_berubah(self):
        self.ubah("episode.json", lambda q: q["balon"][0].update(pusat=[340, 620])); self.assertIsNone(P.status(self.e, "naskah")); self.assertIsNone(P.status(self.e, "fikih")); self.assertIn("berubah", P.status(self.e, "gambar"))

    def test_klaim_terbuka(self):
        self.ubah("persetujuan.json", lambda q: q["naskah"].pop("terima")); self.assertIn("K6", P.status(self.e, "naskah"))
        with self.assertRaises(SystemExit): P.setujui(self.e, "naskah", "Uji")
        P.setujui(self.e, "naskah", "Uji", ["K6"]); self.assertIsNone(P.status(self.e, "naskah"))

    def test_render_ditahan(self):
        (self.e / "persetujuan.json").unlink()
        for c in ("render", "video"): r = self.buat(c); self.assertNotEqual(r.returncode, 0); self.assertIn("DITAHAN", r.stderr)

    def test_isi_rusak_berhenti(self):
        self.ubah("episode.json", lambda q: q["hadis"].pop())
        for c in ("lapisan", "cek", "render", "video"): r = self.buat(c); self.assertNotEqual(r.returncode, 0); self.assertIn("BERHENTI", r.stderr)

    def test_setuju_gambar_butuh_lembar_cek(self):
        r = self.buat("setuju", "gambar", "Uji"); self.assertNotEqual(r.returncode, 0); self.assertIn("lembar cek", r.stderr)


class Cek(Dasar):
    def test_semua_transisi_ikut(self):
        g = P.garis_waktu(self.e); t = P.waktu_cek(self.e, "semua")
        for a, b, _, _ in P.transisi(g): self.assertIn(a, t); self.assertIn(b, t)
        for (_, mulai, _), (_, habis, _) in zip(g["SHOTS"], g["SHOTS"][1:]): self.assertTrue(any(mulai <= x < habis for x in t))


if __name__ == "__main__": unittest.main()
