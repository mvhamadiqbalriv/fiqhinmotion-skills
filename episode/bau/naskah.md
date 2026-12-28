# Naskah: "Bau apaan, nih?"

Durasi 53 detik (`waktu.py`, dari waktu kata rekaman). Sudah direkam 28 Des 2026, 24 take, 904 kredit; pemilik memilih take A semua kecuali baris 2 (`r1`) B.

**Latar:** teras rumah Dika, sesudah Magrib menjelang Isya, langit biru gelap, lampu teras menyala. Bukan Ramadan.
**Pesan:** bawang mentah boleh dimakan, tapi hilangkan dulu baunya sebelum ke masjid.

| Shot | Baris | Suara | Gambar |
|---|---|---|---|
| 1 | d1 | Dika: "Bau apaan, nih?" | Dika mengendus kiri kanan. Di meja teras ada cobek sambal dan piring kosong. Rafi, yang baru datang menjemput, sudah menutup hidung. Judul besar. |
| 2 | r1 | Rafi: "Habis makan apa, Dik?" | Rafi mundur satu langkah. |
| 3 | d2 | Dika: "Sambal bawang mentah. Yuk Raf, ke masjid!" | Tiap Dika maju selangkah, Rafi mundur selangkah, sampai punggungnya mentok pagar. |
| 4 | r2 | Rafi: "Stop, Dik. Di situ aja." | Rafi menempel di pagar dengan telapak tangan terangkat. Dika berhenti, bingung. |
| 5 | n1 | Narator: "Dalam Sahih al-Bukhari nomor delapan ratus lima puluh lima, Rasulullah shallallahu 'alaihi wasallam bersabda:" | Angka 8-5-5 jatuh satu per satu, lalu kartu hadis. Dika dan Rafi menyimak, tetap berjauhan. |
| 6 | n2 | Narator: "Siapa yang makan bawang putih atau bawang merah, hendaklah ia menjauhi kami, atau beliau bersabda: menjauhi masjid kami, dan hendaklah ia duduk di rumahnya." | Enam frasa bergantian. Di bawahnya: Dika menengok ke cobek, meniup telapak tangannya lalu menciumnya sendiri, tersentak, lalu masuk ke rumah. |
| 7 | n3 | Narator: "Bawangnya halal. Tapi kalau baunya masih ada, hilangkan dulu sebelum ke masjid." | Dari teras, lewat jendela yang terang, terlihat Dika sikat gigi dengan semangat. Rafi menunggu di samping jendela. |
| 8 | d3 | Dika: "Raf, sekarang gimana?" | Dika keluar dan berdiri di depan Rafi. Rafi condong ke depan pelan-pelan untuk memastikan. |
| 9 | r3 | Rafi: "Nah, udah nggak bau, Dik." | Rafi mendekat dan menepuk pundak Dika. |
| 10 | r4 | Rafi: "Ayo, kita lanjut ke masjid!" | Rafi menunjuk ke arah luar pagar. Dika mengangguk, lalu keduanya mulai berjalan ke sana. |
| 11 | d4 | Dika: "Pulangnya makan sambal lagi, yuk!" | Rafi langsung mundur selangkah lagi, persis seperti di awal. |
| 12 | n4 | Narator: "Wallahu a'lam bishawab." | Keduanya berjalan keluar pagar berdampingan. Judul besar. |

## Kartu hadis (penggalan)

| Frasa | Arab | Terjemahan kerja |
|---|---|---|
| 1 | «مَنْ أَكَلَ ثُومًا | Siapa yang makan *bawang putih* |
| 2 | أَوْ بَصَلًا، | atau *bawang merah,* |
| 3 | فَلْيَعْتَزِلْنَا. | hendaklah ia *menjauhi* kami, |
| 4 | أَوْ قَالَ: | atau beliau *bersabda:* |
| 5 | فَلْيَعْتَزِلْ مَسْجِدَنَا، | menjauhi *masjid kami,* |
| 6 | وَلْيَقْعُدْ فِي بَيْتِهِ.» | dan hendaklah ia duduk di *rumahnya.* |

## Catatan adegan
- Rafi menjaga jarak tanpa mengejek. Lucunya dari langkah yang selalu berpasangan: satu maju, satu mundur.
- Masjid tidak terlihat dari teras. Dika tidak keluar pagar sebelum baunya hilang.
- Belum ada azan Isya, jadi mereka tidak terlambat karena Dika sikat gigi.
- Teras harus jelas terbaca: pintu rumah, jendela, meja, lampu, pagar. Jangan mirip balkon di episode `satu`.
- Bau digambarkan lewat gerak badan, bukan asap hijau.
- Tidak ada buku di depan Dika dan Rafi. Nabi dan para sahabat tidak digambarkan.
- Di `lines.json` frasa n2 harus enam, sama dengan tabel kartu hadis.

## Storyboard
- 28 Des 2026, atas permintaan pemilik: ditambah ajakan ke masjid (r4) sebelum "Pulangnya makan sambal lagi, yuk!".
- 28 Des 2026: 25 gambar diam dirender dan diperiksa. Belum disetujui pemilik. Gerak di antara gambar-gambar itu belum diperiksa.
- Kartu hadis dipecah menjadi enam frasa supaya teks Arabnya tidak terpotong. Teks, urutan, dan ucapannya tidak berubah.
- Latar baru ada di `teras.py`. Jendelanya berlubang sungguhan, jadi Dika benar-benar berdiri di dalam rumah saat sikat gigi. Sandalnya ada di keset.
- `suara/waktu.json` berisi waktu kata dari take yang dipilih pemilik. Kalau take diganti, gambar, balon, dan subtitle ikut bergeser.

## Gerbang 1
- [x] Setiap klaim punya baris di `kartu-sumber.md`
- [x] Setiap sumber dibuka: edisi, jilid, halaman, dan nomor hadis tertera di halamannya
- [x] Teks Arab dibandingkan dengan halaman Sulthaniyah 1/170 di Shamela
- [x] Rujukan Syafi'i memuat klaimnya; kesimpulan ditandai di K3 dan K7
- [x] Gerakan karakter dicatat (K5, K6)
- [x] Terjemahan ditandai `terjemahan kerja`
- [x] Pertanyaan untuk reviewer ditulis di kartu sumber
- [ ] Pemilik memutuskan apakah reviewer melihat naskah dulu
- [x] Pemilik menyetujui naskah ("lanjut", 28 Des 2026)
- [x] Pemilik menyetujui storyboard ("oke udah cocok, lanjut", 28 Des 2026)
- [x] Pemilik menyetujui perkiraan kredit suara (sekitar 800; terpakai 904)
- [x] Pemilik memilih take: 2B, sisanya A (28 Des 2026)
- [x] Pemilik menyetujui video ("oke enough", 28 Des 2026)
