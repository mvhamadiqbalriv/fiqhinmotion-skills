"""Satu pintu untuk satu episode. Jalankan dari folder ini:

  python buat.py contoh-bersin periksa               cocokkan naskah, suara, teks di layar, dan kartu sumber
  python buat.py contoh-bersin waktu                 garis waktu shot dan kata
  python buat.py contoh-bersin lapisan               buat semua lapisan teks (otomatis diulang kalau isinya berubah)
  python buat.py contoh-bersin cek semua             gambar diam tiap shot, balon, dan transisi -> hasil/cek/lembar.png
  python buat.py contoh-bersin cek 0.7,transisi      detik pilihan; "transisi" = tengah semua transisi
  python buat.py contoh-bersin setuju naskah "Nama"  catat persetujuan: naskah, gambar, atau fikih. Hanya setelah orangnya bilang ya
  python buat.py contoh-bersin setuju naskah "Nama" K2,K6   sama, dan klaim yang belum dicek itu diterima
  python buat.py contoh-bersin render                semua gambar 3D (lama; bisa dilanjutkan kalau terputus)
  python buat.py contoh-bersin render 16.1-26.3      hapus lalu render ulang bagian itu saja
  python buat.py contoh-bersin render ulang          hapus semua gambar 3D lalu render dari awal
  python buat.py contoh-bersin video                 suara + teks + gambar -> hasil/video.mp4 dan video.srt

lapisan, cek, render, dan video berhenti kalau periksa menemukan error. render dan video juga butuh persetujuan naskah dan gambar.
Variabel: BLENDER, PERAMBAN (alamat program), BLENDER_JUMLAH (2; satu proses kira-kira 1,5 GB memori GPU), PEKERJA (5), SAMPEL (16)."""
import sys, os, glob, shutil, subprocess, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/mesin")
import periksa as P


def blender():
    c = [os.environ.get("BLENDER", ""), shutil.which("blender") or "", "/Applications/Blender.app/Contents/MacOS/Blender", *sorted(glob.glob("C:/Program Files/Blender Foundation/Blender */blender.exe"), reverse=True)]
    return next((x for x in c if x and os.path.exists(x)), None) or sys.exit("Blender tidak ditemukan; isi variabel BLENDER.")


def py(e, *a):
    r = subprocess.run([sys.executable, *a], cwd=e, env={**os.environ, "PYTHONIOENCODING": "utf-8"}).returncode
    if r: sys.exit(r)


def jalan(e, daftar, skala):
    """Beberapa Blender sekaligus; keluaran masing-masing disimpan di hasil/."""
    os.makedirs(e + "/hasil", exist_ok=True); b = blender(); p = []
    for i, a in enumerate(daftar):
        f = open(f"{e}/hasil/blender{i}.log", "w", encoding="utf-8")
        p.append((subprocess.Popen([b, "-b", "--python-exit-code", "1", "-P", e + "/adegan.py", "--", *a], stdout=f, stderr=subprocess.STDOUT, env={**os.environ, "SKALA": str(skala)}), f.name))
    for q, f in p:
        q.wait(); s = open(f, encoding="utf-8", errors="replace").read(); print(next((l for l in s.splitlines()[::-1] if l.startswith("SELESAI")), "GAGAL, lihat " + f))
        if q.returncode or "SELESAI" not in s: sys.exit(1)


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
    s = P.sidik_berkas([*(e + "/" + n for n in ("lines.json", "episode.json", "suara/waktu.json", "waktu.py", "susun.py")), H + "/mesin/teks.py", H + "/mesin/layar.py"])
    if catat(d + "/sidik.txt") == s: return
    for f in glob.glob(d + "/*.png") + glob.glob(d + "/sidik.txt"): os.remove(f)
    py(e, "susun.py", "lapisan"); catat(d + "/sidik.txt", s)


def gambar(e, a):
    """Siapkan hasil/gambar: gambar dari versi adegan lain tidak boleh diam-diam tercampur."""
    d = e + "/hasil/gambar"; os.makedirs(d, exist_ok=True); ada = glob.glob(d + "/*.png"); f = d + "/sidik.txt"
    s = P.sidik_berkas([*(x for x in sorted(glob.glob(e + "/*.py")) if not x.endswith("susun.py")), e + "/lines.json", e + "/suara/waktu.json", *(f"{H}/mesin/{n}.py" for n in ("karakter", "ruang", "gaya"))])
    if a == ["ulang"]: [os.remove(x) for x in ada]
    elif a:
        for r in a: x, y = map(float, r.split("-")); [os.remove(g) for k in range(int(x * 30), int(y * 30) + 2) if os.path.exists(g := f"{d}/{k:04d}.png")]
    elif ada and catat(f) != s: sys.exit(f"{len(ada)} gambar di {d} dibuat dari versi adegan yang lain. Pilih: 'render ulang' (dari awal), atau 'render 16.1-26.3' untuk bagian yang berubah saja.")
    catat(f, s); return d


if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    e, c, a = folder(sys.argv[1]), sys.argv[2], sys.argv[3:]; n = int(os.environ.get("BLENDER_JUMLAH", 2)); t0 = time.time()
    if not os.path.isdir(e): sys.exit("Folder episode tidak ditemukan: " + e)
    if c == "setuju":
        if len(a) < 2: sys.exit(__doc__)
        if a[0] == "gambar" and catat(e + "/hasil/cek/sidik.txt") != P.sidik(e, "gambar"): sys.exit("Belum ada lembar cek untuk isi yang sekarang. Jalankan 'cek semua', tunjukkan lembarnya, baru catat persetujuan.")
        P.setujui(e, a[0], a[1], a[2].split(",") if len(a) > 2 else ()); print(f"Tercatat: {a[0]} disetujui {a[1]}."); sys.exit(0)
    if os.path.basename(os.path.normpath(e)) in P.KHUSUS: sys.exit("Episode ini memakai alur sendiri; lihat render.md di foldernya.")
    if c == "waktu": py(e, "waktu.py"); sys.exit(0)
    r = P.periksa(e); P.cetak(r)
    if not r["ok"]: sys.exit("BERHENTI: perbaiki error di atas dulu.")
    if c in ("render", "video"): P.jaga(e, ("naskah", "gambar"))
    if c == "periksa": sys.exit(0)
    elif c == "lapisan": py(e, "susun.py", "lapisan", *a) if a else lapisan(e)
    elif c == "cek":
        lapisan(e); d = e + "/hasil/cek"; os.makedirs(d, exist_ok=True); ts = ["%.2f" % t for t in P.waktu_cek(e, a[0] if a else "semua")]; print(len(ts), "gambar diam:", ",".join(ts))
        [os.remove(f) for f in glob.glob(d + "/s*.png") + glob.glob(d + "/sidik.txt")]
        jalan(e, [[d, "still", ",".join(ts[i::n])] for i in range(n) if ts[i::n]], 50); py(e, "susun.py", "cek", d, d + "/lembar.png"); catat(d + "/sidik.txt", P.sidik(e, "gambar")); print(d + "/lembar.png")
    elif c == "render":
        d = gambar(e, a); jalan(e, [[d, "render", str(i), str(n)] for i in range(n)], 100)
    elif c == "video": lapisan(e); py(e, "susun.py", "video")
    else: sys.exit(__doc__)
    print(round(time.time() - t0, 1), "detik")
