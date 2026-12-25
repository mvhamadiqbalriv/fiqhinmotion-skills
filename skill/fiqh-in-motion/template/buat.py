"""Satu pintu untuk satu episode. Jalankan dari folder ini:

  python buat.py contoh-bersin waktu                 garis waktu shot dan kata
  python buat.py contoh-bersin lapisan               buat semua lapisan teks (ulangi setelah mengubah episode.json)
  python buat.py contoh-bersin cek 0.7,1.5,20.3      gambar diam + teks pada detik itu -> hasil/cek/lembar.png
  python buat.py contoh-bersin render                semua gambar 3D (lama; bisa dilanjutkan kalau terputus)
  python buat.py contoh-bersin render 16.1-26.3      hapus lalu render ulang bagian itu saja
  python buat.py contoh-bersin video                 suara + teks + gambar -> hasil/video.mp4 dan video.srt

Variabel: BLENDER, PERAMBAN (alamat program), BLENDER_JUMLAH (2; satu proses kira-kira 1,5 GB memori GPU), PEKERJA (5), SAMPEL (16)."""
import sys, os, glob, shutil, subprocess, time
H = os.path.dirname(os.path.abspath(__file__))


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


if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    e, c, a = os.path.join(H, sys.argv[1]), sys.argv[2], sys.argv[3:]; n = int(os.environ.get("BLENDER_JUMLAH", 2)); t0 = time.time()
    if not os.path.exists(e + "/adegan.py"): sys.exit("Folder episode tidak ditemukan: " + e)
    if c == "waktu": py(e, "waktu.py")
    elif c == "lapisan": py(e, "susun.py", "lapisan", *a)
    elif c == "cek":
        if not os.path.exists(e + "/hasil/lapisan/_arab.png"): py(e, "susun.py", "lapisan")
        d = e + "/hasil/cek"; os.makedirs(d, exist_ok=True); ts = a[0].split(","); [os.remove(f) for f in glob.glob(d + "/s*.png")]
        jalan(e, [[d, "still", ",".join(ts[i::n])] for i in range(n) if ts[i::n]], 50); py(e, "susun.py", "cek", d, d + "/lembar.png"); print(d + "/lembar.png")
    elif c == "render":
        d = e + "/hasil/gambar"; os.makedirs(d, exist_ok=True)
        for r in a: x, y = map(float, r.split("-")); [os.remove(f) for k in range(int(x * 30), int(y * 30) + 2) if os.path.exists(f := f"{d}/{k:04d}.png")]
        jalan(e, [[d, "render", str(i), str(n)] for i in range(n)], 100)
    elif c == "video": py(e, "susun.py", "video")
    else: sys.exit(__doc__)
    print(round(time.time() - t0, 1), "detik")
