from datetime import datetime


class User:
    """Model akun untuk role admin dan pengguna."""

    ROLE_VALID = {"admin", "pengguna"}

    def __init__(
        self,
        user_id: str,
        username: str,
        password_hash: str,
        salt: str,
        role: str = "pengguna",
        aktif: bool = True,
        dibuat_pada: str | None = None,
    ):
        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("ID pengguna wajib diisi.")
        if not isinstance(username, str) or not username.strip():
            raise ValueError("Username wajib diisi.")
        if not isinstance(password_hash, str) or not password_hash.strip():
            raise ValueError("Hash password wajib diisi.")
        if not isinstance(salt, str) or not salt.strip():
            raise ValueError("Salt password wajib diisi.")
        if role not in self.ROLE_VALID:
            raise ValueError("Role akun tidak valid.")
        if type(aktif) is not bool:
            raise ValueError("Status akun harus berupa boolean.")
        waktu = dibuat_pada or datetime.now().isoformat(timespec="seconds")
        try:
            datetime.fromisoformat(waktu)
        except (TypeError, ValueError) as exc:
            raise ValueError("Format waktu pembuatan akun tidak valid.") from exc

        self.__user_id = user_id.strip().upper()
        self.__username = username.strip()
        self.__password_hash = password_hash
        self.__salt = salt
        self.__role = role
        self.__aktif = aktif
        self.__dibuat_pada = waktu

    @property
    def user_id(self) -> str:
        return self.__user_id

    @property
    def username(self) -> str:
        return self.__username

    @property
    def password_hash(self) -> str:
        return self.__password_hash

    @property
    def salt(self) -> str:
        return self.__salt

    @property
    def role(self) -> str:
        return self.__role

    @property
    def aktif(self) -> bool:
        return self.__aktif

    @property
    def dibuat_pada(self) -> str:
        return self.__dibuat_pada

    def ubah_status(self, aktif: bool) -> None:
        if type(aktif) is not bool:
            raise ValueError("Status akun harus berupa boolean.")
        self.__aktif = aktif

    def ubah_password(self, password_hash: str, salt: str) -> None:
        if not password_hash or not salt:
            raise ValueError("Hash dan salt password wajib diisi.")
        self.__password_hash = password_hash
        self.__salt = salt

    def to_dict(self) -> dict:
        return {
            "user_id": self.user_id,
            "username": self.username,
            "password_hash": self.password_hash,
            "salt": self.salt,
            "role": self.role,
            "aktif": self.aktif,
            "dibuat_pada": self.dibuat_pada,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        if not isinstance(data, dict):
            raise ValueError("Data akun harus berbentuk objek/dictionary.")
        try:
            return cls(**data)
        except TypeError as exc:
            raise ValueError(f"Struktur data akun tidak valid: {exc}") from exc
