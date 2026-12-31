"""Mencocokkan naskah.md dengan gambarnya, baris per baris. cek semua menulis hasil/cek/cocok.md; kolom terakhirnya diisi orang atau AI yang melihat gambarnya,
dan setuju gambar menolak selama masih kosong."""
import json
import os
import re

import periksa as P

BERKAS = "hasil/cek/cocok.md"


def benda(isi):
    """'3 pisang, piring' -> [(3, 'pisang'), (None, 'piring')]; '-' -> []."""
    r = []
    for x in re.split(r"[,;]", isi):
        m = re.fullmatch(r"(?:(\d+)\s*x?\s+)?([\w ]+?)", x.strip().strip("`"))
        if m and m[2] != "-": r.append((int(m[1]) if m[1] else None, m[2].strip().replace(" ", "_").casefold()))
    return r


def jenis(nama): return re.sub(r"[\d.]+$", "", nama).casefold()


def sidik(akar): return P.sidik(akar, "gambar") + "-" + P.sidik_berkas([os.path.join(akar, "naskah.md")])


def lembar(akar, stills):
    """Tulis cocok.md. Kembalikan daftar benda yang disebut naskah tapi tidak terlihat dalam jumlah itu."""
    baris = P.tabel_naskah(akar)
    if not baris: return []
    g = P.garis_waktu(akar); T = sorted(g["T"].items(), key=lambda x: x[1]); mulai = {k: 0 if i == 0 else t for i, (k, t) in enumerate(T)}; habis = {k: T[i + 1][1] if i + 1 < len(T) else g["END"] for i, (k, _) in enumerate(T)}
    a = json.loads(P.baca(os.path.join(akar, "hasil/awas.json"))); beda, isi = [], []
    for r in baris:
        ks = [k for k in r["baris"] if k in mulai]; nama = ", ".join(ks) or r.get("shot") or "?"
        if ks: x, y = mulai[ks[0]], habis[ks[-1]]
        lihat = [set(n) for t, n in a["terlihat"] if ks and x <= t < y]; minta = benda(r.get("benda", "")); hitung = lambda n, s: sum(jenis(m) == n for m in s)
        for n, b in minta if ks else []:
            c = {hitung(b, s) for s in lihat}
            if not (n in c if n is not None else any(c)): beda.append(f"baris {nama} ({x:.1f}-{y:.1f} detik): naskah menyebut {n or ''} {b}".replace("  ", " ") + f", di gambar paling banyak {max(c, default=0)}")
        semua = sorted({jenis(m) for s in lihat for m in s if m in a["benda"] or any(jenis(m) == b for _, b in minta)}); ada = [f"{lo}-{hi} {n}" if lo != hi else f"{hi} {n}" for n in semua for lo, hi in [(min(hitung(n, s) for s in lihat), max(hitung(n, s) for s in lihat))]]
        gambar = " ".join(f"{t:.2f}" for t in stills if ks and x <= t < y); isi.append(f"| {nama} | {f'{x:.1f}-{y:.1f}' if ks else '?'} | {gambar or '-'} | {r['gambar']} | {r.get('benda') or '-'} | {', '.join(ada) or '-'} | |")
    f = os.path.join(akar, BERKAS); s = sidik(akar)
    if os.path.exists(f) and P.baca(f).startswith(f"<!-- {s} -->"): return beda                            # isi yang sudah ditulis untuk gambar yang sama tidak dihapus
    with open(f, "w", encoding="utf-8", newline="\n") as h:
        h.write(f"<!-- {s} -->\n# Naskah dan gambar\nBuka gambar tiap baris di `lembar.png`, lalu isi kolom terakhir: `ya` atau `tidak`, dan apa yang benar-benar terlihat. Gerak di antara dua gambar dilihat dengan `gerak 4 mulai-selesai`.\n"
                "`tidak` berarti gambarnya diperbaiki, atau perubahan naskahnya diajukan ke pemilik. Jangan mengganti benda atau menghilangkan gerak diam-diam.\n\n"
                "| Baris | Detik | Gambar diam | Yang diminta naskah | Benda diminta | Benda di layar (hitungan mesin) | Cocok? Terlihat apa? |\n|---|---|---|---|---|---|---|\n" + "\n".join(isi) + "\n")
    return beda


def periksa(akar):
    """(alasan menahan atau None, baris yang ditulis tidak cocok)."""
    if not P.tabel_naskah(akar): return None, []
    f = os.path.join(akar, BERKAS)
    if not os.path.exists(f) or not P.baca(f).startswith(f"<!-- {sidik(akar)} -->"): return "cocok.md belum dibuat untuk isi yang sekarang; jalankan 'cek semua'", []
    r = [[k.strip() for k in b.strip().strip("|").split("|")] if b.strip().endswith("|") else [] for b in P.baca(f).splitlines() if b.startswith("| ") and not b.startswith("| Baris")]
    kosong = [k[0] if k else "?" for k in r if len(k) < 7 or not re.match(r"(ya|tidak)\b", k[-1], re.I)]
    if kosong: return f"{BERKAS} belum diisi untuk baris: {'; '.join(kosong)}. Lihat gambarnya, lalu tulis 'ya' atau 'tidak' dan apa yang terlihat", []
    return None, [f"{k[0]}: {k[-1]}" for k in r if k[-1].casefold().startswith("tidak")]
