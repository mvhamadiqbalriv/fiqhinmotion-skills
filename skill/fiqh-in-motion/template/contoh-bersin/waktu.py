"""Garis waktu dari suara: kapan tiap baris, tiap kata, dan tiap shot mulai. Dipakai adegan.py dan susun.py. Semua jeda diatur di sini, bukan di berkas suara.
suara/waktu.json: {"d2": {"words": [["Kok", mulai, selesai], ...]}}, detik dari awal suara/d2.wav; jumlah kata sama dengan lines.json."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); DIR = H + "/suara"
L = json.load(open(H + "/lines.json", encoding="utf-8")); W = json.load(open(DIR + "/waktu.json", encoding="utf-8"))
end = lambda k: W[k]["words"][-1][2]
T = {}                                                       # line -> start of its audio file on the timeline
A1 = -1.5                                                    # d1 mulai dari "haa" kedua (hening di 1,50), bersin meledak di 1,2 detik
HA = A1 + 1.85                                               # "Haaa" mulai
SN1 = A1 + W["d1"]["words"][1][1]                            # ledakan bersin pertama
T["d2"] = SN1 + 1.80
T["r1"] = T["d2"] + end("d2") + .55
S3b = T["r1"] + end("r1") + .30
S4 = S3b + 1.05
T["n1"] = S4 + .35
NO, RS = T["n1"] + W["n1"]["words"][3][1] - .06, T["n1"] + W["n1"]["words"][11][1] - .10      # "nomor ...", "Rasulullah ..."
S5 = T["n1"] + end("n1") + .12
T["n2"] = S5 + .30
S6 = T["n2"] + end("n2") + .55
T["n3"] = S6 + .10
S6b = T["n3"] + W["n3"]["words"][4][1] - .08
S7 = T["n3"] + end("n3") + .40
T["d3"] = S7 + .55
SN2 = T["d3"] + .02
S8 = T["d3"] + end("d3") + .30
T["r2"] = S8 + .10
S9 = T["r2"] + end("r2") + .30
T["d4"] = S9 + .05
T["n4"] = T["d4"] + end("d4") + .45
END = T["n4"] + end("n4") + .75
SHOTS = [("dua1", 0, 0), ("dika1", T["d2"] - .15, .2), ("rafi1", T["r1"] - .15, .2), ("dua2", S3b, .2), ("buku", S4, .42), ("nomor", NO, .25), ("rasul", RS, .42), ("hadis", S5, .30),
         ("dika2", S6, .42), ("rafi2", S6b, .2), ("dua3", S7, .42), ("rafi3", S8, .2), ("dika3", S9, .2), ("dua4", T["n4"] - .3, .2)]


def phrases(k):
    """[(text, start, end)] on the timeline."""
    out, i, ws = [], 0, W[k]["words"]
    for ph in [p.strip() for p in L["lines"][k].split("|")]:
        n = len([w for w in ph.split() if re.search(r"\w", w)])
        a, b = ws[i][1], ws[min(i + n, len(ws)) - 1][2]
        out.append((ph, T[k] + a, T[k] + b)); i += n
    return out


if __name__ == "__main__":
    for s in SHOTS: print(s[0], round(s[1], 2))
    print("END", round(END, 2))
    for k in T: print(k, [(p, round(a, 2), round(b, 2)) for p, a, b in phrases(k)])
