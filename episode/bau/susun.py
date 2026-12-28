"""Teks animasi episode "Bau apaan, nih?" di atas gambar 3D. Isi teks ada di episode.json. Jalankan lewat buat.py."""
import sys, os, json
from math import sin
H = os.path.dirname(os.path.abspath(__file__)); MESIN = next(p for p in (H + "/../mesin", H + "/../../skill/fiqh-in-motion/template/mesin") if os.path.isdir(p)); sys.path[:0] = [H, MESIN]
from PIL import ImageDraw
import waktu as T, teks as G, layar as Y
from layar import K, blank, put, pop, sm, ESP, DEEP
Q = json.load(open(H + "/episode.json", encoding="utf-8")); SB, HD = Q["sumber"], Q["hadis"]
SH = {n: t for n, t, _ in T.SHOTS}; e = T.phrases
wd = lambda k, i: T.T[k] + T.W[k]["words"][i][1]
kapan = lambda x: SH[x] if isinstance(x, str) else wd(*x)


def pil(): o = blank(); G.seri(ImageDraw.Draw(o), 540, 122, "m"); return o


def turun(o): p = blank(); p.alpha_composite(o.crop((0, 0, 1080, 1906)), (0, 14)); return p      # Arab sedikit turun, supaya hamzah tidak menyentuh pita judul


LAY = {"besar": lambda: G.judul_besar(K, Q["judul"]), "kecil": lambda: G.judul_kecil(K, Q["judul_kecil"]), "pil": pil, "tanda": lambda: G.tanda(blank(), Q["tanda"]),
       "kartu": lambda: G.kartu(K, SB["label"], SB["catatan"]), "pita": lambda: Y.pita(SB["pita"], 400, 76), "no": lambda: Y.angka("no.", 262, 130, ESP)}
for i, c in enumerate(SB["angka"]): LAY[f"n{i}"] = lambda c=c, i=i: Y.angka(c, 458 + i * 178, 330)              # pas untuk tiga angka
for i, h in enumerate(HD): LAY[f"a{i}"] = lambda i=i: turun(Y.frasa_arab(i)); LAY[f"t{i}"] = lambda a=h["arti"]: Y.teks(a, 606, 68 if len(a) == 1 else 50, 760)
for i, r in enumerate(Q["pembuka_hadis"]): LAY[f"rs{i}"] = lambda r=r: Y.teks(r["teks"], r["y"], r["ukuran"])
for b in Q["balon"]: LAY["b_" + b["nama"]] = lambda b=b: G.balon(K, b["teks"], *b["pusat"], b["ujung"], b["ukuran"], b.get("bentuk", 3), b.get("lengkung", 18))
BAL = [("b_" + b["nama"], kapan(b["mulai"]) - .06, kapan(b["selesai"]) - .03, b["ujung"]) for b in Q["balon"]]


def judul(im, t):
    """Besar di pembuka dan penutup, kecil di tengah."""
    a, b = SH["rafi1"] - .15, SH["tutup"] + .15; q = sm((t - a) / .45) * (1 - sm((t - b) / .45)); w = .7 * sin(t * 1.7)
    if q < 1: put(im, "besar", (540, 330), 1 - .56 * q, w * (1 - q), 1 - sm((q - .72) / .2), (0, -104 * q))
    if q > .7: put(im, "kecil", (540, 226), 1 + .5 * (1 - q), 0, sm((q - .70) / .16))
    put(im, "pil")


def kartu(im, t):
    """Kartu hadis: muncul di tempatnya, lalu satu frasa Arab + arti per kalimat yang dibacakan."""
    a, b = SH["rasul"] + .05, SH["sikat"] + .15
    if not a <= t < b: return
    q = min(1, (t - a) / .5); y = q - 1; z = 1 + 2.4 * y ** 3 + 1.4 * y * y; o = sm((t - b + .3) / .3); d = (0, 70 * (1 - z) + 40 * o); r = 5 * (1 - z) + .35 * sin(t * 1.3) * (1 - o)
    P0 = (540, 320); A = min(1, q * 3) * (1 - o); put(im, "kartu", P0, 1, r, A, d); x = e("n2"); n = len(HD)
    for i, p in enumerate(Q["pembuka_hadis"]):
        s, al = pop(t, max(wd("n1", p["kata"]) - .06, a + .12), x[0][1] - .10, .24); put(im, f"rs{i}", None, s, r, al * A, d)
    for i, (_, u, v) in enumerate(x):
        v = x[i + 1][1] - .10 if i < n - 1 else 99
        for l, u1 in ((f"a{i}", u - .08), (f"t{i}", u + .06)): s, al = pop(t, u1, v, .24, .09); put(im, l, None, .6 + .4 * s if s < 1 else s, r, al * A, d)
    if t >= x[0][1] - .1 and o == 0:
        j = max(i for i in range(n) if t >= x[i][1] - .1); dr = ImageDraw.Draw(im)
        for i in range(n): w = 9 if i == j else 6; X = 540 + (i - (n - 1) / 2) * 30; dr.ellipse((X - w, 672 - w, X + w, 672 + w), fill=DEEP if i <= j else "#D3B08C")


def nomor(im, t):
    """Nama kitab lalu angka nomor hadis jatuh satu per satu mengikuti ucapan narator."""
    b = SH["rasul"] + .1; s, a = pop(t, wd("n1", SB["kata_pita"]) - .06, b); put(im, "pita", None, s, 1.0 * sin(t * 1.9), a)
    s, a = pop(t, wd("n1", SB["kata_no"]) - .05, b); put(im, "no", None, s, 0, a)
    for i, w in enumerate(SB["kata_angka"]):
        u = wd("n1", w) - .05
        if u <= t < b: q = min(1, (t - u) / .30); y = q - 1; z = 1 + 3.0 * y ** 3 + 2.0 * y * y; put(im, f"n{i}", None, 1.35 - .35 * z, (-14, 11, -9, 13)[i % 4] * (1 - z) + 1.3 * sin(t * 2 + i), min(1, q * 4) * sm((b - t) / .12), (0, -240 * (1 - z)))


def teks_di(im, t):
    if SH["buku"] <= t < SH["hadis"]: nomor(im, t)
    kartu(im, t); judul(im, t)
    for n, a, b, tip in BAL:
        s, al = pop(t, a, b)
        if al: put(im, n, tip, s, .5 * sin(t * 2.3), al)
    n3 = T.phrases("n3"); Y.subjudul(im, t, "n3", [([[0], [1]], n3[1][1] - .06), ([[2, 3], [4, 5, 6]], n3[2][1] - .06), ([[7, 8], [9, 10, 11]], SH["gimana"])])
    put(im, "tanda"); return im.convert("RGB")


Y.siap(T, LAY, teks_di)
if __name__ == "__main__": Y.utama([h["ar"] for h in HD])
