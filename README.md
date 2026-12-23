🍽️ Food Delivery Dashboard

Aplikasi desktop pemesanan makanan berbasis Python, CustomTkinter, dan MySQL yang dibangun dengan konsep Object-Oriented Programming (OOP). Aplikasi ini dibuat sebagai laporan praktikum Program Studi Teknik Informatika, Sekolah Tinggi Teknologi Bontang.

Tampilkan Gambar Tampilkan Gambar Tampilkan Gambar Tampilkan Gambar Tampilkan Gambar

Dashboard Food Delivery

📑 Daftar Isi
Latar Belakang dan Tujuan
Fitur Aplikasi
Teknologi yang Digunakan
Struktur Proyek
Arsitektur dan Rancangan Class
Penerapan Konsep OOP
Perancangan Database
Instalasi dan Menjalankan Aplikasi
Hasil Tampilan Aplikasi
Pengujian Fitur
Kendala dan Solusi
Kesimpulan dan Pengembangan Lanjutan
Penulis
1. Latar Belakang dan Tujuan

Pemesanan makanan secara daring membutuhkan aplikasi yang mampu menampilkan menu, mengelola keranjang pesanan, memproses pembayaran, dan mencatat riwayat transaksi. Proyek ini membangun versi desktop dari aplikasi tersebut dengan tampilan dashboard modern yang terhubung langsung ke database MySQL.

Tujuan pengembangan:

Membangun aplikasi desktop berbasis Python dengan antarmuka grafis modern menggunakan CustomTkinter.
Menerapkan lima konsep OOP: class dan object, encapsulation, inheritance, polymorphism, dan abstraction.
Menghubungkan aplikasi dengan MySQL menggunakan mysql-connector-python, termasuk transaksi database.
Merancang database relasional lengkap dengan primary key dan foreign key.
Menguji seluruh fitur utama: login, pencarian, keranjang, checkout, riwayat pesanan, restoran favorit, laporan keuangan, dan pengaturan.
2. Fitur Aplikasi
No	Fitur	Keterangan
1	Login dan Logout	Autentikasi pengguna dari tabel users; kata sandi disimpan sebagai hash SHA-256.
2	Dashboard	Menampilkan kategori makanan, Top meals this week, dan restoran favorit (dapat digeser dengan tombol panah).
3	Pencarian	Mencari makanan dan restoran berdasarkan nama.
4	Kategori	Klik kategori untuk melihat daftar makanan di dalamnya.
5	Keranjang (My Order)	Tambah makanan, ubah jumlah (+/−), hapus item, total otomatis, serta edit alamat dan catatan pesanan.
6	Checkout	Menyimpan pesanan dan item pesanan ke database dalam satu transaksi, menambah jumlah terjual, dan memotong saldo kartu.
7	Orders	Riwayat pesanan, filter status, serta perubahan status Pending menjadi Delivered atau Cancelled (pembatalan mengembalikan saldo).
8	Restaurants	Daftar seluruh restoran dengan tombol favorit dan filter Favorites only.
9	Finance	Total pengeluaran, jumlah pesanan, rata-rata pesanan, dan grafik batang harian (7 hari) atau bulanan (6 bulan).
10	Settings	Ubah nama, alamat bawaan, catatan bawaan, dan uji koneksi database.
11	Gambar placeholder otomatis	Gambar dibuat otomatis dengan Pillow; foto asli cukup ditaruh di assets/images/ dengan nama yang sama.
3. Teknologi yang Digunakan
Teknologi	Fungsi
Python 3.10 atau lebih baru	Bahasa pemrograman (dijalankan dengan Python 3.14.7 di Windows)
CustomTkinter	Antarmuka grafis modern (komponen bersudut membulat)
mysql-connector-python	Koneksi dan query ke MySQL
Pillow	Pembuatan dan pemrosesan gambar
MySQL (XAMPP)	Database relasional
Visual Studio Code	Editor kode
4. Struktur Proyek
Laporan-aplikasi/
├── main.py                 # FoodDeliveryApp: login, navigasi, checkout
├── database.py             # Database, DatabaseError, skema, data contoh
├── models.py               # Entity, User, Category, Restaurant, Food, OrderItem, Order, Cart
├── managers.py             # UserManager, FoodManager, RestaurantManager, OrderManager
├── components.py           # Sidebar, TopBar, CartPanel, kartu, LoginFrame, BarChart
├── theme.py                # Warna, font, helper, ImageStore
├── requirements.txt
├── views/
│   ├── __init__.py
│   ├── base_view.py        # BaseView (kelas abstrak)
│   ├── dashboard_view.py
│   ├── orders_view.py
│   ├── restaurants_view.py
│   ├── finance_view.py
│   └── settings_view.py
├── database/
│   └── food_delivery.sql   # skrip SQL opsional
├── assets/images/          # dibuat otomatis (placeholder)
└── docs/images/            # screenshot dan diagram untuk README

Catatan: folder views/ wajib ada karena main.py mengimpor seluruh halaman dari folder tersebut.

5. Arsitektur dan Rancangan Class

Aplikasi dibagi menjadi lima lapisan. Setiap lapisan hanya berhubungan dengan lapisan di bawahnya sehingga tanggung jawab tiap bagian jelas.

Arsitektur berlapis

Hierarki class yang digunakan:

Hierarki class

Class	Berkas	Peran
Database, DatabaseError	database.py	Koneksi MySQL, eksekusi query, transaksi, pembuatan skema, dan data contoh.
Entity, NamedEntity, RatedEntity	models.py	Class induk model (id, nama, gambar, rating beserta validasinya).
User, Category, Restaurant, Food, OrderItem, Order	models.py	Representasi objek data dari database.
Cart	models.py	Keranjang pesanan dengan pola Observer.
UserManager, FoodManager, RestaurantManager, OrderManager	managers.py	Logika bisnis dan query: login, pencarian, favorit, checkout, status, laporan.
BaseView + 5 view	views/	Halaman Dashboard, Orders, Restaurants, Finance, Settings.
Sidebar, TopBar, CartPanel, LoginFrame	components.py	Komponen antarmuka yang dipakai ulang.
FoodDeliveryApp	main.py	Class utama yang merakit seluruh bagian aplikasi.
6. Penerapan Konsep OOP
Konsep	Penerapan pada program	Berkas
Class dan Object	Setiap makanan, restoran, pengguna, dan pesanan dibuat sebagai objek dari class model. Manager dan Database diinstansiasi pada main.py.	models.py, main.py
Encapsulation	Koneksi pada Database serta atribut name, price, rating, quantity, status, dan balance bersifat private dan diakses melalui property yang memvalidasi nilai.	database.py, models.py
Inheritance	Restaurant dan Food mewarisi RatedEntity → NamedEntity → Entity. Semua manager mewarisi BaseManager, semua halaman mewarisi BaseView.	models.py, managers.py, views/
Polymorphism	Method describe() dan to_dict() menghasilkan keluaran berbeda pada tiap class model. render() dan refresh() dipanggil pada semua jenis view tanpa memeriksa jenisnya.	models.py, main.py
Abstraction	Entity dan BaseView adalah class abstrak (ABC) dengan abstract method yang wajib diimplementasikan subclass.	models.py, views/base_view.py

Pola desain tambahan: Cart menerapkan pola Observer — setiap isi keranjang berubah, panel My Order diperbarui otomatis. Setiap pemanggilan database pada tampilan dibungkus decorator guarded sehingga kesalahan ditampilkan sebagai kotak dialog tanpa menghentikan aplikasi.

7. Perancangan Database

Database food_delivery terdiri atas tujuh tabel yang berelasi melalui foreign key.

ERD

Tabel	Atribut utama	Keterangan
users	id (PK), username, password, full_name, address, note, card_number, card_expiry, balance, avatar	Data pengguna dan kartu pembayaran
categories	id (PK), name, image	Kategori makanan
restaurants	id (PK), category_id (FK), name, address, description, rating, image	Data restoran
foods	id (PK), category_id (FK), restaurant_id (FK), name, price, rating, image, sold	Data makanan; sold menentukan Top meals
orders	id (PK), user_id (FK), order_time, address, note, total, status	Status: Pending, Delivered, Cancelled
order_items	id (PK), order_id (FK), food_id (FK), quantity, price	Rincian item pesanan
favorites	user_id (PK, FK), restaurant_id (PK, FK)	Restoran favorit pengguna

Aplikasi membuat database, tabel, dan data contoh secara otomatis saat pertama kali dijalankan (1 pengguna, 4 kategori, 6 restoran, 10 makanan, 3 favorit, dan 7 pesanan). Skrip SQL manual tersedia di database/food_delivery.sql.

Alur Checkout (transaksi)
Kunci baris saldo pengguna (SELECT ... FOR UPDATE) dan periksa saldo.
Simpan data pesanan ke tabel orders.
Simpan setiap item ke order_items dan tambah kolom sold pada foods.
Potong saldo kartu pengguna.
Jika ada kegagalan di langkah mana pun, seluruh perubahan di-rollback.
8. Instalasi dan Menjalankan Aplikasi
Prasyarat
Windows dengan Python 3.10 atau lebih baru
Visual Studio Code
XAMPP (modul MySQL)
Git (opsional)
Langkah-langkah
powershell
# 1. Ambil kode
git clone https://github.com/isahabbas82-bot/Laporan-aplikasi.git
cd Laporan-aplikasi

# 2. Buat dan aktifkan virtual environment
python -m venv venv
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
venv\Scripts\activate

# 3. Pasang library
python -m pip install -r requirements.txt

# 4. Nyalakan MySQL di XAMPP Control Panel (tombol Start), lalu jalankan
python main.py
Konfigurasi MySQL

Parameter koneksi dibaca dari environment variable sehingga kata sandi tidak ditulis di dalam kode. Nilai bawaan cocok untuk XAMPP.

Variabel	Bawaan
DB_HOST	localhost
DB_PORT	3306
DB_USER	root
DB_PASSWORD	(kosong)
DB_NAME	food_delivery

Contoh mengatur kata sandi di Windows:

powershell
setx DB_PASSWORD "kata_sandi_anda"

Tutup dan buka kembali VS Code setelah menjalankan setx.

Akun demo
Username	Password
james	james123
9. Hasil Tampilan Aplikasi
Halaman login

Login

Dashboard

Sidebar dengan profil dan menu, kategori, Top meals this week, restoran favorit, serta panel My Order.

Dashboard

Keranjang pesanan

Klik kartu makanan untuk menambahkannya ke panel My Order.

Keranjang

Pencarian

Pencarian

Orders

Orders

Restaurants

Restaurants

Finance

Finance

Settings

Settings

10. Pengujian Fitur
No	Fitur	Langkah pengujian	Hasil yang diharapkan	Hasil
1	Login gagal	Memasukkan kata sandi yang salah	Muncul pesan username atau password salah	✅ Berhasil
2	Login berhasil	Login dengan james / james123	Masuk ke Dashboard, sidebar menampilkan Hello James	✅ Berhasil
3	Dashboard	Membuka Dashboard	Kategori, Top meals, dan restoran favorit tampil dari database	✅ Berhasil
4	Klik kategori	Klik kartu kategori Burger	Daftar makanan tampil; tombol Back kembali ke Dashboard	✅ Berhasil
5	Search	Mengetik burger pada kolom pencarian	Makanan dan restoran yang sesuai tampil	✅ Berhasil
6	Tambah ke pesanan	Klik kartu makanan	Item masuk ke My Order, total terhitung otomatis	✅ Berhasil
7	Ubah jumlah dan hapus	Tombol +, −, dan hapus	Jumlah dan total berubah; jumlah 1 lalu dikurangi menghapus item	✅ Berhasil
8	Checkout	Tekan Checkout dan pilih Yes	Pesanan tersimpan, keranjang kosong, saldo berkurang	✅ Berhasil
9	Riwayat pesanan	Buka Orders dan pilih filter status	Daftar sesuai status	✅ Berhasil
10	Ubah status	Mark Delivered atau Cancel Order	Status berubah; pembatalan mengembalikan saldo; status akhir tidak dapat diubah	✅ Berhasil
11	Restoran favorit	Tekan ikon hati dan aktifkan Favorites only	Status favorit tersimpan di tabel favorites	✅ Berhasil
12	Finance	Buka Finance, pilih Daily atau Monthly	Ringkasan dan grafik sesuai data pesanan	✅ Berhasil
13	Settings	Ubah nama lalu Save changes	Nama tersimpan di database dan tampil di sidebar	✅ Berhasil
14	Logout	Tekan Logout dan pilih Yes	Kembali ke halaman login	✅ Berhasil
11. Kendala dan Solusi
Kendala	Penyebab	Solusi
running scripts is disabled on this system saat venv\Scripts\activate	Kebijakan eksekusi PowerShell memblokir skrip aktivasi	Jalankan Set-ExecutionPolicy -Scope CurrentUser RemoteSigned, lalu ulangi aktivasi
pip is not recognized	Virtual environment belum aktif	Aktifkan venv atau gunakan python -m pip install -r requirements.txt
Gagal terhubung ke MySQL	MySQL belum dinyalakan atau kata sandi tidak sesuai	Tekan Start pada MySQL di XAMPP dan periksa DB_USER serta DB_PASSWORD
ModuleNotFoundError: views	Folder views/ belum ikut terunggah	Pastikan seluruh folder views/ ada di repositori
12. Kesimpulan dan Pengembangan Lanjutan

Kesimpulan

Aplikasi desktop Food Delivery Dashboard berhasil dibangun dengan Python dan CustomTkinter dengan tampilan modern yang menyesuaikan ukuran jendela (minimal 1100 × 700).
Lima konsep OOP berhasil diterapkan pada model, manager, dan tampilan.
Seluruh fitur utama bekerja dengan data dari database MySQL.
Penggunaan transaksi pada checkout dan perubahan status menjaga konsistensi data saldo, pesanan, dan item pesanan.
Pemisahan lapisan model, manager, dan tampilan membuat kode terstruktur dan mudah dikembangkan.

Rencana pengembangan

Fitur registrasi pengguna baru dan manajemen banyak akun.
Metode pembayaran dan top-up saldo.
Ekspor riwayat pesanan dan laporan keuangan ke PDF atau Excel.
Pengujian otomatis (unit test) untuk lapisan manager.
Mode gelap (dark mode).
13. Penulis

Julian Fauzan Noor Program Studi Teknik Informatika Sekolah Tinggi Teknologi Bontang

Laporan praktikum — Bontang, Desember 2026.
