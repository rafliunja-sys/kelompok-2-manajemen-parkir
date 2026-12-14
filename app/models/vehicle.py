import re
from abc import ABC, abstractmethod


def normalisasi_plat_nomor(plat_nomor: str) -> str:
    """
    Memvalidasi dan menstandarkan plat nomor kendaraan Indonesia.

    Contoh:
    "b1234cd", "B 1234 CD", dan " B   1234   cd "
    akan menjadi "B 1234 CD".
    """
    if not isinstance(plat_nomor, str):
        raise ValueError("Plat nomor harus berupa teks.")

    plat = re.sub(r"\s+", "", plat_nomor).upper()

    if not plat:
        raise ValueError("Plat nomor tidak boleh kosong.")

    # Format umum: 1-2 huruf wilayah, 1-4 angka, 0-3 huruf belakang.
    hasil = re.fullmatch(r"([A-Z]{1,2})([0-9]{1,4})([A-Z]{0,3})", plat)
    if hasil is None:
        raise ValueError(
            "Format plat nomor tidak valid. Contoh format: B 1234 CD."
        )

    wilayah, angka, akhiran = hasil.groups()
    if akhiran:
        return f"{wilayah} {angka} {akhiran}"
    return f"{wilayah} {angka}"


def kunci_plat_nomor(plat_nomor: str) -> str:
    """Menghasilkan kunci pembanding tanpa spasi dan dengan huruf kapital."""
    return normalisasi_plat_nomor(plat_nomor).replace(" ", "")


class Kendaraan(ABC):
    """Kelas abstrak yang menjadi dasar semua jenis kendaraan."""

    def __init__(self, plat_nomor: str):
        self.__plat_nomor = normalisasi_plat_nomor(plat_nomor)

    @property
    def plat_nomor(self) -> str:
        return self.__plat_nomor

    @property
    @abstractmethod
    def jenis(self) -> str:
        """Jenis kendaraan yang ditentukan oleh subclass."""
        raise NotImplementedError

    @property
    @abstractmethod
    def tarif_per_jam(self) -> int:
        """Tarif per jam yang ditentukan oleh subclass."""
        raise NotImplementedError

    def hitung_biaya_parkir(
        self, durasi_jam: int, tarif_per_jam: int | None = None
    ) -> int:
        """Menghitung biaya parkir berdasarkan durasi dan tarif."""
        if type(durasi_jam) is not int or durasi_jam < 1:
            durasi_jam = 1

        tarif = self.tarif_per_jam if tarif_per_jam is None else tarif_per_jam
        if type(tarif) is not int or tarif < 0:
            raise ValueError("Tarif per jam harus bilangan bulat dan tidak negatif.")

        return durasi_jam * tarif

    def to_dict(self) -> dict:
        return {"plat_nomor": self.plat_nomor, "jenis": self.jenis}


class Motor(Kendaraan):
    @property
    def jenis(self) -> str:
        return "Motor"

    @property
    def tarif_per_jam(self) -> int:
        return 2000


class Mobil(Kendaraan):
    @property
    def jenis(self) -> str:
        return "Mobil"

    @property
    def tarif_per_jam(self) -> int:
        return 5000


def buat_kendaraan(jenis: str, plat_nomor: str) -> Kendaraan:
    if not isinstance(jenis, str) or not jenis.strip():
        raise ValueError("Jenis kendaraan harus diisi.")

    pilihan = jenis.strip().lower()
    if pilihan == "motor":
        return Motor(plat_nomor)
    if pilihan == "mobil":
        return Mobil(plat_nomor)

    raise ValueError("Jenis kendaraan harus Motor atau Mobil.")
