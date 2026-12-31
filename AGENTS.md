# Panduan untuk semua agen AI

Repo ini membuat Shorts *Fikih Sehari-hari* (@fiqhinmotion): Dika dan Rafi versi 3D, dari naskah sampai MP4. Panduan ini berlaku untuk model dan alat apa pun
(Claude Code, Codex, Cursor, Gemini CLI, dan lainnya). Bicara dengan pemilik dalam bahasa Indonesia santai.

## Baca dulu
Sebelum mengerjakan episode, baca **seluruhnya**, berurutan:
1. `skill/fiqh-in-motion/SKILL.md`: alur kerja dan larangan
2. `skill/fiqh-in-motion/references/selera.md`: yang disukai dan pernah ditolak pemilik
3. `skill/fiqh-in-motion/references/karakter.md`: penampilan, sifat, dan gambar acuan tiap tokoh. Semua tokoh di sana boleh dipakai; tokoh di luar daftar perlu persetujuan pemilik
4. Berkas `references/` lain saat sampai di langkahnya (SKILL.md menyebut yang mana)

Pakai skill langsung dari repo ini. Jangan memakai salinan lama di folder skill komputer.

## Satu alur, tanpa jalan lain
Semua perintah lewat `skill/fiqh-in-motion/template/buat.py`. Jalankan tanpa argumen untuk melihat daftarnya.

| Langkah | Perintah | Berhenti dan tunggu pemilik? |
|---|---|---|
| Cek komputer | `python buat.py siap` | |
| Cek topik di `KONTEN.md` versi terbaru di `main`, tawarkan beberapa ide, lalu latar dan cerita | | **ya** |
| Folder baru | `python buat.py baru nama` (ruang tamu), atau `baru nama dasar teras`, `dasar jalan`, `dasar balkon` (keduanya duduk). Jangan menyalin episode lama | |
| Kartu sumber, naskah, `lines.json`, lalu `taksir`, `waktu.py`, `episode.json` | `python buat.py nama periksa` sampai `[OK]` | |
| Persetujuan naskah | `python buat.py nama setuju naskah "Nama"` | **ya**, sebelum perintah ini |
| Storyboard dengan waktu taksiran; gerak khusus di `adegan.py` | `cek semua`, lalu isi `hasil/cek/cocok.md`: tiap baris naskah dicocokkan dengan gambarnya | **ya** |
| Rekam 2 take per baris | `rekam 2`, setelah biaya disetujui | **ya**, pemilik memilih take |
| Pasang take, periksa gerak dan gambar | `pasang d1=a ...`, `gerak`, `cek semua` | |
| Persetujuan gambar | `python buat.py nama setuju gambar "Nama"` | **ya**, sebelum perintah ini |
| Render | `render`, lalu `video` | |
| Opsional: review ahli fikih | `python buat.py nama setuju fikih "Nama reviewer"` | tidak, lanjut saja kalau kosong |
| Unggah sebagai draf, lalu jadwalkan | `python unggah/satuklip.py` (tanpa argumen: daftar perintah) | **ya**, sebelum menjadwalkan |

## Aturan keras
- **`BUKAN KESALAHAN EPISODE` berarti alatmu, bukan adegannya.** Chrome dan Blender sering tidak bisa jalan di dalam sandbox (misalnya Codex). Jangan menyentuh `adegan.py`, naskah, atau mesin;
  ulangi perintah yang sama di luar sandbox. Caranya di bawah. Cek sejak awal dengan `python buat.py siap`.
- **Gambar mengikuti naskah yang disetujui.** Kalau sebuah benda atau gerak tidak bisa dibuat, bilang ke pemilik dan ajukan perubahan naskah. Jangan diam-diam menggantinya atau menghilangkannya.
- **Naskah yang sudah disetujui tidak diubah diam-diam**, termasuk kolom Gambar, Benda, dan tabel Kartu hadis di `naskah.md`. Kalau perlu berubah, sebutkan bedanya ke pemilik dan minta persetujuan lagi. Naskah tidak disesuaikan dengan gambar supaya cocok.
- **Potongan hadis di layar sama persis dengan tabel Kartu hadis yang disetujui.** Di tiap potongan, arti menerjemahkan Arab di potongan itu juga, bukan potongan sebelum atau sesudahnya.
- **`cocok.md` diisi dari gambarnya, bukan dari naskah atau kode.** Tulis siapa melakukan apa. `tidak` itu jawaban yang berguna; `ya` yang salah membuat pemilik menyetujui gambar yang keliru.
- **Jangan mencatat persetujuan yang tidak pernah diucapkan orangnya.** Jangan menyunting `persetujuan.json` dengan tangan.
- Kalau `buat.py` berhenti, perbaiki penyebabnya. Jangan membuat skrip render sendiri, mengubah pemeriksa supaya lolos, atau menambah nama ke `KHUSUS`.
- `[OK]` dari `periksa` hanya soal naskah, teks, dan sumber. Gerak dinilai lewat `cek semua`: lihat gambarnya, lalu bereskan daftar `HARUS DIBERESKAN` di akhirnya, baik yang diawali `gerak` maupun `naskah`. Catatan yang tidak diperbaiki **disebutkan ke pemilik**, jangan didiamkan.
- Teks hadis, nomor, dan derajat **disalin dari halaman yang benar-benar dibuka**, tidak pernah dari ingatan. Yang belum dibuka ditulis `Belum dicek`.
- Nabi dan para sahabat tidak pernah digambarkan.
- Jangan commit kunci API, rekaman, atau video.
- Episode disimpan di `episode/<nama>/` dan di-push, termasuk kartu sumber dan naskahnya. `KONTEN.md` diperbarui di commit yang sama; ubah hanya baris episodemu.

## Kalau modelmu terbatas
- **Tidak bisa melihat gambar?** Jangan menilai `lembar.png` sendiri. Kirim ke pemilik dan bilang kamu tidak bisa melihatnya.
- **Tidak bisa mendengar?** Bilang begitu. Pemilik yang menilai suara.
- **Tidak bisa membuka situs sumber?** Minta pemilik membukanya. Jangan mengisi dari ingatan.
- **Tidak ada Blender?** Kerjakan sampai kartu sumber, naskah, dan `periksa`, lalu serahkan render ke komputer yang punya.

## Kalau alatmu membatasi perintah (sandbox, misalnya Codex)
`buat.py` menguji alatnya sendiri. Kalau Blender atau Chrome tidak bisa menggambar apa pun, ia menulis `BUKAN KESALAHAN EPISODE`. Kalau yang salah berkas episodenya, ia menampilkan errornya.
Jalankan perintah `buat.py` yang sama lewat permintaan izin alatmu untuk keluar dari sandbox, dan minta izin untuk perintah itu saja. Di Codex ini muncul kalau `approval_policy` bernilai `on-request`;
dengan `never` izinnya tidak pernah ditanyakan. Kalau tetap tidak bisa, beri pemilik perintahnya untuk dijalankan di Terminal, lalu baca `hasil/cek/lembar.png` dan `hasil/awas.txt`.
Jangan mematikan sandbox untuk seluruh sesi.

## Sebelum commit
```bash
python tools/validate_episode.py episode/* skill/fiqh-in-motion/template/contoh-bersin
python -m unittest discover tests
```
