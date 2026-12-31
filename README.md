# fiqhinmotion-skills

Skill **fiqh-in-motion** untuk agen AI apa pun: bikin Shorts *Fikih Sehari-hari* 35-45 detik dengan Dika dan Rafi versi 3D, dari naskah sampai MP4 dan SRT,
dirender lewat Blender di komputermu.

> **Isi fikih di episode contoh belum direview.** Contoh ini ada untuk gaya dan cara kerja, bukan rujukan hukum. Status tiap klaim ada di
> [`kartu-sumber.md`](skill/fiqh-in-motion/template/contoh-bersin/kartu-sumber.md).

**Sudah ada konten apa saja?** Lihat [`KONTEN.md`](KONTEN.md). Cek dan perbarui daftar itu sebelum mulai episode baru, supaya tidak bentrok antar-PC.

## Isi

| Folder | Isinya |
|---|---|
| `skill/fiqh-in-motion/SKILL.md` | Alur kerja dan batasan buat agen AI |
| `skill/fiqh-in-motion/references/` | Gaya visual, sumber dan naskah, suara, adegan, daftar kesalahan yang pernah kejadian |
| `skill/fiqh-in-motion/template/mesin/` | Karakter, ruangan, tekstur, cahaya, balon, kartu hadis, penyusun video |
| `skill/fiqh-in-motion/template/dasar/` | Titik awal episode baru: ruang tamu, teras, jalan, atau balkon |
| `skill/fiqh-in-motion/template/contoh-bersin/` | Episode contoh "Kok nggak didoain?" |
| `skill/fiqh-in-motion/template/font/` | Baloo 2, Grandstander, Plus Jakarta Sans, Noto Naskh Arabic, beserta lisensinya |

Tidak disertakan: rekaman suara, video jadi, dokumen induk brand, dan kunci API. Tanpa rekaman, episode contoh tetap jalan tapi hening.

## Yang dibutuhkan

Agen AI yang bisa menjalankan perintah dan melihat gambar (Claude Code, Codex, Cursor, Gemini CLI, atau lainnya), Blender 5.2 atau 5.3, Python 3.12, FFmpeg,
dan Edge atau Chrome (untuk teks Arab). Untuk suara: akun ElevenLabs. Sudah dipakai di Windows 11 (RAM 16 GB, GPU 4 GB) dan Mac M4 Pro; di Linux baru gambar diam yang dites.

## Pasang

```bash
git clone https://github.com/mvhamadiqbalriv/fiqhinmotion-skills
cd fiqhinmotion-skills
python -m pip install -r requirements.txt
cd skill/fiqh-in-motion/template
python buat.py siap
```

`siap` menyebut apa yang masih kurang. Setelah itu buka folder repo ini di agenmu dan bilang: *"bikin episode Fikih Sehari-hari tentang ..."*
Petunjuk untuk semua agen ada di [`AGENTS.md`](AGENTS.md); `CLAUDE.md` dan `GEMINI.md` hanya menunjuk ke sana. Skill dipakai langsung dari repo, jadi cukup `git pull`
untuk mendapat versi terbaru. Kalau dulu pernah menyalin skill ini ke `~/.claude/skills`, hapus salinan itu supaya tidak terpakai yang lama.

## Coba dulu tanpa suara

Dari folder `skill/fiqh-in-motion/template`:

```powershell
python buat.py contoh-bersin cek 0.7,1.5,12.2,20.3
python buat.py contoh-bersin cek semua
```

Hasilnya `contoh-bersin/hasil/cek/lembar.png`. `cek semua` menggambar tiap shot, balon, dan transisi, jadi lebih lama. Untuk video penuh jalankan `render`, lalu `video` (sekitar 20 menit di komputer di atas).

## Pemeriksa dan gerbang

`buat.py` memeriksa isi episode sebelum `lapisan`, `cek`, `render`, dan `video`, lalu berhenti kalau ada yang salah: teks Arab dan nomor hadis
dibandingkan dengan `kartu-sumber.md`, frasa dan artinya dengan naskah, balon dengan dialog, dan kata dengan `suara/waktu.json`.
Pemeriksa ini tidak menilai hukumnya. Review ahli fikih opsional: kalau kosong, render, jadwal, dan unggah tetap jalan.

`render` dan `video` juga butuh persetujuan yang tercatat di `persetujuan.json`. Catat hanya setelah orangnya bilang ya:

```bash
python buat.py nama-episode setuju naskah "Nama"    # gerbang 1, sebelum rekam suara
python buat.py nama-episode setuju gambar "Nama"    # gerbang 2, setelah melihat lembar cek
python buat.py nama-episode setuju fikih "Nama"     # opsional, kalau ada reviewer fikih
```

Kalau isinya berubah setelah disetujui, persetujuan itu gugur dan harus diminta lagi. `unggah/satuklip.py jadwal` menolak episode yang isinya salah atau yang persetujuan naskah atau gambarnya gugur.

Untuk memeriksa semua episode tanpa Blender, dari akar repo (dijalankan otomatis di tiap pull request):

```bash
python3 tools/validate_episode.py episode/* skill/fiqh-in-motion/template/contoh-bersin
python3 -m unittest discover tests
```

## Aturan utama: cek dulu, baru eksekusi

Semua harus dipastikan sesuai sebelum rekam suara atau render:

- **Sebelum rekam:** tiap klaim dicek ke sumber yang dibuka langsung, teks Arab dicocokkan kata per kata, adab gerakan karakter ikut dicek, dan naskah disetujui.
- **Sebelum render:** suara, timing, teks di layar, dan gambar diam tiap adegan dicek dan disetujui.

Daftar lengkapnya ada di [`cek-sebelum-render.md`](skill/fiqh-in-motion/references/cek-sebelum-render.md).

## Bikin episode baru

```bash
python buat.py baru nama-episode
```

Folder baru muncul di `episode/`, dengan gerak, kamera, dan teks yang langsung jalan; kamu tinggal mengisi cerita dan gerak khususnya. Urutan pengerjaan dan titik persetujuannya ada di [`AGENTS.md`](AGENTS.md).
