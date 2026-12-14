import hashlib
import hmac
import secrets
from app.models.user import User


class UserService:
    """Mengelola akun, password, status, dan penyimpanan pengguna."""

    ITERATIONS = 310_000

    def __init__(self, repository):
        self.repository = repository

    @staticmethod
    def _hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
        if not isinstance(password, str) or len(password) < 8:
            raise ValueError("Password minimal 8 karakter.")
        salt = salt or secrets.token_hex(16)
        hasil = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt),
            UserService.ITERATIONS
        ).hex()
        return hasil, salt

    @staticmethod
    def verifikasi_password(password: str, salt: str, password_hash: str) -> bool:
        kandidat = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt),
            UserService.ITERATIONS
        ).hex()
        return hmac.compare_digest(kandidat, password_hash)

    def semua_akun(self) -> list[User]:
        return [User.from_dict(item) for item in self.repository.baca_semua()]

    def cari_username(self, username: str) -> User | None:
        target = username.strip().casefold()
        return next((u for u in self.semua_akun() if u.username.casefold() == target), None)

    def cari_id(self, user_id: str) -> User | None:
        target = user_id.strip().upper()
        return next((u for u in self.semua_akun() if u.user_id == target), None)

    def buat_akun(self, username: str, password: str, role: str = "pengguna") -> User:
        if role != "pengguna":
            raise ValueError(
                "Pembuatan akun melalui menu ini hanya untuk role Pengguna."
            )
        if self.cari_username(username):
            raise ValueError("Username sudah digunakan.")
        if not username.strip() or any(ch.isspace() for ch in username.strip()):
            raise ValueError("Username tidak boleh kosong atau mengandung spasi.")
        hash_password, salt = self._hash_password(password)
        akun = self.semua_akun()
        nomor = max(
            (int(u.user_id[1:]) for u in akun
             if u.user_id.startswith("U") and u.user_id[1:].isdigit()),
            default=0
        ) + 1
        user = User(f"U{nomor:04d}", username, hash_password, salt, role)
        akun.append(user)
        self.repository.simpan_semua([u.to_dict() for u in akun])
        return user

    def buat_admin_awal(self, username: str, password: str) -> User:
        """Membuat satu akun Admin awal saat inisialisasi aplikasi."""
        if any(u.role == "admin" for u in self.semua_akun()):
            raise ValueError("Akun Admin sudah tersedia.")
        if not isinstance(username, str) or not username.strip():
            raise ValueError("Username tidak boleh kosong.")
        if any(ch.isspace() for ch in username.strip()):
            raise ValueError("Username tidak boleh mengandung spasi.")
        if self.cari_username(username):
            raise ValueError("Username sudah digunakan.")
        hash_password, salt = self._hash_password(password)
        akun = self.semua_akun()
        nomor = max(
            (int(u.user_id[1:]) for u in akun
             if u.user_id.startswith("U") and u.user_id[1:].isdigit()),
            default=0
        ) + 1
        admin = User(f"U{nomor:04d}", username, hash_password, salt, "admin")
        akun.append(admin)
        self.repository.simpan_semua([u.to_dict() for u in akun])
        return admin

    def ubah_status(self, user_id: str, aktif: bool) -> User:
        akun = self.semua_akun()
        target = next((u for u in akun if u.user_id == user_id.upper()), None)
        if target is None:
            raise ValueError("Akun tidak ditemukan.")
        if target.role == "admin":
            raise ValueError("Status akun Admin tidak diubah melalui menu pengguna.")
        target.ubah_status(aktif)
        self.repository.simpan_semua([u.to_dict() for u in akun])
        return target

    def reset_password(self, user_id: str, password_baru: str) -> User:
        akun = self.semua_akun()
        target = next((u for u in akun if u.user_id == user_id.upper()), None)
        if target is None:
            raise ValueError("Akun tidak ditemukan.")
        if target.role != "pengguna":
            raise ValueError("Reset melalui menu ini hanya untuk akun pengguna.")
        hash_password, salt = self._hash_password(password_baru)
        target.ubah_password(hash_password, salt)
        self.repository.simpan_semua([u.to_dict() for u in akun])
        return target
