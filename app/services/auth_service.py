from app.models.user import User
from app.services.user_service import UserService


class AuthService:
    """Menangani inisialisasi admin, autentikasi, dan sesi aktif."""

    def __init__(self, user_service: UserService):
        self.user_service = user_service
        self._pengguna_aktif: User | None = None

    def admin_sudah_ada(self) -> bool:
        return any(u.role == "admin" for u in self.user_service.semua_akun())

    def buat_admin_awal(self, username: str, password: str) -> User:
        if self.admin_sudah_ada():
            raise ValueError("Akun Admin sudah tersedia.")
        return self.user_service.buat_admin_awal(username, password)

    def login(self, username: str, password: str) -> User:
        akun = self.user_service.cari_username(username)
        if akun is None or not akun.aktif:
            raise ValueError("Username atau password salah, atau akun tidak aktif.")
        if not self.user_service.verifikasi_password(
            password, akun.salt, akun.password_hash
        ):
            raise ValueError("Username atau password salah, atau akun tidak aktif.")
        self._pengguna_aktif = akun
        return akun

    def logout(self) -> None:
        self._pengguna_aktif = None

    @property
    def pengguna_aktif(self) -> User | None:
        return self._pengguna_aktif
