from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, IntPrompt
from rich import box
from app.storage.json_repository import JsonRepository
from app.storage.settings_repository import PengaturanRepository
from app.services.parking_service import ParkirService
from app.reports.parking_report import ringkasan_parkir
from app.storage.user_repository import UserRepository
from app.services.user_service import UserService
from app.services.auth_service import AuthService

console = Console()
BASE_DIR = Path(__file__).resolve().parent
user_service = UserService(UserRepository(BASE_DIR / "data" / "users.json"))
service = ParkirService(
    JsonRepository(BASE_DIR / "data" / "parkir.json"),
    settings_repository=PengaturanRepository(BASE_DIR / "data" / "pengaturan.json"),
    user_service=user_service,
)
auth_service = AuthService(user_service)

def rupiah(nilai: int | None) -> str:
    return f"Rp{(nilai or 0):,}".replace(",", ".")

def tampilkan_header(judul: str, deskripsi: str = "") -> None:
    console.clear()
    isi = f"[bold white]{judul}[/bold white]"
    if deskripsi:
        isi += f"\n[dim]{deskripsi}[/dim]"
    console.print(Panel(isi, border_style="cyan", box=box.DOUBLE, padding=(1, 2)))

def jeda() -> None:
    console.input("\n[dim]Tekan ENTER untuk kembali ke menu...[/dim]")

def tabel_menu() -> None:
    tampilkan_header("DASHBOARD ADMIN", f"Akun: {auth_service.pengguna_aktif.username} • Administrator")
    ringkas = ringkasan_parkir(service.semua_tiket())
    console.print(Panel(
        f"[bold cyan]Kendaraan tercatat:[/bold cyan] {ringkas['total_kendaraan']}    "
        f"[bold yellow]Sedang parkir:[/bold yellow] {ringkas['sedang_parkir']}    "
        f"[bold green]Pendapatan:[/bold green] {rupiah(ringkas['pendapatan'])}",
        title="Ringkasan Operasional", border_style="blue"))
    table = Table(title="MENU ADMIN", box=box.ROUNDED, header_style="bold cyan", expand=True)
    table.add_column("No", justify="center", width=6)
    table.add_column("Fitur", style="white")
    table.add_column("Keterangan", style="dim")
    rows = [
        ("1", "Kendaraan Masuk", "Catat kendaraan dan buat tiket parkir"),
        ("2", "Daftar Kendaraan Aktif", "Lihat kendaraan yang masih parkir"),
        ("3", "Pencarian Tiket", "Cari berdasarkan ID tiket atau plat nomor"),
        ("4", "Kendaraan Keluar", "Hitung biaya dan tutup tiket aktif"),
        ("5", "Riwayat Parkir", "Lihat seluruh transaksi parkir"),
        ("6", "Laporan Pendapatan", "Lihat ringkasan transaksi dan pendapatan"),
        ("7", "Informasi Kapasitas Parkir", "Lihat kapasitas, terisi, dan slot tersedia"),
        ("8", "Pengaturan Tarif", "Ubah tarif Motor dan Mobil"),
        ("9", "Pembatalan Tiket", "Batalkan tiket yang masih aktif"),
        ("10", "Diagnostik OOP", "Lihat tipe objek dan urutan MRO"),
        ("11", "Manajemen Pengguna", "Buat dan kelola akun pengguna"),
        ("0", "Logout", "Keluar dari akun Admin"),
    ]
    for row in rows:
        table.add_row(*row)
    console.print(table)

def menu_masuk() -> None:
    tampilkan_header("KENDARAAN MASUK", "Pencatatan kendaraan dan penerbitan tiket")
    table = Table(box=box.SIMPLE_HEAVY, header_style="bold cyan")
    table.add_column("Jenis")
    table.add_column("Tarif per Jam", justify="right")
    tarif = service.pengaturan()["tarif"]
    table.add_row("Motor", rupiah(tarif["Motor"]))
    table.add_row("Mobil", rupiah(tarif["Mobil"]))
    console.print(table)
    jenis = Prompt.ask("Jenis kendaraan", choices=["Motor", "Mobil"], case_sensitive=False).title()
    plat = Prompt.ask("Plat nomor kendaraan")
    pengguna = [u for u in user_service.semua_akun() if u.role == "pengguna" and u.aktif]
    user_id = None
    if pengguna:
        console.print("\n[bold]Hubungkan tiket dengan akun pengguna?[/bold]")
        console.print("0. Tanpa pemilik akun")
        for index, akun in enumerate(pengguna, start=1):
            console.print(f"{index}. {akun.username} ({akun.user_id})")
        pilihan_pemilik = Prompt.ask(
            "Pilih akun", choices=[str(i) for i in range(len(pengguna) + 1)], default="0"
        )
        if pilihan_pemilik != "0":
            user_id = pengguna[int(pilihan_pemilik) - 1].user_id
    tiket = service.kendaraan_masuk(jenis, plat, user_id=user_id)
    hasil = Table(box=box.ROUNDED, title="TIKET PARKIR BERHASIL DIBUAT", header_style="bold green")
    hasil.add_column("Informasi")
    hasil.add_column("Detail")
    hasil.add_row("ID Tiket", tiket.id_tiket)
    hasil.add_row("Plat Nomor", tiket.plat_nomor)
    hasil.add_row("Jenis", tiket.jenis_kendaraan)
    hasil.add_row("Waktu Masuk", tiket.waktu_masuk.strftime("%d-%m-%Y %H:%M:%S"))
    hasil.add_row("Status", "Aktif")
    hasil.add_row("Pemilik Akun", user_id or "Tidak terhubung")
    console.print(hasil)

def menu_keluar() -> None:
    tampilkan_header("KENDARAAN KELUAR", "Perhitungan durasi dan biaya parkir")
    aktif = service.tiket_aktif()
    if not aktif:
        console.print("[yellow]Tidak ada kendaraan yang sedang parkir.[/yellow]")
        return
    table = Table(title="TIKET AKTIF", box=box.SIMPLE_HEAVY, header_style="bold cyan")
    for col in ["ID Tiket", "Plat Nomor", "Jenis", "Waktu Masuk"]:
        table.add_column(col)
    for item in aktif:
        table.add_row(item.id_tiket, item.plat_nomor, item.jenis_kendaraan, item.waktu_masuk.strftime("%d-%m-%Y %H:%M"))
    console.print(table)
    id_tiket = Prompt.ask("Masukkan ID tiket yang akan ditutup")
    tiket = service.kendaraan_keluar(id_tiket)
    detail = Table(title="RINCIAN BIAYA PARKIR", box=box.ROUNDED, header_style="bold green")
    detail.add_column("Keterangan")
    detail.add_column("Nilai", justify="right")
    detail.add_row("ID Tiket", tiket.id_tiket)
    detail.add_row("Plat Nomor", tiket.plat_nomor)
    detail.add_row("Durasi (pembulatan ke atas)", f"{tiket.durasi_jam} jam")
    detail.add_row("Tarif", rupiah(tiket.tarif_per_jam) + "/jam")
    detail.add_row("Total Biaya", f"[bold green]{rupiah(tiket.biaya)}[/bold green]")
    detail.add_row("Status", tiket.status)
    console.print(detail)


def menu_daftar_aktif() -> None:
    tampilkan_header("DAFTAR KENDARAAN AKTIF", "Kendaraan yang belum menyelesaikan proses keluar")
    items = service.tiket_aktif()
    table = Table(box=box.ROUNDED, header_style="bold cyan", expand=True)
    for col in ["ID Tiket", "Plat Nomor", "Jenis", "Waktu Masuk", "Status"]:
        table.add_column(col)
    for item in items:
        table.add_row(item.id_tiket, item.plat_nomor, item.jenis_kendaraan, item.waktu_masuk.strftime("%d-%m-%Y %H:%M"), "[yellow]Aktif[/yellow]")
    if not items:
        table.add_row("-", "Belum ada kendaraan aktif", "-", "-", "-")
    console.print(table)

def menu_riwayat() -> None:
    tampilkan_header("RIWAYAT PARKIR", "Seluruh data tiket, termasuk transaksi yang telah selesai")
    items = service.semua_tiket()
    table = Table(box=box.ROUNDED, header_style="bold cyan", expand=True)
    for col in ["ID", "Plat Nomor", "Jenis", "Masuk", "Keluar", "Durasi", "Biaya", "Status"]:
        table.add_column(col, overflow="fold")
    for item in items:
        table.add_row(item.id_tiket, item.plat_nomor, item.jenis_kendaraan,
                      item.waktu_masuk.strftime("%d/%m %H:%M"),
                      item.waktu_keluar.strftime("%d/%m %H:%M") if item.waktu_keluar else "-",
                      f"{item.durasi_jam} jam" if item.durasi_jam else "-",
                      rupiah(item.biaya) if item.biaya is not None else "-",
                      "[green]Selesai[/green]" if item.status == "Selesai" else
                      "[red]Dibatalkan[/red]" if item.status == "Dibatalkan" else "[yellow]Aktif[/yellow]")
    if not items:
        table.add_row(*(["Belum ada data"] + ["-"] * 7))
    console.print(table)

def menu_laporan() -> None:
    tampilkan_header("LAPORAN PARKIR", "Ringkasan operasional berdasarkan data tersimpan")
    data = service.semua_tiket()
    r = ringkasan_parkir(data)
    table = Table(box=box.ROUNDED, header_style="bold cyan")
    table.add_column("Indikator")
    table.add_column("Jumlah", justify="right")
    table.add_row("Total kendaraan tercatat", str(r["total_kendaraan"]))
    table.add_row("Kendaraan masih parkir", str(r["sedang_parkir"]))
    table.add_row("Transaksi selesai", str(r["transaksi_selesai"]))
    table.add_row("Total pendapatan", f"[bold green]{rupiah(r['pendapatan'])}[/bold green]")
    console.print(table)

def menu_pencarian() -> None:
    """Mencari tiket berdasarkan ID tiket atau sebagian plat nomor."""
    tampilkan_header("PENCARIAN TIKET", "Cari data menggunakan ID tiket atau plat nomor")
    kata_kunci = Prompt.ask("Masukkan ID tiket atau plat nomor")
    hasil = service.cari_tiket(kata_kunci)

    table = Table(title="HASIL PENCARIAN", box=box.ROUNDED, header_style="bold cyan", expand=True)
    for kolom in ["ID Tiket", "Plat Nomor", "Jenis", "Waktu Masuk", "Status", "Biaya"]:
        table.add_column(kolom)

    if not hasil:
        table.add_row("-", "Data tidak ditemukan", "-", "-", "-", "-")
    else:
        for item in hasil:
            table.add_row(
                item.id_tiket,
                item.plat_nomor,
                item.jenis_kendaraan,
                item.waktu_masuk.strftime("%d-%m-%Y %H:%M"),
                item.status,
                rupiah(item.biaya) if item.biaya is not None else "-",
            )
    console.print(table)

def menu_kapasitas() -> None:
    """Menampilkan kapasitas, jumlah kendaraan aktif, dan slot tersedia."""
    tampilkan_header("INFORMASI KAPASITAS PARKIR", "Kondisi kapasitas parkir saat ini")
    data = service.informasi_kapasitas()

    table = Table(box=box.ROUNDED, header_style="bold cyan")
    table.add_column("Informasi")
    table.add_column("Jumlah", justify="right")
    table.add_row("Kapasitas maksimum", f"{data['kapasitas']} kendaraan")
    table.add_row("Kendaraan terisi", f"{data['terisi']} kendaraan")
    table.add_row("Slot tersedia", f"{data['tersedia']} kendaraan")
    console.print(table)

def menu_pengaturan_tarif() -> None:
    """Mengubah tarif per jam Motor atau Mobil dan menyimpannya ke JSON."""
    tampilkan_header("PENGATURAN TARIF", "Ubah tarif parkir untuk transaksi kendaraan berikutnya")
    tarif_saat_ini = service.pengaturan()["tarif"]

    table = Table(title="TARIF SAAT INI", box=box.SIMPLE_HEAVY, header_style="bold cyan")
    table.add_column("Jenis Kendaraan")
    table.add_column("Tarif per Jam", justify="right")
    table.add_row("Motor", rupiah(tarif_saat_ini["Motor"]))
    table.add_row("Mobil", rupiah(tarif_saat_ini["Mobil"]))
    console.print(table)

    jenis = Prompt.ask("Pilih jenis kendaraan", choices=["Motor", "Mobil"], case_sensitive=False).title()
    tarif_baru = IntPrompt.ask("Masukkan tarif baru per jam", default=int(tarif_saat_ini[jenis]))
    service.ubah_tarif(jenis, tarif_baru)
    console.print(f"[bold green]Tarif {jenis} berhasil diperbarui menjadi {rupiah(tarif_baru)}/jam.[/bold green]")
    console.print("[dim]Tarif baru berlaku untuk tiket yang dibuat setelah perubahan.[/dim]")

def menu_pembatalan() -> None:
    """Membatalkan tiket aktif setelah pengguna memasukkan alasan."""
    tampilkan_header("PEMBATALAN TIKET", "Hanya tiket yang masih berstatus Aktif yang dapat dibatalkan")
    aktif = service.tiket_aktif()
    if not aktif:
        console.print("[yellow]Tidak ada tiket aktif yang dapat dibatalkan.[/yellow]")
        return

    table = Table(title="TIKET AKTIF", box=box.ROUNDED, header_style="bold cyan")
    table.add_column("ID Tiket")
    table.add_column("Plat Nomor")
    table.add_column("Jenis")
    table.add_column("Waktu Masuk")
    for item in aktif:
        table.add_row(
            item.id_tiket,
            item.plat_nomor,
            item.jenis_kendaraan,
            item.waktu_masuk.strftime("%d-%m-%Y %H:%M"),
        )
    console.print(table)

    id_tiket = Prompt.ask("Masukkan ID tiket yang akan dibatalkan")
    alasan = Prompt.ask("Alasan pembatalan")
    konfirmasi = Prompt.ask("Yakin membatalkan tiket ini?", choices=["Y", "T"], default="T").upper()
    if konfirmasi != "Y":
        console.print("[yellow]Pembatalan dibatalkan oleh pengguna.[/yellow]")
        return

    tiket = service.batalkan_tiket(id_tiket, alasan)
    console.print(
        f"[bold green]Tiket {tiket.id_tiket} berhasil dibatalkan. "
        f"Status: {tiket.status}.[/bold green]"
    )

def menu_diagnostik() -> None:
    from app.models.vehicle import Motor, Mobil
    tampilkan_header("DIAGNOSTIK OOP", "Pemeriksaan inheritance, polymorphism, dan Method Resolution Order")
    table = Table(box=box.ROUNDED, header_style="bold cyan")
    table.add_column("Objek")
    table.add_column("Class aktual")
    table.add_column("Tarif per jam")
    table.add_column("Biaya 2 jam")
    table.add_column("MRO")
    for obj in [Motor("B 1234 CD"), Mobil("D 5678 EF")]:
        mro = " → ".join(c.__name__ for c in type(obj).__mro__)
        table.add_row(
            obj.jenis,
            type(obj).__name__,
            rupiah(obj.tarif_per_jam),
            rupiah(obj.hitung_biaya_parkir(2)),
            mro,
        )
    console.print(table)
    console.print(
        "[dim]Polymorphism terlihat saat property tarif_per_jam dan method hitung_biaya_parkir() "
        "menggunakan objek kendaraan yang berbeda.[/dim]"
    )

def menu_manajemen_pengguna() -> None:
    while True:
        tampilkan_header("MANAJEMEN PENGGUNA", "Khusus Admin")
        table = Table(box=box.ROUNDED, header_style="bold cyan")
        table.add_column("No", justify="center")
        table.add_column("Menu")
        table.add_row("1", "Buat akun pengguna")
        table.add_row("2", "Lihat daftar akun pengguna")
        table.add_row("3", "Aktifkan / nonaktifkan akun")
        table.add_row("4", "Reset password pengguna")
        table.add_row("0", "Kembali")
        console.print(table)
        pilihan = Prompt.ask("Pilih menu", choices=["0", "1", "2", "3", "4"])
        if pilihan == "0":
            return
        if pilihan == "1":
            username = Prompt.ask("Username baru")
            password = Prompt.ask("Password awal", password=True)
            konfirmasi = Prompt.ask("Ulangi password", password=True)
            if password != konfirmasi:
                raise ValueError("Konfirmasi password tidak sama.")
            akun = user_service.buat_akun(username, password, "pengguna")
            console.print(f"[green]Akun berhasil dibuat: {akun.username} ({akun.user_id}).[/green]")
        elif pilihan == "2":
            akun = [u for u in user_service.semua_akun() if u.role == "pengguna"]
            table = Table(title="DAFTAR AKUN PENGGUNA", box=box.ROUNDED)
            for col in ["User ID", "Username", "Status", "Dibuat pada"]:
                table.add_column(col)
            for item in akun:
                table.add_row(item.user_id, item.username,
                              "Aktif" if item.aktif else "Nonaktif", item.dibuat_pada)
            if not akun:
                table.add_row("-", "Belum ada akun", "-", "-")
            console.print(table)
        elif pilihan == "3":
            user_id = Prompt.ask("User ID pengguna")
            target = user_service.cari_id(user_id)
            if target is None or target.role != "pengguna":
                raise ValueError("Akun pengguna tidak ditemukan.")
            status_baru = not target.aktif
            user_service.ubah_status(user_id, status_baru)
            console.print(f"[green]Akun {target.username} sekarang {'aktif' if status_baru else 'nonaktif'}.[/green]")
        elif pilihan == "4":
            user_id = Prompt.ask("User ID pengguna")
            password = Prompt.ask("Password baru", password=True)
            konfirmasi = Prompt.ask("Ulangi password baru", password=True)
            if password != konfirmasi:
                raise ValueError("Konfirmasi password tidak sama.")
            user_service.reset_password(user_id, password)
            console.print("[green]Password pengguna berhasil direset.[/green]")
        jeda()


def menu_tiket_pengguna(akun) -> None:
    tampilkan_header("TIKET PARKIR SAYA", "Tiket yang terhubung dengan akun Anda")
    items = [t for t in service.tiket_milik_user(akun.user_id) if t.status == "Aktif"]
    table = Table(box=box.ROUNDED, header_style="bold cyan")
    for col in ["ID Tiket", "Plat Nomor", "Jenis", "Waktu Masuk", "Status"]:
        table.add_column(col)
    for item in items:
        table.add_row(item.id_tiket, item.plat_nomor, item.jenis_kendaraan,
                      item.waktu_masuk.strftime("%d-%m-%Y %H:%M"), item.status)
    if not items:
        table.add_row("-", "Belum ada tiket aktif", "-", "-", "-")
    console.print(table)


def menu_riwayat_pengguna(akun) -> None:
    tampilkan_header("RIWAYAT PARKIR SAYA", "Hanya transaksi yang terhubung dengan akun Anda")
    items = [t for t in service.tiket_milik_user(akun.user_id) if t.status != "Aktif"]
    table = Table(box=box.ROUNDED, header_style="bold cyan")
    for col in ["ID", "Plat Nomor", "Jenis", "Masuk", "Keluar", "Durasi", "Biaya", "Status"]:
        table.add_column(col, overflow="fold")
    for item in items:
        table.add_row(item.id_tiket, item.plat_nomor, item.jenis_kendaraan,
                      item.waktu_masuk.strftime("%d/%m %H:%M"),
                      item.waktu_keluar.strftime("%d/%m %H:%M") if item.waktu_keluar else "-",
                      f"{item.durasi_jam} jam" if item.durasi_jam else "-",
                      rupiah(item.biaya) if item.biaya is not None else "-", item.status)
    if not items:
        table.add_row("-", "Belum ada riwayat", "-", "-", "-", "-", "-", "-")
    console.print(table)


def menu_pencarian_pengguna(akun) -> None:
    tampilkan_header("PENCARIAN TIKET SAYA", "Pencarian dibatasi pada tiket milik akun Anda")
    kata_kunci = Prompt.ask("Masukkan ID tiket atau plat nomor")
    hasil = [t for t in service.tiket_milik_user(akun.user_id)
             if kata_kunci.strip().upper() in t.id_tiket
             or kata_kunci.strip().upper().replace(" ", "") in t.plat_nomor.replace(" ", "")]
    table = Table(title="HASIL PENCARIAN", box=box.ROUNDED)
    for col in ["ID Tiket", "Plat Nomor", "Jenis", "Waktu Masuk", "Status", "Biaya"]:
        table.add_column(col)
    for item in hasil:
        table.add_row(item.id_tiket, item.plat_nomor, item.jenis_kendaraan,
                      item.waktu_masuk.strftime("%d-%m-%Y %H:%M"), item.status,
                      rupiah(item.biaya) if item.biaya is not None else "-")
    if not hasil:
        table.add_row("-", "Tiket tidak ditemukan", "-", "-", "-", "-")
    console.print(table)


def menu_profil(akun) -> None:
    tampilkan_header("PROFIL SAYA", "Informasi akun yang sedang digunakan")
    table = Table(box=box.ROUNDED)
    table.add_column("Informasi")
    table.add_column("Detail")
    table.add_row("User ID", akun.user_id)
    table.add_row("Username", akun.username)
    table.add_row("Role", akun.role.title())
    table.add_row("Status", "Aktif" if akun.aktif else "Nonaktif")
    table.add_row("Dibuat pada", akun.dibuat_pada)
    console.print(table)


def dashboard_pengguna(akun) -> None:
    aksi = {
        "1": lambda: menu_tiket_pengguna(akun),
        "2": lambda: menu_pencarian_pengguna(akun),
        "3": lambda: menu_riwayat_pengguna(akun),
        "4": menu_pengaturan_tarif_baca,
        "5": menu_kapasitas,
        "6": lambda: menu_profil(akun),
    }
    while auth_service.pengguna_aktif is not None:
        tampilkan_header("DASHBOARD PENGGUNA", f"Selamat datang, {akun.username}")
        table = Table(title="MENU PENGGUNA", box=box.ROUNDED, header_style="bold green")
        table.add_column("No", justify="center")
        table.add_column("Menu")
        table.add_column("Keterangan", style="dim")
        for row in [
            ("1", "Tiket Parkir Saya", "Lihat tiket aktif milik sendiri"),
            ("2", "Pencarian Tiket", "Cari tiket pribadi berdasarkan ID atau plat"),
            ("3", "Riwayat Parkir Saya", "Lihat transaksi pribadi yang selesai/dibatalkan"),
            ("4", "Informasi Tarif", "Lihat tarif Motor dan Mobil"),
            ("5", "Informasi Kapasitas", "Lihat kapasitas dan slot tersedia"),
            ("6", "Profil Saya", "Lihat informasi akun"),
            ("0", "Logout", "Keluar dari akun Pengguna"),
        ]:
            table.add_row(*row)
        console.print(table)
        pilihan = Prompt.ask("Pilih menu", choices=["0", "1", "2", "3", "4", "5", "6"])
        if pilihan == "0":
            auth_service.logout()
            console.print("[green]Logout berhasil. Kembali ke halaman login.[/green]")
            return
        try:
            aksi[pilihan]()
        except (ValueError, OSError) as exc:
            console.print(Panel(f"[red]{exc}[/red]", border_style="red"))
        jeda()


def menu_pengaturan_tarif_baca() -> None:
    tampilkan_header("INFORMASI TARIF", "Tarif parkir yang berlaku saat ini")
    tarif = service.pengaturan()["tarif"]
    table = Table(box=box.ROUNDED)
    table.add_column("Jenis Kendaraan")
    table.add_column("Tarif per Jam", justify="right")
    table.add_row("Motor", rupiah(tarif["Motor"]))
    table.add_row("Mobil", rupiah(tarif["Mobil"]))
    console.print(table)


def dashboard_admin() -> None:
    aksi = {
        "1": menu_masuk, "2": menu_daftar_aktif, "3": menu_pencarian,
        "4": menu_keluar, "5": menu_riwayat, "6": menu_laporan,
        "7": menu_kapasitas, "8": menu_pengaturan_tarif,
        "9": menu_pembatalan, "10": menu_diagnostik,
        "11": menu_manajemen_pengguna,
    }
    while auth_service.pengguna_aktif is not None:
        tabel_menu()
        pilihan = Prompt.ask("Pilih menu", choices=["0"] + [str(i) for i in range(1, 12)])
        if pilihan == "0":
            auth_service.logout()
            console.print("[green]Logout berhasil. Kembali ke halaman login.[/green]")
            return
        try:
            aksi[pilihan]()
        except (ValueError, OSError) as exc:
            console.print(Panel(f"[bold red]Proses tidak dapat dilakukan[/bold red]\n{exc}", border_style="red"))
        jeda()


def setup_admin_awal() -> None:
    if auth_service.admin_sudah_ada():
        return
    tampilkan_header("INISIALISASI ADMIN", "Buat akun administrator pertama kali")
    console.print("[yellow]Belum ada akun Admin. Buat username dan password Admin untuk memulai aplikasi.[/yellow]")
    while True:
        username = Prompt.ask("Username Admin")
        password = Prompt.ask("Password Admin (minimal 8 karakter)", password=True)
        konfirmasi = Prompt.ask("Ulangi password Admin", password=True)
        if password != konfirmasi:
            console.print("[red]Konfirmasi password tidak sama.[/red]")
            continue
        try:
            akun = auth_service.buat_admin_awal(username, password)
            console.print(f"[green]Akun Admin {akun.username} berhasil dibuat.[/green]")
            jeda()
            return
        except ValueError as exc:
            console.print(f"[red]{exc}[/red]")


def main() -> None:
    try:
        setup_admin_awal()
        while True:
            tampilkan_header("SISTEM MANAJEMEN PARKIR", "Aplikasi PBO • Kelompok 2")
            console.print(Panel("[bold cyan]HALAMAN AWAL[/bold cyan]\n1. Login\n0. Keluar aplikasi", border_style="cyan"))
            pilihan_awal = Prompt.ask("Pilih menu", choices=["0", "1"], default="1")
            if pilihan_awal == "0":
                console.print("[bold cyan]Program selesai. Data tetap tersimpan.[/bold cyan]")
                return
            console.print("[bold cyan]LOGIN[/bold cyan]")
            username = Prompt.ask("Username")
            password = Prompt.ask("Password", password=True)
            try:
                akun = auth_service.login(username, password)
                console.print(f"[green]Login berhasil. Role: {akun.role.title()}[/green]")
                if akun.role == "admin":
                    dashboard_admin()
                else:
                    dashboard_pengguna(akun)
            except ValueError as exc:
                console.print(f"[red]{exc}[/red]")
                jeda()
    except KeyboardInterrupt:
        console.print("\n[bold yellow]Program dihentikan oleh pengguna.[/bold yellow]")


if __name__ == "__main__":
    main()
