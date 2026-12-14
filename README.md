## SISTEM MANAJEMEN PARKIR
Proyek Akhir Pemrograman Berorientasi Objek (PBO) - Kelompok 2 Manajemen Parkir

## Identitas Anggota Kelompok :
1. Cindy Seftianingsih (F1E325006)
2. Ello Bagas Wicaksono (F1E325015)
3. Rafli Rahmat (F1E325062)
4. Pascal Touriqe Alkhoiri (F1E325067)

## Deskripsi Aplikasi
Aplikasi CLI Python untuk mengelola transaksi parkir dengan dua role: Admin dan Pengguna. Kedua role menggunakan satu halaman login. Setelah autentikasi, sistem mengarahkan akun ke dashboard sesuai role.

## Teknologi yang Digunakan
- Python
- Object-Oriented Programming (OOP)
- JSON
- Rich (untuk tampilan CLI)

## Autentikasi dan role
- Saat pertama kali dijalankan, aplikasi meminta pembuatan akun Admin awal. Tidak ada password bawaan.
- Admin dapat membuat akun Pengguna, melihat daftar akun, mengaktifkan/menonaktifkan akun, dan mereset password.
- Pengguna tidak dapat mendaftar sendiri. Akun dibuat oleh Admin.
- Password disimpan sebagai hash PBKDF2-HMAC-SHA256 dengan salt acak, bukan teks biasa.
- Logout menghapus sesi aktif dan mengembalikan aplikasi ke halaman login.

## Menu Admin
1. Kendaraan Masuk
2. Daftar Kendaraan Aktif
3. Pencarian Tiket
4. Kendaraan Keluar
5. Riwayat Parkir seluruh transaksi
6. Laporan Pendapatan
7. Informasi Kapasitas Parkir
8. Pengaturan Tarif
9. Pembatalan Tiket
10. Diagnostik OOP
11. Manajemen Pengguna
0. Logout

Saat kendaraan masuk, Admin dapat menghubungkan tiket dengan akun Pengguna aktif atau membiarkan tiket tanpa pemilik akun.

## Menu Pengguna
1. Tiket Parkir Saya
2. Pencarian Tiket pribadi
3. Riwayat Parkir Saya
4. Informasi Tarif
5. Informasi Kapasitas
6. Profil Saya
0. Logout

Pengguna hanya dapat membaca tiket yang memiliki `user_id` sama dengan akun yang sedang login. Pengguna tidak dapat membuat transaksi, memproses kendaraan keluar, mengubah tarif, membatalkan tiket, atau melihat laporan operasional.

## Penyimpanan data
- `data/parkir.json`: transaksi tiket parkir. Atribut `user_id` menghubungkan tiket dengan akun pemilik. Tiket lama yang belum memiliki atribut ini tetap dapat dibaca dan dianggap tidak terhubung ke akun.
- `data/pengaturan.json`: tarif dan kapasitas parkir.
- `data/users.json`: akun, role, status akun, hash password, dan salt.

## Aturan bisnis
- Jenis kendaraan: Motor dan Mobil.
- Tarif awal: Motor Rp2.000/jam dan Mobil Rp5.000/jam.
- Durasi dihitung dengan pembulatan ke atas; durasi kurang dari satu jam dikenakan biaya satu jam.
- Plat nomor yang sama tidak boleh memiliki dua tiket aktif pada waktu bersamaan.
- Tiket yang sudah selesai tidak dapat ditutup kembali.
- Seluruh transaksi kendaraan tetap dilakukan Admin.

## Menjalankan Aplikasi

Gunakan Python 3.10 atau lebih baru.

1. Instalasi Library

Buka terminal pada folder utama proyek, kemudian jalankan:

py -m pip install -r requirements.txt

Instalasi library cukup dilakukan satu kali atau ketika terdapat perubahan dependensi.

2. Menjalankan Program

Setelah instalasi selesai, jalankan:

py main.py

Program Manajemen Parkir akan berjalan melalui terminal (CLI).

Catatan: Virtual environment (.venv) tidak wajib digunakan. Pastikan Python dan seluruh library yang dibutuhkan sudah terpasang.

## Menjalankan pengujian
```bash
py -m unittest discover -s tests -v
```

## Struktur utama
- `app/models/vehicle.py`: abstraksi kendaraan dan subclass Motor/Mobil.
- `app/models/ticket.py`: data tiket, status transaksi, dan relasi `user_id`.
- `app/models/user.py`: model akun dan role.
- `app/services/parking_service.py`: proses bisnis transaksi parkir dan filter tiket per pengguna.
- `app/services/auth_service.py`: autentikasi dan sesi login.
- `app/services/user_service.py`: pembuatan dan pengelolaan akun serta hashing password.
- `app/services/settings_service.py`: pengaturan tarif dan kapasitas.
- `app/storage/json_repository.py`: penyimpanan tiket.
- `app/storage/user_repository.py`: penyimpanan akun.
- `app/storage/settings_repository.py`: penyimpanan konfigurasi.
- `app/storage/protocols.py`: kontrak repository.
- `app/reports/parking_report.py`: ringkasan transaksi.
- `main.py`: antarmuka CLI dan dashboard berdasarkan role.
- `tests/`: pengujian transaksi, autentikasi, dan akun.

## Prinsip OOP dan SOLID
- **Encapsulation:** atribut pada `Kendaraan`, `TiketParkir`, dan `User` dikelola melalui atribut privat dan property.
- **Abstraction:** `Kendaraan` merupakan abstract base class; penyimpanan tiket dan pengaturan menggunakan `Protocol`.
- **Inheritance:** `Motor` dan `Mobil` mewarisi `Kendaraan`.
- **Polymorphism:** perilaku tarif dan jenis kendaraan berbeda pada subclass.
- **Composition:** service autentikasi menggunakan `UserService`, sedangkan `UserService` menggunakan repository akun.
- **SRP:** autentikasi, manajemen akun, transaksi parkir, pengaturan, dan penyimpanan dipisahkan.
- **DIP:** service menerima dependency repository melalui constructor.

## Batasan
Aplikasi merupakan prototipe pembelajaran. Penyimpanan masih menggunakan JSON dan belum mendukung banyak proses pengguna secara bersamaan. Aplikasi belum terhubung ke gate, sensor, kamera, pembayaran elektronik, atau database server. Password hashing melindungi password yang tersimpan, tetapi file JSON dan perangkat tempat aplikasi dijalankan tetap perlu dijaga aksesnya.


## Catatan revisi validasi
- Tiket yang dikaitkan ke akun harus memakai ID akun Pengguna yang terdaftar dan aktif.
- Pembuatan akun melalui layanan biasa hanya mengizinkan role Pengguna. Admin pertama dibuat melalui proses inisialisasi.
- Kesalahan format atau akses file JSON saat startup ditangani dengan pesan kesalahan yang dapat dibaca.
- Diagram kelas diperbarui agar mencakup service, repository, protocol, dan relasi objek yang digunakan.
- Pengujian otomatis versi ini: 32 tes.
