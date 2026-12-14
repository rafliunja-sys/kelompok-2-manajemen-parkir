from datetime import datetime
from .vehicle import buat_kendaraan


class TiketParkir:
    """Mewakili satu sesi parkir kendaraan."""

    STATUS_VALID = {"Aktif", "Selesai", "Dibatalkan"}

    def __init__(
        self,
        id_tiket: str,
        plat_nomor: str,
        jenis_kendaraan: str,
        waktu_masuk: str,
        waktu_keluar: str | None = None,
        durasi_jam: int | None = None,
        biaya: int | None = None,
        status: str = "Aktif",
        tarif_per_jam: int | None = None,
        alasan_pembatalan: str | None = None,
        user_id: str | None = None,
    ):
        if not isinstance(id_tiket, str) or not id_tiket.strip():
            raise ValueError("ID tiket tidak boleh kosong.")
        if not isinstance(status, str) or status not in self.STATUS_VALID:
            raise ValueError("Status tiket tidak dikenal.")
        if not isinstance(waktu_masuk, str) or not waktu_masuk.strip():
            raise ValueError("Waktu masuk wajib diisi.")

        try:
            masuk = datetime.fromisoformat(waktu_masuk)
            keluar = datetime.fromisoformat(waktu_keluar) if waktu_keluar else None
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "Format waktu tiket harus menggunakan ISO 8601."
            ) from exc

        kendaraan = buat_kendaraan(jenis_kendaraan, plat_nomor)
        tarif = kendaraan.tarif_per_jam if tarif_per_jam is None else tarif_per_jam
        if type(tarif) is not int or tarif <= 0:
            raise ValueError(
                "Tarif per jam harus berupa bilangan bulat lebih dari nol."
            )

        if durasi_jam is not None and (
            type(durasi_jam) is not int or durasi_jam < 1
        ):
            raise ValueError(
                "Durasi harus berupa bilangan bulat minimal satu jam."
            )
        if biaya is not None and (type(biaya) is not int or biaya < 0):
            raise ValueError(
                "Biaya harus berupa bilangan bulat tidak negatif."
            )
        if keluar is not None and keluar < masuk:
            raise ValueError(
                "Waktu keluar tidak boleh lebih awal dari waktu masuk."
            )

        if status == "Aktif":
            if any(
                value is not None
                for value in (keluar, durasi_jam, biaya, alasan_pembatalan)
            ):
                raise ValueError(
                    "Tiket aktif tidak boleh memiliki data keluar, biaya, "
                    "durasi, atau alasan pembatalan."
                )

        elif status == "Selesai":
            if keluar is None or durasi_jam is None or biaya is None:
                raise ValueError(
                    "Tiket selesai harus memiliki waktu keluar, durasi, dan biaya."
                )
            if alasan_pembatalan is not None:
                raise ValueError(
                    "Tiket selesai tidak boleh memiliki alasan pembatalan."
                )

        elif status == "Dibatalkan":
            if keluar is not None or durasi_jam is not None or biaya is not None:
                raise ValueError(
                    "Tiket dibatalkan tidak boleh memiliki data transaksi keluar."
                )
            if not isinstance(alasan_pembatalan, str) or not alasan_pembatalan.strip():
                raise ValueError("Tiket dibatalkan wajib memiliki alasan.")

        if user_id is not None and (not isinstance(user_id, str) or not user_id.strip()):
            raise ValueError("ID pemilik tiket harus berupa teks yang valid atau None.")

        self.__id_tiket = id_tiket.strip().upper()
        self.__kendaraan = kendaraan
        self.__waktu_masuk = masuk
        self.__waktu_keluar = keluar
        self.__durasi_jam = durasi_jam
        self.__biaya = biaya
        self.__status = status
        self.__tarif_per_jam = tarif
        self.__alasan_pembatalan = (
            alasan_pembatalan.strip() if alasan_pembatalan else None
        )
        self.__user_id = user_id.strip().upper() if user_id else None

    @property
    def id_tiket(self) -> str:
        return self.__id_tiket

    @property
    def plat_nomor(self) -> str:
        return self.__kendaraan.plat_nomor

    @property
    def jenis_kendaraan(self) -> str:
        return self.__kendaraan.jenis

    @property
    def waktu_masuk(self) -> datetime:
        return self.__waktu_masuk

    @property
    def waktu_keluar(self) -> datetime | None:
        return self.__waktu_keluar

    @property
    def durasi_jam(self) -> int | None:
        return self.__durasi_jam

    @property
    def biaya(self) -> int | None:
        return self.__biaya

    @property
    def status(self) -> str:
        return self.__status

    @property
    def tarif_per_jam(self) -> int:
        return self.__tarif_per_jam

    @property
    def alasan_pembatalan(self) -> str | None:
        return self.__alasan_pembatalan

    @property
    def user_id(self) -> str | None:
        return self.__user_id

    def tutup(self, waktu_keluar: datetime) -> int:
        if self.__status != "Aktif":
            raise ValueError("Tiket ini sudah ditutup atau dibatalkan.")
        if not isinstance(waktu_keluar, datetime):
            raise ValueError("Waktu keluar harus berupa objek datetime.")
        if waktu_keluar < self.__waktu_masuk:
            raise ValueError(
                "Waktu keluar tidak boleh lebih awal dari waktu masuk."
            )

        total_detik = (waktu_keluar - self.__waktu_masuk).total_seconds()
        durasi = max(1, int((total_detik + 3599) // 3600))
        biaya = self.__kendaraan.hitung_biaya_parkir(
            durasi, self.__tarif_per_jam
        )

        self.__durasi_jam = durasi
        self.__biaya = biaya
        self.__waktu_keluar = waktu_keluar
        self.__status = "Selesai"
        return biaya

    def batalkan(self, alasan: str) -> None:
        if self.__status != "Aktif":
            raise ValueError("Hanya tiket aktif yang dapat dibatalkan.")
        if not isinstance(alasan, str) or not alasan.strip():
            raise ValueError("Alasan pembatalan wajib diisi.")

        self.__status = "Dibatalkan"
        self.__alasan_pembatalan = alasan.strip()

    def to_dict(self) -> dict:
        """Mengubah objek tiket menjadi dictionary yang siap disimpan ke JSON."""
        return {
            "id_tiket": self.id_tiket,
            "plat_nomor": self.plat_nomor,
            "jenis_kendaraan": self.jenis_kendaraan,
            "waktu_masuk": self.waktu_masuk.isoformat(timespec="seconds"),
            "waktu_keluar": (
                self.waktu_keluar.isoformat(timespec="seconds")
                if self.waktu_keluar else None
            ),
            "durasi_jam": self.durasi_jam,
            "biaya": self.biaya,
            "status": self.status,
            "tarif_per_jam": self.tarif_per_jam,
            "alasan_pembatalan": self.alasan_pembatalan,
            "user_id": self.user_id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "TiketParkir":
        """Membentuk kembali objek tiket dari dictionary hasil pembacaan JSON."""
        if not isinstance(data, dict):
            raise ValueError("Data tiket harus berbentuk objek/dictionary.")

        # Kompatibilitas data lama: tarif dapat diturunkan dari jenis kendaraan.
        data = dict(data)
        data.setdefault("tarif_per_jam", None)
        data.setdefault("alasan_pembatalan", None)
        data.setdefault("user_id", None)
        try:
            return cls(**data)
        except TypeError as exc:
            raise ValueError(f"Struktur atribut tiket tidak valid: {exc}") from exc
