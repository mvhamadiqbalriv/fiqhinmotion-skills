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
import teks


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
    def test_kata_n1(self): self.ubah("episode.json", lambda q: q["pembuka_hadis"][2].update(kata=40)); self.gagal("n1 cuma 16 kata"); self.gagal("diucapkan di kata 15")
    def test_kata_angka(self): self.ubah("episode.json", lambda q: q["sumber"].update(kata_no=16)); self.gagal("sumber.kata_no = 16")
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

    def test_bagi_baris(self):
        """Subtitle: tidak ada satu kata pendek yang tertinggal di baris terakhir."""
        bagi = lambda q, batas: [" ".join(q.split()[j] for j in b) for b in teks.bagi_baris(q.split(), len, batas)]
        self.assertEqual(bagi("Dia juga pengin Rafi ngerasain hal yang sama.", 41), ["Dia juga pengin Rafi", "ngerasain hal yang sama."]); self.assertEqual(bagi("Muat satu baris.", 20), ["Muat satu baris."])
        self.assertEqual(bagi("satu sangatpanjangsekali", 10), ["satu", "sangatpanjangsekali"])

    def test_terbilang(self):
        for n, t in ((855, "delapan ratus lima puluh lima"), (1146, "seribu seratus empat puluh enam"), (2012, "dua ribu dua belas"), (110, "seratus sepuluh")): self.assertEqual(P.terbilang(n), t)


class Cocok(Dasar):
    """Naskah dan gambar dicocokkan baris per baris sebelum gambar bisa disetujui."""
    KARTU = "\n| Frasa | Arab | Terjemahan kerja |\n|---|---|---|\n"

    def setUp(self):
        super().setUp(); (self.e / "hasil/cek").mkdir(parents=True); g = P.garis_waktu(self.e); self.r1 = g["T"]["r1"]
        self.tulis([[round(i / 10, 1), ["pisang0", "pisang1"] if i < 30 else ["pisang0"]] for i in range(int(g["END"] * 10))])
        self.naskah("| 1 | d1 | Dika dan Rafi makan | 3 pisang, piring |\n| 2 | r1 | diam | 1 pisang di lantai lalu di tangan Dika |\n")

    def naskah(self, baris, kartu=None):
        kartu = kartu or "".join(f"| {i} | {h['ar']} | {' '.join(h['arti'])} |\n" for i, h in enumerate(json.loads(P.baca(self.e / "episode.json"))["hadis"], 1))
        (self.e / "naskah.md").write_text("| Shot | Baris | Gambar | Benda |\n|---|---|---|---|\n" + baris + self.KARTU + kartu, encoding="utf-8")

    def tulis(self, t):
        (self.e / "hasil/awas.json").write_text(json.dumps({"benda": ["pisang0", "pisang1"], "terlihat": t, "ada": t, "pegang": [[.5, {"pisang0": "dika"}]], "momen": [[.5, "dika", "makan"]]}), encoding="utf-8")

    def isi(self, *jawab):
        f = self.e / C.BERKAS; s = P.baca(f).splitlines(); i = [n for n, b in enumerate(s) if b.startswith("| ") and not b.startswith("| Baris")]
        for n, j in zip(i, jawab): s[n] = s[n][:s[n].rstrip("| ").__len__()] + f" | {j} |"
        f.write_text("\n".join(s) + "\n", encoding="utf-8"); return C.periksa(self.e)

    def test_benda(self):
        self.assertEqual(C.benda("3 pisang goreng, piring; 2x gelas"), [(3, ["pisang", "goreng"]), (None, ["piring"]), (2, ["gelas"])]); self.assertEqual(C.benda("-"), [])
        self.assertEqual(C.benda("1 pisang di lantai, lalu 1 pisang di tangan Dika")[1], (1, ["pisang", "di", "tangan", "dika"]))
        for n in ("pisang0", "pisang_goreng", "pisang_jatuh"): self.assertTrue(C.cocok(["pisang", "goreng", "di", "tangan"], n))
        self.assertFalse(C.cocok(["piring"], "pisang0"))

    def test_pelaku(self):
        for teks, mau in (("Dika dan Rafi makan kembali dengan tenang.", {("dika", "makan"), ("rafi", "makan")}), ("Dika meraih, mengelap permukaannya, lalu memegangnya.", {("dika", "ambil"), ("dika", "usap"), ("dika", "pegang")}),
                          ("Dika bersiap mengambilnya.", set()), ("Dika dan Rafi berhenti makan.", set()), ("Rafi mempersilakan Dika mengambilnya.", set()), ("Dika mengangkat pisang yang sudah dibersihkan.", set()), ("Pisang diambil oleh Rafi.", {("rafi", "ambil")})):
            with self.subTest(teks): self.assertEqual(C.pelaku(teks), mau)

    def test_beda_dan_isi(self):
        b = C.lembar(self.e, [1.0]); self.assertEqual(len(b), 3, b); self.assertIn("3 pisang, di gambar paling banyak 2", b[0]); self.assertIn("piring", b[1]); self.assertIn("dika dan rafi makan, yang terlihat dika", b[2])
        self.assertIn("belum diisi", C.periksa(self.e)[0])
        tahan, _ = self.isi("ya, keduanya makan pisang", "ya, pisang di tangan Dika"); self.assertIn("BEDA di baris d1", tahan)

    def test_isi_asal(self):
        C.lembar(self.e, [1.0]); self.assertIn("sama persis", self.isi("tidak, sudah sesuai naskah", "ya, sudah sesuai naskah")[0])

    def test_isi_pendek(self):
        C.lembar(self.e, [1.0]); self.assertIn("belum diisi untuk baris: d1", self.isi("tidak", "ya, pisang di tangan Dika")[0])

    def test_isi_jujur(self):
        C.lembar(self.e, [1.0]); tahan, tahu = self.isi("tidak, cuma Dika yang makan", "ya, pisang di tangan Dika"); self.assertIsNone(tahan); self.assertEqual(len(tahu), 1); self.assertIn("cuma Dika", tahu[0])
        C.lembar(self.e, [1.0]); self.assertIsNone(C.periksa(self.e)[0])                                    # gambar sama: isian tidak hilang
        (self.e / "adegan.py").write_text(P.baca(self.e / "adegan.py") + "# ubah\n", encoding="utf-8"); self.assertIn("belum dibuat", C.periksa(self.e)[0])

    def test_mulai_shot(self):
        shots = [("dua1", 0, 0), ("rafi1", 2.0, .2), ("dua2", 5.0, .2)]
        self.assertEqual(C.mulai_baris([("d1", .2), ("r1", 2.6), ("d2", 3.5), ("n3", 5.5)], shots), {"d1": 0, "r1": 2.0, "d2": 3.5, "n3": 5.0})

    def test_momen(self):
        self.assertEqual(C.momen(self.e, [9.0]), ["0.50"]); self.assertEqual(C.momen(self.e, [.6]), [])

    def test_potongan_hadis(self):
        h = json.loads(P.baca(self.e / "episode.json"))["hadis"]; self.assertEqual(P.periksa(self.e)["errors"], [])
        self.naskah("| 1 | d1 | diam | - |\n", "".join(f"| {i} | {x['ar']} | {' '.join(x['arti'])} |\n" for i, x in enumerate(h[:-1], 1))); self.gagal("potongannya harus sama")
        self.naskah("| 1 | d1 | diam | - |\n", "".join(f"| {i} | {x['ar']} | {' '.join(y['arti'])} |\n" for i, (x, y) in enumerate(zip(h, h[1:] + h[:1]), 1))); self.gagal("arti di episode.json beda")

    def test_naskah_diubah_diam_diam(self):
        P.setujui(self.e, "naskah", "Uji", ["K6"]); self.assertIsNone(P.status(self.e, "naskah")); f = self.e / "naskah.md"; s = P.baca(f)
        f.write_text(s + "\nCatatan baru.\n", encoding="utf-8"); self.assertIsNone(P.status(self.e, "naskah"))                                    # catatan di luar tabel boleh
        f.write_text(s.replace("Rafi makan", "Rafi makan. Tisu tetap di tangan kiri Dika"), encoding="utf-8"); self.assertIn("gambar d1", P.status(self.e, "naskah"))
        f.write_text(s.replace("1 pisang di lantai", "2 pisang di lantai"), encoding="utf-8"); self.assertIn("r1", P.status(self.e, "naskah"))

    def test_catatan_adegan(self):
        f = self.e / "naskah.md"; f.write_text(P.baca(f) + "\n## Catatan adegan\n- Kue Rafi tampak\n  lebih besar.\n- Balkon sore.\n\n## Gerbang\n- Bukan catatan.\n", encoding="utf-8")
        self.assertEqual(P.catatan_adegan(self.e), ["Kue Rafi tampak lebih besar.", "Balkon sore."]); C.lembar(self.e, [1.0])
        self.assertIn("catatan 1; catatan 2", self.isi("tidak, cuma Dika yang makan", "ya, pisang di tangan Dika")[0]); (self.e / C.BERKAS).unlink(); C.lembar(self.e, [1.0])
        tahan, tahu = self.isi("tidak, cuma Dika yang makan", "ya, pisang di tangan Dika", "tidak, semua kue tampak sama", "ya, langitnya jingga"); self.assertIsNone(tahan); self.assertIn("catatan 1: tidak, semua kue tampak sama", tahu)

    def test_lembar_lama(self):
        """Lembar dari kode lama, tanpa baris catatan: ditahan, lalu dilengkapi tanpa menghapus isian."""
        f = self.e / "naskah.md"; f.write_text(P.baca(f) + "\n## Catatan adegan\n- Balkon sore.\n", encoding="utf-8"); C.lembar(self.e, [1.0]); self.isi("tidak, cuma Dika yang makan", "ya, pisang di tangan Dika", "ya, langitnya jingga")
        q = self.e / C.BERKAS; q.write_text("".join(b for b in P.baca(q).splitlines(True) if not b.startswith("| catatan")), encoding="utf-8"); self.assertIn("Balkon sore.", C.periksa(self.e)[0])
        C.lembar(self.e, [1.0]); self.assertIn("belum diisi untuk baris: catatan 1", C.periksa(self.e)[0]); self.assertIn("| tidak, cuma Dika yang makan |", P.baca(q))

    def test_menjatuhkan(self):
        (self.e / "adegan.py").write_text(P.baca(self.e / "adegan.py") + "# panggung\n", encoding="utf-8")
        for teks, ada in (("Dika menjatuhkan pisang", True), ("Pisang terlepas dari tangan Dika", False)):
            self.naskah(f"| 1 | d1 | {teks} | 1 pisang |\n"); self.assertEqual("terbaca disengaja" in " ".join(P.periksa(self.e)["warnings"]), ada)

    def test_mustahil(self): self.assertTrue(P.mustahil("Rafi mengangkat ibu jari.")); self.assertFalse(P.mustahil("Rafi mengangguk."))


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
