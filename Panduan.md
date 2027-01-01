# MotionShelf

Buka **Mulai.cmd** di Windows atau **Mulai.command** di macOS. Aplikasi membuka [MotionShelf](http://127.0.0.1:8765/) di browser PC ini. Biarkan jendela terminal terbuka selama memproses video. Untuk keluar setelah proses selesai, klik **AI lokal** lalu **Matikan server lokal**, atau tekan Ctrl+C di terminal.

## Mulai dalam satu menit

1. Lihat **Acuan gaya** di beranda. Jika pemasang berhasil mengambil empat video dari TikTok, pratinjau tersedia secara lokal tanpa suara. Jika tidak, kartu mengarah ke tautan sumber. Klik kartu untuk memutar atau membuka sumbernya. Gunakan pengaturan pengurangan gerak di perangkat untuk menonaktifkan animasi halaman dan pemutaran otomatis saat kursor melewati kartu.
2. Untuk mencari di internet, ketik **Motion Graphics ai** atau kata kunci lain. Pilih TikTok, Instagram, atau keduanya. Target default adalah **50 video total**. Klik **Cari video**.
3. Untuk topik khusus, coba **referensi motion bunga**. Jika perlu, buka **Fokus otomatis** dan tulis objek yang ingin dikenali, misalnya “kelopak bunga mekar”. Istilah Inggris seperti “blooming flower” juga bisa dipakai.
4. Buka klip untuk memeriksa gerakan. **Putar momen fokus** memutar ulang mulai sekitar satu detik sebelum frame pilihan. Grafik batang membandingkan kemiripan antarframe dalam klip tersebut. Batang tertinggi tidak menunjukkan persentase akurasi.
5. Jeda di frame yang menarik dan klik **Simpan frame aktif**. **Unduh klip** menyimpan salinan MP4. Tombol **Sumber** membuka unggahan asli jika tersedia.

## Koleksi lokal

- **Koleksi** menampilkan klip yang lolos penyaringan gaya. Penyaringan juga berlaku untuk Favorit, impor, dan riwayat. File dari sesi lama tetap ada di disk. Masukkan topik baru dan klik **Cari di koleksi** untuk memberi peringkat ulang dengan AI tanpa mengunduh sumber lagi. Gambar sampul tetap mengikuti analisis pertama. Grafik dan momen fokus di pemutar mengikuti pencarian baru.
- **Riwayat sesi** tersedia di halaman Koleksi. Untuk melihat proses aktif setelah memuat ulang, pilih **Lihat proses** di halaman Jelajahi.
- Ikon penanda menyimpan **Favorit** di browser yang dipakai. Daftar favorit bisa hilang jika data situs dibersihkan. File klip tetap ada di disk.
- **Impor video** menerima tautan langsung HTTPS TikTok atau Reel Instagram, satu per baris, serta file MP4, MOV, M4V, MKV, dan WebM. Batas 50 masukan per sesi, 5 menit per video, dan 300 MB per file lokal. Unduhan publik dibatasi hingga 200 MB per video.
- **Buka folder** menampilkan folder hasil. Setiap sesi menyimpan video sumber, berkas hasil.json berisi metadata dan waktu dalam detik, serta subfolder berisi MP4, JPG dan index.npz untuk pencarian visual lokal. Klip dan unduhan internet disimpan tanpa audio. Salinan file sumber yang kamu impor dari PC tetap utuh.
- Sediakan beberapa GB kosong saat memproses banyak video. Untuk menghapus satu sesi, tutup aplikasi, lalu pindahkan folder sesi terkait dari Koleksi. File impor yang belum sempat diproses dapat tertinggal di Koleksi/impor.

## Cara kerja dan keterbatasan

Pencarian menggunakan [DDGS](https://pypi.org/project/ddgs/) untuk menemukan tautan TikTok dan Instagram dari indeks web publik. Hasil bisa berbeda dari tab pencarian di aplikasi masing-masing. Aplikasi tidak memakai akun atau cookie browser. Jumlah hasil bisa kurang jika indeks terbatas, video duplikat, dibatasi platform, dihapus, atau perlu login. Gunakan hanya konten yang boleh kamu unduh dan simpan. Jika hasil terbatas, coba variasi kata kunci atau impor video sendiri.

Kata kunci pencarian online dikirim ke mesin pencari. [yt-dlp](https://github.com/yt-dlp/yt-dlp) dan FFmpeg mengambil trek visual dari tautan yang dapat diakses. Analisis dan pencarian ulang dilakukan secara lokal. Jika kamu mengatur variabel lingkungan SERPER_API_KEY, pencarian memakai Serper dan dapat menghabiskan kuota layanan tersebut. Biarkan kosong untuk pencarian bawaan.

Aplikasi mendeteksi peralihan gambar dari perubahan warna dan piksel sekitar 8 kali per detik. Pengambilan gambar panjang dipecah lagi menjadi klip pendek sekitar 5–8,5 detik. Model [CLIP visual](https://huggingface.co/Xenova/clip-vit-base-patch32) dan [teks multibahasa](https://huggingface.co/sentence-transformers/clip-ViT-B-32-multilingual-v1) membandingkan sekitar 3 frame per detik dengan permintaan. Peringkat menggabungkan kemiripan, perubahan menuju bentuk yang dicari, dan intensitas gerak. Label “Bentuk muncul” adalah perkiraan. Kamera yang bergerak atau objek statis dapat menyesatkan model. Transisi cepat bisa terlewat. Aplikasi membandingkan frame dengan empat video acuan dan sampel rekaman proses editing. Video yang terindikasi tutorial disisihkan sebelum pemilihan adegan. Klip baru disimpan jika lolos pemeriksaan gaya dan frame sampulnya memiliki detail yang cukup. Filter bisa melewatkan karya yang sesuai atau menerima adegan yang kurang relevan. Jumlah video yang dianalisis bisa lebih banyak dari jumlah yang tampil.

## Pemasangan ulang

Ikuti [petunjuk instalasi Windows dan macOS](README.md).
