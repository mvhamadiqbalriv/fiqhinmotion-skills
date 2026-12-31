"""Garis waktu untuk episode dari dasar/: waktu.py hanya berisi ALUR dan JEDA, sisanya dihitung di sini dari suara/waktu.json."""
import json
import os
import re


def hitung(H, ALUR, JEDA=None, akhir=.9):
    """Kembalikan isi modul waktu.py: T (mulai tiap baris), W, SHOTS, END, phrases, end, DIR, L.
    ALUR: [(shot, [baris])]; ("sumber", ["n1", "n2"]) dipecah jadi buku, nomor, rasul, hadis. JEDA: detik diam sebelum baris, atau lama shot tanpa baris."""
    baca = lambda f: json.load(open(H + "/" + f, encoding="utf-8")); JEDA = JEDA or {}
    L, W, Q = baca("lines.json"), baca("suara/waktu.json"), baca("episode.json"); end = lambda k: W[k]["words"][-1][2]
    ada = [k for _, b in ALUR for k in b]; nama = [n for n, _ in ALUR]
    if ada != L["urutan"]: raise SystemExit(f"ALUR di waktu.py memuat {ada}, lines.json.urutan {L['urutan']}; harus sama dan berurutan")
    if len(set(nama)) != len(nama): raise SystemExit("nama shot di ALUR harus berbeda-beda, misalnya dua1, dua2")
    for n, b in ALUR:
        if n != "sumber" and not re.match(r"(dua|dika|rafi)", n): raise SystemExit(f'nama shot "{n}" harus diawali dua, dika, atau rafi (siapa yang terlihat), atau "sumber"')
        if n == "sumber" and b != ["n1", "n2"]: raise SystemExit('shot "sumber" harus berisi ["n1", "n2"]')
    for k in JEDA:
        if k not in ada + nama: raise SystemExit(f'JEDA "{k}" bukan baris atau shot yang ada di ALUR')
    T, SHOTS, t, lalu = {}, [], 0.0, None
    for n, b in ALUR:
        x = 0 if not SHOTS else .42 if "sumber" in (n, lalu) else .2; mulai = t
        if n == "sumber":
            T["n1"] = t + JEDA.get("n1", .3); kata1 = lambda i: T["n1"] + W["n1"]["words"][i][1]; h = T["n1"] + end("n1") + .12; T["n2"] = h + .3; t = T["n2"] + end("n2") + .55
            SHOTS += [("buku", mulai, x), ("nomor", kata1(Q["sumber"]["kata_no"]) - .06, .25), ("rasul", kata1(Q["pembuka_hadis"][0]["kata"]) - .10, .42), ("hadis", h, .30)]
        else:
            SHOTS.append((n, mulai, x))
            for k in b: T[k] = t + JEDA.get(k, .55 if not T else .25); t = T[k] + end(k)
            t += .4 if b else JEDA.get(n, 1.5)
        lalu = n

    def phrases(k):
        """[(teks, mulai, selesai)] di garis waktu."""
        out, i, ws = [], 0, W[k]["words"]
        for ph in [p.strip() for p in L["lines"][k].split("|")]:
            n = len([w for w in ph.split() if re.search(r"\w", w)]); out.append((ph, T[k] + ws[i][1], T[k] + ws[min(i + n, len(ws)) - 1][2])); i += n
        return out
    return dict(H=H, DIR=H + "/suara", L=L, W=W, T=T, SHOTS=[(n, round(a, 3), x) for n, a, x in SHOTS], END=t - .4 + akhir, end=end, phrases=phrases)


def cetak(T):
    for s in T["SHOTS"]: print(s[0], round(s[1], 2))
    print("END", round(T["END"], 2))
    for k in T["T"]: print(k, [(p, round(a, 2), round(b, 2)) for p, a, b in T["phrases"](k)])
