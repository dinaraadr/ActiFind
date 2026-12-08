# akun.py - daftar, masuk, dan pengecekan akun
import hashlib
from datetime import date

import storage
from models import Akun

UMUR_MINIMAL = 13
PASSWORD_MINIMAL = 6

# Acak password dengan SHA-256, hasilnya teks 64 karakter
def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

# Susun tanggal lahir jadi TTTT-BB-HH, None kalau tidak valid (misal 31 Februari)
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

# Cek isian formulir daftar.
# Kembalikan pesan kesalahan, atau "" kalau semuanya benar.
def cek_daftar(nama, username, tahun, bulan, tanggal, password, ulangi):
    nama = nama.strip()
    username = username.strip()
    if nama == "" or username == "":
        return "Nama dan username tidak boleh kosong"
    if "|" in nama or "|" in username:
        return "Nama dan username tidak boleh memuat tanda |"
    if len(password) < PASSWORD_MINIMAL:
        return "Password minimal 6 karakter"
    if password != ulangi:
        return "Password dan pengulangannya tidak sama"
    tgl_lahir = susun_tanggal(tahun, bulan, tanggal)
    if tgl_lahir is None:
        return "Tanggal lahir belum lengkap atau tidak valid"
    if hitung_umur(tgl_lahir) < UMUR_MINIMAL:
        return "Umur minimal 13 tahun"
    if storage.cari_akun_username(username) is not None:
        return "Username sudah dipakai"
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