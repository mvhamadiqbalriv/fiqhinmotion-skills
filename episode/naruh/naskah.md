# Naskah: "Siapa yang naruh?"

Durasi 48,1 detik (`waktu.py`) dengan take C untuk baris 2 dan 9, take A untuk sisanya; bisa bergeser sedikit setelah pemilik memilih take.

**Latar:** jalan kompleks, pagi, setelah semalam angin kencang. Daun berserakan. Bukan Ramadan: mereka berangkat membeli bubur dan pulang membawa bungkusannya.
**Pesan:** kalau ada yang mengganggu di jalan, singkirkan, walau bukan kita yang menaruh.

| Shot | Baris | Suara | Gambar |
|---|---|---|---|
| 1 | d1 | Dika: "Aduh! Siapa sih yang naruh?" | Kaki Dika tersangkut dahan berduri di tengah jalan, badannya oleng. Judul besar. |
| 2 | r1 | Rafi: "Angin, Dik." | Rafi melihat daun yang berserakan dan pohon di pinggir jalan. |
| 3 | d2 | Dika: "Angin siapa?" | Dika berkacak pinggang, menengok kiri kanan mencari pelaku. |
| 4 | r2 | Rafi: "Udah, pinggirin aja." | Di belakang Dika, Rafi membungkuk meraih pangkal dahan yang tidak berduri. |
| 5 | n1 | Narator: "Dalam Sahih al-Bukhari nomor dua ribu empat ratus tujuh puluh dua, Rasulullah shallallahu 'alaihi wasallam bersabda:" | Angka 2-4-7-2 jatuh satu per satu, lalu kartu hadis. Dika dan Rafi menyimak. |
| 6 | n2 | Narator: "Ketika seorang lelaki berjalan di sebuah jalan, ia menemukan dahan berduri, lalu mengambilnya. Maka Allah menerima amalnya, lalu mengampuninya." | Enam frasa bergantian. Di bawahnya: Rafi berdiri memegang pangkal dahan, lalu mengangkatnya, Rafi menaruhnya di rumput bawah pohon, jalannya bersih. |
| 7 | n3 | Narator: "Ada yang mengganggu di jalan? Singkirkan, walau bukan kita yang menaruh." | Dika menengok jalan yang sudah bersih, lalu mereka lanjut berjalan. |
| 8 | r3 | Rafi: "Dik, dahannya udah nggak ada." | Pulang, arah sebaliknya, Rafi membawa bungkusan bubur. Dika melangkah tinggi sekali di tempat yang tadi, padahal jalannya kosong. |
| 9 | d3 | Dika: "Jaga-jaga, Raf. Takut ada dahan yang terbang lagi." | Dika masih mengangkat satu kaki dengan wajah serius, lalu menengadah ke pohon. |
| 10 | n4 | Narator: "Wallahu a'lam bishawab." | Dika melihat ranting kecil di depan, lalu meminggirkannya sendiri. Rafi menunggu. Judul besar. |

## Kartu hadis

| Frasa | Arab | Terjemahan kerja |
|---|---|---|
| 1 | «بَيْنَمَا رَجُلٌ | Ketika *seorang lelaki* |
| 2 | يَمْشِي بِطَرِيقٍ، | *berjalan* di sebuah jalan, |
| 3 | وَجَدَ غُصْنَ شَوْكٍ | ia menemukan *dahan berduri,* |
| 4 | فَأَخَذَهُ، | lalu *mengambilnya.* |
| 5 | فَشَكَرَ اللهُ لَهُ | Maka Allah *menerima* amalnya, |
| 6 | فَغَفَرَ لَهُ.» | lalu *mengampuninya.* |

## Catatan adegan
- Lelaki dalam hadis tidak digambarkan. Rafi hanya menyelesaikan kejadian di ceritanya sendiri.
- Dahan dipegang di pangkal yang tidak berduri, lalu ditaruh di rumput bawah pohon, bukan di selokan, halaman orang, atau trotoar.
- Dika memakai sepatu dan kakinya tidak terluka. Dia tersangkut, tidak jatuh.
- Arah berangkat dan pulang harus berlawanan di layar. Pohon yang sama menandai tempat dahan tadi.
- Jalan harus jelas terbaca sebagai jalan kompleks: aspal, rumput pinggir jalan, pagar rumah, pohon. Tidak ada kendaraan yang lewat.
- Tidak ada buku di depan Dika dan Rafi.
- Di `lines.json` frasa n2 harus enam, sama dengan tabel kartu hadis.

## Storyboard
- 28 Des 2026: 22 gambar diam dirender dan diperiksa. Belum disetujui pemilik. Gerak di antara gambar-gambar itu belum diperiksa.
- Kartu hadis dipecah menjadi enam frasa, karena dua frasa Arab pertama terlalu lebar dan terpotong di kartu. Teks, urutan, dan suaranya tidak berubah.
- Latar baru ada di `jalan.py`. Dahannya dari pohon bugenvil, supaya durinya masuk akal dan warnanya terbaca.
- Selama kartu hadis, Rafi berdiri memegang pangkal dahan. Dahan diangkat tepat di frasa "lalu mengambilnya".
- `suara/waktu.json` berisi waktu kata dari take C (baris 2 dan 9) dan take A (sisanya), sementara sampai pemilik memilih take. Batas kata di dalam nomor hadis diperkirakan dari panjang katanya.

## Gerbang 1
- [x] Setiap klaim punya baris di `kartu-sumber.md`
- [x] Setiap sumber dibuka: edisi, jilid, halaman, dan nomor hadis tertera di halamannya
- [x] Teks Arab dibandingkan dengan halaman Sulthaniyah 3/135 di Shamela
- [x] Rujukan Syafi'i memuat klaimnya; K4 ditandai sebagai kesimpulan
- [x] Gerakan karakter dicatat (K5)
- [x] Terjemahan ditandai `terjemahan kerja`
- [x] Pertanyaan untuk reviewer ditulis di kartu sumber
- [ ] Pemilik memutuskan apakah reviewer melihat naskah dulu
- [x] Pemilik menyetujui naskah ("lanjutt", 28 Des 2026)
- [x] Pemilik menyetujui storyboard ("lanjut rekam", 28 Des 2026)
- [x] Pemilik menyetujui perkiraan kredit suara, sekitar 700 untuk 20 rekaman ("lanjut rekam", 28 Des 2026; terpakai 710, lalu 252 untuk rekam ulang baris 2 dan 9)
- [ ] Pemilik memilih take
