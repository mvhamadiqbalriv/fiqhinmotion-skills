# fiqhinmotion-skills

Skill Claude Code **fiqh-in-motion**: bikin Shorts *Fikih Sehari-hari* 35-45 detik dengan Dika dan Rafi versi 3D, dari naskah sampai MP4 dan SRT,
dirender lewat Blender di komputermu.

> **Isi fikih di episode contoh belum direview.** Contoh ini ada untuk gaya dan cara kerja, bukan rujukan hukum. Status tiap klaim ada di
> [`kartu-sumber.md`](skill/fiqh-in-motion/template/contoh-bersin/kartu-sumber.md).

**Sudah ada konten apa saja?** Lihat [`KONTEN.md`](KONTEN.md). Cek dan perbarui daftar itu sebelum mulai episode baru, supaya tidak bentrok antar-PC.

## Isi

| Folder | Isinya |
|---|---|
| `skill/fiqh-in-motion/SKILL.md` | Alur kerja dan batasan buat Claude |
| `skill/fiqh-in-motion/references/` | Gaya visual, sumber dan naskah, suara, adegan, daftar kesalahan yang pernah kejadian |
| `skill/fiqh-in-motion/template/mesin/` | Karakter, ruangan, tekstur, cahaya, balon, kartu hadis, penyusun video |
| `skill/fiqh-in-motion/template/contoh-bersin/` | Episode contoh "Kok nggak didoain?" |
| `skill/fiqh-in-motion/template/font/` | Baloo 2, Grandstander, Plus Jakarta Sans, Noto Naskh Arabic, beserta lisensinya |

Tidak disertakan: rekaman suara, video jadi, dokumen induk brand, dan kunci API. Tanpa rekaman, episode contoh tetap jalan tapi hening.

## Yang dibutuhkan

Claude Code, Blender 5.3, Python 3.12, FFmpeg, dan Edge atau Chrome (untuk teks Arab). Dites di Windows 11 dengan RAM 16 GB dan GPU 4 GB;
versi lain, macOS, dan Linux belum dites. Untuk suara: ElevenLabs.

## Pasang

Salin folder skill ke folder skill Claude Code, lalu mulai sesi baru.

Windows (PowerShell):

```powershell
git clone https://github.com/mvhamadiqbalriv/fiqhinmotion-skills
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse fiqhinmotion-skills\skill\fiqh-in-motion "$HOME\.claude\skills\"
python -m pip install pillow numpy
```

Setelah itu cukup bilang ke Claude: *"bikin episode Fikih Sehari-hari tentang ..."*

## Coba dulu tanpa suara

Dari folder `skill/fiqh-in-motion/template`:

```powershell
python buat.py contoh-bersin cek 0.7,1.5,12.2,20.3
```

Hasilnya `contoh-bersin/hasil/cek/lembar.png`. Untuk video penuh jalankan `render`, lalu `video` (sekitar 20 menit di komputer di atas).

## Validasi otomatis

Sebelum merekam atau merender, jalankan validator ringan dari root repo. Validator
ini tidak menggantikan review sumber fikih. Ia memeriksa struktur episode, jumlah
kata terhadap `suara/waktu.json`, urutan timestamp, syntax Python, dan durasi
timeline.

```bash
python3 tools/validate_episode.py skill/fiqh-in-motion/template/contoh-bersin episode/*
python3 tools/validate_episode.py --json episode/bau > hasil-validasi.json
```

Status `OK` berarti berkas konsisten secara teknis. Peringatan tentang review
fikih, suara, atau durasi tetap harus diselesaikan di gate yang dijelaskan di
`skill/fiqh-in-motion/references/cek-sebelum-render.md`.

## Aturan utama: cek dulu, baru eksekusi

Semua harus dipastikan sesuai sebelum rekam suara atau render:

- **Sebelum rekam:** tiap klaim dicek ke sumber yang dibuka langsung, teks Arab dicocokkan kata per kata, adab gerakan karakter ikut dicek, dan naskah disetujui.
- **Sebelum render:** suara, timing, teks di layar, dan gambar diam tiap adegan dicek dan disetujui.

Daftar lengkapnya ada di [`cek-sebelum-render.md`](skill/fiqh-in-motion/references/cek-sebelum-render.md).

## Bikin episode baru

Salin `contoh-bersin` jadi folder baru di sebelahnya, lalu ubah berurutan:

1. `kartu-sumber.md`: klaim, rujukan, status
2. `lines.json`: dialog dan narasi
3. `suara/`: rekaman per baris dan `waktu.json`
4. `waktu.py`: jeda dan urutan shot
5. `episode.json`: semua teks di layar, termasuk Arab dan balon
6. `adegan.py`: gerak tubuh dan kamera
7. `susun.py`: efek khusus cerita itu
