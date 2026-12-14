import tempfile
import unittest
from pathlib import Path

from app.services.auth_service import AuthService
from app.services.user_service import UserService
from app.storage.user_repository import UserRepository


class AuthenticationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        repo = UserRepository(Path(self.temp.name) / "users.json")
        self.users = UserService(repo)
        self.auth = AuthService(self.users)

    def tearDown(self):
        self.temp.cleanup()

    def test_first_admin_can_be_initialized_and_login(self):
        self.assertFalse(self.auth.admin_sudah_ada())
        admin = self.auth.buat_admin_awal("admin", "adminrahasia123")
        self.assertEqual(admin.role, "admin")
        logged_in = self.auth.login("admin", "adminrahasia123")
        self.assertEqual(logged_in.role, "admin")

    def test_admin_cannot_be_initialized_twice(self):
        self.auth.buat_admin_awal("admin", "adminrahasia123")
        with self.assertRaises(ValueError):
            self.auth.buat_admin_awal("admin2", "passwordaman123")

    def test_user_account_login_and_logout(self):
        self.users.buat_akun("rafli", "passwordaman123")
        akun = self.auth.login("rafli", "passwordaman123")
        self.assertEqual(akun.role, "pengguna")
        self.auth.logout()
        self.assertIsNone(self.auth.pengguna_aktif)

    def test_wrong_password_is_rejected(self):
        self.users.buat_akun("rafli", "passwordaman123")
        with self.assertRaises(ValueError):
            self.auth.login("rafli", "salahsekali")

    def test_inactive_user_cannot_login(self):
        akun = self.users.buat_akun("rafli", "passwordaman123")
        self.users.ubah_status(akun.user_id, False)
        with self.assertRaises(ValueError):
            self.auth.login("rafli", "passwordaman123")

    def test_duplicate_username_is_rejected_case_insensitively(self):
        self.users.buat_akun("Rafli", "passwordaman123")
        with self.assertRaises(ValueError):
            self.users.buat_akun("rafli", "passwordaman456")

    def test_password_minimum_length(self):
        with self.assertRaises(ValueError):
            self.users.buat_akun("rafli", "123")

    def test_regular_account_creation_cannot_assign_admin_role(self):
        with self.assertRaises(ValueError):
            self.users.buat_akun("admin_lain", "passwordaman123", "admin")


if __name__ == "__main__":
    unittest.main()
