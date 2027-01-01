"""Satu pintu untuk satu episode. Jalankan dari folder ini:

  python buat.py siap                                cek Blender, peramban, FFmpeg, dan pustaka di komputer ini
  python buat.py baru nama-episode                   folder baru dari dasar/, latar ruang tamu; gerak dan kameranya sudah jalan
  python buat.py baru nama-episode dasar teras       sama, latar lain: teras (malam), jalan (pagi), balkon (sore, keduanya duduk)
  python buat.py baru nama-episode bau salin         salinan episode lain, hanya kalau dasar tidak cukup; semua geraknya harus ditulis ulang

  python buat.py contoh-bersin periksa               cocokkan naskah, suara, teks di layar, dan kartu sumber
  python buat.py contoh-bersin taksir                waktu kata perkiraan, untuk storyboard sebelum rekam suara
  python buat.py contoh-bersin rekam 2 d1,r1 ya      2 take per baris lewat API ElevenLabs; tanpa "ya" hanya perkiraan biaya
  python buat.py contoh-bersin pasang d1=a r1=b      pasang take pilihan pemilik dari suara/take/
  python buat.py contoh-bersin waktu                 garis waktu shot dan kata
  python buat.py contoh-bersin lapisan               buat semua lapisan teks (otomatis diulang kalau isinya berubah)
  python buat.py contoh-bersin cek semua             gambar diam tiap shot, balon, dan transisi -> hasil/cek/lembar.png, plus pengawas gerak dan hasil/cek/cocok.md untuk diisi
  python buat.py contoh-bersin awas                  pengawas gerak saja: benda melompat, tangan kosong ke mulut, tokoh diam (tanpa gambar)
  python buat.py contoh-bersin cek 0.7,transisi      detik pilihan; "transisi" = tengah semua transisi
  python buat.py contoh-bersin gerak 4 10-16         gerak kasar 4 gambar per detik, seluruhnya atau detik 10-16 -> hasil/gerak/
  python buat.py contoh-bersin setuju naskah "Nama"  catat persetujuan: naskah, gambar, atau fikih (opsional). Hanya setelah orangnya bilang ya
  python buat.py contoh-bersin setuju naskah "Nama" K2,K6   sama, dan klaim yang belum dicek itu diterima
  python buat.py contoh-bersin render                semua gambar 3D (lama; bisa dilanjutkan kalau terputus)
  python buat.py contoh-bersin render 16.1-26.3      hapus lalu render ulang bagian itu saja
  python buat.py contoh-bersin render ulang          hapus semua gambar 3D lalu render dari awal
  python buat.py contoh-bersin video                 suara + teks + gambar -> hasil/video.mp4 dan video.srt

lapisan, cek, render, dan video berhenti kalau periksa menemukan error. render dan video juga butuh persetujuan naskah dan gambar.
Variabel: BLENDER, PERAMBAN (alamat program), BLENDER_JUMLAH (2; satu proses kira-kira 1,5 GB memori GPU), PEKERJA (5), SAMPEL (16)."""
import sys, os, re, glob, shutil, subprocess, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/mesin")
import periksa as P, suara as S, cocok as C


def blender():
    c = [os.environ.get("BLENDER", ""), shutil.which("blender") or "", "/Applications/Blender.app/Contents/MacOS/Blender", *sorted(glob.glob("C:/Program Files/Blender Foundation/Blender */blender.exe"), reverse=True)]
    return next((x for x in c if x and os.path.exists(x)), None) or sys.exit("Blender tidak ditemukan; isi variabel BLENDER.")


def py(e, *a):
    r = subprocess.run([sys.executable, *a], cwd=e, env={**os.environ, "PYTHONIOENCODING": "utf-8"}).returncode
    if r: sys.exit(r)


def uji_blender():
    """Alasan Blender tidak bisa menggambar apa pun di sini, atau None."""
    import tempfile
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        try: r = subprocess.run([blender(), "-b", "--python-exit-code", "1", "-P", H + "/mesin/uji_alat.py", "--", d + "/uji.png"], stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", errors="replace", timeout=180)
        except (OSError, subprocess.TimeoutExpired) as x: return str(x)
    return None if r.returncode == 0 and "SELESAI" in r.stdout else (r.stderr.strip() or r.stdout.strip() or f"berhenti dengan kode {r.returncode}").splitlines()[-1]


def gagal(f):
    """Bedakan alat yang tidak bisa jalan dari adegan yang salah, supaya adegan yang benar tidak diutak-atik."""
    import layar
    if x := uji_blender(): sys.exit(layar.GAGAL_ALAT.format("Blender") + f"\nBuktinya, menggambar satu kotak kosong pun gagal: {x}")
    s = open(f, encoding="utf-8", errors="replace").read().strip().splitlines(); sys.exit("Blender sendiri jalan normal, jadi yang salah ada di berkas episode:\n  " + "\n  ".join(s[-8:]))


def jalan(e, daftar, skala, skrip=None):
    """Beberapa Blender sekaligus; keluaran masing-masing disimpan di hasil/."""
    os.makedirs(e + "/hasil", exist_ok=True); b = blender(); p = []
    for i, a in enumerate(daftar):
        f = open(f"{e}/hasil/blender{i}.log", "w", encoding="utf-8")
        p.append((subprocess.Popen([b, "-b", "--python-exit-code", "1", "-P", (skrip[i] if isinstance(skrip, list) else skrip) or e + "/adegan.py", "--", *a], stdout=f, stderr=subprocess.STDOUT, env={**os.environ, "SKALA": str(skala)}), f.name))
    for q, f in p:
        q.wait(); s = open(f, encoding="utf-8", errors="replace").read(); print(next((l for l in s.splitlines()[::-1] if l.startswith("SELESAI")), "GAGAL, lihat " + f))
        if q.returncode or "SELESAI" not in s: [r.kill() for r, _ in p if r.poll() is None]; gagal(f)


def awas(e, bareng=()):
    """Pengawas gerak, bisa bersama gambar diam. Catatannya di hasil/awas.txt."""
    f = e + "/hasil/awas.txt"; os.makedirs(e + "/hasil", exist_ok=True); os.path.exists(f) and os.remove(f)
    jalan(e, [*bareng, [e, f]], 50, [*[None] * len(bareng), H + "/mesin/awas.py"]); return f


def cetak_awas(f):
    isi = open(f, encoding="utf-8").read().splitlines(); print(f"PENGAWAS GERAK: {len(isi)} catatan" + (". Perbaiki, atau sebutkan ke pemilik beserta alasannya kalau memang disengaja:" if isi else " (tetap lihat gambarnya)")); [print("  - " + x) for x in isi]


def folder(nama):
    """Nama atau alamat folder episode: di sebelah buat.py, lalu di episode/ pada akar repo."""
    return next((os.path.normpath(x) for x in (os.path.join(H, nama), os.path.join(H, "../../../episode", nama)) if os.path.isdir(x)), os.path.abspath(nama))


def catat(f, s=None):
    """Baca atau tulis sidik di dalam hasil/."""
    if s is not None: open(f, "w", encoding="utf-8").write(s)
    return open(f, encoding="utf-8").read() if os.path.exists(f) else None


def lapisan(e):
    """Buat ulang semua lapisan teks kalau isi episode atau mesin teksnya berubah sejak terakhir dibuat."""
    d = e + "/hasil/lapisan"; os.makedirs(d, exist_ok=True)
    s = P.sidik_berkas([*(e + "/" + n for n in ("lines.json", "episode.json", "suara/waktu.json", "waktu.py", "susun.py")), *(f"{H}/mesin/{n}.py" for n in ("teks", "layar", "susunan", "alur"))])
    if catat(d + "/sidik.txt") == s: return
    for f in glob.glob(d + "/*.png") + glob.glob(d + "/sidik.txt"): os.remove(f)
    py(e, "susun.py", "lapisan"); catat(d + "/sidik.txt", s)


def gambar(e, a):
    """Siapkan hasil/gambar: gambar dari versi adegan lain tidak boleh diam-diam tercampur."""
    d = e + "/hasil/gambar"; os.makedirs(d, exist_ok=True); ada = glob.glob(d + "/*.png"); f = d + "/sidik.txt"
    s = P.sidik_berkas([*(x for x in sorted(glob.glob(e + "/*.py")) if not x.endswith("susun.py")), e + "/lines.json", e + "/suara/waktu.json", *(f"{H}/mesin/{n}.py" for n in ("karakter", "ruang", "gaya", "panggung", "alur"))])
    if a == ["ulang"]: [os.remove(x) for x in ada]
    elif a:
        for r in a: x, y = map(float, r.split("-")); [os.remove(g) for k in range(int(x * 30), int(y * 30) + 2) if os.path.exists(g := f"{d}/{k:04d}.png")]
    elif ada and catat(f) != s: sys.exit(f"{len(ada)} gambar di {d} dibuat dari versi adegan yang lain. Pilih: 'render ulang' (dari awal), atau 'render 16.1-26.3' untuk bagian yang berubah saja.")
    catat(f, s); return d


def siap():
    """Cek alat di komputer ini tanpa mengubah apa pun."""
    kurang = []
    def lapor(nama, ok, isi): print(f"[{'OK' if ok else 'KURANG'}] {nama}: {isi}"); ok or kurang.append(nama)
    lapor("Python", sys.version_info >= (3, 10), sys.version.split()[0] + " (butuh 3.10 ke atas, dites 3.12 dan 3.13)")
    for m, pip in (("PIL", "pillow"), ("numpy", "numpy")):
        try: lapor(pip, True, __import__(m).__version__)
        except ImportError: lapor(pip, False, "jalankan: python -m pip install -r requirements.txt")
    lapor("FFmpeg", bool(shutil.which("ffmpeg")), shutil.which("ffmpeg") or "pasang FFmpeg dan pastikan ada di PATH")
    try: b = blender(); v = subprocess.run([b, "--version"], stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", errors="replace", timeout=60).stdout.splitlines(); x = uji_blender(); lapor("Blender", not x, f"{b} {v[0] if v else ''}" + (f"; tidak bisa menggambar: {x}. Kalau ini di dalam sandbox, ulangi di luar sandbox" if x else ""))
    except SystemExit as x: lapor("Blender", False, x)
    if "pillow" not in kurang and "numpy" not in kurang:
        import layar
        import tempfile
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            try: b = layar.peramban(); layar.arab(["بسم"], d + "/uji.png"); lapor("Peramban", True, b)
            except SystemExit as x: lapor("Peramban", False, x)
    print("ElevenLabs:", "ELEVENLABS_API_KEY terisi" if os.environ.get("ELEVENLABS_API_KEY") else "ELEVENLABS_API_KEY kosong (tidak perlu kalau suaranya lewat konektor)")
    if kurang: sys.exit("Belum siap: " + ", ".join(kurang))


TEMPAT = {"teras": "bau", "jalan": "naruh", "balkon": "satu"}                 # latar yang bisa dipakai episode dari dasar/, dan episode asalnya


def baru(nama, dari="dasar", latar=None):
    """Folder episode baru dari salinan episode lain, tanpa hasil, rekaman, persetujuan, dan kartu sumber lamanya."""
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", nama): sys.exit("Nama folder: huruf kecil, angka, dan tanda hubung saja.")
    if dari != "dasar" and latar != "salin":
        sys.exit(f"Mulai dari dasar, geraknya sudah jalan: python buat.py baru {nama}, atau baru {nama} dasar {'|'.join(TEMPAT)} (balkon: keduanya duduk, cocok untuk makan dan mengobrol)."
                 f"\nMenyalin {dari} berarti semua gerak, kamera, dan bendanya harus ditulis ulang. Kalau dasar memang tidak cukup: python buat.py baru {nama} {dari} salin")
    if latar == "salin": latar = None
    asal = folder(dari); repo = os.path.normpath(H + "/../../../episode"); e = os.path.join(repo if os.path.isdir(repo) else H, nama)
    if not os.path.exists(asal + "/adegan.py") or os.path.basename(asal) in P.KHUSUS: sys.exit(f"{dari} tidak bisa dijadikan dasar episode baru.")
    if os.path.exists(e + "/adegan.py"): sys.exit("Sudah ada: " + e)
    if latar and latar not in TEMPAT: sys.exit("Latar hanya untuk dasar. Pilihan: " + ", ".join(TEMPAT) + "; kosongkan untuk ruang tamu.")
    shutil.copytree(asal, e, dirs_exist_ok=True, ignore=lambda d, isi: [n for n in isi if n in ("hasil", "suara", "persetujuan.json", "__pycache__", "render.md") or n.endswith(".md") or os.path.exists(os.path.join(e, os.path.relpath(d, asal), n)) and not os.path.isdir(os.path.join(d, n))])
    if latar: shutil.copy(folder(TEMPAT[latar]) + f"/{latar}.py", e)
    for n in ("adegan.py", "susun.py"):
        s = open(f"{e}/{n}", encoding="utf-8").read(); lama = 'sys.path[:0] = [H, os.path.join(H, "..", "mesin")]'
        s = s.replace(lama, 'MESIN = next(p for p in (H + "/../mesin", H + "/../../skill/fiqh-in-motion/template/mesin") if os.path.isdir(p)); sys.path[:0] = [H, MESIN]'); open(f"{e}/{n}", "w", encoding="utf-8", newline="\n").write(s)
    for n in ("kartu-sumber.md", "naskah.md"):
        if not os.path.exists(f"{e}/{n}"): shutil.copy(f"{H}/kosong/{n}", f"{e}/{n}")
    print(f"{e}\nDialog dan teks di folder ini masih contoh dari {os.path.basename(asal)}. Urutannya: kartu-sumber.md, naskah.md, lines.json, taksir, waktu.py, episode.json, periksa, lalu tunjukkan naskahnya ke pemilik."
          + (" Sesudah disetujui: cek semua, lalu adegan.py untuk gerak khusus cerita ini." if dari == "dasar" else " Sesudah disetujui: berkas latar, adegan.py, dan susun.py, karena geraknya masih milik episode asal."))


if __name__ == "__main__":
    if sys.argv[1:2] == ["siap"]: siap(); sys.exit(0)
    if sys.argv[1:2] == ["baru"] and len(sys.argv) in (3, 4, 5): baru(*sys.argv[2:]); sys.exit(0)
    if len(sys.argv) < 3: sys.exit(__doc__)
    e, c, a = folder(sys.argv[1]), sys.argv[2], sys.argv[3:]; n = int(os.environ.get("BLENDER_JUMLAH", 2)); t0 = time.time()
    if not os.path.isdir(e): sys.exit("Folder episode tidak ditemukan: " + e)
    if c == "setuju":
        if len(a) < 2: sys.exit(__doc__)
        if a[0] == "gambar" and catat(e + "/hasil/cek/sidik.txt") != P.sidik(e, "gambar"): sys.exit("Belum ada lembar cek untuk isi yang sekarang. Jalankan 'cek semua', tunjukkan lembarnya, baru catat persetujuan.")
        if a[0] == "naskah":
            r = P.periksa(e)
            if not r["ok"]: P.cetak(r); sys.exit("DITAHAN: perbaiki error di atas, lalu tunjukkan naskah yang benar ke pemilik.")
        if a[0] == "gambar":
            P.jaga(e, ("naskah",)); x, beda = C.periksa(e)
            if x: sys.exit("DITAHAN: " + x)
            if beda: print("Yang ditulis tidak cocok dengan naskah; pastikan pemilik tahu sebelum menyetujui:"); [print("  - " + b) for b in beda]
        P.setujui(e, a[0], a[1], a[2].split(",") if len(a) > 2 else ()); print(f"Tercatat: {a[0]} disetujui {a[1]}."); sys.exit(0)
    if os.path.basename(os.path.normpath(e)) in P.KHUSUS: sys.exit("Episode ini memakai alur sendiri; lihat render.md di foldernya.")
    if c == "taksir": S.taksir(e); sys.exit(0)
    if c == "rekam":
        P.jaga(e, ("naskah",)); S.rekam(e, next((x.split(",") for x in a if not x.isdigit() and x != "ya"), []), next((int(x) for x in a if x.isdigit()), 2), "ya" in a); sys.exit(0)
    if c == "pasang": S.pasang(e, a) if a else sys.exit(__doc__); sys.exit(0)
    if c == "waktu": py(e, "waktu.py"); sys.exit(0)
    r = P.periksa(e); P.cetak(r)
    if not r["ok"]: sys.exit("BERHENTI: perbaiki error di atas dulu.")
    if c in ("render", "video"):
        P.jaga(e, ("naskah", "gambar"))
        if "_taksiran" in P.baca_json(e + "/suara/waktu.json"): sys.exit("DITAHAN: suara/waktu.json masih taksiran. Rekam dan pasang suaranya dulu.")
    if c == "periksa": sys.exit(0)
    if r["salinan"] and c in ("cek", "gerak", "awas", "render", "video"): sys.exit(f"DITAHAN: gerak di adegan.py masih milik episode {r['salinan']}. Tulis ulang GERAK dan kameranya untuk cerita ini, atau mulai lagi dari dasar.")
    elif c == "lapisan": py(e, "susun.py", "lapisan", *a) if a else lapisan(e)
    elif c == "cek":
        lapisan(e); d = e + "/hasil/cek"; os.makedirs(d, exist_ok=True); ts = ["%.2f" % t for t in P.waktu_cek(e, a[0] if a else "semua")]; print(len(ts), "gambar diam:", ",".join(ts))
        [os.remove(f) for f in glob.glob(d + "/s*.png") + glob.glob(d + "/sidik.txt")]
        bagi = lambda w: [[d, "still", ",".join(w[i::n])] for i in range(n) if w[i::n]]; f = awas(e, bagi(ts)) if not a or "semua" in a[0] else jalan(e, bagi(ts), 50)
        if f and (lagi := C.momen(e, [float(t) for t in ts])): print("momen penting yang belum terpotret:", ",".join(lagi)); jalan(e, bagi(lagi), 50); ts = sorted(ts + lagi, key=float)
        py(e, "susun.py", "cek", d, d + "/lembar.png"); catat(d + "/sidik.txt", P.sidik(e, "gambar")); print(d + "/lembar.png")
        if f:
            beda = C.lembar(e, [float(t) for t in ts]); isi = ["gerak, " + x for x in open(f, encoding="utf-8").read().splitlines()] + ["naskah, " + b for b in beda]
            print(f"HARUS DIBERESKAN: {len(isi)} hal. Perbaiki, atau sebutkan satu per satu ke pemilik beserta alasannya. Yang diawali 'naskah' berarti gambarnya belum menurut naskah:" if isi else "PENGAWAS GERAK dan NASKAH: 0 catatan (tetap lihat gambarnya)"); [print(f"  {i}. {x}") for i, x in enumerate(isi, 1)]
            if P.tabel_naskah(e): print(f"BELUM SELESAI sebelum cocok.md terisi. Sekarang buka lembar.png dan isi kolom terakhir di {d}/cocok.md, satu per satu tiap baris, sebelum menunjukkan storyboard ke pemilik.")
            x = P.status(e, "naskah")
            if x and "berubah" in x: print(f"NASKAH BERUBAH sesudah disetujui. Sebutkan perubahannya ke pemilik dan minta persetujuan lagi.\n  - {x}")
    elif c == "awas": cetak_awas(awas(e))
    elif c == "gerak":
        d = e + "/hasil/gerak"; os.makedirs(d, exist_ok=True); [os.remove(f) for f in glob.glob(d + "/g*.png")]; fps = float(a[0]) if a else 4; x, y = map(float, a[1].split("-")) if len(a) > 1 else (0, P.garis_waktu(e)["END"])
        ts = ["%.2f" % (x + i / fps) for i in range(int((y - x) * fps))]; k = -(-len(ts) // n); jalan(e, [[e, d, ",".join(ts[i * k:i * k + k])] for i in range(n) if ts[i * k:i * k + k]], 100, H + "/mesin/gerak.py")
        from PIL import Image, ImageDraw
        for f in glob.glob(d + "/lembar*.png"): os.remove(f)
        fs = sorted(glob.glob(d + "/g*.png"))
        for j in range(0, len(fs), 40):
            s = Image.new("RGB", (10 * 220, -(-len(fs[j:j + 40]) // 10) * 388))
            for i, f in enumerate(fs[j:j + 40]): s.paste(Image.open(f).convert("RGB").resize((216, 384)), (i % 10 * 220, i // 10 * 388)); ImageDraw.Draw(s).text((i % 10 * 220 + 6, i // 10 * 388 + 6), os.path.basename(f)[1:-4], fill="black", stroke_width=2, stroke_fill="white")
            s.save(f"{d}/lembar{j // 40 + 1}.png"); print(f"{d}/lembar{j // 40 + 1}.png")
    elif c == "render":
        d = gambar(e, a); jalan(e, [[d, "render", str(i), str(n)] for i in range(n)], 100)
    elif c == "video": lapisan(e); py(e, "susun.py", "video")
    else: sys.exit(__doc__)
    print(round(time.time() - t0, 1), "detik")
