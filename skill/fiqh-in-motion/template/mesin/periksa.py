"""Pemeriksa isi episode dan penjaga gerbang. Hanya pustaka bawaan Python, jadi bisa jalan tanpa Blender. Dipakai buat.py, tools/validate_episode.py, dan unggah/satuklip.py.

persetujuan.json per episode mencatat siapa menyetujui apa: naskah (gerbang 1), gambar (gerbang 2), fikih (opsional, tidak menahan apa pun). Tiap persetujuan menyimpan
sidik isi yang disetujui; kalau isinya berubah sesudahnya, persetujuan itu tidak berlaku lagi."""
import ast
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import unicodedata
from datetime import date
from pathlib import Path

WAJIB = ("lines.json", "episode.json", "waktu.py", "adegan.py", "susun.py", "kartu-sumber.md", "suara/waktu.json")
SUARA = Path(__file__).resolve().parents[2] / "references/suara.md"
TAHAP = ("naskah", "gambar", "fikih")
WAJIB_SETUJU = ("naskah", "gambar")      # review fikih opsional: keputusan pemilik, 30 Des 2026
KHUSUS = {"tempat"}                                          # dibuat sebelum ada pemeriksa ini, dengan alur sendiri; jangan ditambah
KATA = re.compile(r"[\w'-]+", re.UNICODE)
SATUAN = "nol satu dua tiga empat lima enam tujuh delapan sembilan sepuluh sebelas".split()


def baca(p): return Path(p).read_text(encoding="utf-8")
def baca_json(p): return json.loads(baca(p))


def kata(teks):
    """Kata tanpa tanda baca, huruf besar, bintang warna, dan pemisah frasa."""
    teks = re.sub(r"[‘’ʼ`]", "'", teks.replace("*", "").replace("|", " "))
    return [w for w in (k.strip("'-").casefold() for k in KATA.findall(teks)) if w]


def arab(teks):
    """Huruf dan harakat saja yang dibandingkan: tag warna, tanda kutip, dan spasi dibuang."""
    return re.sub(r"[\s«»\"“”]", "", re.sub(r"</?b>", "", unicodedata.normalize("NFC", teks)))


def terbilang(n):
    if n < 12: return SATUAN[n]
    if n < 20: return SATUAN[n - 10] + " belas"
    for besar, nama in ((1000, "ribu"), (100, "ratus"), (10, "puluh")):
        if n >= besar:
            depan = "se" + nama if n // besar == 1 else terbilang(n // besar) + " " + nama
            return depan + (" " + terbilang(n % besar) if n % besar else "")


def suara_resmi():
    """{nama tokoh: voice id} dari tabel di references/suara.md."""
    if not SUARA.is_file(): return {}
    return {m[1].replace("Narrator", "Narator"): m[2] for m in re.finditer(r"^\| (\w+) \|[^|]*\| `(\w+)` \|", baca(SUARA), re.M)}


def klaim_terbuka(kartu):
    """ID klaim di tabel kartu sumber yang masih bertanda Belum dicek."""
    return [m[1] for m in re.finditer(r"^\|\s*([A-Z]\d+)\s*\|(.*)$", kartu, re.M) if "belum dicek" in m[2].casefold()]


# ------------------------------------------------------------ garis waktu
def garis_waktu(akar):
    """SHOTS, T, dan END dari waktu.py, dijalankan di proses sendiri. Galat dilempar sebagai RuntimeError."""
    kode = "import json, waktu as T; print('\\n@@' + json.dumps({'T': T.T, 'END': T.END, 'SHOTS': getattr(T, 'SHOTS', None)}))"
    lingkungan = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        r = subprocess.run([sys.executable, "-c", kode], cwd=akar, env=lingkungan, capture_output=True, encoding="utf-8", timeout=20)
    except subprocess.TimeoutExpired:
        raise RuntimeError("tidak selesai dalam 20 detik")
    if r.returncode: raise RuntimeError(r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "berhenti tanpa pesan")
    return json.loads(r.stdout.rsplit("@@", 1)[1])


def detik(titik, g, timing):
    """Titik waktu di episode.json: nama shot, atau [baris, kata ke-]."""
    if isinstance(titik, str): return next(t for n, t, _ in g["SHOTS"] if n == titik)
    return g["T"][titik[0]] + timing[titik[0]]["words"][titik[1]][1]


def tabel(akar, wajib):
    """Tabel di naskah.md yang kepalanya memuat semua kolom di wajib: [{kolom: isi}]."""
    p = Path(akar) / "naskah.md"; kepala, r = None, []
    for b in baca(p).splitlines() if p.is_file() else []:
        if not b.strip().startswith("|"): kepala = None; continue
        k = [x.strip() for x in b.strip().strip("|").split("|")]
        if kepala is None: kepala = [x.casefold() for x in k] if wajib <= {x.casefold() for x in k} else []; continue
        if kepala and not re.fullmatch(r"[-: |]+", b.strip()): r.append({**dict.fromkeys(kepala, ""), **dict(zip(kepala, k))})
    return r


def tabel_naskah(akar):
    """Tabel shot: [{shot, baris: [...], gambar, benda (kalau kolomnya ada)}]. Daftar kosong kalau tabelnya tidak ada."""
    return [{**d, "baris": re.findall(r"[a-z]\d+", d["baris"])} for d in tabel(akar, {"baris", "gambar"})]


def catatan_adegan(akar):
    """Butir di bagian Catatan adegan: janji tentang gambarnya yang juga harus dicocokkan."""
    p = Path(akar) / "naskah.md"; m = re.search(r"^## Catatan adegan\s*\n(.*?)(?=^## |\Z)", baca(p), re.S | re.M) if p.is_file() else None
    return [" ".join(x.split()).replace("|", "/") for x in re.findall(r"^[-*] +(.+(?:\n[ \t]+\S.*)*)", m[1], re.M)] if m else []


def tabel_kartu(akar):
    """Tabel kartu hadis: [(Arab, terjemahan)], tanpa baris kosong."""
    return [(d["arab"], next((v for k, v in d.items() if k.startswith("terjemahan")), "")) for d in tabel(akar, {"frasa", "arab"}) if d["arab"]]


MUSTAHIL = ((r"ibu jari|jempol|menjentik\w*|\bjari (telunjuk|manis|tengah)", "jarinya tidak bisa digerakkan satu per satu"),
            (r"tersenyum|senyum\w*|cemberut|berkedip|melotot|mengedip\w*|tertawa|ekspresi|raut|merengut", "tokohnya tanpa wajah"))


def mustahil(gambar):
    """Yang diminta kolom Gambar tapi tidak bisa dibuat."""
    return [f"{m[0]} ({sebab})" for pola, sebab in MUSTAHIL for m in [re.search(pola, gambar.casefold())] if m]


def cek_kartu_naskah(akar, q, err):
    """Potongan hadis di layar harus persis yang disetujui pemilik di naskah.md: jumlah, Arab, dan pasangan artinya."""
    if akar.name in KHUSUS or not (akar / "naskah.md").is_file() or not q["hadis"]: return
    t = tabel_kartu(akar)
    if not t: err.append("naskah.md: tabel Kartu hadis masih kosong; isi tiap frasa Arab bersama artinya, karena pasangan itu yang disetujui pemilik"); return
    if len(t) != len(q["hadis"]): err.append(f"kartu hadis di naskah.md {len(t)} frasa, di episode.json {len(q['hadis'])}; potongannya harus sama dengan yang disetujui pemilik")
    for i, ((ar, arti), h) in enumerate(zip(t, q["hadis"]), 1):
        if arab(ar) != arab(h["ar"]): err.append(f"frasa hadis {i}: Arab di episode.json beda dari tabel Kartu hadis di naskah.md")
        if kata(arti) != kata(" ".join(h["arti"])): err.append(f"frasa hadis {i}: arti di episode.json beda dari tabel Kartu hadis di naskah.md")


def pindah_benda(akar, g):
    """Detik saat benda di LETAK berpindah atau hilang di tengah shot, sejauh angkanya ditulis langsung. Sedikit sesudahnya, supaya tangan dan bendanya sama-sama terlihat."""
    try: pohon = ast.parse(baca(Path(akar) / "adegan.py")).body
    except (SyntaxError, OSError): return set()
    awal = {n: t for n, t, _ in g["SHOTS"]}; r = set()
    for b in pohon:
        if isinstance(b, ast.Assign) and getattr(b.targets[0], "id", "") == "LETAK":
            for x in ast.walk(b.value):
                if isinstance(x, ast.Tuple) and len(x.elts) == 3 and all(isinstance(e, ast.Constant) for e in x.elts[:2]) and x.elts[0].value in awal and isinstance(x.elts[1].value, (int, float)) and x.elts[1].value > 0:
                    hilang = isinstance(x.elts[2], ast.Constant); r.add(round(awal[x.elts[0].value] + x.elts[1].value + (-.1 if hilang else .15), 2))
    return r


def transisi(g):
    """[(detik sebelum potongan, detik di tengah transisi, detik mulai, lama)]; dibulatkan ke 0,01 karena itu nama berkas gambar diam."""
    return [(math.floor((t - .01) * 100) / 100, round(t + x / 2, 2), t, x) for _, t, x in g["SHOTS"][1:] if x]


def waktu_cek(akar, minta):
    """Ubah 'semua', 'transisi', atau daftar detik jadi detik gambar diam. Detik di dalam transisi membawa gambar sebelumnya, supaya layar.py bisa mencampurnya."""
    g = garis_waktu(akar); timing = baca_json(Path(akar) / "suara/waktu.json"); hasil = set(); tr = transisi(g)
    for m in minta.split(","):
        if m == "semua":
            batas = [t for _, t, _ in g["SHOTS"]] + [g["END"]]; hasil |= {round((a + b) / 2, 2) for a, b in zip(batas, batas[1:])}
            for b in baca_json(Path(akar) / "episode.json")["balon"]:
                a, z = detik(b["mulai"], g, timing), detik(b["selesai"], g, timing); hasil.add(round(a + min(.6, (z - a) / 2), 2))
            for t in sorted(pindah_benda(akar, g)): hasil |= {t} if all(abs(t - h) > .12 for h in hasil) else set()
        if m in ("semua", "transisi"): hasil |= {b for _, b, _, _ in tr}
        else: hasil.add(round(float(m), 2))
    for a, _, t, x in tr:
        if any(t <= h < t + x for h in hasil): hasil.add(a)
    return sorted(h for h in hasil if 0 <= h <= g["END"])


# ------------------------------------------------------------ isi
def cek_timing(baris, urutan, timing, err):
    for k in urutan:
        isi = timing.get(k); ws = isi.get("words") if isinstance(isi, dict) else None
        if not isinstance(ws, list) or not ws: err.append(f"waktu kata hilang untuk {k} di suara/waktu.json"); continue
        if not all(isinstance(w, list) and len(w) >= 3 and all(isinstance(v, (int, float)) and math.isfinite(v) for v in w[1:3]) for w in ws):
            err.append(f"suara/waktu.json {k}: tiap kata harus [kata, mulai, selesai]"); continue
        ada, mau = kata(" ".join(str(w[0]) for w in ws)), kata(baris[k])
        if ada != mau: err.append(f"kata {k} beda antara lines.json ({len(mau)} kata) dan suara/waktu.json ({len(ada)} kata)")
        akhir = 0.0
        for i, (_, a, b, *_) in enumerate(ws):
            if not akhir <= a < b: err.append(f"waktu {k} tidak berurutan di kata ke-{i + 1}"); break
            akhir = b


def cek_suara(suara, urutan, err):
    resmi = suara_resmi()
    for k in urutan:
        if k[0] not in suara: err.append(f"profil suara hilang untuk {k}")
    for k, v in suara.items():
        siapa = v.get("who"); benar = resmi.get(siapa)
        if resmi and not benar: err.append(f"suara {k}: tokoh {siapa} belum punya suara yang disetujui di references/suara.md")
        elif benar and v.get("id") != benar: err.append(f"suara {siapa}: id beda dari yang disetujui di references/suara.md")


def cek_hadis(q, baris, kartu, err, warn):
    sb, hd = q["sumber"], q["hadis"]; angka = str(sb["angka"])
    if re.findall(r"\d+", sb["label"]) != [angka]: err.append(f'nomor di label ("{sb["label"]}") beda dari angka {angka}')
    if not sb["label"].startswith(sb["pita"]): err.append(f'nama kitab di label ("{sb["label"]}") beda dari pita "{sb["pita"]}"')
    if not re.search(rf"(?<!\d){angka}(?!\d)", kartu): err.append(f"nomor hadis {angka} tidak ada di kartu-sumber.md")
    n1 = kata(baris.get("n1", ""))
    if " ".join(kata(sb["pita"])) not in " ".join(n1): err.append(f'narator (n1) tidak menyebut "{sb["pita"]}"')
    if angka.isdigit() and not re.search(rf"\bnomor {terbilang(int(angka))}\b(?! (?:puluh|ratus|ribu|belas))", " ".join(n1)): err.append(f"narator (n1) tidak menyebut nomor {angka} ({terbilang(int(angka))})")
    if len(sb["kata_angka"]) != len(angka): err.append("jumlah kata_angka harus sama dengan jumlah angka nomor hadis")
    if any(not 0 <= i < len(n1) for i in [sb["kata_pita"], sb["kata_no"], *sb["kata_angka"]]): err.append("kata_pita, kata_no, atau kata_angka menunjuk kata yang tidak ada di n1")
    if not hd: warn.append("episode.json.hadis kosong"); return
    sumber = arab(kartu)
    for i, h in enumerate(hd, 1):
        if not arab(h["ar"]) or arab(h["ar"]) not in sumber: err.append(f"teks Arab frasa {i} tidak sama dengan kartu-sumber.md")
        if len(h["ar"].split()) > 6: warn.append(f"frasa Arab {i} lebih dari 6 kata; hurufnya jadi kecil. Kalau dipecah, pecah di naskah.md dulu, Arab bersama artinya, sebelum naskah disetujui")
    if arab("".join(h["ar"] for h in hd)) not in sumber: err.append("urutan frasa Arab tidak sama dengan kartu-sumber.md, atau ada bagian yang hilang")
    frasa = [kata(p) for p in baris.get("n2", "").split("|")]
    if len(frasa) != len(hd): err.append(f"n2 punya {len(frasa)} frasa, episode.json.hadis punya {len(hd)}")
    for i, (f, h) in enumerate(zip(frasa, hd), 1):
        if f != kata(" ".join(h["arti"])): err.append(f"arti di kartu hadis frasa {i} beda dari yang dibacakan narator (n2)")


def cek_kata_n1(q, baris, err, warn):
    """Nomor kata di sumber dan pembuka_hadis menunjuk kata n1 yang memang ada, dan tulisannya sama dengan ucapannya."""
    n1 = [kata(w) for w in baris.get("n1", "").replace("|", " ").split()]; s = q["sumber"]
    for apa, i in [(f"sumber.{k}", i) for k in ("kata_pita", "kata_no", "kata_angka") if k in s for i in (s[k] if isinstance(s[k], list) else [s[k]])]:
        if not 0 <= i < len(n1): err.append(f"{apa} = {i}, padahal n1 cuma {len(n1)} kata (0 sampai {len(n1) - 1}); hitung ulang dari 0")
    for p in q["pembuka_hadis"]:
        if "kata" not in p: continue
        i, teks = p["kata"], kata(" ".join(p["teks"])); ada = next((j for j, w in enumerate(n1) if teks and w == teks[:len(w)] and w), None); saran = f'; "{" ".join(p["teks"])}" diucapkan di kata {ada}' if ada is not None else ""
        if not 0 <= i < len(n1): err.append(f"pembuka_hadis.kata = {i}, padahal n1 cuma {len(n1)} kata (0 sampai {len(n1) - 1}){saran}")
        elif n1[i] != teks[:len(n1[i])]: warn.append(f'pembuka_hadis.kata = {i} menunjuk "{" ".join(n1[i])}", bukan "{" ".join(p["teks"])}"{saran}')


def cek_balon(q, baris, timing, g, khusus, err):
    shot = {n for n, _, _ in (g or {}).get("SHOTS") or []}
    for b in q["balon"]:
        n, mulai = b["nama"], b["mulai"]; teks = kata(" ".join(b["teks"]))
        for apa in ("pusat", "ujung"):
            if not (0 <= b[apa][0] <= 1080 and 0 <= b[apa][1] <= 1920): err.append(f"balon {n}: {apa} {b[apa]} di luar layar 1080x1920")
        for apa in ("mulai", "selesai"):
            v = b.get(apa)
            if v is None and khusus: continue
            if isinstance(v, str):
                if g and v not in shot: err.append(f'balon {n}: {apa} menunjuk shot "{v}" yang tidak ada di waktu.py')
            elif not (isinstance(v, list) and len(v) == 2 and v[0] in timing and 0 <= v[1] < len(timing[v[0]]["words"])): err.append(f"balon {n}: {apa} {v} menunjuk kata yang tidak ada")
        if isinstance(mulai, list) and mulai[0] in timing and 0 <= mulai[1] < len(timing[mulai[0]]["words"]):
            ucapan = kata(" ".join(str(w[0]) for w in timing[mulai[0]]["words"][mulai[1]:]))
            if ucapan[:len(teks)] != teks: err.append(f'balon {n}: "{" ".join(b["teks"])}" beda dari ucapan {mulai[0]} mulai kata ke-{mulai[1]}')


def cek_balon_muat(q, err):
    """Tepi balon dihitung dengan huruf aslinya, rumus yang sama dengan teks.balon. Dilewati kalau Pillow belum ada; lapisan tetap memeriksanya lagi."""
    try: from PIL import ImageFont
    except ImportError: return
    huruf = Path(__file__).resolve().parent.parent / "font/baloo-2-latin-800-normal.woff"
    for b in q["balon"]:
        x, y = b["pusat"]; f = ImageFont.truetype(str(huruf), round(b["ukuran"])); w = max(f.getlength(l.replace("*", "")) for l in b["teks"]) / 2 + 74; h = b["ukuran"] * .54 * len(b["teks"]) + 48
        if x - w < 0 or x + w > 1080 or y - h < 0: err.append(f'balon {b["nama"]}: tepinya keluar dari layar (kiri {x - w:.0f}, kanan {x + w:.0f}, atas {y - h:.0f}; layar 0-1080); geser pusatnya, kecilkan ukurannya, atau pecah jadi dua balon')


def isi_gerak(p):
    """Potongan gerak dan kamera yang ditulis di adegan.py: {(nama daftar, kunci...): isi}."""
    try: pohon = ast.parse(baca(p)).body
    except (SyntaxError, OSError): return {}
    r = {}
    def urai(jalur, v):
        if isinstance(v, ast.Dict) and v.keys and all(isinstance(k, ast.Constant) for k in v.keys):
            for k, w in zip(v.keys, v.values): urai((*jalur, k.value), w)
        else: r[jalur] = ast.dump(v)
    for b in pohon:
        if isinstance(b, ast.Assign) and getattr(b.targets[0], "id", "") in ("GERAK", "TR", "C", "KAMERA") and isinstance(b.value, ast.Dict): urai((b.targets[0].id,), b.value)
    return r


def gerak_salinan(akar):
    """Nama episode lain yang geraknya masih dipakai lebih dari separuh, atau None. Episode yang gambarnya sudah disetujui tidak diperiksa."""
    akar = Path(akar).resolve(); punya = isi_gerak(akar / "adegan.py")
    if not punya or not status(akar, "gambar"): return None
    template = Path(__file__).resolve().parent.parent
    for lain in [*sorted((template / "../../../episode").resolve().glob("*/adegan.py")), template / "contoh-bersin/adegan.py"]:
        if lain.parent.resolve() == akar or status(lain.parent, "gambar") and lain.parent.name != "contoh-bersin": continue
        asal = isi_gerak(lain); sama = sum(asal.get(k) == v for k, v in punya.items())
        if sama > 5 and sama > len(punya) / 2: return lain.parent.name


def cek_python(akar, khusus, err):
    for n in ("waktu.py", "adegan.py", "susun.py"):
        try: pohon = ast.parse(baca(akar / n))
        except SyntaxError as x: err.append(f"{n} baris {x.lineno}: {x.msg}"); continue
        fungsi = {f.name for f in ast.walk(pohon) if isinstance(f, ast.FunctionDef)}
        kurang = {"adegan.py": {"tubuh", "kamera"}, "susun.py": {"teks_di"}, "waktu.py": {"phrases"}}[n] - fungsi
        impor = {a.name for m in ast.walk(pohon) if isinstance(m, ast.Import) for a in m.names}      # episode dari dasar/ memakai fungsi mesin
        if kurang and not khusus and {"adegan.py": "panggung", "susun.py": "susunan", "waktu.py": "alur"}[n] not in impor: err.append(f"{n} tidak punya fungsi {', '.join(sorted(kurang))}; mulai dari salinan dasar")


def gerak_hadis_bawaan(akar):
    """True kalau episode dari dasar/ belum menulis gerak sendiri untuk shot hadis."""
    try: isi = ast.parse(baca(akar / "adegan.py")).body
    except SyntaxError: return False
    if not any(isinstance(b, ast.Import) and any(a.name == "panggung" for a in b.names) for b in isi): return False
    kunci = [k.value for b in isi if isinstance(b, ast.Assign) and getattr(b.targets[0], "id", "") == "GERAK" and isinstance(b.value, ast.Dict) for k in b.value.keys if isinstance(k, ast.Constant)]
    return "hadis" not in kunci


def periksa(akar):
    akar = Path(akar).resolve(); err, warn, info = [], [], []
    r = dict(episode=akar.name, ok=False, draf=False, errors=err, warnings=warn, info=info)
    kurang = [n for n in WAJIB if not (akar / n).is_file()]
    if not akar.is_dir(): err.append("folder tidak ada"); return r
    if "adegan.py" in kurang and "kartu-sumber.md" not in kurang:
        r.update(ok=True, draf=True); info.append("draf, belum ada: " + ", ".join(kurang))
        buka = klaim_terbuka(baca(akar / "kartu-sumber.md"))
        if buka: warn.append("klaim belum dicek: " + ", ".join(buka))
        return r
    if kurang: err.extend("berkas wajib tidak ada: " + n for n in kurang); return r
    try: L, q, timing = (baca_json(akar / n) for n in ("lines.json", "episode.json", "suara/waktu.json"))
    except ValueError as x: err.append(f"JSON tidak valid: {x}"); return r
    kartu = baca(akar / "kartu-sumber.md"); g = None
    try:
        khusus = akar.name in KHUSUS; baris, urutan, suara = L["lines"], L["urutan"], L["voices"]
        if khusus: warn.append("alur khusus: tidak bisa dijalankan lewat buat.py, jangan dijadikan contoh")
        if set(baris) != set(urutan) or len(set(urutan)) != len(urutan): err.append("urutan harus memuat tiap baris di lines.json tepat sekali")
        cek_suara(suara, urutan, err); cek_timing(baris, [k for k in urutan if k in baris], timing, err); cek_python(akar, khusus, err)
        try:
            g = garis_waktu(akar); info.append(f"durasi timeline {g['END']:.2f} detik")
            if not 35 <= g["END"] <= 45: warn.append(f"durasi {g['END']:.2f} detik di luar target 35–45 detik")
            if not g["SHOTS"] and not khusus: err.append("waktu.py tidak punya daftar SHOTS")
        except RuntimeError as x: err.append(f"waktu.py gagal dijalankan: {x}")
        if kata(" ".join(q["judul"])) != kata(q["judul_kecil"]): err.append("judul dan judul_kecil berbeda")
        if q["tanda"] != "@fiqhinmotion": err.append("tanda air harus @fiqhinmotion")
        cek_kata_n1(q, baris, err, warn); cek_hadis(q, baris, kartu, err, warn); cek_kartu_naskah(akar, q, err); cek_balon(q, baris, timing, g, khusus, err)
        if not khusus: cek_balon_muat(q, err)
    except (KeyError, TypeError, AttributeError, IndexError) as x: err.append(f"isi JSON tidak lengkap atau salah bentuk: {type(x).__name__} {x}")
    buka = klaim_terbuka(kartu)
    if buka: warn.append("klaim belum dicek: " + ", ".join(buka))
    if gerak_hadis_bawaan(akar): warn.append('selama hadis tokohnya masih memakai gerak bawaan (bergantian membuka tangan dan mengangguk); tulis GERAK["hadis"] di adegan.py supaya isinya diperagakan')
    if (akar / "naskah.md").is_file() and "panggung" in baca(akar / "adegan.py"):
        tabel = tabel_naskah(akar); hilang = [k for k in urutan if k not in {b for t in tabel for b in t["baris"]}]
        if hilang: warn.append("naskah.md: tidak ada baris tabel untuk " + ", ".join(hilang))
        for t in tabel:
            for x in mustahil(t["gambar"]): warn.append(f"naskah.md baris {', '.join(t['baris'])}: {x} tidak bisa dibuat; ganti dengan gerak tubuh sebelum naskah disetujui")
            if re.search(r"\bmenjatuhkan", t["gambar"].casefold()): warn.append(f'naskah.md baris {", ".join(t["baris"])}: "menjatuhkan" terbaca disengaja. Kalau maksudnya tidak sengaja, tulis sebabnya, misalnya "terlepas saat ...", dan perlihatkan di gambarnya')
        kosong = [", ".join(t["baris"]) or "?" for t in tabel if not t["gambar"] or not t.get("benda")]
        if kosong: warn.append('naskah.md: isi kolom Gambar dan Benda (misalnya "3 pisang, piring", atau "-") untuk ' + "; ".join(kosong))
    r["salinan"] = gerak_salinan(akar)
    if r["salinan"]: warn.append(f"gerak dan kamera di adegan.py masih milik episode {r['salinan']}; cek dan render ditahan sampai GERAK dan C ditulis ulang untuk cerita ini")
    kosong = [t for t in WAJIB_SETUJU if status(akar, t)]
    if kosong: warn.append("belum disetujui: " + ", ".join(kosong))
    info.append("review fikih (opsional): " + ((status(akar, "fikih") or "sudah").removeprefix("fikih: ")))
    info.append("[OK] hanya berarti naskah, teks, waktu, dan sumbernya cocok; gambar dan gerak dinilai lewat cek semua")
    r["ok"] = not err; return r


def cetak(r):
    print(f"[{'DRAF' if r['draf'] else 'OK' if r['ok'] else 'GAGAL'}] {r['episode']}")
    for nama, isi in (("info", r["info"]), ("peringatan", r["warnings"]), ("error", r["errors"])):
        for x in isi: print(f"  {nama}: {x}")


# ------------------------------------------------------------ gerbang
def sidik_berkas(berkas):
    h = hashlib.sha256()
    for p in berkas: h.update(Path(p).name.encode() + b"\0" + Path(p).read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()[:16]


def sidik(akar, tahap):
    """naskah: kata yang diucapkan. fikih: kata, judul, dan kartu hadis. gambar: semua berkas yang menentukan gambar."""
    akar = Path(akar)
    if tahap == "gambar": return sidik_berkas([akar / "lines.json", akar / "episode.json", akar / "suara/waktu.json", *sorted(akar.glob("*.py"))])
    L = baca_json(akar / "lines.json"); isi = [[k, kata(L["lines"][k])] for k in L["urutan"]]
    if tahap == "fikih": q = baca_json(akar / "episode.json"); isi += [q["judul"], q["sumber"], q["hadis"]]
    return hashlib.sha256(json.dumps(isi, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def isi_naskah(akar):
    """Semua yang dibaca pemilik saat menyetujui naskah: ucapan, gambar dan benda tiap baris, serta pasangan Arab dan arti."""
    akar = Path(akar); L, q = baca_json(akar / "lines.json"), baca_json(akar / "episode.json"); r = {f"ucapan {k}": " ".join(kata(L["lines"][k])) for k in L["urutan"]}
    for i, d in enumerate(tabel_naskah(akar), 1):
        for apa in ("gambar", "benda"): r[f"{apa} {', '.join(d['baris']) or i}"] = " ".join(d.get(apa, "").split())
    for i, h in enumerate(q["hadis"], 1): r[f"frasa hadis {i}"] = arab(h["ar"]) + " = " + " ".join(kata(" ".join(h["arti"])))
    return r


def persetujuan(akar):
    p = Path(akar) / "persetujuan.json"; return baca_json(p) if p.is_file() else {}


def status(akar, tahap):
    """None kalau persetujuan tahap ini masih berlaku; kalau tidak, alasannya."""
    s = persetujuan(akar).get(tahap)
    if not s or not s.get("oleh"): return f"{tahap}: belum disetujui"
    beda = ""
    try:
        sama = s.get("sidik") == sidik(akar, tahap)
        if "isi" in s: kini = isi_naskah(akar); ubah = [k for k in {**s["isi"], **kini} if s["isi"].get(k) != kini.get(k)]; sama = not ubah; beda = f": {', '.join(ubah)}"      # persetujuan lama hanya mencakup ucapan
    except (OSError, ValueError, KeyError): return f"{tahap}: isinya tidak bisa dibaca"
    if not sama: return f"{tahap}: isinya berubah sejak disetujui {s['oleh']} ({s['tanggal']}), minta persetujuan lagi{beda}"
    buka = [k for k in klaim_terbuka(baca(Path(akar) / "kartu-sumber.md")) if k not in s.get("terima", [])]
    if tahap != "gambar" and buka: return f"{tahap}: klaim {', '.join(buka)} masih Belum dicek dan belum diterima"


def setujui(akar, tahap, oleh, terima=(), catatan=""):
    if tahap not in TAHAP: sys.exit("tahap harus salah satu dari: " + ", ".join(TAHAP))
    if not oleh.strip(): sys.exit("tulis nama orang yang menyetujui")
    s = persetujuan(akar); s[tahap] = {"oleh": oleh.strip(), "tanggal": date.today().isoformat(), "sidik": sidik(akar, tahap)}
    if tahap == "naskah": s[tahap]["isi"] = isi_naskah(akar)
    if terima: s[tahap]["terima"] = list(terima)
    if catatan: s[tahap]["catatan"] = catatan
    lama = persetujuan(akar); p = Path(akar) / "persetujuan.json"; p.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    masalah = status(akar, tahap)
    if masalah:
        p.write_text(json.dumps(lama, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n") if lama else p.unlink()
        sys.exit(masalah + f'. Cek dulu, atau sebut ID yang diterima: setuju {tahap} "{oleh}" K2,K6')


def jaga(akar, tahap):
    """Berhenti kalau salah satu tahap belum disetujui."""
    masalah = [m for m in (status(akar, t) for t in tahap) if m]
    if masalah: sys.exit("DITAHAN, gerbang belum lengkap:\n  " + "\n  ".join(masalah) + "\nTunjukkan hasilnya ke pemilik. Setelah pemilik bilang ya: python buat.py <episode> setuju <tahap> \"Nama\"")
