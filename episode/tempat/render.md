# Render V4

- Video: `tempat.mp4`
- Durasi: 45,34 detik
- Ukuran: 1080 × 1920
- Frame rate: 30 fps
- Codec: H.264 + AAC
- Audio: sekitar -16,5 LUFS, tanpa musik dan efek suara
- Subtitle: `tempat.srt`
- Status fikih: disetujui setelah review fikih dan review video oleh pemilik proyek, 30 Desember 2026

Render memakai 20 acuan storyboard V4. Blender merender gerakan 3D pada 15 fps dan FFmpeg menggandakan frame untuk ekspor 30 fps. Mihrab dibuat menjorok ke dalam, sajadah imam diperbesar dan dikosongkan, jam dinding menunjukkan sekitar 14.55, dan blok cerita digeser dua petak ke kanan dari garis imam.

## Render ulang V4

Jalankan dari folder episode ini dengan dependensi template, Blender dan FFmpeg di PATH. Gunakan folder hasil baru untuk menghindari frame lama.

1. Jalankan `python waktu.py` untuk mencetak waktu dan menulis subtitle.
2. Jalankan `SAMPEL=8 blender -b --python-exit-code 1 -P adegan.py -- 0 1` untuk merender animasi.
3. Jalankan `python susun.py` untuk memasang teks dan menyusun MP4 di folder hasil.

Rekaman lokal memakai nama seperti `suara/d1.wav`. Jika seluruh rekaman tidak tersedia, video dibuat hening. Urutan, jeda, posisi teks, dan gerakan mengikuti take V4. Periksa ulang bila rekaman berubah.
