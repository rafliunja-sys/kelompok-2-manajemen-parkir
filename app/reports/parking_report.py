from app.models.ticket import TiketParkir


def ringkasan_parkir(tiket: list[TiketParkir]) -> dict:
    selesai = [item for item in tiket if item.status == "Selesai"]
    aktif = [item for item in tiket if item.status == "Aktif"]
    return {
        "total_kendaraan": len(tiket),
        "sedang_parkir": len(aktif),
        "transaksi_selesai": len(selesai),
        "pendapatan": sum(item.biaya or 0 for item in selesai),
    }
