# storage.py - membaca dan menulis file .txt untuk ActiFind
import os

from models import buat_komunitas_dari_baris, buat_akun_dari_baris

FOLDER_DATA = "data"
FOLDER_AWAL = "data_awal"

DAFTAR_FILE = [
    "komunitas.txt", "akun.txt", "minat.txt", "notifikasi.txt",
    "anggota.txt", "permintaan.txt", "jadwal.txt", "pengumuman.txt",
]

# Gabungkan nama folder data dengan nama file
def jalur(nama_file):
    return os.path.join(FOLDER_DATA, nama_file)

# Pastikan folder data dan 8 file .txt ada.
# Kalau belum ada, salin dari data_awal atau buat file kosong.
def siapkan_data():
    try:
        os.makedirs(FOLDER_DATA, exist_ok=True)
    except OSError:
        print("Peringatan: folder data tidak bisa dibuat")
        return

    for nama in DAFTAR_FILE:
        if not os.path.exists(jalur(nama)):
            isi = ""
            asal = os.path.join(FOLDER_AWAL, nama)
            if os.path.exists(asal):
                try:
                    with open(asal, "r", encoding="utf-8") as f:
                        isi = f.read()
                except (OSError, UnicodeDecodeError):
                    isi = ""
            try:
                with open(jalur(nama), "w", encoding="utf-8") as f:
                    f.write(isi)
            except OSError:
                print("Peringatan: file", nama, "tidak bisa dibuat")

# Baca file, kembalikan daftar baris yang tidak kosong
def baca_baris(nama_file):
    hasil = []
    try:
        with open(jalur(nama_file), "r", encoding="utf-8") as f:
            for baris in f:
                baris = baris.strip()
                if baris != "":
                    hasil.append(baris)
    except (OSError, UnicodeDecodeError):
        print("Peringatan: file", nama_file, "tidak bisa dibaca")
    return hasil

# Timpa isi file dengan daftar baris, kembalikan True kalau berhasil
def tulis_baris(nama_file, daftar_baris):
    try:
        with open(jalur(nama_file), "w", encoding="utf-8") as f:
            for baris in daftar_baris:
                f.write(baris + "\n")
        return True
    except OSError:
        print("Peringatan: file", nama_file, "tidak bisa ditulis")
        return False

# Tambah satu baris di akhir file, kembalikan True kalau berhasil
def tambah_baris(nama_file, baris):
    try:
        with open(jalur(nama_file), "a", encoding="utf-8") as f:
            f.write(baris + "\n")
        return True
    except OSError:
        print("Peringatan: file", nama_file, "tidak bisa ditulis")
        return False

# Hitung id baru, misalnya K025 setelah K024
def id_berikutnya(nama_file, awalan):
    terbesar = -1
    for baris in baca_baris(nama_file):
        id_lama = baris.split("|")[0]
        if id_lama.startswith(awalan):
            angka = id_lama[len(awalan):]
            if angka.isdigit() and int(angka) > terbesar:
                terbesar = int(angka)
    return f"{awalan}{terbesar + 1:03d}"


# ---------- Komunitas ----------

# Baca semua komunitas jadi daftar objek Komunitas
def baca_komunitas():
    hasil = []
    for baris in baca_baris("komunitas.txt"):
        komunitas = buat_komunitas_dari_baris(baris)
        if komunitas is not None:
            hasil.append(komunitas)
        else:
            print("Peringatan: satu baris komunitas rusak dilewati")
    return hasil

# Simpan daftar objek Komunitas ke komunitas.txt
def simpan_komunitas(daftar):
    baris_baru = []
    for komunitas in daftar:
        baris_baru.append(komunitas.ke_baris())
    return tulis_baris("komunitas.txt", baris_baru)

# Cari satu komunitas dari id-nya, None kalau tidak ada
def cari_komunitas_id(id_komunitas):
    for komunitas in baca_komunitas():
        if komunitas.id == id_komunitas:
            return komunitas
    return None


# ---------- Akun ----------

# Baca semua akun jadi daftar objek Akun
def baca_akun():
    hasil = []
    for baris in baca_baris("akun.txt"):
        akun = buat_akun_dari_baris(baris)
        if akun is not None:
            hasil.append(akun)
        else:
            print("Peringatan: satu baris akun rusak dilewati")
    return hasil

# Simpan daftar objek Akun ke akun.txt
def simpan_akun(daftar):
    baris_baru = []
    for akun in daftar:
        baris_baru.append(akun.ke_baris())
    return tulis_baris("akun.txt", baris_baru)

# Cari satu akun dari id-nya, None kalau tidak ada
def cari_akun_id(id_akun):
    for akun in baca_akun():
        if akun.id == id_akun:
            return akun
    return None

# Cari akun dari username (huruf besar dan kecil dianggap sama)
def cari_akun_username(username):
    for akun in baca_akun():
        if akun.username.lower() == username.lower():
            return akun
    return None