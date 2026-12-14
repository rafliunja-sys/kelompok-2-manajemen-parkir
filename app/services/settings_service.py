from typing import Callable

from app.storage.protocols import PenyimpananPengaturan


class PengaturanService:
    """Menangani aturan bisnis untuk tarif dan kapasitas parkir."""

    def __init__(
        self,
        repository: PenyimpananPengaturan,
        jumlah_kendaraan_aktif: Callable[[], int],
    ):
        self.repository = repository
        self.jumlah_kendaraan_aktif = jumlah_kendaraan_aktif

    def baca(self) -> dict:
        return self.repository.baca()

    def ubah_tarif(self, jenis: str, tarif: int) -> None:
        if not isinstance(jenis, str):
            raise ValueError("Jenis kendaraan harus berupa teks.")

        jenis = jenis.strip().title()
        if jenis not in ("Motor", "Mobil"):
            raise ValueError("Jenis kendaraan harus Motor atau Mobil.")
        if type(tarif) is not int or tarif <= 0:
            raise ValueError("Tarif harus berupa bilangan bulat lebih dari nol.")

        data = self.repository.baca()
        data["tarif"][jenis] = tarif
        self.repository.simpan(data)

    def ubah_kapasitas(self, kapasitas: int) -> None:
        if type(kapasitas) is not int or kapasitas <= 0:
            raise ValueError(
                "Kapasitas harus berupa bilangan bulat lebih dari nol."
            )
        if kapasitas < self.jumlah_kendaraan_aktif():
            raise ValueError(
                "Kapasitas tidak boleh lebih kecil dari jumlah kendaraan aktif."
            )

        data = self.repository.baca()
        data["kapasitas"] = kapasitas
        self.repository.simpan(data)

    def informasi_kapasitas(self) -> dict:
        data = self.repository.baca()
        terisi = self.jumlah_kendaraan_aktif()
        kapasitas = data["kapasitas"]
        return {
            "kapasitas": kapasitas,
            "terisi": terisi,
            "tersedia": max(0, kapasitas - terisi),
        }
