"""Mencocokkan naskah.md dengan gambarnya, baris per baris. cek semua menulis hasil/cek/cocok.md; kolom terakhirnya diisi orang atau AI yang melihat gambarnya,
dan setuju gambar menolak selama masih kosong. Yang bisa dihitung mesin: jumlah benda, dan siapa yang makan, mengambil, memegang, atau mengusap."""
import json
import os
import re

import periksa as P

BERKAS = "hasil/cek/cocok.md"
ANGKA = {"sebuah": 1, "sebutir": 1, "sepotong": 1, "selembar": 1, "sepiring": 1, **{n: i for i, n in enumerate(P.SATUAN) if i}}
TOKOH = ("dika", "rafi")
AKSI = {"makan": r"(?:di|me)?makan(?:nya)?|menyantap\w*|menggigit\w*|menyuap\w*|(?:di|me)?minum(?:nya)?", "ambil": r"mengambil\w*|diambil\w*|memungut\w*|dipungut\w*|meraih\w*",
        "pegang": r"memegang\w*|dipegang\w*|menggenggam\w*|membawa\w*", "usap": r"mengusap\w*|diusap\w*|mengelap\w*|dilap\w*|membersihkan\w*|dibersihkan\w*"}
BUKAN = re.compile(r"\b(tidak|tak|belum|jangan|nggak|enggak|mau|ingin|hendak|akan|sebelum|tanpa|batal|hampir|menyuruh|mengajak|melarang|mempersilakan|meminta|berhenti|selesai|sesudah|setelah|sudah|telah|bersiap|siap|bersiap-siap)\b")


def benda(isi):
    """'3 pisang goreng, sebuah piring' -> [(3, {'pisang', 'goreng'}), (1, {'piring'})]; '-' -> []."""
    r = []
    for x in re.split(r"[,;]|\bdan\b", re.sub(r"\([^)]*\)", " ", isi.casefold())):
        k = [w for w in re.findall(r"[^\W_]+", x) if w not in ("buah", "butir", "potong", "lembar")]; n = None
        while k and k[0] in ("lalu", "kemudian", "terus", "sisa", "tetap", "masih", "tinggal"): k.pop(0)
        for w in list(k):
            if w in ANGKA or re.fullmatch(r"x?\d+x?", w): n = ANGKA.get(w) or int(w.strip("x")); k.remove(w); break
        if k: r.append((n, k))
    return r


def jenis(nama): return re.sub(r"[\d.]+$", "", nama).casefold()


def cocok(kata, nama):
    """pisang_goreng, pisang_jatuh, dan dika_pisang0 semuanya pisang."""
    return kata[0] in re.findall(r"[^\W\d_]+", jenis(nama)) or "".join(kata) == jenis(nama).replace("_", "")


def pelaku(gambar):
    """{(tokoh, aksi)} yang diminta satu baris naskah. Kalimat dengan 'belum', 'jangan', 'mau', dan sejenisnya dilewati."""
    r, subjek = set(), ()
    for k in re.split(r"[.;,]|\b(?:lalu|kemudian|sementara|sedangkan|sambil|terus)\b", gambar.casefold()):
        for apa, pola in AKSI.items():
            for m in re.finditer(rf"\b(?:{pola})\b", k):
                depan, belakang = k[:m.start()], k[m.end():]; cari = belakang if m[0].startswith("di") and re.match(r"\s*(oleh\s+)?(dika|rafi)", belakang) else depan
                ada = [n for n in re.findall(r"dika|rafi", cari)]; berdua = re.search(r"\b(keduanya|berdua|masing-masing|sama-sama|mereka)\b|dika dan rafi|rafi dan dika", k)
                siapa = TOKOH if berdua else (ada[0] if cari is belakang else ada[-1],) if ada else subjek
                if not BUKAN.search(depan): r |= {(s, apa) for s in siapa}
        if re.search(r"\b(keduanya|berdua|mereka|masing-masing)\b|dika dan rafi|rafi dan dika", k): subjek = TOKOH
        elif n := re.search(r"dika|rafi", k): subjek = (n[0],)
    return r


def mulai_baris(T, shots):
    """Baris pertama di sebuah shot dihitung sejak shot itu mulai, supaya gerak sebelum kalimatnya ikut. T = [(baris, detik)] berurutan."""
    r = {}
    for i, (k, t) in enumerate(T):
        s = max((x[1] for x in shots if x[1] <= t + 1e-6), default=0); r[k] = 0 if i == 0 else s if s > T[i - 1][1] else t
    return r


def awasan(akar): return json.loads(P.baca(os.path.join(akar, "hasil/awas.json")))


def momen(akar, stills, paling=12):
    """Detik tambahan supaya mengambil, melepas, mengusap, dan makan ikut terpotret."""
    g = P.garis_waktu(akar); r = []
    for t, _, apa in sorted(awasan(akar).get("momen", []), key=lambda m: ("usap", "makan", "ambil", "lepas").index(m[2])):
        for _, _, a, x in P.transisi(g):
            if a <= t < a + x: t = a + x + .05
        if t < g["END"] and all(abs(t - h) > (.3 if apa in ("makan", "lepas") else .12) for h in [*stills, *r]): r.append(round(t, 2))
    return ["%.2f" % t for t in sorted(r[:paling])]


def sidik(akar): return P.sidik(akar, "gambar") + "-" + P.sidik_berkas([os.path.join(akar, "naskah.md")])


def isi_lembar(akar):
    """Baris cocok.md yang ada sekarang: [[sel]]. Baris yang tabelnya rusak menjadi []."""
    return [[k.strip() for k in b.strip()[1:-1].split("|")] if b.strip().endswith("|") else [] for b in P.baca(os.path.join(akar, BERKAS)).splitlines() if b.startswith("| ") and not b.startswith("| Baris")]


def lembar(akar, stills):
    """Tulis cocok.md. Kembalikan yang diminta naskah tapi tidak ditemukan mesin."""
    baris = P.tabel_naskah(akar)
    if not baris: return []
    g = P.garis_waktu(akar); T = sorted(g["T"].items(), key=lambda x: x[1]); mulai = mulai_baris(T, g["SHOTS"]); habis = {k: mulai[T[i + 1][0]] if i + 1 < len(T) else g["END"] for i, (k, _) in enumerate(T)}
    a = awasan(akar); beda, isi = [], []
    for r in baris:
        ks = [k for k in r["baris"] if k in mulai]; nama = ", ".join(ks) or r.get("shot") or "?"
        if not ks: isi.append((nama, "?", "-", r["gambar"], r.get("benda") or "-", "-")); continue
        x, y = mulai[ks[0]], habis[ks[-1]]; antara = lambda q: [v for t, v in a.get(q, []) if x <= t < y]; lihat, semua = antara("terlihat"), antara("ada") or antara("terlihat")
        minta = benda(r.get("benda") or ""); banyak = lambda b, d: max((sum(cocok(b, m) for m in s) for s in d), default=0); salah, catat = [], []
        for n, b in minta:
            if banyak(b, lihat) >= (n or 1): continue
            if banyak(b, semua) >= (n or 1): catat.append(f"{' '.join(b)} ada, tapi di luar gambar"); continue
            salah.append(f"naskah menyebut {f'{n} ' if n else ''}{' '.join(b)}, di gambar paling banyak {banyak(b, lihat)}")
        salah += [f"{q} tidak bisa dibuat" for q in P.mustahil(r["gambar"])]
        if a["benda"]:                                         # episode dari dasar: LETAK menyebut siapa memegang apa
            gerak = {(s, apa) for t, s, apa in a.get("momen", []) if x <= t < y} | {(s, "pegang") for p in antara("pegang") for s in p.values()}
            for apa in AKSI:
                mau = {s for s, q in pelaku(r["gambar"]) if q == apa}; ada = {s for s, q in gerak if q == apa}
                if mau - ada: salah.append(f"naskah meminta {' dan '.join(sorted(mau))} {apa}, yang terlihat {' dan '.join(sorted(ada)) or 'tidak ada'}")
            catat += [f"{s} {apa}" for s, apa in sorted(gerak)]
        jumlah = {}
        for s in lihat:
            for m in {jenis(m) for m in s if m in a["benda"] or any(cocok(b, m) for _, b in minta)}: jumlah[m] = max(jumlah.get(m, 0), sum(jenis(z) == m for z in s))
        mesin = "; ".join([f"{n} {m}" for m, n in sorted(jumlah.items())] + catat) or "-"
        beda += [f"baris {nama} ({x:.1f}-{y:.1f} detik): {q}" for q in salah]; gambar = " ".join(f"{t:.2f}" for t in stills if x <= t < y) or "-"
        isi.append((nama, f"{x:.1f}-{y:.1f}", gambar, r["gambar"], r.get("benda") or "-", mesin + (" **BEDA:** " + "; ".join(salah) if salah else "")))
    isi += [(f"catatan {i}", "semua", "-", c, "-", "-") for i, c in enumerate(P.catatan_adegan(akar), 1)]
    f = os.path.join(akar, BERKAS); s = sidik(akar); lama = P.baca(f) if os.path.exists(f) else ""; jawab = {}
    if lama.startswith(f"<!-- {s} -->"):                       # gambarnya sama: isi yang sudah ditulis tidak dihapus, baris yang kurang atau berubah ditambahkan
        if all(any(b.startswith(f"| {k[0]} |") and f"| {' | '.join(k[3:])} |" in b for b in lama.splitlines()) for k in isi): return beda
        jawab = {(k[0], k[3]): k[6] for k in isi_lembar(akar) if len(k) == 7}
    with open(f, "w", encoding="utf-8", newline="\n") as h:
        h.write(f"<!-- {s} -->\n# Naskah dan gambar\nBuka gambar tiap baris di `lembar.png`, lalu isi kolom terakhir dengan `ya, ...` atau `tidak, ...` ditambah siapa melakukan apa di gambar itu. "
                "Baca kolom naskah kata demi kata: siapa, berapa, dan melakukan apa. Baris `catatan` berisi janji dari Catatan adegan, berlaku untuk seluruh cerita. Gerak di antara dua gambar dilihat dengan `gerak 4 mulai-selesai`.\n"
                "`tidak` berarti gambarnya diperbaiki, atau perubahan naskahnya diajukan ke pemilik. Baris bertanda **BEDA** hanya boleh `tidak, ...` atau `ya, karena ...` dengan bukti dari gambarnya.\n\n"
                "| Baris | Detik | Gambar diam | Yang diminta naskah | Benda diminta | Hitungan mesin | Cocok? Siapa melakukan apa? |\n|---|---|---|---|---|---|---|\n" + "\n".join(f"| {' | '.join(k)} | {jawab.get((k[0], k[3]), '')} |" for k in isi) + "\n")
    return beda


def periksa(akar):
    """(alasan menahan atau None, baris yang harus diketahui pemilik)."""
    if not P.tabel_naskah(akar): return None, []
    f = os.path.join(akar, BERKAS)
    if not os.path.exists(f) or not P.baca(f).startswith(f"<!-- {sidik(akar)} -->"): return "cocok.md belum dibuat untuk isi yang sekarang; jalankan 'cek semua'", []
    r = isi_lembar(akar); ada = {k[3] for k in r if len(k) == 7}; kurang = [c for c in [q["gambar"] for q in P.tabel_naskah(akar)] + P.catatan_adegan(akar) if c not in ada]
    if kurang and all(r): return f"{BERKAS} tidak memuat semua yang diminta naskah, misalnya \"{kurang[0]}\"; jalankan 'cek semua' lagi, isian yang ada tidak hilang", []
    pakai = lambda k: re.fullmatch(r"(?:ya|tidak)\b\W+(.{10,})", k[-1], re.I) if len(k) == 7 else None
    kosong = [k[0] if k else "?" for k in r if not pakai(k)]
    if kosong: return f"{BERKAS} belum diisi untuk baris: {'; '.join(kosong)}. Lihat gambarnya, lalu tulis 'ya, ...' atau 'tidak, ...' dan siapa melakukan apa di sana", []
    isi = [pakai(k)[1].casefold() for k in r]; kembar = {i for i in isi if isi.count(i) > 1}
    if kembar: return f"{BERKAS}: beberapa baris diisi kalimat yang sama persis (\"{sorted(kembar)[0]}\"). Tulis apa yang terlihat di tiap gambar", []
    asal = [k[0] for k in r if "**BEDA:**" in k[5] and not re.match(r"tidak\b|ya\W+karena\b", k[-1], re.I)]
    if asal: return f"{BERKAS}: mesin menemukan BEDA di baris {'; '.join(asal)}, tapi diisi 'ya'. Lihat lagi, lalu tulis 'tidak, ...' atau 'ya, karena ...'", []
    return None, [f"{k[0]}: {k[-1]}" + (f" (mesin: {k[5].split('**BEDA:**')[1].strip()})" if "**BEDA:**" in k[5] else "") for k in r if k[-1].casefold().startswith("tidak") or "**BEDA:**" in k[5]]
