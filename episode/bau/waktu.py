"""Garis waktu dari suara: kapan tiap baris, tiap kata, dan tiap shot mulai. Semua jeda diatur di sini.
suara/waktu.json berisi waktu kata dari rekaman; ganti rekamannya, sisanya ikut bergeser."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); DIR = H + "/suara"
L = json.load(open(H + "/lines.json", encoding="utf-8")); W = json.load(open(DIR + "/waktu.json", encoding="utf-8"))
end = lambda k: W[k]["words"][-1][2]
T = {"d1": .55}
S2 = T["d1"] + end("d1") + .45
T["r1"] = S2 + .35
S3 = T["r1"] + end("r1") + .35
T["d2"] = S3 + .25
S4 = T["d2"] + end("d2") + .55                              # Rafi mentok pagar dulu
T["r2"] = S4 + .35
S5 = T["r2"] + end("r2") + .8
T["n1"] = S5 + .3
w1 = lambda i: T["n1"] + W["n1"]["words"][i][1]
NO, RS = w1(3) - .06, w1(9) - .10                            # "nomor ...", "Rasulullah ..."
S6 = T["n1"] + end("n1") + .12
T["n2"] = S6 + .30
S7 = T["n2"] + end("n2") + .8                                # Dika sampai di pintu dulu
T["n3"] = S7 + .15
S8 = T["n3"] + end("n3") + .5
T["d3"] = S8 + .7
S9 = T["d3"] + end("d3") + 1.1                               # Rafi condong pelan-pelan untuk memastikan
T["r3"] = S9 + .2
S9B = T["r3"] + end("r3") + .4
T["r4"] = S9B + .3
S10 = T["r4"] + end("r4") + .5
T["d4"] = S10 + .3
S11 = T["d4"] + end("d4") + 1.0                              # Rafi mundur lagi
T["n4"] = S11 + .4
END = T["n4"] + end("n4") + 1.4
SHOTS = [("bau", 0, 0), ("rafi1", S2, .2), ("maju", S3, .2), ("stop", S4, .2), ("buku", S5, .42), ("nomor", NO, .25), ("rasul", RS, .42), ("hadis", S6, .30),
         ("sikat", S7, .42), ("gimana", S8, .42), ("lega", S9, .2), ("berangkat", S9B, .2), ("lagi", S10, .2), ("tutup", S11, .42)]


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
