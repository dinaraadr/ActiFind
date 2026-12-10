# akun.py - daftar, masuk, dan pengecekan akun
import hashlib
from datetime import date

import storage
from models import Akun

UMUR_MINIMAL = 13
PASSWORD_MINIMAL = 6
NAMA_BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
              "Agustus", "September", "Oktober", "November", "Desember"]

# Acak password dengan SHA-256, hasilnya teks 64 karakter
def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

# True kalau tahun kabisat (Februari punya 29 hari)
def tahun_kabisat(tahun):
    if tahun % 400 == 0:
        return True
    if tahun % 100 == 0:
        return False
    return tahun % 4 == 0

# Jumlah hari dalam satu bulan pada tahun tertentu
def hari_dalam_bulan(tahun, bulan):
    if bulan == 2:
        if tahun_kabisat(tahun):
            return 29
        return 28
    if bulan in (4, 6, 9, 11):
        return 30
    return 31

# Cek tahun, bulan, dan tanggal lahir.
# Kembalikan pesan kesalahan, atau "" kalau tanggalnya ada di kalender.
def cek_tanggal(tahun, bulan, tanggal):
    try:
        t = int(tahun)
        b = int(bulan)
        h = int(tanggal)
    except (ValueError, TypeError):
        return "Tanggal lahir belum lengkap, pilih tahun, bulan, dan tanggal"
    if b < 1 or b > 12:
        return "Bulan lahir tidak valid"
    maksimal = hari_dalam_bulan(t, b)
    if h < 1 or h > maksimal:
        if b == 2 and maksimal == 28:
            return f"Februari {t} hanya sampai tanggal 28 (bukan kabisat)"
        return f"{NAMA_BULAN[b - 1]} {t} hanya sampai tanggal {maksimal}"
    return ""

# Susun tanggal lahir jadi TTTT-BB-HH, None kalau tidak valid
def susun_tanggal(tahun, bulan, tanggal):
    try:
        lahir = date(int(tahun), int(bulan), int(tanggal))
    except (ValueError, TypeError):
        return None
    return f"{lahir.year:04d}-{lahir.month:02d}-{lahir.day:02d}"

# Hitung umur dari tanggal lahir TTTT-BB-HH, None kalau formatnya salah
def hitung_umur(tgl_lahir):
    try:
        tahun, bulan, hari = tgl_lahir.split("-")
        lahir = date(int(tahun), int(bulan), int(hari))
    except ValueError:
        return None
    hari_ini = date.today()
    umur = hari_ini.year - lahir.year
    # Kurangi 1 kalau ulang tahun tahun ini belum lewat
    if hari_ini.month < lahir.month:
        umur -= 1
    elif hari_ini.month == lahir.month and hari_ini.day < lahir.day:
        umur -= 1
    return umur

# Umur satu akun
def umur_akun(akun):
    return hitung_umur(akun.tgl_lahir)

# Cek isian formulir daftar, urut dari kolom paling atas ke bawah.
# Setiap kesalahan punya pesan sendiri. Kembalikan "" kalau semuanya benar.
def cek_daftar(nama, username, tahun, bulan, tanggal, password, ulangi):
    nama = nama.strip()
    username = username.strip()

    if nama == "":
        return "Nama lengkap belum diisi"
    if "|" in nama:
        return "Nama lengkap tidak boleh memuat tanda |"
    if username == "":
        return "Username belum diisi"
    if "|" in username:
        return "Username tidak boleh memuat tanda |"
    if storage.cari_akun_username(username) is not None:
        return "Username sudah dipakai"

    pesan_tanggal = cek_tanggal(tahun, bulan, tanggal)
    if pesan_tanggal != "":
        return pesan_tanggal
    umur = hitung_umur(susun_tanggal(tahun, bulan, tanggal))
    if umur < 0:
        return "Tanggal lahir tidak boleh di masa depan"
    if umur < UMUR_MINIMAL:
        return f"Umur minimal {UMUR_MINIMAL} tahun, umurmu baru {umur} tahun"

    if password == "":
        return "Password belum diisi"
    if len(password) < PASSWORD_MINIMAL:
        return f"Password minimal {PASSWORD_MINIMAL} karakter, baru {len(password)} karakter"
    if ulangi == "":
        return "Ulangi password belum diisi"
    if password != ulangi:
        return "Password dan pengulangannya tidak sama"
    return ""

# Buat akun baru. Kembalikan (berhasil, pesan).
def daftar_akun(nama, username, tahun, bulan, tanggal, password, ulangi):
    pesan = cek_daftar(nama, username, tahun, bulan, tanggal, password, ulangi)
    if pesan != "":
        return False, pesan

    akun = Akun(
        storage.id_berikutnya("akun.txt", "U"),
        username.strip(),
        hash_password(password),
        nama.strip(),
        susun_tanggal(tahun, bulan, tanggal),
        "pengguna",
    )
    if storage.tambah_baris("akun.txt", akun.ke_baris()):
        return True, "Akun berhasil dibuat!"
    return False, "Akun gagal disimpan, coba lagi"

# Cek login. Kembalikan objek Akun kalau cocok, None kalau salah.
def masuk(username, password):
    akun = storage.cari_akun_username(username.strip())
    if akun is not None and akun.password_hash == hash_password(password):
        return akun
    return None

# True kalau akun ini admin
def adalah_admin(akun):
    return akun.peran == "admin"