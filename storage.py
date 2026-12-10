# storage.py - membaca dan menulis file .txt untuk ActiFind
import os
from datetime import datetime

from models import bersihkan, buat_komunitas_dari_baris, buat_akun_dari_baris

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

    # ---------- Data tabel (minat, notifikasi, anggota, dll) ----------

# Nama kolom tiap file. Kolom kosong diisi tanda "-".
KOLOM = {
    "minat.txt": ["id_akun", "id_komunitas"],
    "notifikasi.txt": ["id", "id_akun", "jenis", "isi",
                       "id_komunitas", "waktu", "dibaca"],
    "anggota.txt": ["kode", "id_komunitas", "dipakai_oleh"],
    "permintaan.txt": ["id", "id_akun", "id_komunitas", "jenis",
                       "alasan", "status", "waktu"],
    "jadwal.txt": ["id", "id_komunitas", "tanggal", "jam",
                   "judul", "tempat"],
    "pengumuman.txt": ["id", "id_komunitas", "waktu", "isi"],
}

# Waktu sekarang untuk dicatat, contoh 2026-12-08 15:30
def waktu_sekarang():
    return datetime.now().strftime("%Y-%m-%d %H:%M")

# Baca file jadi daftar dictionary, baris rusak dilewati
def baca_tabel(nama_file):
    kolom = KOLOM[nama_file]
    hasil = []
    for baris in baca_baris(nama_file):
        bagian = baris.split("|")
        if len(bagian) == len(kolom):
            data = {}
            for i in range(len(kolom)):
                data[kolom[i]] = bagian[i]
            hasil.append(data)
        else:
            print("Peringatan: satu baris", nama_file, "rusak dilewati")
    return hasil

# Ubah satu dictionary jadi satu baris teks
def baris_dari_data(nama_file, data):
    bagian = []
    for nama_kolom in KOLOM[nama_file]:
        bagian.append(bersihkan(data[nama_kolom]))
    return "|".join(bagian)

# Timpa seluruh isi file dengan daftar dictionary
def simpan_tabel(nama_file, daftar):
    baris_baru = []
    for data in daftar:
        baris_baru.append(baris_dari_data(nama_file, data))
    return tulis_baris(nama_file, baris_baru)

# Tambah satu dictionary di akhir file
def tambah_data(nama_file, data):
    return tambah_baris(nama_file, baris_dari_data(nama_file, data))


# ---------- Minat ----------

# Daftar id komunitas yang disimpan satu akun
def baca_minat(id_akun):
    hasil = []
    for data in baca_tabel("minat.txt"):
        if data["id_akun"] == id_akun:
            hasil.append(data["id_komunitas"])
    return hasil

# Simpan ke daftar minat, False kalau sudah pernah disimpan
def tambah_minat(id_akun, id_komunitas):
    if id_komunitas in baca_minat(id_akun):
        return False
    data = {"id_akun": id_akun, "id_komunitas": id_komunitas}
    return tambah_data("minat.txt", data)

# Keluarkan dari daftar minat (komunitasnya tidak dihapus)
def hapus_minat(id_akun, id_komunitas):
    sisa = []
    for data in baca_tabel("minat.txt"):
        if data["id_akun"] != id_akun or data["id_komunitas"] != id_komunitas:
            sisa.append(data)
    return simpan_tabel("minat.txt", sisa)


# ---------- Notifikasi ----------

# jenis: permintaan, hasil, pengumuman, atau status. dibaca: 0 = belum, 1 = sudah.
def tambah_notifikasi(id_akun, jenis, isi, id_komunitas="-"):
    data = {
        "id": id_berikutnya("notifikasi.txt", "N"),
        "id_akun": id_akun,
        "jenis": jenis,
        "isi": isi,
        "id_komunitas": id_komunitas,
        "waktu": waktu_sekarang(),
        "dibaca": "0",
    }
    return tambah_data("notifikasi.txt", data)

# Notifikasi satu akun, yang terbaru di atas
def baca_notifikasi(id_akun):
    hasil = []
    for data in baca_tabel("notifikasi.txt"):
        if data["id_akun"] == id_akun:
            hasil.append(data)
    hasil.reverse()
    return hasil

# Jumlah notifikasi yang belum dibaca (untuk angka merah di menu)
def jumlah_belum_dibaca(id_akun):
    jumlah = 0
    for data in baca_notifikasi(id_akun):
        if data["dibaca"] == "0":
            jumlah += 1
    return jumlah

# Tandai semua notifikasi satu akun sebagai sudah dibaca
def tandai_dibaca(id_akun):
    semua = baca_tabel("notifikasi.txt")
    for data in semua:
        if data["id_akun"] == id_akun:
            data["dibaca"] = "1"
    return simpan_tabel("notifikasi.txt", semua)


# ---------- Kode anggota ----------

# Semua kode milik satu komunitas
def baca_anggota(id_komunitas):
    hasil = []
    for data in baca_tabel("anggota.txt"):
        if data["id_komunitas"] == id_komunitas:
            hasil.append(data)
    return hasil

# Cari satu kode, None kalau tidak ada
def cari_kode(kode):
    for data in baca_tabel("anggota.txt"):
        if data["kode"] == kode:
            return data
    return None

# Simpan kode baru yang belum dipakai ("-" artinya belum dipakai)
def tambah_kode(kode, id_komunitas):
    data = {"kode": kode, "id_komunitas": id_komunitas, "dipakai_oleh": "-"}
    return tambah_data("anggota.txt", data)

# Tandai kode dipakai oleh satu akun, False kalau kode tidak ada atau sudah dipakai
def pakai_kode(kode, id_akun):
    semua = baca_tabel("anggota.txt")
    ketemu = False
    for data in semua:
        if data["kode"] == kode and data["dipakai_oleh"] == "-":
            data["dipakai_oleh"] = id_akun
            ketemu = True
    if ketemu:
        return simpan_tabel("anggota.txt", semua)
    return False


# ---------- Permintaan gabung ----------

# Semua permintaan dari semua komunitas
def baca_permintaan():
    return baca_tabel("permintaan.txt")

# jenis: kode atau baru. status: menunggu, diterima, atau ditolak.
# Kembalikan id permintaan, atau None kalau gagal disimpan.
def tambah_permintaan(id_akun, id_komunitas, jenis, alasan, status):
    id_baru = id_berikutnya("permintaan.txt", "P")
    data = {
        "id": id_baru,
        "id_akun": id_akun,
        "id_komunitas": id_komunitas,
        "jenis": jenis,
        "alasan": alasan,
        "status": status,
        "waktu": waktu_sekarang(),
    }
    if tambah_data("permintaan.txt", data):
        return id_baru
    return None

# Ubah status satu permintaan, misalnya dari menunggu jadi diterima
def ubah_status_permintaan(id_permintaan, status_baru):
    semua = baca_tabel("permintaan.txt")
    for data in semua:
        if data["id"] == id_permintaan:
            data["status"] = status_baru
    return simpan_tabel("permintaan.txt", semua)


# ---------- Jadwal ----------

# Kunci pengurutan: tanggal dulu, lalu jam
def kunci_jadwal(data):
    return data["tanggal"] + " " + data["jam"]

# Jadwal satu komunitas, urut dari yang paling awal
def baca_jadwal(id_komunitas):
    hasil = []
    for data in baca_tabel("jadwal.txt"):
        if data["id_komunitas"] == id_komunitas:
            hasil.append(data)
    return sorted(hasil, key=kunci_jadwal)

def tambah_jadwal(id_komunitas, tanggal, jam, judul, tempat):
    data = {
        "id": id_berikutnya("jadwal.txt", "J"),
        "id_komunitas": id_komunitas,
        "tanggal": tanggal,
        "jam": jam,
        "judul": judul,
        "tempat": tempat,
    }
    return tambah_data("jadwal.txt", data)

def hapus_jadwal(id_jadwal):
    sisa = []
    for data in baca_tabel("jadwal.txt"):
        if data["id"] != id_jadwal:
            sisa.append(data)
    return simpan_tabel("jadwal.txt", sisa)


# ---------- Pengumuman ----------

# Pengumuman satu komunitas, yang terbaru di atas
def baca_pengumuman(id_komunitas):
    hasil = []
    for data in baca_tabel("pengumuman.txt"):
        if data["id_komunitas"] == id_komunitas:
            hasil.append(data)
    hasil.reverse()
    return hasil

def tambah_pengumuman(id_komunitas, isi):
    data = {
        "id": id_berikutnya("pengumuman.txt", "A"),
        "id_komunitas": id_komunitas,
        "waktu": waktu_sekarang(),
        "isi": isi,
    }
    return tambah_data("pengumuman.txt", data)