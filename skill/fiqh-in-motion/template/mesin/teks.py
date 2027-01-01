"""Teks dan bentuk 2D gaya Fiqh in Motion: judul, balon gambar tangan, ledakan, garis kejut, kepulan, kartu hadis. Satu fungsi = satu lapisan 1080x1920."""
import os, random
from math import sin, cos, pi, hypot
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
H = os.path.dirname(os.path.abspath(__file__)); W, HH = 1080, 1920; SS = 3
ESP, LINEN, CREAM, TERA, DEEP, SAGE, SAND = "#4A372B", "#FBF5E9", "#FFFBF0", "#C8896F", "#B04E2C", "#8C9583", "#C5AD95"
FN = {"A": ("baloo-2", 800, 1.0, .06), "B": ("grandstander", 800, .90, .02)}                # A = pilihan yang disetujui; nama, tebal, skala, geser vertikal


def bagi_baris(kata, lebar, batas):
    """Nomor kata per baris: sesedikit mungkin baris yang muat di batas, lalu lebarnya diratakan supaya tidak ada satu kata pendek yang tertinggal sendirian. lebar(teks) -> piksel."""
    def isi(b):
        r = [[]]
        for j in range(len(kata)):
            if r[-1] and lebar(" ".join(kata[x] for x in r[-1] + [j])) > b: r.append([])
            r[-1].append(j)
        return r
    n = len(isi(batas)); a = max(map(lebar, kata), default=0)
    while a < batas and len(isi(a)) > n: a += 10
    return isi(min(a, batas))


def F(p, w, s): return ImageFont.truetype(f"{H}/../font/{p}-latin-{w}-normal.woff", int(round(s)))
def J(s, w=700): return F("plus-jakarta-sans", w, s)
def blank(): return Image.new("RGBA", (W, HH), (0, 0, 0, 0))
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


# ------------------------------------------------------------ cahaya dan kertas
def noise(cell, seed):
    r = np.random.default_rng(seed).random((HH // cell + 2, W // cell + 2)).astype(np.float32)
    return np.asarray(Image.fromarray(r).resize((W + 2 * cell, HH + 2 * cell), Image.BICUBIC))[cell:cell + HH, cell:cell + W]


def kertas():
    """Butiran kertas: serat halus dan bercak lembut, dikali ke gambar."""
    g = np.random.default_rng(5).normal(0, 1, (HH, W)).astype(np.float32)
    fib = sum(np.roll(g, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)); fib = fib / fib.std()
    return 1 + .011 * fib + .035 * (noise(6, 1) - .5) + .05 * (noise(90, 2) - .5)


# ------------------------------------------------------------ bentuk gambar tangan
def smooth(p, k=8):
    n, o = len(p), []
    for i in range(n):
        a, b, c, d = (np.array(p[(i + j) % n], float) for j in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, k, endpoint=False): o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return o


def blob(cx, cy, w, h, seed, amp=5, n=2.9, m=22):
    R = random.Random(seed); ph = [R.uniform(0, 6.3) for _ in range(3)]
    p = []
    for i in range(m):
        t = 2 * pi * i / m; q = lambda v: abs(v) ** (2 / n) * (1 if v >= 0 else -1)
        j = amp * (sin(2 * t + ph[0]) + .6 * sin(3 * t + ph[1]) + .4 * sin(5 * t + ph[2])); p.append((cx + q(cos(t)) * (w + j), cy + q(sin(t)) * (h + j * .8)))
    return smooth(p)


def horn(base, tip, wd, bend):
    """Ekor balon melengkung."""
    (bx, by), (tx, ty) = base, tip; L = hypot(tx - bx, ty - by); nx, ny = -(ty - by) / L, (tx - bx) / L
    m = ((bx + tx) / 2 + nx * bend, (by + ty) / 2 + ny * bend); q = lambda a, c, t: (1 - t) ** 2 * a + 2 * (1 - t) * t * c[0] + t * t * c[1]
    s = lambda k: [(q(bx + nx * wd * k, (m[0] + nx * wd * k * .35, tx), t), q(by + ny * wd * k, (m[1] + ny * wd * k * .35, ty), t)) for t in np.linspace(0, 1, 14)]
    return s(1) + s(-1)[::-1]


def poly(shapes):
    m = Image.new("L", (W * SS, HH * SS)); d = ImageDraw.Draw(m)
    for s in shapes: d.polygon([(x * SS, y * SS) for x, y in s], fill=255)
    return m


def grow(m, r):                                              # menebalkan siluet r piksel
    return m.filter(ImageFilter.GaussianBlur(r * SS * .62)).point(lambda v: 255 if v > 26 else 0) if r else m


def body(m, fill, line, lw, shadow=(9, 12), dots=True):
    """Isi + garis tepi tebal-tipis + bayangan + raster titik di pojok bawah."""
    out = blank(); q = lambda x: x.resize((W, HH), Image.LANCZOS)
    big = grow(m, lw); big = ImageChops.lighter(big, ImageChops.offset(grow(m, lw * .8), int(1.6 * SS), int(2.4 * SS)))
    b, i = q(big), q(m); bb = m.resize((W, HH)).getbbox()
    sh = ImageChops.offset(b, *shadow); out.paste(Image.new("RGBA", (W, HH), rgb(ESP) + (255,)), (0, 0), sh.point(lambda v: int(v * .30)))
    out = Image.alpha_composite(out, Image.composite(Image.new("RGBA", (W, HH), rgb(line) + (255,)), blank(), b))
    fl = Image.new("RGBA", (W, HH), rgb(fill) + (255,))
    if dots:
        d = ImageDraw.Draw(fl); x0, y0, x1, y1 = bb
        for r, y in enumerate(range(y0, y1, 11)):
            for x in range(x0 - (r % 2) * 6, x1, 12):
                k = max(0, ((x - x0) / (x1 - x0) * .55 + (y - y0) / (y1 - y0) * .75) - .72) * 11
                if k > .6: k = min(k, 3.6); d.ellipse((x - k, y - k, x + k, y + k), fill=(236, 205, 170, 255))
    return Image.alpha_composite(out, Image.composite(fl, blank(), i))


def rich(im, x, y, lines, f, gap, dy=0, stroke=0, sc=CREAM):
    """Teks rata tengah; bagian di antara * diberi warna aksen."""
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        seg = l.split("*"); w = sum(d.textlength(s, font=f) for s in seg); px = x - w / 2; py = y + (i - (len(lines) - 1) / 2) * gap + dy
        for ps in (0, 1) if stroke else (1,):
            qx = px
            for j, s in enumerate(seg):
                c = DEEP if j % 2 else ESP
                d.text((qx, py), s, font=f, fill=sc if not ps else c, anchor="lm", stroke_width=0 if ps else stroke, stroke_fill=sc); qx += d.textlength(s, font=f)


def balon(k, lines, cx, cy, tip, size, seed=3, bend=18):
    p, wt, sc, dy = FN[k]; f = F(p, wt, size * sc); d = ImageDraw.Draw(Image.new("L", (1, 1))); w = max(d.textlength(l.replace("*", ""), font=f) for l in lines) / 2 + 58; h = size * .54 * len(lines) + 34
    bx = cx + max(-w * .55, min(w * .55, (tip[0] - cx) * .7)); o = body(poly([blob(cx, cy, w, h, seed), horn((bx, cy + h * .72), tip, 30, bend)]), CREAM, ESP, 6)
    rich(o, cx, cy, lines, f, size * 1.02, size * dy); return o


def ledak(k, cx, cy, w, h, seed=4, s="HATCHIII!"):
    """Balon bersin: ledakan bergerigi, huruf makin besar dan berantakan."""
    R = random.Random(seed); p = []; n = 17
    for i in range(2 * n):
        t = pi * i / n + .1; q = R.uniform(1.02, 1.30) if i % 2 == 0 else R.uniform(.80, .88); p.append((cx + cos(t) * w * q, cy + sin(t) * h * q))
    big = [(cx + (x - cx) * 1.10 + 6, cy + (y - cy) * 1.13 + 6) for x, y in p]
    o = Image.alpha_composite(body(poly([big]), "#E08A55", ESP, 6, dots=False), body(poly([p]), "#FFF0C2", ESP, 4, (0, 0)))
    f0, wt, sc, dy = FN[k]; sizes = [(66 + 5.2 * i) * sc for i in range(len(s))]; ws = [F(f0, wt, z).getlength(c) + 1 for c, z in zip(s, sizes)]; q = (w * 1.86) / sum(ws); x = cx - sum(ws) * q / 2
    for i, (c, z) in enumerate(zip(s, sizes)):
        f = F(f0, wt, z * q); t = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); ImageDraw.Draw(t).text((150, 150 + z * dy), c, font=f, fill=DEEP, anchor="mm", stroke_width=7, stroke_fill=CREAM)
        ImageDraw.Draw(t).text((150, 150 + z * dy), c, font=f, fill=DEEP, anchor="mm"); t = t.rotate((-7, 5, -5, 6, -4, 3, -3, 4, 7)[i], Image.BICUBIC); o.alpha_composite(t, (int(x + ws[i] * q / 2 - 150), int(cy - 150 + R.uniform(-7, 7) - (i - 4) * 5))); x += ws[i] * q
    return o


def seri(d, x, y, anchor="l", s="FIKIH SEHARI-HARI"):
    f = J(27, 800); w = sum(d.textlength(c, font=f) + 3 for c in s); x0 = x if anchor == "l" else x - w / 2 - 24
    d.rounded_rectangle((x0, y, x0 + w + 46, y + 50), 25, fill=ESP); x = x0 + 24
    for c in s: d.text((x, y + 25), c, font=f, fill=LINEN, anchor="lm"); x += d.textlength(c, font=f) + 3


def judul_besar(k, baris, ukuran=176):
    p, wt, sc, dy = FN[k]; t = blank(); f = F(p, wt, ukuran * sc)
    rich(t, 540, 330, baris, f, ukuran * .9, ukuran * dy, 13)
    t = t.rotate(2.2, Image.BICUBIC, center=(540, 330)); a = t.getchannel("A"); o = blank()
    o.paste(Image.new("RGBA", (W, HH), rgb(ESP) + (255,)), (0, 0), ImageChops.offset(a, 8, 11).point(lambda v: int(v * .42))); o = Image.alpha_composite(o, t)
    return o


def judul_kecil(k, teks, ukuran=78):
    p, wt, sc, dy = FN[k]; o = blank(); rich(o, 540, 226, [teks], F(p, wt, ukuran * sc), 80, ukuran * dy, 8); return o


def tanda(o, s_="@fiqhinmotion"):
    f = J(33, 800); s = blank(); ImageDraw.Draw(s).text((540, 1822), s_, font=f, fill=ESP, anchor="mm"); s = s.filter(ImageFilter.GaussianBlur(5))
    o = Image.alpha_composite(Image.alpha_composite(o, s), s); ImageDraw.Draw(o).text((540, 1822), s_, font=f, fill=LINEN, anchor="mm"); return o


# ------------------------------------------------------------ efek adegan
def garis_kejut(cx, cy, seed=2):
    R = random.Random(seed); m = Image.new("L", (W, HH)); d = ImageDraw.Draw(m); t = 0
    while t < 2 * pi:
        r0 = R.uniform(690, 860) / max(.62, abs(sin(t)) ** .5); g = R.uniform(.006, .020); d.polygon([(cx + cos(t) * r0, cy + sin(t) * r0), (cx + cos(t - g) * 2300, cy + sin(t - g) * 2300), (cx + cos(t + g) * 2300, cy + sin(t + g) * 2300)], fill=R.randint(110, 205)); t += R.uniform(.07, .17)
    o = Image.new("RGBA", (W, HH), rgb("#FFF6DC") + (0,)); o.putalpha(m.filter(ImageFilter.GaussianBlur(.8))); return o


def napas(x, y):
    """Kepulan kecil dari bersin."""
    o = blank()
    for dx, dy, r in ((58, 46, 19), (112, 92, 29), (188, 122, 40)):
        c = lambda a, b, q: [(x + dx + r * a + cos(t) * r * q, y + dy + r * b + sin(t) * r * q) for t in np.linspace(0, 2 * pi, 28)]
        o = Image.alpha_composite(o, body(poly([c(0, -.25, .78), c(-.75, .15, .58), c(.78, .12, .60), c(0, .28, .62)]), CREAM, ESP, 3.4, (4, 5), False))
    return o


def kartu(k, sumber, catatan="Penggalan hadis · terjemahan kerja"):
    """Kartu kertas kosong dengan pita sumber dan catatan; teks Arab dan artinya ditempel per frasa oleh layar.py."""
    p, wt, sc, dy = FN[k]; R = random.Random(6); x0, y0, x1, y1 = 74, 326, 1006, 742; e = []
    side = lambda a, b, n: [(a[0] + (b[0] - a[0]) * i / n + R.uniform(-3, 3), a[1] + (b[1] - a[1]) * i / n + R.uniform(-3, 3)) for i in range(n)]
    for a, b, n in (((x0, y0 + 5), (x1, y0 - 4), 26), ((x1, y0 - 4), (x1 - 5, y1 + 4), 12), ((x1 - 5, y1 + 4), (x0 + 5, y1 - 3), 26), ((x0 + 5, y1 - 3), (x0, y0 + 5), 12)): e += side(a, b, n)
    o = blank(); m = poly([e]).resize((W, HH), Image.LANCZOS); s = ImageChops.offset(m, 6, 16).filter(ImageFilter.GaussianBlur(15))
    o.paste(Image.new("RGBA", (W, HH), rgb("#2E2018") + (255,)), (0, 0), s.point(lambda v: int(v * .55)))
    a = np.array(Image.new("RGB", (W, HH), "#FFF3DE")).astype(np.float32); y, x = np.mgrid[0:HH, 0:W]; edge = np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y)).clip(0, 90) / 90
    a *= (1 - .13 * (1 - edge) ** 2 + .07 * (noise(40, 9) - .5) + .05 * (noise(5, 10) - .5))[..., None]; a[..., 1] *= 1 - .035 * (1 - edge) ** 2; a[..., 2] *= 1 - .12 * (1 - edge) ** 2
    pp = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA"); o = Image.alpha_composite(o, Image.composite(pp, blank(), m)); d = ImageDraw.Draw(o)
    d.rounded_rectangle((x0 + 22, y0 + 22, x1 - 22, y1 - 16), 16, outline="#D9B991", width=3)
    f = J(31, 800); t = sumber; w = d.textlength(t, font=f) / 2 + 34; d.polygon([(540 - w - 24, y0 + 6), (540 - w, y0 + 6), (540 - w, y0 + 40), (540 - w - 24, y0 + 40), (540 - w - 8, y0 + 23)], fill="#8F5A40"); d.polygon([(540 + w + 24, y0 + 6), (540 + w, y0 + 6), (540 + w, y0 + 40), (540 + w + 24, y0 + 40), (540 + w + 8, y0 + 23)], fill="#8F5A40")
    d.rounded_rectangle((540 - w, y0 - 28, 540 + w, y0 + 32), 10, fill=DEEP); d.text((540, y0 + 1), t, font=f, fill=LINEN, anchor="mm")
    d.text((540, y0 + 377), catatan, font=J(28, 700), fill="#6B4F3B", anchor="mm"); return o
