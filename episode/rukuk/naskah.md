# Naskah: "Buruan, udah rukuk!"

Durasi 43 detik, dihitung dari rekaman 28 Des 2026 dengan take pilihan pemilik.

**Latar:** serambi masjid, menjelang malam, salat Magrib. Jamaah terlihat sebentar saat rukuk (orang biasa, dari samping belakang); imam tidak ditampilkan.
**Pesan:** datang ke salat dengan tenang; yang tertinggal bisa disempurnakan.

| Shot | Detik | Baris | Suara | Gambar |
|---|---|---|---|---|
| 1 | 0-1 | d1 | Dika: "Buruan Raf, ..." | Dika lari di halaman, satu sandal terlempar. Judul besar. |
| 1b | 1-3 | d1 | Dika: "... udah rukuk!" (suara dari luar) | Di dalam masjid, satu saf jamaah sedang rukuk. |
| 2 | 3-5 | r1 | Rafi: "Jalan aja, Dik." | Rafi berjalan santai dari belakang, suaranya pelan. |
| 3 | 5-7 | d2 | Dika: "Nanti ketinggalan!" | Dika lari di tempat, menunjuk ke dalam masjid. |
| 4 | 7-10 | r2 | Rafi: "Yang ketinggalan, nanti disempurnain." | Rafi mengangkat telapak tangan. Dika berhenti. |
| 5 | 10-17 | n1 | Narator: "Dalam Sahih al-Bukhari nomor enam ratus tiga puluh enam, Rasulullah shallallahu 'alaihi wasallam bersabda:" | Buku terbuka, angka 6-3-6 jatuh satu per satu, lalu kartu hadis. |
| 6 | 18-31 | n2 | Narator: "Jika kalian mendengar iqamah, berjalanlah menuju salat, hendaklah tenang dan berwibawa, dan jangan terburu-buru. Yang kalian dapati, salatlah, dan yang terlewat, sempurnakanlah." | Enam frasa bergantian. Di bawahnya: Dika menoleh saat iqamah, keduanya berjalan, Dika merapikan kufi, Dika mau lari lalu menahan diri, keduanya melangkah tenang. |
| 7 | 31-35 | n3 | Narator: "Datang dengan tenang, sempurnakan yang tertinggal." | Dika merapikan sandalnya, lalu berjalan di samping Rafi. |
| 8 | 35-37 | d3 | Dika: "Begini?" | Dika melangkah sangat pelan dan serius. Rafi sudah di depan pintu. |
| 9 | 37-40 | r3 | Rafi: "Nggak selambat itu juga." | Rafi menoleh dan menunggu. Dika kembali ke langkah biasa. |
| 10 | 40-42 | n4 | Narator: "Wallahu a'lam bishawab." | Keduanya berjalan masuk berdampingan. Judul besar. |

## Kartu hadis

| Frasa | Arab | Terjemahan kerja |
|---|---|---|
| 1 | «إِذَا سَمِعْتُمُ الْإِقَامَةَ | Jika kalian mendengar *iqamah,* |
| 2 | فَامْشُوا إِلَى الصَّلَاةِ، | *berjalanlah* menuju salat, |
| 3 | وَعَلَيْكُمْ بِالسَّكِينَةِ وَالْوَقَارِ، | hendaklah *tenang* dan berwibawa, |
| 4 | وَلَا تُسْرِعُوا، | dan *jangan terburu-buru.* |
| 5 | فَمَا أَدْرَكْتُمْ فَصَلُّوا، | Yang kalian dapati, *salatlah,* |
| 6 | وَمَا فَاتَكُمْ فَأَتِمُّوا» | dan yang terlewat, *sempurnakanlah.* |

## Catatan adegan
- Cerita ini salat Magrib. Jangan menampilkan mimbar atau tanda salat Jumat, karena hukum bergegas untuk Jumat berbeda (lihat kartu sumber).
- Dika di penutup terlihat serius belajar tenang, bukan bercanda. Al-Majmu' 4/206 menyebut sunnahnya tidak bermain-main saat berjalan ke salat.
- Nomor hadisnya tiga digit. `kata_angka` di `episode.json` menjadi `[4, 6, 8]` dan kata "Rasulullah" ada di urutan 9. Posisi angka di `susun.py` ikut diubah.

## Storyboard
- Revisi 1 (28 Des 2026) atas permintaan pemilik: batas suci diperjelas, ada adegan jamaah rukuk, dan buku di depan Dika dan Rafi dihapus. 18 gambar diam sudah dirender dan diperiksa. Pemilik belum menyetujuinya.
- `suara/waktu.json` berisi waktu tiap kata dari rekaman yang dipilih. Jeda diperiksa lagi dari sinyal suaranya.
- Batas suci ada di tepi serambi. Di halaman mereka memakai sandal; di serambi harus tanpa alas kaki.
- Revisi 2 (28 Des 2026) atas permintaan pemilik: arah jalan harus jelas masuk ke masjid. Kalau masjid di belakang gambar, badan mereka membelakangi kamera atau menyamping ke arah pintu. Kalau mereka menghadap kamera, latarnya gerbang dan jalan (`DEPAN` di `adegan.py`, `gerbang()` di `serambi.py`).
- Revisi 3 dan 4 (28 Des 2026) atas permintaan pemilik: di balik lengkung masjid terlihat jamaah dari kejauhan, bukan pemandangan. Dari arah pintu masuk mereka membelakangi kamera (kiblat di depan), dengan orang, baju, karpet, dan jendela yang sama seperti shot 1b. Mereka rukuk di shot 1-4 dan duduk tahiyat di shot 7 dan 10.
- Revisi 5 (28 Des 2026) atas permintaan pemilik: tangan di frasa "Yang kalian dapati, salatlah" dulu saling menembus dan tidak jelas maksudnya. Sekarang sedekap, tangan kanan di atas pergelangan kiri.
- 28 Des 2026, atas permintaan pemilik: baris d1 menjadi "Buruan Raf, udah rukuk!" dan direkam ulang (45 kredit). Judul episode tetap "Buruan, udah rukuk!".
- Setelah render pertama (28 Des 2026): tangan saat menyimak (shot rasul dan frasa pertama hadis) diganti ke `simak_kanan` dan `simak_kiri` karena jarinya menyatu, dan jarak Dika-Rafi di shot 8 dilebarkan supaya tangan Dika tidak lewat di depan bahu Rafi.
- Beda dari tabel shot: di shot 8 Rafi berdiri di samping Dika, bukan di depan pintu.
- Latar `serambi.py` dibuat baru karena latar "Sandal gue mana?" tidak ada di repo. Sepatu Dika diganti sandal.

## Gerbang 1
- [x] Setiap klaim punya baris di `kartu-sumber.md`, termasuk alasan di balik lelucon
- [x] Setiap sumber dibuka: edisi, jilid, halaman, dan nomor hadis tertera di halamannya
- [x] Teks Arab dibandingkan dengan halaman Sulthaniyah 1/129 di Shamela
- [x] Rujukan Syafi'i memuat klaimnya, termasuk syarat dan pengecualian
- [x] Gerakan karakter ikut dicek
- [x] Terjemahan ditandai `terjemahan kerja`
- [x] Pertanyaan untuk reviewer ditulis di kartu sumber
- [x] Pemilik memilih lanjut rekam tanpa menunggu reviewer ("oke approve lanjutkan", 28 Des 2026). Review fikih tetap wajib sebelum tayang
- [x] Pemilik menyetujui naskah dan storyboard (28 Des 2026)
- [x] Pemilik menyetujui perkiraan kredit suara, sekitar 660. Terpakai 604 kredit untuk 20 rekaman, lalu 45 kredit untuk rekam ulang d1

## Gerbang 2
- [x] Pemilik memilih take (28 Des 2026): baris 5 (`n1`) memakai B, sisanya A
- [x] Jumlah dan urutan kata di `suara/waktu.json` sama dengan `lines.json`
- [x] `python buat.py rukuk waktu` dibaca: 43,4 detik, urutan shot benar
- [x] Gambar diam tiap shot dan tiap balon diperiksa di waktu yang baru (37 gambar). Transisi 3D belum diperiksa per gambar
- [x] Pemilik melihat pratinjau dan menyetujui render penuh di Mac miliknya (28 Des 2026)
