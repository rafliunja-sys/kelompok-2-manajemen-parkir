import json
from pathlib import Path
from app.models.user import User


class UserRepository:
    """Menyimpan dan membaca data akun dari users.json."""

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
            raise ValueError("File users.json tidak valid.") from exc
        except OSError as exc:
            raise ValueError(f"File akun tidak dapat dibaca: {exc}") from exc
        if not isinstance(data, list):
            raise ValueError("Format users.json harus berupa daftar akun.")
        for index, item in enumerate(data, start=1):
            try:
                User.from_dict(item)
            except (TypeError, ValueError, KeyError) as exc:
                raise ValueError(f"Data akun ke-{index} tidak valid: {exc}") from exc
        usernames = [item["username"].casefold() for item in data]
        if len(usernames) != len(set(usernames)):
            raise ValueError("Terdapat username duplikat di users.json.")
        return data

    def simpan_semua(self, data: list[dict]) -> None:
        if not isinstance(data, list):
            raise ValueError("Data akun harus berupa daftar.")
        for index, item in enumerate(data, start=1):
            try:
                User.from_dict(item)
            except (TypeError, ValueError, KeyError) as exc:
                raise ValueError(f"Data akun ke-{index} tidak valid: {exc}") from exc
        usernames = [item["username"].casefold() for item in data]
        if len(usernames) != len(set(usernames)):
            raise ValueError("Username harus unik.")
        temp = self.path.with_suffix(self.path.suffix + ".tmp")
        try:
            with temp.open("w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
                file.write("\
")
            temp.replace(self.path)
        except OSError as exc:
            temp.unlink(missing_ok=True)
            raise ValueError(f"Data akun gagal disimpan: {exc}") from exc
