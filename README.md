# MotionShelf

[![Desktop checks](https://github.com/Steven-flac/MotionShelf/actions/workflows/desktop.yml/badge.svg)](https://github.com/Steven-flac/MotionShelf/actions/workflows/desktop.yml)

Cari referensi motion design dari video publik TikTok dan Instagram atau impor file sendiri. MotionShelf memilih klip yang dekat dengan empat acuan visual, menyaring tutorial, dan memberi peringkat sesuai kata kunci. Analisis berjalan di PC atau Mac melalui browser lokal.

## Instalasi

Gunakan **Python 3.12** dari [python.org](https://www.python.org/downloads/). Pilih versi 64-bit. Sediakan koneksi internet saat instalasi dan beberapa GB ruang kosong untuk aplikasi dan video. FFmpeg disiapkan otomatis.

Unduh ZIP dari tombol **Code** di GitHub dan ekstrak, atau jalankan perintah berikut di Terminal.

```sh
git clone https://github.com/Steven-flac/MotionShelf.git
cd MotionShelf
```

### Windows 11 x64

Buka **Pasang.cmd** satu kali, lalu **Mulai.cmd**. Bila Python tidak ditemukan, pastikan Python Launcher atau Python 3.12 tersedia di PATH. Dari PowerShell, jalankan perintah berikut di folder proyek.

```powershell
.\Pasang.cmd
.\Mulai.cmd
```

### macOS 15 atau lebih baru, Apple Silicon dan Intel

Jalankan perintah berikut di Terminal dari folder proyek. Buka **Mulai.command** untuk pemakaian berikutnya. Jika memakai ZIP, perintah pertama juga memulihkan izin eksekusi.

```sh
chmod +x Pasang.command Mulai.command
./Pasang.command
./Mulai.command
```

Browser akan membuka [MotionShelf lokal](http://127.0.0.1:8765/). Biarkan terminal berjalan. Untuk menutup server pilih **AI lokal → Matikan server lokal**.

## Data dan privasi

- Instalasi membuat lingkungan Python terpisah dan mengunduh sekitar 228 MB model dari Hugging Face. Aplikasi memeriksa SHA-256 setiap berkas.
- Empat pratinjau opsional diambil langsung dari TikTok saat instalasi. Gunakan `Pasang.cmd --no-previews` atau `./Pasang.command --no-previews` untuk melewatinya. Jika pratinjau tidak tersedia, kartu membuka video sumber. Filter gaya tetap aktif.
- Kata kunci pencarian online dikirim ke mesin pencari. Tidak perlu akun TikTok atau Instagram. Gunakan hanya video yang boleh disimpan. Jumlah hasil bergantung pada ketersediaan video publik.
- Video dan riwayat berada di folder `Koleksi`. Git mengabaikan folder ini, cache pratinjau, berkas model besar dan lingkungan Python. Profil visual numerik `models/style.npz` termasuk dalam proyek. Favorit disimpan di browser.
- Untuk memindahkan koleksi, tutup server lalu salin folder `Koleksi` sendiri. Di perangkat baru, jalankan pemasang lagi.

## Pemeriksaan

[GitHub Actions](https://github.com/Steven-flac/MotionShelf/actions) menguji instalasi tanpa pratinjau di Windows dan kedua arsitektur Mac. Tes memeriksa peluncur, server lokal, model visual, filter gaya, deteksi adegan dan ekspor MP4 tanpa audio. Tes tidak memerlukan login media sosial.

Setelah instalasi, jalankan `.venv\Scripts\python.exe -m unittest -v` di Windows atau `.venv/bin/python -m unittest -v` di Mac.

Lihat [Panduan penggunaan](Panduan.md) untuk pencarian, impor, favorit, dan penyimpanan klip.
