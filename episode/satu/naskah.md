# Naskah: "Satu-satu, dong!"

Durasi 43,2 detik, dihitung dari rekaman 28 Des 2026 dengan take pilihan pemilik.

**Latar:** balkon rumah, sore biasa, langit mulai jingga. Bukan Ramadan: tidak ada azan, takjil, atau hiasan Ramadan.
**Pesan:** makanan milik bersama jangan diambil dobel, kecuali temannya mengizinkan.

| Shot | Baris | Suara | Gambar |
|---|---|---|---|
| 1 | d1 | Dika: "Wih Raf, oleh-oleh umrah!" | Piring berisi tiga kurma di atas kotak oleh-oleh. Tangan kanan Dika langsung menyambar dua. Judul besar. |
| 2 | r1 | Rafi: "Satu-satu dong Dik!" | Kamera dekat ke Rafi, telapak tangannya terangkat. |
| 3 | d2 | Dika: "Kan kecil-kecil." | Dika memamerkan dua kurma di telapak tangannya. |
| 4 | r2 | Rafi: "Tapi ini buat berdua." | Rafi melirik piring yang tinggal satu. Dika ikut melihat, lalu mengembalikan satu. |
| 5 | n1 | Narator: "Dalam Sahih al-Bukhari nomor dua ribu empat ratus delapan puluh sembilan, Ibnu Umar radhiyallahu 'anhuma berkata:" | Angka 2-4-8-9 jatuh satu per satu, lalu kartu hadis. |
| 6 | n2 | Narator: "Nabi shallallahu 'alaihi wasallam melarang seseorang menggabungkan dua kurma sekaligus, sampai ia meminta izin teman-temannya." | Empat frasa bergantian. Di bawahnya: keduanya menyimak, tangan Dika yang sudah memegang satu kurma melayang ke kurma kedua, Dika menarik tangannya lagi, Dika menoleh ke Rafi. |
| 7 | n3 | Narator: "Kalau makanannya milik bersama, jangan ambil dobel tanpa izin." | Dika dan Rafi masing-masing makan satu. Di piring tersisa satu. |
| 8 | d3 | Dika: "Raf, yang terakhir boleh buat gue?" | Tangan Dika berhenti sebelum menyentuh piring. |
| 9 | r3 | Rafi: "Boleh." | Rafi mengangguk dan membuka telapak tangannya ke arah piring. |
| 10 | d4 | Dika: "Kita bagi dua aja, deh." | Dika membelah kurmanya dan memberikan separuh ke Rafi. |
| 11 | n4 | Narator: "Wallahu a'lam bishawab." | Keduanya makan bagian masing-masing, langit sore di belakang mereka. Judul besar. |

## Kartu hadis

| Frasa | Arab | Terjemahan kerja |
|---|---|---|
| 1 | «نَهَى النَّبِيُّ ﷺ | Nabi shallallahu 'alaihi wasallam *melarang* |
| 2 | أَنْ يَقْرُنَ الرَّجُلُ | seseorang *menggabungkan* |
| 3 | بَيْنَ التَّمْرَتَيْنِ جَمِيعًا | *dua kurma* sekaligus, |
| 4 | حَتَّى يَسْتَأْذِنَ أَصْحَابَهُ.» | sampai ia *meminta izin* teman-temannya. |

## Catatan adegan
- Jumlah kurma harus cocok di setiap gambar: 3, lalu 1 (Dika memegang 2), 2 (satu dikembalikan), 1 (masing-masing sudah makan satu), 0.
- Dika mengembalikan kurma sebelum menyentuh mulutnya.
- Makan dan mengambil dengan tangan kanan, dari sisi piring yang dekat. Mereka duduk di bangku, tidak bersandar, tanpa alas kaki.
- Tidak ada buku di depan Dika dan Rafi. Ibnu Umar tidak digambarkan.
- Balkon harus jelas terbaca: pagar, pintu ke dalam rumah, atap rumah tetangga di kejauhan.
- Di `lines.json` frasa n2 harus empat, sama dengan tabel kartu hadis.

## Storyboard
- 28 Des 2026: 20 gambar diam dirender, diperiksa, dan disetujui pemilik.
- Setelah rekaman masuk: seluruh gerak diperiksa dari render kasar 10 gambar per detik. Kurma sekarang berpindah halus selama `PINDAH` detik, dan tangan Rafi di shot 10 didekatkan supaya separuh kurma tidak melompat.
- Latar baru ada di `balkon.py`: bangku di depan pagar lantai dua, atap tetangga, tembok dan pintu rumah di kanan layar.
- `suara/waktu.json` berisi waktu kata dari take pilihan (r1 C, sisanya A). Rekamannya tidak ada di repo.
- Suara: "رضي الله عنهما" dalam huruf Arab dibaca narator sebagai "'anhu", dengan atau tanpa harakat. Tulis "radhiyallahu anhumaa" dengan huruf Latin supaya "-ma"-nya terucap. Baris n1 disambung dari dua rekaman di jeda setelah "sembilan,".
- 28 Des 2026, atas permintaan pemilik: Dika dan Rafi saling panggil nama ("Raf" di d1 dan d3, "Dik" di r1). Tiga baris itu direkam ulang, 196 kredit. Judul episode tetap "Satu-satu, dong!".
- Suara: r1 direkam ulang sekali lagi (110 kredit) karena "Dik" terdengar "De". Tanpa koma sebelum "Dik!", huruf k-nya terucap. Balon teksnya tetap memakai koma.
- Suara: "Boleh." sendirian terucap dua kali, jadi dipotong. Kedua ucapannya menjadi take A dan B.
- Letak tiap kurma diatur di `ISI` dalam `adegan.py`. Tangan yang menyentuh sesuatu memakai titik tujuan `W(...)` atau `B(...)`, sikunya dihitung sendiri.
- Kurma dipegang di atas telapak yang menghadap ke atas. Kalau telapak menghadap badan, kurmanya tertutup jari dan gerak makan terlihat seperti menutup mulut.

## Gerbang 1
- [x] Setiap klaim punya baris di `kartu-sumber.md`, termasuk alasan di balik lelucon
- [x] Setiap sumber dibuka: edisi, jilid, halaman, dan nomor hadis tertera di halamannya
- [x] Teks Arab dibandingkan dengan halaman Sulthaniyah 3/139 di Shamela
- [x] Rujukan Syafi'i memuat klaimnya, termasuk syarat dan pengecualian
- [ ] Gerakan karakter: tangan kanan dan makan dari yang dekat sudah dicek (Sahih al-Bukhari 5376); cara duduk belum
- [x] Terjemahan ditandai `terjemahan kerja`
- [x] Pertanyaan untuk reviewer ditulis di kartu sumber
- [ ] Pemilik memutuskan apakah reviewer melihat naskah dulu
- [x] Pemilik menyetujui naskah ("oke boleh, lanjutkan", 28 Des 2026)
- [x] Pemilik menyetujui storyboard ("oke cocok lanjutkan", 28 Des 2026)
- [x] Pemilik menyetujui perkiraan kredit suara, sekitar 680 untuk 22 rekaman. Terpakai 832 kredit: 723 untuk 22 rekaman, 109 untuk memperbaiki "'anhuma" di n1

## Gerbang 2
- [x] Pemilik memilih take (28 Des 2026): r1 memakai C, sisanya A
- [x] Jumlah dan urutan kata di `suara/waktu.json` sama dengan `lines.json`
- [x] `python buat.py satu waktu` dibaca: 43,2 detik, urutan shot benar
- [x] Gerak semua shot diperiksa dari render kasar, teks dari pratinjau dan 6 gambar diam di waktu yang baru
- [x] Pemilik menyetujui render penuh di Mac miliknya (28 Des 2026)

## Hasil render (28 Des 2026)
- Blender 5.2.2 di Mac pemilik, 1295 gambar, 1080x1920, 30 fps, 43,15 detik, -15,7 LUFS, tanpa galat saat dibaca ulang.
- Render kedua hanya detik 37,6-39,85: tangan kiri Rafi menembus lutut di 38,0-39,5, sekarang bertumpu di paha.
- Dibiarkan: separuh kurma melayang sekitar 3 frame saat berpindah tangan (38,8), kurma menembus bibir piring sekitar 3 frame (27,0), kurma hilang di mulut tanpa gerakan menggigit.
- [x] Pemilik menyetujui video ("videonya udah oke, approve", 28 Des 2026)
- [ ] Review ahli fikih sebelum tayang
