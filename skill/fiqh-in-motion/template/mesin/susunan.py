"""Teks animasi untuk episode dari dasar/: judul, balon, nomor hadis, kartu hadis, dan subtitle narator, semuanya diisi dari episode.json dan lines.json."""
import json
from math import sin

import teks as G
import layar as Y
from layar import B, DEEP, ESP, K, blank, pop, put, sm
from PIL import Image, ImageDraw


def potong_subtitle(T, k):
    """Bagi satu baris narator jadi bagian berisi paling banyak dua baris yang muat di layar."""
    d = ImageDraw.Draw(Image.new("L", (1, 1))); f = B(88); ws = [w[0] for w in T.W[k]["words"]]; bagian, i = [], 0
    for ph, _, _ in T.phrases(k):
        n = len([w for w in ph.split() if any(c.isalnum() for c in w)]); baris = [[]]
        for j in range(i, i + n):
            if baris[-1] and d.textlength(" ".join(ws[x] for x in baris[-1] + [j]), font=f) > 900: baris.append([])
            baris[-1].append(j)
        i += n; bagian += [baris[x:x + 2] for x in range(0, len(baris), 2)]
    w = lambda j: T.T[k] + T.W[k]["words"][j][1]; habis = min([t for _, t, _ in T.SHOTS if t > T.T[k] + T.end(k) - .01] + [T.T[k] + T.end(k) + .5])
    return [(b, w(bagian[x + 1][0][0]) - .06 if x + 1 < len(bagian) else habis) for x, b in enumerate(bagian)]


def pasang(T, tambahan=None):
    """tambahan(im, t): efek khusus episode ini, digambar di bawah tanda air."""
    Q = json.load(open(T.H + "/episode.json", encoding="utf-8")); SB, HD = Q["sumber"], Q["hadis"]; SH = {n: t for n, t, _ in T.SHOTS}; NAMA = [n for n, _, _ in T.SHOTS]
    wd = lambda k, i: T.T[k] + T.W[k]["words"][i][1]; kapan = lambda x: SH[x] if isinstance(x, str) else wd(*x); i = NAMA.index("hadis"); tutup_kartu = SH[NAMA[i + 1]] + .15 if i + 1 < len(NAMA) else T.END
    def pil(): o = blank(); G.seri(ImageDraw.Draw(o), 540, 122, "m"); return o
    n = len(SB["angka"]); lebar = {1: 178, 2: 178, 3: 178, 4: 172}.get(n, 150); kiri = 540 - (120 + n * lebar) / 2      # "no." lalu angkanya, bersama-sama di tengah
    LAY = {"besar": lambda: G.judul_besar(K, Q["judul"]), "kecil": lambda: G.judul_kecil(K, Q["judul_kecil"]), "pil": pil, "tanda": lambda: G.tanda(blank(), Q["tanda"]),
           "kartu": lambda: G.kartu(K, SB["label"], SB["catatan"]), "pita": lambda: Y.pita(SB["pita"], 400, 76), "no": lambda: Y.angka("no.", kiri + 55, 130, ESP)}
    for i, c in enumerate(SB["angka"]): LAY[f"n{i}"] = lambda c=c, i=i: Y.angka(c, kiri + 160 + (i + .45) * lebar, 330 if n < 5 else 280)
    for i, h in enumerate(HD): LAY[f"a{i}"] = lambda i=i: Y.frasa_arab(i); LAY[f"t{i}"] = lambda a=h["arti"]: Y.teks(a, 606 if len(a) == 1 else 596, 68 if len(a) == 1 else 54, 800)
    for i, r in enumerate(Q["pembuka_hadis"]): LAY[f"rs{i}"] = lambda r=r: Y.teks(r["teks"], r["y"], r["ukuran"])
    for b in Q["balon"]: LAY["b_" + b["nama"]] = lambda b=b: G.balon(K, b["teks"], *b["pusat"], b["ujung"], b["ukuran"], b.get("bentuk", 3), b.get("lengkung", 18))
    BAL = [("b_" + b["nama"], kapan(b["mulai"]) - .06, kapan(b["selesai"]) - .03, b["ujung"]) for b in Q["balon"]]
    SUB = [(k, potong_subtitle(T, k)) for k in T.T if k[0] == "n" and k not in ("n1", "n2") and "a'lam" not in T.L["lines"][k]]

    def judul(im, t):
        a, b = T.SHOTS[1][1] - .15, T.SHOTS[-1][1] + .15; q = sm((t - a) / .45) * (1 - sm((t - b) / .45)); w = .7 * sin(t * 1.7)
        if q < 1: put(im, "besar", (540, 330), 1 - .56 * q, w * (1 - q), 1 - sm((q - .72) / .2), (0, -104 * q))
        if q > .7: put(im, "kecil", (540, 226), 1 + .5 * (1 - q), 0, sm((q - .70) / .16))
        put(im, "pil")

    def kartu(im, t):
        a, b = SH["rasul"] + .05, tutup_kartu
        if not a <= t < b: return
        q = min(1, (t - a) / .5); y = q - 1; z = 1 + 2.4 * y ** 3 + 1.4 * y * y; o = sm((t - b + .3) / .3); d = (0, 70 * (1 - z) + 40 * o); r = 5 * (1 - z) + .35 * sin(t * 1.3) * (1 - o)
        P0 = (540, 320); A = min(1, q * 3) * (1 - o); put(im, "kartu", P0, 1, r, A, d); x = T.phrases("n2"); n = len(HD)
        for i, p in enumerate(Q["pembuka_hadis"]): s, al = pop(t, max(wd("n1", p["kata"]) - .06, a + .12), x[0][1] - .10, .24); put(im, f"rs{i}", None, s, r, al * A, d)
        for i, (_, u, v) in enumerate(x):
            v = x[i + 1][1] - .10 if i < n - 1 else 999
            for l, u1 in ((f"a{i}", u - .08), (f"t{i}", u + .06)): s, al = pop(t, u1, v, .24, .09); put(im, l, None, .6 + .4 * s if s < 1 else s, r, al * A, d)
        if t >= x[0][1] - .1 and o == 0:
            j = max(i for i in range(n) if t >= x[i][1] - .1); dr = ImageDraw.Draw(im)
            for i in range(n): w = 9 if i == j else 6; X = 540 + (i - (n - 1) / 2) * 30; dr.ellipse((X - w, 672 - w, X + w, 672 + w), fill=DEEP if i <= j else "#D3B08C")

    def nomor(im, t):
        b = SH["rasul"] + .1; s, a = pop(t, wd("n1", SB["kata_pita"]) - .06, b); put(im, "pita", None, s, 1.0 * sin(t * 1.9), a); s, a = pop(t, wd("n1", SB["kata_no"]) - .05, b); put(im, "no", None, s, 0, a)
        for i, w in enumerate(SB["kata_angka"]):
            u = wd("n1", w) - .05
            if u <= t < b: q = min(1, (t - u) / .30); y = q - 1; z = 1 + 3.0 * y ** 3 + 2.0 * y * y; put(im, f"n{i}", None, 1.35 - .35 * z, (-14, 11, -9, 13)[i % 4] * (1 - z) + 1.3 * sin(t * 2 + i), min(1, q * 4) * sm((b - t) / .12), (0, -240 * (1 - z)))

    def teks_di(im, t):
        if SH["buku"] <= t < SH["hadis"]: nomor(im, t)
        kartu(im, t); judul(im, t)
        for n, a, b, tip in BAL:
            s, al = pop(t, a, b)
            if al: put(im, n, tip, s, .5 * sin(t * 2.3), al)
        for k, bagian in SUB: Y.subjudul(im, t, k, bagian)
        if tambahan: tambahan(im, t)
        put(im, "tanda"); return im.convert("RGB")
    Y.siap(T, LAY, teks_di); return [h["ar"] for h in HD]
