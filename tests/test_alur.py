"""Uji episode baru, waktu taksiran, dan suara tanpa jaringan."""
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR / "skill/fiqh-in-motion/template/mesin"))
import periksa as P
sys.path.insert(0, str(AKAR / "tests"))
import isi_kartu
import suara as S


class Alur(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); self.akar = Path(tmp.name) / "repo"
        shutil.copytree(AKAR, self.akar, ignore=shutil.ignore_patterns(".git", "hasil", "__pycache__", "*.wav", "*.mp3")); self.t = self.akar / "skill/fiqh-in-motion/template"

    def buat(self, *a): return subprocess.run([sys.executable, "buat.py", *a], cwd=self.t, capture_output=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})

    def test_baru_dari_semua_dasar(self):
        for d in ("dasar", "contoh-bersin", "bau", "naruh", "satu", "rukuk"):
            with self.subTest(d):
                r = self.buat("baru", "uji-" + d, d, *["salin"] * (d != "dasar")); self.assertEqual(r.returncode, 0, r.stderr); e = self.akar / "episode" / ("uji-" + d)
                self.assertFalse((e / "persetujuan.json").exists()); self.assertIn("Belum dicek", P.baca(e / "kartu-sumber.md"))
                self.assertEqual(self.buat("uji-" + d, "taksir").returncode, 0); err = P.periksa(e)["errors"]
                self.assertTrue(err); self.assertTrue(all("Arab" in x or "tidak ada di kartu" in x for x in err), err); isi_kartu.isi(e)      # hanya kartu sumbernya yang masih kosong
                self.assertIn("MESIN", P.baca(e / "adegan.py")); self.assertEqual(self.salinan(e), {"dasar": None}.get(d, d))      # gerak lama ketahuan
                if d == "satu":
                    shutil.copy(self.akar / "episode/satu/kartu-sumber.md", e); r = self.buat("uji-satu", "cek", "semua"); self.assertNotEqual(r.returncode, 0); self.assertIn("masih milik episode satu", r.stderr)

    def salinan(self, e):
        r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import periksa as P; print(P.gerak_salinan(sys.argv[2]) or '')", str(self.t / "mesin"), str(e)], capture_output=True, encoding="utf-8"); self.assertEqual(r.returncode, 0, r.stderr); return r.stdout.strip() or None

    def test_latar_balkon(self):
        self.assertEqual(self.buat("baru", "uji", "dasar", "balkon").returncode, 0); self.assertTrue((self.akar / "episode/uji/balkon.py").is_file())

    def test_dasar(self):
        """Episode dari dasar/: ALUR yang salah ditolak dengan alasan, dan nomor atau jumlah frasa lain tetap jalan."""
        self.assertEqual(self.buat("baru", "uji", "dasar", "teras").returncode, 0); e = self.akar / "episode/uji"; self.assertTrue((e / "teras.py").is_file()); self.assertNotEqual(self.buat("baru", "uji2", "dasar", "bulan").returncode, 0)
        shutil.copy(self.t / "contoh-bersin/kartu-sumber.md", e); self.assertEqual(self.buat("uji", "taksir").returncode, 0); self.assertIn("Kartu hadis masih kosong", " ".join(P.periksa(e)["errors"])); isi_kartu.isi(e); self.assertEqual(P.periksa(e)["errors"], [])
        self.assertIn("gerak bawaan", " ".join(P.periksa(e)["warnings"])); a = e / "adegan.py"; a.write_text(P.baca(a).replace("GERAK = {", 'GERAK = {"hadis": {},', 1), encoding="utf-8"); self.assertNotIn("gerak bawaan", " ".join(P.periksa(e)["warnings"]))
        g = P.garis_waktu(e); self.assertEqual([n for n, _, _ in g["SHOTS"]], ["dua1", "rafi1", "buku", "nomor", "rasul", "hadis", "dua2", "dika1", "rafi2", "dua3"]); self.assertTrue(all(a[1] < b[1] for a, b in zip(g["SHOTS"], g["SHOTS"][1:])))
        w = P.baca(e / "waktu.py")
        for lama, baru, kata in (('("dua1", ["d1"])', '("dua1", [])', "berurutan"), ('"rafi1"', '"kafe"', "diawali"), ('"rafi2"', '"rafi1"', "berbeda"), ('"d2": .4', '"d9": .4', "JEDA")):
            with self.subTest(kata): (e / "waktu.py").write_text(w.replace(lama, baru), encoding="utf-8"); self.assertIn(kata, " ".join(P.periksa(e)["errors"]))

    def test_baru_menolak(self):
        self.assertNotEqual(self.buat("baru", "satu").returncode, 0); self.assertNotEqual(self.buat("baru", "Nama Salah").returncode, 0); r = self.buat("baru", "x", "satu"); self.assertNotEqual(r.returncode, 0); self.assertIn("dasar", r.stderr); self.assertNotEqual(self.buat("baru", "x", "tempat", "salin").returncode, 0)

    def test_draf_tidak_tertimpa(self):
        lama = P.baca(self.akar / "episode/puasa-syaban/naskah.md"); self.assertEqual(self.buat("baru", "puasa-syaban", "bau", "salin").returncode, 0); self.assertEqual(P.baca(self.akar / "episode/puasa-syaban/naskah.md"), lama)

    def test_taksiran_menahan_render(self):
        e = self.akar / "episode/satu"; self.assertNotEqual(self.buat("satu", "taksir").returncode, 0); (e / "suara/waktu.json").unlink(); self.assertEqual(self.buat("satu", "taksir").returncode, 0)
        s = P.baca_json(e / "persetujuan.json"); s["gambar"]["sidik"] = P.sidik(e, "gambar"); S.tulis(e / "persetujuan.json", s)
        r = self.buat("satu", "render"); self.assertIn("taksiran", r.stderr); self.assertNotEqual(r.returncode, 0)


class Suara(unittest.TestCase):
    def test_ucapan_beda(self):
        teks, kel = S.urai("[warmly] Rasulullah {shallallahu 'alaihi wasallam|صلى الله عليه وسلم} bersabda:"); self.assertEqual(teks, "[warmly] Rasulullah صلى الله عليه وسلم bersabda:")
        t = [i / 10 for i in range(len(teks))]; w = S.waktu_kata(teks, t, [x + .1 for x in t], kel)
        self.assertEqual([x[0] for x in w], ["Rasulullah", "shallallahu", "'alaihi", "wasallam", "bersabda:"]); self.assertAlmostEqual(w[0][1], .9); self.assertAlmostEqual(w[-1][1], teks.index("bersabda") / 10)
        self.assertTrue(all(a[2] <= b[1] + 1e-6 for a, b in zip(w, w[1:])))

    @unittest.skipUnless(shutil.which("ffmpeg"), "butuh FFmpeg")
    def test_rekam_lalu_pasang(self):
        with tempfile.TemporaryDirectory() as tmp:
            e = Path(tmp) / "satu"; shutil.copytree(AKAR / "episode/satu", e, ignore=shutil.ignore_patterns("hasil"))
            mp3 = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=duration=2", "-f", "mp3", "-"], capture_output=True, check=True).stdout; minta = []
            def panggil(voice, teks, kunci):
                minta.append(voice); t = [i / 20 for i in range(len(teks))]
                return {"audio_base64": base64.b64encode(mp3).decode(), "alignment": {"characters": list(teks), "character_start_times_seconds": t, "character_end_times_seconds": [x + .05 for x in t]}}
            with mock.patch.object(S, "panggil", panggil), mock.patch.dict(os.environ, {"ELEVENLABS_API_KEY": "uji"}):
                with self.assertRaises(SystemExit): S.rekam(e, ["d2"], 2, False)
                self.assertEqual(minta, []); S.rekam(e, ["d2"], 2, True)
            self.assertEqual(minta, [P.suara_resmi()["Dika"]] * 2); S.pasang(e, ["d2=b"]); self.assertTrue((e / "suara/d2.wav").is_file()); self.assertEqual(P.periksa(e)["errors"], [])
            with self.assertRaises(SystemExit): S.pasang(e, ["d2=z"])
            m = e / "suara/take/d2_a.mp3"; self.assertEqual(S.suara_luar(m, [["Oh", .05, 1.95]]), []); self.assertEqual(len(S.suara_luar(m, [["Oh", .9, 1.95]])), 1)      # suara sebelum kata pertama: kata terucap dua kali


if __name__ == "__main__": unittest.main()
