"""Unggah video ke SatuKlip sebagai draf, lalu jadwalkan. Dokumentasi: https://satuklip.app/docs/api.md

  python3 unggah/satuklip.py cek                       kunci, akun, dan isi antrean
  python3 unggah/satuklip.py draf FOLDER_VIDEO [slug]   unggah sebagai draf, tidak tayang
  python3 unggah/satuklip.py jadwal [slug]              jadwalkan draf yang sudah direview

Kunci API dibaca dari SATUKLIP_KEY. Id post disimpan di unggah/terunggah.json.
"""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

DASAR = "https://satuklip.app/api/v1"
SINI = Path(__file__).resolve().parent
CATATAN = SINI / "terunggah.json"


def panggil(metode, jalur, **kw):
    kepala = {"Authorization": "Bearer " + os.environ.get("SATUKLIP_KEY", "lewat-proxy"), **kw.pop("headers", {})}
    r = requests.request(metode, DASAR + jalur, headers=kepala, timeout=600, **kw)
    if not r.ok:
        sys.exit(f"{metode} {jalur}: {r.status_code} {r.text[:500]}")
    return r.json()


def waktu(teks):
    w = datetime.fromisoformat(teks.replace("Z", "+00:00"))
    if w.tzinfo is None:
        sys.exit(f"{teks}: tulis zona waktunya, misalnya +07:00")
    return w


def periksa(slug, v, target):
    if not target:
        sys.exit('"target" di jadwal.json masih kosong. Isi dari hasil perintah cek.')
    if len(v["judul"]) > 100:
        sys.exit(f"{slug}: judul lebih dari 100 huruf")
    batas = 500 if any(t["platform"] == "threads" for t in target) else 2200
    if len(v["caption"]) > batas:
        sys.exit(f"{slug}: caption lebih dari {batas} huruf")
    for t in target:
        if "account_id" not in t:
            sys.exit(f'{t["platform"]}: account_id wajib diisi supaya tidak salah akun')
        if t["platform"] == "tiktok":
            o = t.get("options", {})
            if "mode" not in o or (o["mode"] == "direct" and "privacy" not in o):
                sys.exit("tiktok: isi options.mode, dan options.privacy kalau mode-nya direct")


def cek():
    print(json.dumps({j: panggil("GET", j) for j in ("/me", "/accounts", "/posts?limit=100")}, indent=1, ensure_ascii=False))


def draf(data, slugs, folder, catatan):
    for s in slugs:
        periksa(s, data["video"][s], data["target"])
        if not (folder / data["video"][s]["berkas"]).is_file():
            sys.exit(f"{s}: video tidak ada di {folder}")
    for s in slugs:
        if s in catatan:
            print(f"{s}: sudah ada, post {catatan[s]}")
            continue
        v = data["video"][s]
        isi = (folder / v["berkas"]).read_bytes()
        form = {"title": v["judul"], "caption": v["caption"], "draft": "true", "targets": json.dumps(data["target"])}
        kunci = hashlib.sha256(isi + json.dumps(form, sort_keys=True).encode()).hexdigest()[:40]
        p = panggil("POST", "/posts", data=form, files={"video": (v["berkas"], isi, "video/mp4")},
                    headers={"Idempotency-Key": f"{s}-{kunci}"})
        catatan[s] = p["id"]
        CATATAN.write_text(json.dumps(catatan, indent=1) + "\n")
        print(f'{s}: post {p["id"]}, status {p["status"]}, draft {p["draft"]}')


def jadwal(data, slugs, catatan):
    for s in slugs:
        v = data["video"][s]
        if s not in catatan:
            sys.exit(f"{s}: belum diunggah sebagai draf")
        if v["review_fikih"] is not True:
            sys.exit(f"{s}: review fikih belum selesai, jadi tidak dijadwalkan")
        if waktu(v["tayang"]) <= datetime.now(timezone.utc):
            sys.exit(f'{s}: {v["tayang"]} sudah lewat')
    for s in slugs:
        v = data["video"][s]
        # draft:false tanpa scheduled_at langsung tayang, jadi keduanya selalu dikirim bersama
        panggil("PATCH", f"/posts/{catatan[s]}", json={"draft": False, "scheduled_at": v["tayang"]})
        p = panggil("GET", f"/posts/{catatan[s]}")
        cocok = p["scheduled_at"] and waktu(p["scheduled_at"]) == waktu(v["tayang"])
        print(f'{s}: diminta {v["tayang"]}, tercatat {p["scheduled_at"]}, {"COCOK" if cocok else "TIDAK COCOK"}')
        if not cocok:
            sys.exit(1)


def main():
    arg = sys.argv[1:]
    perintah = arg.pop(0) if arg else ""
    data = json.loads((SINI / "jadwal.json").read_text())
    catatan = json.loads(CATATAN.read_text()) if CATATAN.exists() else {}
    if perintah == "cek":
        cek()
    elif perintah == "draf" and arg:
        folder = Path(arg.pop(0))
        draf(data, arg or list(data["video"]), folder, catatan)
    elif perintah == "jadwal":
        jadwal(data, arg or list(data["video"]), catatan)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
