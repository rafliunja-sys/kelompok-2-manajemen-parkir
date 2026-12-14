from datetime import datetime
from typing import Callable

from app.models.ticket import TiketParkir
from app.models.vehicle import buat_kendaraan, kunci_plat_nomor
from app.services.settings_service import PengaturanService
from app.storage.protocols import PenyimpananParkir, PenyimpananPengaturan


class ParkirService:
    """Mengelola proses bisnis kendaraan dan transaksi parkir."""

    def __init__(
        self,
        repository: PenyimpananParkir,
        settings_repository: PenyimpananPengaturan,
        clock: Callable[[], datetime] = datetime.now,
        user_service=None,
    ):
        self.repository = repository
        self.clock = clock
        self.user_service = user_service
        self.pengaturan_service = PengaturanService(
            settings_repository,
            jumlah_kendaraan_aktif=lambda: len(self.tiket_aktif()),
        )

    def _ambil_tiket(self) -> list[TiketParkir]:
        return [
            TiketParkir.from_dict(item)
            for item in self.repository.baca_semua()
        ]

    def _simpan_tiket(self, tiket: list[TiketParkir]) -> None:
        self.repository.simpan_semua([item.to_dict() for item in tiket])

    # Delegasi agar antarmuka ParkirService yang dipakai main.py tetap kompatibel.
    def pengaturan(self) -> dict:
        return self.pengaturan_service.baca()

    def ubah_tarif(self, jenis: str, tarif: int) -> None:
        self.pengaturan_service.ubah_tarif(jenis, tarif)

    def ubah_kapasitas(self, kapasitas: int) -> None:
        self.pengaturan_service.ubah_kapasitas(kapasitas)

    def informasi_kapasitas(self) -> dict:
        return self.pengaturan_service.informasi_kapasitas()

    def kendaraan_masuk(
        self, jenis: str, plat_nomor: str, user_id: str | None = None
    ) -> TiketParkir:
        kendaraan = buat_kendaraan(jenis, plat_nomor)
        if user_id is not None:
            if self.user_service is None:
                raise ValueError("Validasi akun pengguna belum dikonfigurasi.")
            akun = self.user_service.cari_id(user_id)
            if akun is None or akun.role != "pengguna" or not akun.aktif:
                raise ValueError(
                    "Akun pengguna tidak ditemukan, tidak aktif, atau bukan akun Pengguna."
                )
            user_id = akun.user_id
        tiket = self._ambil_tiket()
        plat_baru = kunci_plat_nomor(kendaraan.plat_nomor)

        for item in tiket:
            if item.status == "Aktif":
                if kunci_plat_nomor(item.plat_nomor) == plat_baru:
                    raise ValueError(
                        "Kendaraan dengan plat tersebut masih tercatat parkir."
                    )

        kapasitas = self.informasi_kapasitas()
        if kapasitas["terisi"] >= kapasitas["kapasitas"]:
            raise ValueError(
                "Kapasitas parkir penuh. Kendaraan tidak dapat masuk."
            )

        nomor = max(
            (
                int(item.id_tiket[1:])
                for item in tiket
                if item.id_tiket.startswith("T")
                and item.id_tiket[1:].isdigit()
            ),
            default=0,
        ) + 1

        tarif = self.pengaturan()["tarif"][kendaraan.jenis]
        baru = TiketParkir(
            id_tiket=f"T{nomor:04d}",
            plat_nomor=kendaraan.plat_nomor,
            jenis_kendaraan=kendaraan.jenis,
            waktu_masuk=self.clock().isoformat(timespec="seconds"),
            tarif_per_jam=tarif,
            user_id=user_id,
        )

        tiket.append(baru)
        self._simpan_tiket(tiket)
        return baru

    def cari_tiket(self, kata_kunci: str) -> list[TiketParkir]:
        if not isinstance(kata_kunci, str) or not kata_kunci.strip():
            raise ValueError(
                "Masukkan ID tiket atau plat nomor untuk pencarian."
            )

        kata_kunci = kata_kunci.strip().upper()
        kata_kunci_plat = kata_kunci.replace(" ", "")
        return [
            item
            for item in self.semua_tiket()
            if kata_kunci in item.id_tiket.upper()
            or kata_kunci_plat in item.plat_nomor.upper().replace(" ", "")
        ]

    def batalkan_tiket(self, id_tiket: str, alasan: str) -> TiketParkir:
        if not isinstance(id_tiket, str) or not id_tiket.strip():
            raise ValueError("ID tiket wajib diisi.")

        tiket = self._ambil_tiket()
        target = next(
            (item for item in tiket if item.id_tiket == id_tiket.strip().upper()),
            None,
        )
        if target is None:
            raise ValueError("Tiket tidak ditemukan.")

        target.batalkan(alasan)
        self._simpan_tiket(tiket)
        return target

    def kendaraan_keluar(self, id_tiket: str) -> TiketParkir:
        if not isinstance(id_tiket, str) or not id_tiket.strip():
            raise ValueError("ID tiket wajib diisi.")

        tiket = self._ambil_tiket()
        target = next(
            (item for item in tiket if item.id_tiket == id_tiket.strip().upper()),
            None,
        )
        if target is None:
            raise ValueError("Tiket tidak ditemukan.")

        target.tutup(self.clock())
        self._simpan_tiket(tiket)
        return target

    def semua_tiket(self) -> list[TiketParkir]:
        return sorted(
            self._ambil_tiket(),
            key=lambda item: item.waktu_masuk,
            reverse=True,
        )

    def tiket_aktif(self) -> list[TiketParkir]:
        return [
            item for item in self.semua_tiket()
            if item.status == "Aktif"
        ]

    def tiket_milik_user(self, user_id: str) -> list[TiketParkir]:
        """Mengambil tiket yang terhubung dengan satu akun pengguna."""
        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("ID pengguna wajib diisi.")
        target = user_id.strip().upper()
        return [item for item in self.semua_tiket() if item.user_id == target]

    def total_pendapatan(self) -> int:
        return sum(
            item.biaya or 0
            for item in self._ambil_tiket()
            if item.status == "Selesai"
        )
