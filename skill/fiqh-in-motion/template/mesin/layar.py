"""Layar: menempel dan menggerakkan lapisan teks, mewarnai gambar 3D, audio, SRT, dan menyusun video.
Episode memanggil siap(...) lalu menulis fungsi teks_di(im, t); lihat contoh-bersin/susun.py."""
import sys, os, subprocess, random, glob, shutil, tempfile
from math import sin, cos, pi, exp
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import teks as G
from teks import W, HH, ESP, LINEN, CREAM, DEEP, blank, rgb, J, F
FPS = 30; K = "A"; P, WT, _, DY = G.FN[K]; B = lambda s: F(P, WT, s)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "font")
T = H = L = SRC = LAY = TEKS = None


def siap(waktu, lapisan, teks_di):
    """waktu: modul waktu.py episode; lapisan: {nama: fungsi -> RGBA}; teks_di(im, t) menggambar semua teks pada waktu t."""
    global T, H, L, SRC, LAY, TEKS
    T, LAY, TEKS = waktu, lapisan, teks_di; H = T.H; L, SRC = H + "/hasil/lapisan", H + "/hasil/gambar"; os.makedirs(L, exist_ok=True)


# ------------------------------------------------------------ lapisan
def peramban():
    c = [os.environ.get("PERAMBAN", ""), "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "C:/Program Files/Microsoft/Edge/Application/msedge.exe", "C:/Program Files/Google/Chrome/Application/chrome.exe",
         "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", *(shutil.which(n) or "" for n in ("google-chrome", "chromium", "microsoft-edge"))]
    return next((x for x in c if x and os.path.exists(x)), None) or sys.exit("Butuh Edge atau Chrome untuk membentuk teks Arab; isi variabel PERAMBAN dengan alamat programnya.")


GAGAL_ALAT = ("BUKAN KESALAHAN EPISODE: {} tidak bisa jalan di sini. Kalau kamu AI di dalam mode aman (sandbox, misalnya Codex), jalankan perintah yang sama di luar mode aman lewat permintaan izin."
              "\nJANGAN mengubah adegan, naskah, atau mesin karena pesan ini. Lihat AGENTS.md, bagian sandbox.")


def arab(baris, out):
    """Teks Arab asli (harakat, sambungan, RTL) dibentuk peramban, satu baris 900x230 per frasa. <b> = warna aksen."""
    n = os.path.abspath(FONT).replace("\\", "/"); h = out[:-4] + ".html"
    open(h, "w", encoding="utf-8").write(f"""<!DOCTYPE html><meta charset=utf-8><style>@font-face{{font-family:N;src:url('file:///{n.lstrip("/")}/noto-naskh-arabic-arabic-700-normal.woff2')}}*{{margin:0}}body{{background:transparent}}
div{{width:900px;height:230px;font:700 118px/230px N;direction:rtl;text-align:center;color:{ESP};white-space:nowrap;overflow:hidden}}b{{color:{DEEP}}}</style>""" + "".join(f"<div lang=ar><span>{a}</span></div>" for a in baris)
        + "<script>document.fonts.ready.then(()=>document.querySelectorAll('span').forEach(s=>{for(let z=118;s.offsetWidth>850&&z>60;)s.style.fontSize=--z+'px'}))</script>")      # frasa panjang dikecilkan, jangan terpotong
    if os.path.exists(out): os.remove(out)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        try: subprocess.run([peramban(), *(["--no-sandbox"] if getattr(os, "geteuid", lambda: 1)() == 0 else []), "--headless", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", "--default-background-color=00000000", "--user-data-dir=" + d,
                        f"--window-size=900,{230 * len(baris)}", "--screenshot=" + out, "file:///" + h.replace("\\", "/").lstrip("/")], capture_output=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired): pass
    if not os.path.exists(out): sys.exit(GAGAL_ALAT.format("Peramban (Chrome atau Edge)") + "\nKalau bukan karena itu, cek alamat peramban di variabel PERAMBAN.")
    a = np.asarray(Image.open(out).convert("RGBA"))[..., 3]
    for i in range(len(baris)):
        if a[230 * i:230 * i + 230, [0, 1, 2, -3, -2, -1]].any(): os.remove(out); sys.exit(f"Teks Arab frasa {i + 1} terlalu panjang dan terpotong; pecah jadi dua frasa di lines.json (n2) dan episode.json.")


def frasa_arab(i): o = blank(); o.alpha_composite(Image.open(L + "/_arab.png").convert("RGBA").crop((0, 230 * i, 900, 230 * i + 230)), (90, 362)); return o


def teks(lines, y, size, maxw=840, stroke=0, gap=1.04):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    while max(d.textlength(l.replace("*", ""), font=B(size)) for l in lines) > maxw: size -= 1
    o = blank(); G.rich(o, 540, y, lines, B(size), size * gap, size * DY, stroke); return o


def pita(s, y, size):
    o = blank(); d = ImageDraw.Draw(o); f = B(size); w = d.textlength(s, font=f) / 2 + 46; h = size * .72
    for q in (-1, 1): d.polygon([(540 + q * (w - 10), y - h + 16), (540 + q * (w + 44), y - h + 16), (540 + q * (w + 22), y + 8), (540 + q * (w + 44), y + h + 16), (540 + q * (w - 10), y + h + 16)], fill="#8F5A40")
    d.rounded_rectangle((540 - w, y - h, 540 + w, y + h), 14, fill=DEEP); d.text((540, y + size * DY), s, font=f, fill=CREAM, anchor="mm"); return bayang(o)


def bayang(o, dx=6, dy=10, k=.34, r=5):
    a = o.getchannel("A").filter(ImageFilter.GaussianBlur(r)); s = Image.new("RGBA", (W, HH), rgb("#2E2018") + (0,)); s.putalpha(Image.fromarray((np.roll(np.asarray(a), (dy, dx), (0, 1)) * k).astype(np.uint8)))
    return Image.alpha_composite(s, o)


def angka(s, x, size, col=DEEP):
    o = blank(); d = ImageDraw.Draw(o); f = B(size); y = 610 + (0 if size > 200 else 46)
    d.text((x, y + size * DY), s, font=f, fill=CREAM, anchor="mm", stroke_width=15, stroke_fill=CREAM); d.text((x, y + size * DY), s, font=f, fill=col, anchor="mm"); return bayang(o, 8, 12, .4, 4)


def buat(n):
    o = LAY[n]()
    if n.startswith("b_"):
        a = np.asarray(o)[..., 3]
        if a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any(): raise ValueError(f"balon {n[2:]} keluar dari layar; geser pusatnya atau kecilkan ukurannya di episode.json")
    o.save(f"{L}/{n}.png", compress_level=1); return n


_c = {}
def memo(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]


def lay(n):
    def go(): o = Image.open(f"{L}/{n}.png").convert("RGBA"); b = o.getbbox(); return o.crop(b), b[:2]
    return memo(("L", n), go)


def put(im, n, at=None, s=1.0, rot=0.0, a=1.0, d=(0, 0)):
    """Tempel lapisan n; skala s dan putaran rot (derajat) di sekitar titik at."""
    if a <= 0 or s <= .02: return
    c, (x0, y0) = lay(n) if isinstance(n, str) else n
    if s == 1 and not rot: o, (px, py) = c, (x0 + d[0], y0 + d[1]); px, py = int(round(px)), int(round(py))
    else:
        ax, ay = at or (x0 + c.width / 2, y0 + c.height / 2); r = rot * pi / 180; C, S = cos(r) * s, sin(r) * s
        q = [(ax + d[0] + (x - ax) * C + (y - ay) * S, ay + d[1] - (x - ax) * S + (y - ay) * C) for x, y in ((x0, y0), (x0 + c.width, y0), (x0, y0 + c.height), (x0 + c.width, y0 + c.height))]
        px, py = max(0, int(min(v[0] for v in q)) - 1), max(0, int(min(v[1] for v in q)) - 1); ex, ey = min(W, int(max(v[0] for v in q)) + 2), min(HH, int(max(v[1] for v in q)) + 2)
        if ex <= px or ey <= py: return
        i, j = cos(r) / s, sin(r) / s; u, v = px - ax - d[0], py - ay - d[1]
        o = c.transform((ex - px, ey - py), Image.AFFINE, (i, -j, u * i - v * j + ax - x0, j, i, u * j + v * i + ay - y0), Image.BICUBIC)
    if px >= W or py >= HH or px + o.width <= 0 or py + o.height <= 0: return
    if a < 1: o = o.copy(); o.putalpha(o.getchannel("A").point(lambda z: int(z * a)))
    cx, cy = max(0, -px), max(0, -py); o = o.crop((cx, cy, min(o.width, W - px), min(o.height, HH - py))); im.alpha_composite(o, (px + cx, py + cy))


# ------------------------------------------------------------ gerak
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, x)))
def pop(t, a, b, d=.26, out=.12):
    """(skala, alfa): masuk memantul, keluar mengecil cepat."""
    if not a <= t < b: return 0, 0
    y = min(1, (t - a) / d) - 1; s = 1 + 2.9 * y ** 3 + 1.9 * y * y; q = sm((b - t) / out); return max(.05, s) * (.75 + .25 * q), min(1, (t - a) / .07) * q


def subjudul(im, t, k, bagian, y=1400, ukuran=88):
    """Subtitle narator, kata yang sedang diucapkan menyala. bagian: [(baris-baris nomor kata, selesai)], mis. [([[0, 1], [2, 3]], 28.4)]."""
    ws = T.W[k]["words"]; w = lambda j: T.T[k] + ws[j][1]; f = B(ukuran); gap = ukuran * 1.09
    for ls, end in bagian:
        js = [j for l in ls for j in l]; a = w(js[0]) - .05
        if not a <= t < end: continue
        i = max([j for j in js if t >= w(j) - .04] or js[:1])
        def go():
            o = blank(); d = ImageDraw.Draw(o); g = d.textlength(" ", font=f)
            for pas in (0, 1):
                for r, l in enumerate(ls):
                    x = 540 - (sum(d.textlength(ws[j][0], font=f) for j in l) + g * (len(l) - 1)) / 2; yy = y + gap * r + ukuran * DY
                    for j in l:
                        if pas: d.text((x, yy), ws[j][0], font=f, fill="#FFC45E" if j == i else CREAM, anchor="lm")
                        else: d.text((x, yy), ws[j][0], font=f, fill=ESP, anchor="lm", stroke_width=13, stroke_fill=ESP)
                        x += d.textlength(ws[j][0], font=f) + g
            o = bayang(o, 5, 9, .45, 4); b = o.getbbox(); return o.crop(b), b[:2]
        s, al = pop(t, a, end, .22); put(im, memo(("s", k, i), go), (540, y + 50), s, 0, al)


# ------------------------------------------------------------ warna
def dasar():
    y, x = np.mgrid[0:HH, 0:W].astype(np.float32); d = (x - 1180) * .84 + (y + 60) * .54; s = -(x - 1180) * .54 + (y + 60) * .84
    v = ((x - W / 2) / 900) ** 2 + ((y - HH * .52) / 1450) ** 2; k = (1 - .20 * np.clip(v, 0, 1.4)) * G.kertas()
    f = np.clip(1 - s / 2100, 0, 1); return d[::4, ::4], s[::4, ::4], f[::4, ::4], k[..., None].astype(np.float32)


def suasana(im, t):
    """Seperti gaya_teks.suasana, tetapi berkas cahayanya bergerak pelan dan cepat dihitung."""
    d, s, f, k = memo("dasar", dasar); a = np.asarray(im, np.float32) / 255; lum = (a @ np.array([.3, .59, .11], np.float32))[..., None]
    a = lum + (a - lum) * 1.06; a += .045 * np.sin((a - .5) * np.float32(pi)); a += (1 - lum) ** 2 * np.array([-.012, 0, .014], np.float32)
    lo = Image.fromarray((np.clip(a[::4, ::4] - .74, 0, 1) * 3 * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8.5))
    ray = np.zeros_like(d)
    for i, (c, w, g) in enumerate(((-40, 70, .8), (150, 46, .55), (330, 105, 1.0), (560, 60, .6), (760, 120, .7))): ray += g * (1 + .22 * sin(t * .9 + i * 1.7)) * np.exp(-((d + c + 14 * sin(t * .35 + i) + s * .10) / (w + s * .05).clip(20)) ** 2)
    g = (1 - np.asarray(lo, np.float32) / 255 * np.array([.18, .13, .10], np.float32)) * (1 - (ray * f)[..., None] * np.array([.17, .125, .075], np.float32))
    g = np.asarray(Image.fromarray((g.clip(0, 1) * 255).astype(np.uint8)).resize((W, HH), Image.BICUBIC), np.float32) / 255
    a = (1 - (1 - a.clip(0, 1)) * g) * k; im = Image.fromarray((a.clip(0, 1) * 255 + .5).astype(np.uint8)).convert("RGBA")
    def titik():
        r = []
        for q in (2, 3, 4, 6): m = Image.new("L", (28, 28)); ImageDraw.Draw(m).ellipse((14 - q, 14 - q, 14 + q, 14 + q), fill=255); m = m.filter(ImageFilter.GaussianBlur(1.8)); z = Image.new("RGBA", (28, 28), (255, 240, 200, 0)); z.putalpha(m); r.append(z)
        return r
    R = random.Random(8); sp = memo("titik", titik)
    for i in range(46):
        px, py, q, al, ph = R.uniform(0, W), R.uniform(120, 1500), R.choice((0, 0, 1, 1, 2, 3)), R.uniform(.25, .6), R.uniform(0, 6.3)
        put(im, (sp[q], (px + 26 * sin(t * .5 + ph) - 14, 120 + (py - 120 - t * (12 + 5 * q)) % 1400 - 14)), a=al * (.6 + .4 * sin(t * 1.6 + ph)))
    return im


# ------------------------------------------------------------ gambar, suara, video
def gambar(i, t):
    n, t0, _ = T.SHOTS[i]; nx = T.SHOTS[i + 1][1] if i + 1 < len(T.SHOTS) else 99
    k = max(int(round(min(t, nx) * FPS)), int(np.ceil(t0 * FPS - 1e-6)))
    while k / FPS >= nx - 1e-6: k -= 1
    if len([q for q in _c if q[0] == "f"]) > 3: _c.pop([q for q in _c if q[0] == "f"][0])
    return memo(("f", k), lambda: Image.open(f"{SRC}/{k:04d}.png").convert("RGB"))


def frame(t):
    i = [j for j, s in enumerate(T.SHOTS) if t >= s[1] - 1e-6][-1]; im = gambar(i, t); _, t0, x = T.SHOTS[i]
    if i and t - t0 < x: im = Image.blend(gambar(i - 1, t), im, (t - t0) / x)
    return TEKS(suasana(im, t), t)


def audio(awal=None):
    """Suara tiap baris ditaruh di waktunya. Berkas yang belum ada jadi hening, supaya gambar bisa dicek dulu. awal: (nama baris, detik yang dibuang dari depannya) untuk baris pembuka yang diputar dari 0."""
    SR = 48000; mix = np.zeros(int(T.END * SR) + 1, np.float32); hilang = []
    def load(k):
        f = f"{T.DIR}/{k}.wav"
        if not os.path.exists(f): hilang.append(k); return np.zeros(SR // 2, np.float32)
        return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32) * .85
    def taruh(x, t):
        n = int(.012 * SR); x = x.copy()
        if len(x) < n * 5: return
        x[:n] *= np.linspace(0, 1, n); x[-n * 4:] *= np.linspace(1, 0, n * 4); a = max(0, int(t * SR)); x = x[:len(mix) - a]; mix[a:a + len(x)] += x
    for k in T.T: taruh(load(k)[:int((T.end(k) + .30) * SR)], T.T[k])
    if awal: taruh(load(awal[0])[int(awal[1] * SR):], 0)
    if hilang: print("SUARA BELUM ADA, dibuat hening:", ", ".join(hilang))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", *(["-af", "loudnorm=I=-15:TP=-1.5:LRA=11"] if abs(mix).max() > 0 else []), "-ar", str(SR), "-ac", "2", H + "/hasil/suara.wav"], input=mix.tobytes(), check=True)


def srt(ganti=()):
    """ganti: [(teks, mulai, selesai)] untuk baris yang waktunya diatur sendiri (tidak ada di T.T)."""
    f = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t % 3600 // 60, t % 60, t % 1 * 1000)
    r = list(ganti) + [q for k in T.T for q in T.phrases(k)]; r.sort(key=lambda q: q[1])
    r = [(p, a, min(max(b, a + .7), r[i + 1][1] - .02 if i + 1 < len(r) else 99)) for i, (p, a, b) in enumerate(r)]
    open(H + "/hasil/video.srt", "w", encoding="utf-8").write("\n".join(f"{i}\n{f(a)} --> {f(b)}\n{p}\n" for i, (p, a, b) in enumerate(r, 1)))


def raw(i): return frame(i / FPS).tobytes()
def potong(a):
    """Satu potongan video, dikodekan langsung di prosesnya sendiri."""
    i0, i1, f = a
    o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-video_track_timescale", "15360", f], stdin=subprocess.PIPE)
    for i in range(i0, i1): o.stdin.write(raw(i))
    o.stdin.close(); assert o.wait() == 0; return i1 - i0
def satu(a):
    """Satu gambar diam + teks. Di dalam transisi, gambar terakhir shot sebelumnya ikut dicampur seperti di video."""
    p, t = a; buka = lambda f: Image.open(f).convert("RGB").resize((W, HH), Image.LANCZOS); im = buka(p)
    i = [j for j, s in enumerate(T.SHOTS) if t >= s[1] - 1e-6][-1]; _, t0, x = T.SHOTS[i]
    if i and t - t0 < x:
        lalu = [f for f in glob.glob(os.path.dirname(p) + "/s*.png") if T.SHOTS[i - 1][1] - 1e-6 <= float(os.path.basename(f)[1:-4]) < t0]
        if lalu: im = Image.blend(buka(max(lalu, key=lambda f: float(os.path.basename(f)[1:-4]))), im, (t - t0) / x)
    o = TEKS(suasana(im, t), t).resize((432, 768), Image.LANCZOS); d = ImageDraw.Draw(o); d.rectangle((0, 742, 78, 768), fill=ESP); d.text((39, 755), f"{t:.2f}", font=J(20), fill=LINEN, anchor="mm"); return o


def utama(baris_arab, awal=None, srt_ganti=()):
    """Perintah: lapisan | cek <folder still> <out.png> | video. awal: detik yang dibuang dari depan berkas suara pertama."""
    from multiprocessing import Pool
    c = sys.argv[1]
    if c == "lapisan":
        if baris_arab: arab(baris_arab, L + "/_arab.png")
        q = sys.argv[2].split(",") if len(sys.argv) > 2 else list(LAY)
        with Pool(5) as p: print(len(p.map(buat, q, 1)), "lapisan")
    elif c == "cek":
        f = sorted(glob.glob(sys.argv[2] + "/s*.png"))
        with Pool(min(5, len(f))) as p: r = p.map(satu, [(x, float(os.path.basename(x)[1:-4])) for x in f], 1)
        n = 6; s = Image.new("RGB", (436 * min(n, len(r)), 772 * -(-len(r) // n)))
        for i, x in enumerate(r): s.paste(x, (i % n * 436, i // n * 772))
        s.save(sys.argv[3])
    elif c == "video":
        kurang = [k for k in range(int(T.END * FPS) + 1) if not os.path.exists(f"{SRC}/{k:04d}.png")]
        if kurang: sys.exit(f"{len(kurang)} gambar 3D belum ada (mulai {kurang[0]}); jalankan render dulu.")
        audio(awal); srt(srt_ganti); D = H + "/hasil/potong"; os.makedirs(D, exist_ok=True); n = int(T.END * FPS); c = 48; q = [(a, min(n, a + c), f"{D}/{a:05d}.mp4") for a in range(0, n, c)]
        with Pool(int(os.environ.get("PEKERJA", 5))) as pool: r = list(pool.imap_unordered(potong, q))          # RAM 16 GB: jangan lebih dari 6
        open(D + "/daftar.txt", "w").write("".join(f"file '{os.path.basename(f)}'\n" for _, _, f in q))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", D + "/daftar.txt", "-i", H + "/hasil/suara.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", D + "/jadi.mp4"], check=True)
        os.replace(D + "/jadi.mp4", H + "/hasil/video.mp4"); print("selesai", sum(r), "gambar ->", H + "/hasil/video.mp4")
