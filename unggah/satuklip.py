"""Unggah video ke SatuKlip sebagai draf, lalu jadwalkan. Dokumentasi: https://satuklip.app/docs/api.md

  python3 unggah/satuklip.py cek                       kunci, akun, dan isi antrean
  python3 unggah/satuklip.py draf VIDEO COVER [slug]   unggah sebagai draf, tidak tayang
  python3 unggah/satuklip.py jadwal [slug]              jadwalkan draf; review fikih opsional

VIDEO dan COVER adalah folder. Kunci API dibaca dari SATUKLIP_API_KEY. Id post disimpan di unggah/terunggah.json.
"""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skill/fiqh-in-motion/template/mesin"))
import periksa as gerbang

DASAR = "https://satuklip.app/api/v1"
SINI = Path(__file__).resolve().parent
CATATAN = SINI / "terunggah.json"
CONTOH = {"bersin": SINI.parent / "skill/fiqh-in-motion/template/contoh-bersin"}


def panggil(metode, jalur, **kw):
    kepala = {"Authorization": "Bearer " + os.environ["SATUKLIP_API_KEY"], **kw.pop("headers", {})}
    r = requests.request(metode, DASAR + jalur, headers=kepala, timeout=600, **kw)
    if not r.ok:
        sys.exit(f"{metode} {jalur}: {r.status_code} {r.text[:500]}")
    return r.json()


def waktu(teks):
    w = datetime.fromisoformat(teks.replace("Z", "+00:00"))
    if w.tzinfo is None:
        sys.exit(f"{teks}: tulis zona waktunya, misalnya +07:00")
    return w


BATAS = {"instagram": 2200, "tiktok": 2200, "youtube": 5000, "threads": 500}


def periksa(slug, v):
    for t in v["target"]:
        p, o = t["platform"], t.get("options", {})
        if len(o.get("title", v["judul"])) > 100:
            sys.exit(f"{slug}: judul lebih dari 100 huruf")
        if "account_id" not in t:
            sys.exit(f"{slug} {p}: account_id wajib diisi supaya tidak salah akun")
        panjang = len(t["caption"].encode()) if p == "youtube" else len(t["caption"])
        if panjang > BATAS.get(p, panjang):
            sys.exit(f"{slug} {p}: caption lebih dari {BATAS[p]}")
        if p == "tiktok" and ("mode" not in o or (o["mode"] == "direct" and "privacy" not in o)):
            sys.exit(f"{slug} tiktok: isi options.mode, dan options.privacy kalau mode-nya direct")


def cek():
    print(json.dumps({j: panggil("GET", j) for j in ("/me", "/accounts", "/posts?limit=100")}, indent=1, ensure_ascii=False))


def draf(data, slugs, folder, cover, catatan):
    for s in slugs:
        periksa(s, data["video"][s])
        for f in (folder / data["video"][s]["berkas"], cover / data["video"][s]["cover"]):
            if not f.is_file():
                sys.exit(f"{f} tidak ada")
    for s in slugs:
        if s in catatan:
            print(f"{s}: sudah ada, post {catatan[s]}")
            continue
        v = data["video"][s]
        isi, gambar = (folder / v["berkas"]).read_bytes(), (cover / v["cover"]).read_bytes()
        form = {"title": v["judul"], "caption": v["caption"], "draft": "true", "targets": json.dumps(v["target"])}
        kunci = hashlib.sha256(isi + gambar + json.dumps(form, sort_keys=True).encode()).hexdigest()[:40]
        p = panggil("POST", "/posts", data=form, files={"video": (v["berkas"], isi, "video/mp4"), "cover": (v["cover"], gambar, "image/jpeg")},
                    headers={"Idempotency-Key": f"{s}-{kunci}"})
        catatan[s] = p["id"]
        CATATAN.write_text(json.dumps(catatan, indent=1) + "\n", encoding="utf-8")
        # opsi yang tidak dikenal diabaikan server tanpa error, jadi bandingkan dengan yang dikirim
        balik = {t["platform"]: t for t in p["targets"]}
        beda = [t["platform"] for t in v["target"] if t["platform"] not in balik or balik[t["platform"]]["account_id"] != t["account_id"]
                or balik[t["platform"]]["caption"] != t["caption"] or not t["options"].items() <= (balik[t["platform"]]["options"] or {}).items()]
        print(f'{s}: post {p["id"]}, status {p["status"]}, draft {p["draft"]}, beda dari yang dikirim: {beda or "tidak ada"}')


def jadwal(data, slugs, catatan):
    for s in slugs:
        v = data["video"][s]
        if s not in catatan:
            sys.exit(f"{s}: belum diunggah sebagai draf")
        folder = CONTOH.get(s, SINI.parent / "episode" / s)
        if not (folder / "episode.json").is_file():
            print(f"{s}: PERINGATAN, folder episodenya tidak ada di repo, jadi isi dan persetujuannya tidak bisa diperiksa")
            fikih = None if v.get("review_fikih") is True else "belum direview"
        else:
            if masalah := gerbang.periksa(folder)["errors"] + [m for t in gerbang.WAJIB_SETUJU if (m := gerbang.status(folder, t))]:
                sys.exit(f"{s}: tidak dijadwalkan, " + "; ".join(masalah))
            fikih = gerbang.status(folder, "fikih")
        if fikih:
            print(f"{s}: catatan, review fikih (opsional) kosong atau sudah gugur: {fikih}")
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
    data = json.loads((SINI / "jadwal.json").read_text(encoding="utf-8"))
    catatan = json.loads(CATATAN.read_text(encoding="utf-8")) if CATATAN.exists() else {}
    if perintah == "cek":
        cek()
    elif perintah == "draf" and len(arg) > 1:
        folder, cover = Path(arg.pop(0)), Path(arg.pop(0))
        draf(data, arg or list(data["video"]), folder, cover, catatan)
    elif perintah == "jadwal":
        jadwal(data, arg or list(data["video"]), catatan)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
