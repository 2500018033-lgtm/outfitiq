# OUTFITIQ — Intelligent Outfit Recommendation System

Aplikasi sistem pakar rekomendasi kombinasi outfit berbasis Python, Streamlit, Pandas, SQLite, Forward Chaining, dan Rule-Based Scoring.

## Menjalankan aplikasi di Windows

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Jika PowerShell memblokir aktivasi virtual environment, gunakan Command Prompt dan jalankan `venv\Scripts\activate.bat`, atau ubah execution policy untuk CurrentUser sesuai kebutuhan.

## Gambar pakaian otomatis

- Dataset awal berisi 46 item pakaian.
- Setiap item memiliki ilustrasi katalog lokal yang dibuat otomatis berdasarkan kategori dan warna pakaian.
- Gambar tersedia di `assets/generated/` dan tetap tampil tanpa koneksi internet.
- Ilustrasi otomatis merupakan visual representatif, bukan foto produk asli. Pengguna dapat menggantinya melalui menu **Manajemen Pakaian** dengan mengunggah foto sendiri atau memasukkan URL gambar.
- Foto yang diunggah akan digunakan menggantikan ilustrasi otomatis pada rekomendasi.

## Fitur

- Dashboard ringkasan data
- Rekomendasi kombinasi outfit
- Proses inferensi Forward Chaining
- Rule-Based Scoring berbobot
- Knowledge Base aturan dan data pakaian
- CRUD Manajemen Pakaian
- Riwayat rekomendasi
- Analisis harmoni warna

## Catatan

Database SQLite dibuat/diperbarui otomatis ketika aplikasi pertama kali dijalankan. Jangan menghapus `database/outfit_database.db` jika ingin mempertahankan data yang sudah dimasukkan.


## AI Outfit Scanner - aturan acara dan rekomendasi

Scanner memeriksa atribut yang dikonfirmasi pengguna (jenis atasan, lengan, outer, bawahan, alas kaki, formalitas, dan dress code). Jika tidak sesuai, sistem menampilkan alasan dan alternatif dari katalog pakaian beserta ilustrasi/gambar katalog. Foto kamera/unggahan pada versi ini belum diproses oleh model computer vision untuk mengenali pakaian secara otomatis.


### Foto katalog produk

Aplikasi memprioritaskan foto katalog lokal untuk item yang memiliki pasangan foto di `assets/catalog/`. Jika item belum memiliki foto produk, aplikasi menggunakan ilustrasi kategori sebagai fallback. Untuk menambahkan foto produk yang tepat, buka **Manajemen Pakaian** dan unggah foto produk yang jelas (disarankan sisi depan, latar bersih, minimal 900 px). Foto yang diunggah akan diprioritaskan di atas foto katalog bawaan.


## Impor foto produk asli secara massal

Buka menu **Manajemen Pakaian** → **Impor foto produk asli secara massal**.

1. Unduh template `foto_produk.csv` dari tombol pada halaman (atau gunakan file di folder `data`).
2. Isi kolom `url_gambar` untuk setiap `id_pakaian` dengan URL langsung gambar produk asli (HTTP/HTTPS).
3. Simpan CSV dengan format CSV UTF-8.
4. Unggah CSV pada panel yang sama, lalu klik **Simpan semua URL foto ke katalog**.

Baris yang URL-nya kosong akan dilewati. ID pakaian harus sama dengan ID di database. Foto asli dari URL/unggahan ditampilkan di katalog dan rekomendasi; item tanpa foto asli memakai placeholder netral, bukan ilustrasi AI.

Catatan: template ini adalah pemetaan URL, bukan kumpulan foto. URL gambar harus diisi dengan tautan gambar yang bisa diakses publik. Sebagian toko memblokir hotlink; gunakan sumber yang mengizinkan embed atau unggah foto produk.


## Live Camera Scanner (fitur tambahan)

1. Instal dependensi: `pip install -r requirements.txt`.
2. Jalankan aplikasi: `streamlit run app.py`.
3. Buka menu **AI Outfit Scanner** lalu tab **Live Camera Scanner**.
4. Pilih acara, klik **Muat model AI**, lalu klik **START** pada panel kamera dan izinkan akses kamera.
5. Deteksi kategori pakaian diumumkan otomatis menggunakan suara browser berbahasa Indonesia.

Model deteksi diunduh dari Hugging Face saat pertama kali digunakan sehingga memerlukan internet. Proses inferensi berjalan lokal setelah model terunduh. Hasil model bersifat perkiraan dan kategori visual tidak cukup untuk menilai kesopanan, panjang pakaian, transparansi, atau kepatuhan terhadap aturan kampus. Fitur ini mengenali kategori umum (atasan, bawahan, dress, outer, sepatu, tas, aksesori, dan penutup kepala/topi), bukan merek atau detail busana.

**Catatan instalasi Windows:** jika instalasi `torch` gagal pada versi Python yang terlalu baru, gunakan Python 3.11 atau 3.12, buat ulang virtual environment, lalu instal ulang `requirements.txt`.
