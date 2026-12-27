"""Garis waktu dari suara: kapan tiap baris, tiap kata, dan tiap shot mulai. Semua jeda diatur di sini.
suara/waktu.json masih PERKIRAAN dari kecepatan bicara episode contoh; ganti setelah rekaman jadi, sisanya ikut bergeser."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); DIR = H + "/suara"
L = json.load(open(H + "/lines.json", encoding="utf-8")); W = json.load(open(DIR + "/waktu.json", encoding="utf-8"))
end = lambda k: W[k]["words"][-1][2]
T = {"d1": .75}
RK = T["d1"] + W["d1"]["words"][1][1] - .06                 # "udah rukuk!" terdengar di atas gambar jamaah
S2 = T["d1"] + end("d1") + .95
T["r1"] = S2 + .15
S3 = T["r1"] + end("r1") + .3
T["d2"] = S3 + .1
S4 = T["d2"] + end("d2") + .3
T["r2"] = S4 + .1
S5 = T["r2"] + end("r2") + .75
T["n1"] = S5 + .3
w1 = lambda i: T["n1"] + W["n1"]["words"][i][1]
NO, RS = w1(3) - .06, w1(9) - .10                            # "nomor ...", "Rasulullah ..."
S6 = T["n1"] + end("n1") + .12
T["n2"] = S6 + .30
S7 = T["n2"] + end("n2") + .55
T["n3"] = S7 + .15
S8 = T["n3"] + end("n3") + .35
T["d3"] = S8 + .75
S9 = T["d3"] + end("d3") + .8
T["r3"] = S9 + .15
S10 = T["r3"] + end("r3") + .6
T["n4"] = S10 + .3
END = T["n4"] + end("n4") + .75
SHOTS = [("lari", 0, 0), ("rukuk", RK, .2), ("rafi1", S2, .2), ("dika1", S3, .2), ("dua1", S4, .2), ("buku", S5, .42), ("nomor", NO, .25), ("rasul", RS, .42), ("hadis", S6, .30),
         ("rapi", S7, .42), ("pelan", S8, .42), ("rafi2", S9, .2), ("masuk", S10, .42)]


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
