import json
from pathlib import Path


class PengaturanRepository:
    """Menyimpan konfigurasi tarif dan kapasitas dalam file JSON."""

    DEFAULT = {"kapasitas": 50, "tarif": {"Motor": 2000, "Mobil": 5000}}

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.simpan(self.DEFAULT)

    @staticmethod
    def _validasi(data: dict) -> None:
        if not isinstance(data, dict):
            raise ValueError("Pengaturan harus berbentuk objek/dictionary.")

        kapasitas = data.get("kapasitas")
        tarif = data.get("tarif")

        if type(kapasitas) is not int or kapasitas <= 0:
            raise ValueError("Kapasitas harus berupa bilangan bulat lebih dari nol.")
        if not isinstance(tarif, dict) or set(tarif) != {"Motor", "Mobil"}:
            raise ValueError("Pengaturan tarif harus memuat Motor dan Mobil.")

        for jenis in ("Motor", "Mobil"):
            if type(tarif[jenis]) is not int or tarif[jenis] <= 0:
                raise ValueError(
                    f"Tarif {jenis} harus berupa bilangan bulat lebih dari nol."
                )

    def baca(self) -> dict:
        try:
            with self.path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError("File pengaturan.json tidak valid.") from exc
        except OSError as exc:
            raise ValueError(f"File pengaturan tidak dapat dibaca: {exc}") from exc

        self._validasi(data)
        return data

    def simpan(self, data: dict) -> None:
        self._validasi(data)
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
            raise ValueError(f"Pengaturan gagal disimpan: {exc}") from exc
