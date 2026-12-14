import json
from pathlib import Path
from app.models.ticket import TiketParkir


class JsonRepository:
    """Penyimpanan permanen tiket parkir menggunakan JSON."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.simpan_semua([])

    def baca_semua(self) -> list[dict]:
        try:
            with self.path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "File data parkir rusak atau format JSON tidak valid."
            ) from exc
        except OSError as exc:
            raise ValueError(f"File data parkir tidak dapat dibaca: {exc}") from exc

        if not isinstance(data, list):
            raise ValueError(
                "Format file parkir.json harus berupa daftar data."
            )

        for nomor, item in enumerate(data, start=1):
            if not isinstance(item, dict):
                raise ValueError(
                    f"Data tiket ke-{nomor} harus berbentuk objek."
                )
            try:
                # Validasi skema dan nilai tanpa mengubah data sumber.
                TiketParkir.from_dict(item)
            except (TypeError, ValueError, KeyError) as exc:
                raise ValueError(
                    f"Data tiket ke-{nomor} tidak valid: {exc}"
                ) from exc

        return data

    def simpan_semua(self, data: list[dict]) -> None:
        if not isinstance(data, list):
            raise ValueError(
                "Data tiket yang disimpan harus berbentuk daftar."
            )

        for nomor, item in enumerate(data, start=1):
            if not isinstance(item, dict):
                raise ValueError(
                    f"Data tiket ke-{nomor} harus berbentuk objek."
                )
            try:
                TiketParkir.from_dict(item)
            except (TypeError, ValueError, KeyError) as exc:
                raise ValueError(
                    f"Data tiket ke-{nomor} tidak valid: {exc}"
                ) from exc

        # Tulis ke file sementara terlebih dahulu agar file utama
        # tidak langsung terpotong jika proses penulisan gagal.
        file_sementara = self.path.with_suffix(self.path.suffix + ".tmp")
        try:
            with file_sementara.open("w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
                file.write("\n")
            file_sementara.replace(self.path)
        except OSError as exc:
            try:
                file_sementara.unlink(missing_ok=True)
            except OSError:
                pass
            raise ValueError(
                f"Data parkir gagal disimpan: {exc}"
            ) from exc
