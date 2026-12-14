import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from app.storage.json_repository import JsonRepository
from app.storage.settings_repository import PengaturanRepository
from app.services.parking_service import ParkirService
from app.models.vehicle import Motor, Mobil, Kendaraan
from app.storage.user_repository import UserRepository
from app.services.user_service import UserService


class FakeClock:
    def __init__(self, now): self.now = now
    def __call__(self): return self.now


class ParkingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = JsonRepository(Path(self.temp.name) / "parkir.json")
        self.clock = FakeClock(datetime(2026, 11, 19, 8, 0, 0))
        self.settings = PengaturanRepository(Path(self.temp.name) / "pengaturan.json")
        self.user_service = UserService(
            UserRepository(Path(self.temp.name) / "users.json")
        )
        self.user = self.user_service.buat_akun("rafli_test", "password123")
        self.service = ParkirService(
            self.repo, self.settings, self.clock,
            user_service=self.user_service
        )

    def tearDown(self): self.temp.cleanup()

    def test_vehicle_hierarchy_and_rates(self):
        self.assertTrue(issubclass(Motor, Kendaraan))
        self.assertEqual(Motor("b1").tarif_per_jam, 2000)
        self.assertEqual(Mobil("b2").tarif_per_jam, 5000)

    def test_ticket_can_be_linked_to_user_account(self):
        ticket = self.service.kendaraan_masuk(
            "Motor", "B1234CD", user_id=self.user.user_id
        )
        self.assertEqual(ticket.user_id, self.user.user_id)
        self.assertEqual(
            self.service.tiket_milik_user(self.user.user_id)[0].id_tiket,
            ticket.id_tiket
        )
        self.assertEqual(self.service.tiket_milik_user("U9999"), [])

    def test_ticket_rejects_unknown_user_id(self):
        with self.assertRaises(ValueError):
            self.service.kendaraan_masuk("Motor", "B1234CD", user_id="U9999")

    def test_ticket_rejects_inactive_user(self):
        self.user_service.ubah_status(self.user.user_id, False)
        with self.assertRaises(ValueError):
            self.service.kendaraan_masuk(
                "Motor", "B1234CD", user_id=self.user.user_id
            )

    def test_motor_entry_persists(self):
        ticket = self.service.kendaraan_masuk("Motor", "b 1234 cd")
        self.assertEqual(ticket.plat_nomor, "B 1234 CD")
        self.assertEqual(len(self.repo.baca_semua()), 1)

    def test_duplicate_active_plate_rejected(self):
        self.service.kendaraan_masuk("Motor", "B1234CD")
        with self.assertRaises(ValueError): self.service.kendaraan_masuk("Mobil", "B1234CD")

    def test_exit_calculates_rounded_up_duration(self):
        ticket = self.service.kendaraan_masuk("Motor", "B1234CD")
        self.clock.now += timedelta(hours=1, minutes=1)
        closed = self.service.kendaraan_keluar(ticket.id_tiket)
        self.assertEqual(closed.durasi_jam, 2)
        self.assertEqual(closed.biaya, 4000)
        self.assertEqual(closed.status, "Selesai")

    def test_car_rate(self):
        ticket = self.service.kendaraan_masuk("Mobil", "D1234EF")
        self.clock.now += timedelta(minutes=10)
        closed = self.service.kendaraan_keluar(ticket.id_tiket)
        self.assertEqual(closed.biaya, 5000)

    def test_unknown_ticket_rejected(self):
        with self.assertRaises(ValueError): self.service.kendaraan_keluar("T9999")

    def test_closed_ticket_cannot_be_closed_again(self):
        ticket = self.service.kendaraan_masuk("Motor", "B1234CD")
        self.clock.now += timedelta(minutes=5)
        self.service.kendaraan_keluar(ticket.id_tiket)
        with self.assertRaises(ValueError): self.service.kendaraan_keluar(ticket.id_tiket)

    def test_data_survives_repository_reopen(self):
        self.service.kendaraan_masuk("Mobil", "D1234EF")
        repo_again = JsonRepository(Path(self.temp.name) / "parkir.json")
        self.assertEqual(repo_again.baca_semua()[0]["plat_nomor"], "D 1234 EF")



    def test_ticket_search_by_plate(self):
        ticket = self.service.kendaraan_masuk("Motor", "B1234CD")
        self.assertEqual(self.service.cari_tiket("1234")[0].id_tiket, ticket.id_tiket)

    def test_capacity_limit(self):
        self.service.ubah_kapasitas(1)
        self.service.kendaraan_masuk("Motor", "B1234CD")
        with self.assertRaises(ValueError):
            self.service.kendaraan_masuk("Mobil", "D1234EF")

    def test_tariff_change_applies_to_new_ticket_only(self):
        old_ticket = self.service.kendaraan_masuk("Motor", "B1234CD")
        self.service.ubah_tarif("Motor", 3000)
        new_ticket = self.service.kendaraan_masuk("Motor", "B5678CD")
        self.assertEqual(old_ticket.tarif_per_jam, 2000)
        self.assertEqual(new_ticket.tarif_per_jam, 3000)

    def test_active_ticket_can_be_cancelled(self):
        ticket = self.service.kendaraan_masuk("Motor", "B1234CD")
        cancelled = self.service.batalkan_tiket(ticket.id_tiket, "Data salah")
        self.assertEqual(cancelled.status, "Dibatalkan")
        self.assertEqual(len(self.service.tiket_aktif()), 0)
        with self.assertRaises(ValueError):
            self.service.kendaraan_keluar(ticket.id_tiket)

    def test_settings_persist_after_service_reopen(self):
        self.service.ubah_tarif("Mobil", 7000)
        self.service.ubah_kapasitas(80)
        service_again = ParkirService(
            JsonRepository(Path(self.temp.name) / "parkir.json"),
            PengaturanRepository(Path(self.temp.name) / "pengaturan.json"),
            self.clock,
        )
        self.assertEqual(service_again.pengaturan()["tarif"]["Mobil"], 7000)
        self.assertEqual(service_again.informasi_kapasitas()["kapasitas"], 80)

    def test_repositories_follow_protocol_contracts(self):
        from app.storage.protocols import PenyimpananParkir, PenyimpananPengaturan
        self.assertIsInstance(self.repo, PenyimpananParkir)
        self.assertIsInstance(self.settings, PenyimpananPengaturan)

    def test_invalid_settings_are_rejected(self):
        with self.assertRaises(ValueError):
            self.settings.simpan({"kapasitas": 0, "tarif": {"Motor": 2000, "Mobil": 5000}})

    def test_invalid_ticket_status_is_rejected(self):
        from app.models.ticket import TiketParkir
        with self.assertRaises(ValueError):
            TiketParkir("T0001", "B1234CD", "Motor", "2026-11-19T08:00:00", status="TidakValid")

    def test_corrupt_ticket_record_is_rejected(self):
        path = Path(self.temp.name) / "invalid.json"
        path.write_text('[{"id_tiket": "T1"}]', encoding="utf-8")
        repo = JsonRepository(path)
        with self.assertRaises(ValueError):
            repo.baca_semua()


    def test_settings_service_is_separated_from_parking_service(self):
        from app.services.settings_service import PengaturanService
        self.assertIsInstance(self.service.pengaturan_service, PengaturanService)

    def test_json_repository_writes_valid_json_with_newline(self):
        self.service.kendaraan_masuk("Motor", "B1234CD")
        raw = (Path(self.temp.name) / "parkir.json").read_text(encoding="utf-8")
        self.assertTrue(raw.endswith("\n"))
        import json
        self.assertEqual(len(json.loads(raw)), 1)

    def test_invalid_plate_is_rejected(self):
        with self.assertRaises(ValueError):
            self.service.kendaraan_masuk("Motor", "102030")

    def test_boolean_tariff_is_rejected(self):
        with self.assertRaises(ValueError):
            self.service.ubah_tarif("Motor", True)


if __name__ == "__main__": unittest.main()
