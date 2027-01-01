"""Suara tiap baris: taksiran waktu untuk storyboard, rekam lewat API ElevenLabs, dan pasang take pilihan. Dijalankan lewat buat.py (taksir | rekam | pasang).

Take disimpan di suara/take/<baris>_<a, b, ...>.mp3, dengan waktu katanya di berkas .json bernama sama: {"words": [["Kok", mulai, selesai], ...]}.
Rekaman dari alat lain (misalnya konektor ElevenLabs) cukup ditaruh di sana dengan bentuk yang sama, lalu dipasang dengan perintah pasang.

lines.json boleh punya "ucapan": {baris: teks khusus untuk suara}. Catatan gaya ditulis di kurung siku. Kata yang tulisannya beda dari subtitle ditulis
{subtitle|ucapan}, misalnya: [warmly] {shallallahu 'alaihi wasallam|صلى الله عليه وسلم} bersabda:"""
import base64
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

import periksa as P

MODEL = "eleven_v4"
LAJU = {"d": .070, "r": .080, "n": .068}                     # detik per huruf di luar jeda, dari rekaman 5 episode


def naskah(e):
    L = P.baca_json(Path(e) / "lines.json"); return L, L["lines"], L.get("ucapan", {})
def kata_subtitle(teks): return [w for w in teks.replace("|", " ").split() if re.search(r"\w", w)]
def tulis(p, isi): Path(p).parent.mkdir(parents=True, exist_ok=True); Path(p).write_text(json.dumps(isi, ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")


def taksir(e):
    """suara/waktu.json perkiraan, supaya storyboard bisa dibuat sebelum rekam suara."""
    p = Path(e) / "suara/waktu.json"
    if p.is_file() and "_taksiran" not in P.baca_json(p): sys.exit("suara/waktu.json sudah berisi waktu rekaman asli, tidak ditimpa. Hapus dulu kalau memang mau taksiran.")
    L, baris, _ = naskah(e); W = {"_taksiran": True}
    for k in L["urutan"]:
        t, ws = .1, []
        for w in kata_subtitle(baris[k]):
            d = max(.16, len(w) * LAJU.get(k[0], .07)); ws.append([w, round(t, 2), round(t + d - .02, 2)]); t += d + (.25 if w[-1] in ",.:?!" else 0)
        W[k] = {"words": ws}
    tulis(p, W); print("Waktu taksiran ditulis. render dan video menolak jalan sampai rekaman asli dipasang.")


def urai(teks):
    """Teks untuk suara, dan [(kata subtitle, jumlah kata ucapan)] per kelompok."""
    kirim, kelompok = "", []
    for m in re.finditer(r"\{([^{}|]+)\|([^{}|]+)\}|(\[[^\]]*\])|([^\s{\[]+)|(\s+)", teks):
        if m[1]: kirim += m[2]; kelompok.append((kata_subtitle(m[1]), len(m[2].split())))
        else:
            kirim += m[0]
            if m[4]:
                if re.search(r"\w", m[4]): kelompok.append(([m[4]], 1))
                elif kirim[-len(m[4]) - 1:-len(m[4])].isspace(): kelompok.append(([], 1))
    return kirim.strip(), kelompok


def waktu_kata(huruf, mulai, selesai, kelompok):
    """Waktu per huruf dari API -> waktu per kata subtitle. Catatan di kurung siku dibuang; ucapan yang jumlah katanya beda dibagi menurut panjang kata."""
    kata, buka, isi = [], False, None
    for c, a, b in zip(huruf, mulai, selesai):
        if c == "[": buka = True
        elif c == "]": buka = False
        elif buka: continue
        elif c.isspace(): isi = None
        else:
            if isi is None: isi = [a, b]; kata.append(isi)
            isi[1] = b
    if len(kata) != sum(n for _, n in kelompok): raise ValueError(f"suara punya {len(kata)} kata, teksnya {sum(n for _, n in kelompok)}")
    hasil, i = [], 0
    for ws, n in kelompok:
        a, b = kata[i][0], kata[i + n - 1][1]; i += n; total = sum(map(len, ws)) or 1; t = a
        for w in ws: d = (b - a) * len(w) / total; hasil.append([w, round(t, 3), round(t + d, 3)]); t += d
    return hasil


def suara_luar(mp3, ws, batas=.22):
    """Suara di luar kata yang tercatat: kata yang terucap dua kali, tawa, atau helaan napas. [(mulai, selesai, detik bersuara)]. Batasnya dari 90 rekaman."""
    import numpy as np
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    if len(x) < 3200: return []
    r = np.sqrt((x[:len(x) // 160 * 160].reshape(-1, 160) ** 2).mean(1)); keras = r > np.percentile(r, 95) * .12; hasil = []
    for a, b in zip([0] + [w[2] for w in ws], [w[1] for w in ws] + [len(x) / 16000]):
        n = float(keras[round(a * 100) + 5:max(0, round(b * 100) - 5)].sum()) / 100
        if n >= batas: hasil.append((round(a, 2), round(b, 2), n))
    return hasil


def awas_luar(nama, mp3, ws):
    for a, b, n in suara_luar(mp3, ws): print(f"  PERIKSA {nama}: ada suara {n:.1f} detik di {a:.2f}-{b:.2f} yang bukan kata di naskah. Bisa kata yang terucap dua kali, tawa, atau helaan napas: dengarkan, lalu ganti catatan gaya di [ ] dan rekam lagi kalau mengganggu")


def panggil(voice, teks, kunci):
    r = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128", method="POST",
                               data=json.dumps({"text": teks, "model_id": MODEL, "language_code": "id"}).encode(), headers={"xi-api-key": kunci, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=180) as f: return json.load(f)
    except urllib.error.HTTPError as x: sys.exit(f"ElevenLabs menolak: {x.code} {x.read().decode(errors='replace')[:300]}")


def rekam(e, pilih, take, ya):
    L, baris, ucapan = naskah(e); pilih = pilih or L["urutan"]; d = Path(e) / "suara/take"; tugas = []
    for k in pilih:
        if k not in baris: sys.exit(f"baris {k} tidak ada di lines.json")
        teks, kel = urai(ucapan.get(k) or " ".join(baris[k].replace("|", " ").split()))
        if P.kata(" ".join(w for ws, _ in kel for w in ws)) != P.kata(baris[k]): sys.exit(f"ucapan {k} beda dari lines.json; tulis kata yang beda sebagai {{subtitle|ucapan}}")
        tugas.append((k, teks, kel))
    huruf = sum(len(t) for _, t, _ in tugas) * take
    print(f"{len(tugas)} baris x {take} take = {huruf} huruf, kira-kira {huruf // 2} kredit (tarif Desember 2026; cek tarif akunmu)")
    if not ya: sys.exit("Belum direkam. Setelah pemilik setuju biayanya, ulangi dengan menambahkan kata: ya")
    kunci = os.environ.get("ELEVENLABS_API_KEY") or sys.exit("Isi variabel ELEVENLABS_API_KEY dulu. Jangan tulis kuncinya di chat atau di repo.")
    d.mkdir(parents=True, exist_ok=True)
    for k, teks, kel in tugas:
        for _ in range(take):
            n = next(c for c in "abcdefghijklmnopqrstuvwxyz" if not (d / f"{k}_{c}.mp3").exists()); r = panggil(L["voices"][k[0]]["id"], teks, kunci); a = r["alignment"]
            (d / f"{k}_{n}.mp3").write_bytes(base64.b64decode(r["audio_base64"]))
            try: ws = waktu_kata(a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"], kel)
            except ValueError as x: print(f"{k}_{n}: {x}; suaranya disimpan, isi {k}_{n}.json sendiri"); continue
            tulis(d / f"{k}_{n}.json", {"words": ws}); print(f"{k}_{n}: {ws[-1][2]:.2f} detik"); awas_luar(f"{k}_{n}", d / f"{k}_{n}.mp3", ws)
    print("Dengarkan semuanya bersama pemilik, lalu: pasang d1=a r1=b ...")


def pasang(e, pilihan):
    """Samakan keras suara ke -17 dB RMS, simpan jadi suara/<baris>.wav, dan tulis waktunya."""
    import numpy as np
    L, baris, _ = naskah(e); p = Path(e) / "suara/waktu.json"; W = P.baca_json(p) if p.is_file() else {}; W = {} if "_taksiran" in W else W; siap = []
    for x in pilihan:
        k, _, n = x.partition("="); f = Path(e) / f"suara/take/{k}_{n}"
        if k not in baris or not all(f.with_suffix(s).is_file() for s in (".mp3", ".json")): sys.exit(f"{x}: butuh suara/take/{k}_{n}.mp3 dan .json")
        ws = P.baca_json(f.with_suffix(".json"))["words"]
        if P.kata(" ".join(w[0] for w in ws)) != P.kata(baris[k]): sys.exit(f"{x}: katanya beda dari lines.json")
        siap.append((k, f, ws))
    kurang = [k for k in L["urutan"] if k not in W and k not in [s[0] for s in siap]]
    if kurang: sys.exit("belum ada pilihan untuk: " + ", ".join(kurang))
    for k, f, ws in siap:
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f.with_suffix(".mp3")), "-ac", "1", "-ar", "44100", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        r = np.sqrt(np.convolve(x ** 2, np.ones(882) / 882, "same")); v = x[r > r.max() * .04]
        if not len(v): sys.exit(f"{f.name}: rekamannya hening")
        awas_luar(f.name, f.with_suffix(".mp3"), ws); naik = -17 - 20 * np.log10(np.sqrt((v ** 2).mean()))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f.with_suffix(".mp3")), "-af", f"volume={naik:.2f}dB,alimiter=limit=0.89:level=false", "-ac", "1", "-ar", "44100", str(Path(e) / f"suara/{k}.wav")], check=True); W[k] = {"words": ws}
    tulis(p, {k: W[k] for k in L["urutan"]}); print("Terpasang:", " ".join(pilihan))
