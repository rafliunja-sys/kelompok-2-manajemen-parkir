from typing import Protocol, runtime_checkable


@runtime_checkable
class PenyimpananParkir(Protocol):
    """Kontrak struktural untuk penyimpanan data tiket parkir."""

    def baca_semua(self) -> list[dict]: ...
    def simpan_semua(self, data: list[dict]) -> None: ...


@runtime_checkable
class PenyimpananPengaturan(Protocol):
    """Kontrak struktural untuk penyimpanan konfigurasi parkir."""

    def baca(self) -> dict: ...
    def simpan(self, data: dict) -> None: ...
