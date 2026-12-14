# Diagram Kelas Manajemen Parkir

Diagram berikut menggambarkan kelas utama dan hubungan yang benar-benar digunakan dalam implementasi.

```mermaid
classDiagram
    direction TB

    class Kendaraan {
        <<abstract>>
        -__plat_nomor: str
        +plat_nomor: str
        +jenis: str*
        +tarif_per_jam: int*
        +hitung_biaya_parkir(durasi_jam, tarif_per_jam): int
    }
    class Motor
    class Mobil
    Kendaraan <|-- Motor
    Kendaraan <|-- Mobil

    class TiketParkir {
        -__id_tiket: str
        -__kendaraan: Kendaraan
        -__status: str
        -__user_id: str
        +id_tiket: str
        +plat_nomor: str
        +jenis_kendaraan: str
        +status: str
        +user_id: str
        +tutup(waktu_keluar): int
        +batalkan(alasan): None
        +to_dict(): dict
        +from_dict(data)$ TiketParkir
    }
    TiketParkir *-- Kendaraan : composition

    class User {
        -__user_id: str
        -__username: str
        -__password_hash: str
        -__salt: str
        -__role: str
        -__aktif: bool
        +user_id: str
        +username: str
        +role: str
        +aktif: bool
        +ubah_status(aktif): None
        +ubah_password(hash, salt): None
        +from_dict(data)$ User
    }

    class AuthService {
        -_pengguna_aktif: User
        +admin_sudah_ada(): bool
        +buat_admin_awal(username, password): User
        +login(username, password): User
        +logout(): None
        +pengguna_aktif: User
    }
    class UserService {
        +repository: UserRepository
        +semua_akun(): list
        +cari_username(username): User
        +cari_id(user_id): User
        +buat_akun(username, password): User
        +buat_admin_awal(username, password): User
        +ubah_status(user_id, aktif): User
        +reset_password(user_id, password): User
        +verifikasi_password(password, salt, hash)$ bool
    }
    class UserRepository {
        +path: Path
        +baca_semua(): list
        +simpan_semua(data): None
    }
    AuthService --> UserService : uses
    UserService --> UserRepository : uses
    UserService ..> User : creates and manages

    class ParkirService {
        +repository: PenyimpananParkir
        +user_service: UserService
        +kendaraan_masuk(jenis, plat, user_id): TiketParkir
        +kendaraan_keluar(id_tiket): TiketParkir
        +batalkan_tiket(id_tiket, alasan): TiketParkir
        +cari_tiket(kata_kunci): list
        +tiket_milik_user(user_id): list
        +semua_tiket(): list
        +tiket_aktif(): list
    }
    class PengaturanService {
        +repository: PenyimpananPengaturan
        +ubah_tarif(jenis, tarif): None
        +ubah_kapasitas(kapasitas): None
        +informasi_kapasitas(): dict
    }
    class PenyimpananParkir {
        <<protocol>>
        +baca_semua(): list
        +simpan_semua(data): None
    }
    class PenyimpananPengaturan {
        <<protocol>>
        +baca(): dict
        +simpan(data): None
    }
    class JsonRepository {
        +path: Path
        +baca_semua(): list
        +simpan_semua(data): None
    }
    class PengaturanRepository {
        +path: Path
        +baca(): dict
        +simpan(data): None
    }
    class ParkingReport {
        +ringkasan_parkir(tiket)$ dict
    }

    ParkirService --> PenyimpananParkir : depends on protocol
    ParkirService --> PenyimpananPengaturan : depends on protocol
    ParkirService --> PengaturanService : delegates settings
    JsonRepository ..|> PenyimpananParkir
    PengaturanRepository ..|> PenyimpananPengaturan
    ParkirService ..> TiketParkir : manages
    ParkirService ..> User : validates user_id
    ParkingReport ..> TiketParkir : reads
```

Keterangan:
- `*--` menunjukkan komposisi: objek `TiketParkir` membentuk objek `Kendaraan` sebagai bagian dari tiket.
- `<|--` menunjukkan pewarisan.
- `..|>` menunjukkan implementasi kontrak/protocol.
- `-->` menunjukkan penggunaan/dependensi antarkomponen.
- Relasi akun pada tiket disimpan sebagai `user_id`, bukan sebagai objek `User` langsung.
