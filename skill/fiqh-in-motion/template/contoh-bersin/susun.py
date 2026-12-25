"""Teks animasi episode "Kok nggak didoain?" di atas gambar 3D. Isi teks ada di episode.json; berkas ini hanya mengatur kapan dan bagaimana munculnya.
Jalankan lewat ../buat.py (lapisan | cek | render | video)."""
import sys, os, json
from math import sin, exp
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "mesin")]
from PIL import ImageDraw
import waktu as T, teks as G, layar as Y
from layar import K, B, DY, blank, put, pop, sm, bayang, ESP, CREAM, DEEP
Q = json.load(open(H + "/episode.json", encoding="utf-8")); SB, HD = Q["sumber"], Q["hadis"]
SH = {n: t for n, t, _ in T.SHOTS}; e = T.phrases; S1, S2 = T.SN1, T.SN2
wd = lambda k, i: T.T[k] + T.W[k]["words"][i][1]             # detik mulai kata ke-i dari baris k
BR = wd("n2", 5)                                             # kata "bersin" dalam hadis
kapan = lambda x: SH[x] if isinstance(x, str) else wd(*x)


def haaa():
    """Balon gemetar menjelang bersin."""
    o = G.body(G.poly([G.blob(300, 606, 196, 88, 7, 13, 2.2, 30), G.horn((262, 676), (252, 812), 28, 12)]), CREAM, ESP, 6); x = 156; d = ImageDraw.Draw(o)
    for i, c in enumerate("Haaa..."): f = B(78 + 5 * min(i, 3)); d.text((x, 606 + (-7, 5, -5, 6, 0, 4, -2)[i] + 78 * DY), c, font=f, fill=ESP, anchor="lm"); x += d.textlength(c, font=f) + 1
    return o


def pil(): o = blank(); G.seri(ImageDraw.Draw(o), 540, 122, "m"); return o


LAY = {"besar": lambda: G.judul_besar(K, Q["judul"]), "kecil": lambda: G.judul_kecil(K, Q["judul_kecil"]), "pil": pil, "tanda": lambda: G.tanda(blank(), Q["tanda"]),
       "kartu": lambda: G.kartu(K, SB["label"], SB["catatan"]), "pita": lambda: Y.pita(SB["pita"], 400, 76), "no": lambda: Y.angka("no.", 178, 130, ESP),
       # khusus cerita bersin
       "haaa": haaa, "boom1": lambda: G.ledak(K, 352, 672, 250, 124), "boom2": lambda: G.ledak(K, 330, 590, 236, 116, 9, "HATCHI!"), "napas": lambda: G.napas(376, 1190),
       **{f"kejut{i}": (lambda s=s: G.garis_kejut(420, 1120, s)) for i, s in enumerate((2, 5, 8))}}
for i, c in enumerate(SB["angka"]): LAY[f"n{i}"] = lambda c=c, i=i: Y.angka(c, 372 + i * 172, 330)              # pas untuk empat angka
for i, h in enumerate(HD): LAY[f"a{i}"] = lambda i=i: Y.frasa_arab(i); LAY[f"t{i}"] = lambda a=h["arti"]: Y.teks(a, 606 if len(a) == 1 else 596, 68 if len(a) == 1 else 56)
for i, r in enumerate(Q["pembuka_hadis"]): LAY[f"rs{i}"] = lambda r=r: Y.teks(r["teks"], r["y"], r["ukuran"])
for b in Q["balon"]: LAY["b_" + b["nama"]] = lambda b=b: G.balon(K, b["teks"], *b["pusat"], b["ujung"], b["ukuran"], b.get("bentuk", 3), b.get("lengkung", 18))
BAL = [("haaa", T.HA - .06, S1 - .03, (252, 812))] + [("b_" + b["nama"], kapan(b["mulai"]) - .06, kapan(b["selesai"]) - .03, b["ujung"]) for b in Q["balon"]]


def judul(im, t):
    """Besar di pembuka dan penutup, kecil di tengah."""
    a, b = S1 + 1.0, SH["dua4"] + .15; q = sm((t - a) / .45) * (1 - sm((t - b) / .45)); w = .7 * sin(t * 1.7)
    if q < 1: put(im, "besar", (540, 330), 1 - .56 * q, w * (1 - q), 1 - sm((q - .72) / .2), (0, -104 * q))
    if q > .7: put(im, "kecil", (540, 226), 1 + .5 * (1 - q), 0, sm((q - .70) / .16))
    put(im, "pil")


def bersin(im, t, s, boom, c, k=1.0, d=(0, 0)):
    """Garis kejut, kepulan, dan balon ledakan pada detik s."""
    q = t - s
    if not -.03 <= q < 1.35: return
    if q < .42: put(im, f"kejut{int(q * 15) % 3}", c, 1 + .25 * q, 0, k * sm((.42 - q) / .25))
    if 0 <= q < .75: z = 1 - (1 - min(1, q / .6)) ** 3; put(im, "napas", (376, 1190), .35 + .85 * z, 0, sm((.75 - q) / .35), (d[0] + 60 * z, d[1] + 26 * z))
    if boom:
        z, a = pop(t, s - .03, s + 1.3, .20); g = exp(-max(0, q) * 4); put(im, boom, None, z * (1 + .05 * g * sin(q * 60)), 5 * g * sin(q * 47) + 1.2 * sin(q * 9), a, (7 * g * sin(q * 53), 6 * g * sin(q * 61)))


def kartu(im, t):
    """Kartu hadis: muncul di tempatnya (jangan lewat di belakang judul), lalu satu frasa Arab + arti per kalimat yang dibacakan."""
    a, b = SH["rasul"] + .05, SH["dika2"] + .15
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
    kartu(im, t); bersin(im, t, S1, "boom1", (420, 1120)); bersin(im, t, S2, "boom2", (420, 1120), 1.0, (8, -60)); bersin(im, t, BR, None, (330, 1180), .8, (-76, 40))
    judul(im, t)
    for n, a, b, tip in BAL:
        s, al = pop(t, a, b); g = 2.2 * sin(t * 43) * min(1, (t - a) / (b - a)) if n == "haaa" else .5 * sin(t * 2.3)
        if al: put(im, n, tip, s, g, al)
    Y.subjudul(im, t, "n3", [([[0, 1], [2, 3]], SH["rafi2"]), ([[4, 5], [6]], SH["dua3"])])
    put(im, "tanda"); return im.convert("RGB")


Y.siap(T, LAY, teks_di)
if __name__ == "__main__":
    Y.utama([h["ar"] for h in HD], awal=("d1", -T.A1), srt_ganti=[("Haaa...", T.HA, S1 - .02), ("HATCHIII!", S1, S1 + .9)])
