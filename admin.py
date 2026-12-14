# admin.py - aturan untuk Panel admin: pengecekan, setujui, dan tolak komunitas
import storage
import akun
from models import Komunitas

NAMA_MINIMAL = 5
NAMA_MAKSIMAL = 40
DESKRIPSI_MINIMAL = 30
UMUR_PEMILIK_MINIMAL = 18

# Semua komunitas yang berstatus menunggu
def komunitas_menunggu():
    hasil = []
    for komunitas in storage.baca_komunitas():
        if komunitas.status == "menunggu":
            hasil.append(komunitas)
    return hasil

# Empat pengecekan otomatis. Tiap pengecekan berupa (tulisan, lolos).
def cek_komunitas(komunitas):
    nama = komunitas.nama.strip()

    nama_dipakai = False
    for lain in storage.baca_komunitas():
        if lain.id != komunitas.id and lain.nama.strip().lower() == nama.lower():
            nama_dipakai = True

    pemilik = storage.cari_akun_id(komunitas.pemilik)
    if pemilik is None:
        tulisan_umur = "Data pemilik tidak ditemukan"
        lolos_umur = False
    else:
        tulisan_umur = "Umur pemilik minimal 18 tahun"
        umur = akun.umur_akun(pemilik)
        lolos_umur = umur is not None and umur >= UMUR_PEMILIK_MINIMAL

    lolos_nama = len(nama) >= NAMA_MINIMAL and len(nama) <= NAMA_MAKSIMAL
    lolos_deskripsi = len(komunitas.deskripsi.strip()) >= DESKRIPSI_MINIMAL
    return [
        ("Nama 5 sampai 40 karakter", lolos_nama),
        ("Nama belum dipakai komunitas lain", not nama_dipakai),
        ("Deskripsi minimal 30 karakter", lolos_deskripsi),
        (tulisan_umur, lolos_umur),
    ]

# Ubah status satu komunitas lalu simpan. Kembalikan komunitasnya, None kalau tidak ada.
def ubah_status(id_komunitas, status_baru):
    semua = storage.baca_komunitas()
    for komunitas in semua:
        if komunitas.id == id_komunitas:
            komunitas.status = status_baru
            storage.simpan_komunitas(semua)
            return komunitas
    return None

# Setujui komunitas dan beri tahu pemiliknya. Kembalikan (berhasil, pesan).
def setujui(id_komunitas):
    komunitas = ubah_status(id_komunitas, "disetujui")
    if komunitas is None:
        return False, "Komunitas tidak ditemukan"
    isi = f'Komunitas "{komunitas.nama}" disetujui dan sekarang tampil di pencarian'
    storage.tambah_notifikasi(komunitas.pemilik, "status", isi, komunitas.id)
    return True, "Komunitas disetujui"

# Tolak komunitas, alasan wajib diisi. Kembalikan (berhasil, pesan).
def tolak(id_komunitas, alasan):
    alasan = alasan.strip()
    if alasan == "":
        return False, "Alasan penolakan belum diisi"
    komunitas = ubah_status(id_komunitas, "ditolak")
    if komunitas is None:
        return False, "Komunitas tidak ditemukan"
    isi = f'Komunitas "{komunitas.nama}" ditolak. Alasan: {alasan}'
    storage.tambah_notifikasi(komunitas.pemilik, "status", isi, komunitas.id)
    return True, "Komunitas ditolak"

# Khusus uji: tambah dua komunitas berstatus menunggu supaya panel admin ada isinya.
# Yang pertama lolos semua pengecekan, yang kedua gagal semuanya.
def tambah_contoh_uji():
    contoh = [
        ("Komunitas Contoh Satu", "Hobi", "Surabaya", -7.2575, 112.7521,
         "Pemula", 15, "U009", "Ini komunitas contoh untuk menguji panel admin."),
        ("Abc", "Hobi", "Surabaya", -7.2575, 112.7521,
         "Pemula", 15, "U999", "Terlalu pendek"),
    ]
    for (nama, kategori, kota, lat, lon, level, umur_min, pemilik, deskripsi) in contoh:
        baru = Komunitas(storage.id_berikutnya("komunitas.txt", "K"), nama, kategori,
                         "Kegiatan umum", deskripsi, kota, lat, lon, level, umur_min,
                         pemilik, "menunggu")
        storage.tambah_baris("komunitas.txt", baru.ke_baris())

STATUS_KOMUNITAS = ["menunggu", "disetujui", "ditolak"]


def semua_komunitas_filter(status_filter="semua"):
    hasil = []
    for kom in storage.baca_komunitas():
        if status_filter == "semua" or kom.status == status_filter:
            hasil.append(kom)
    return hasil


def ubah_komunitas_admin(id_komunitas, nama, kategori, aktivitas, deskripsi, kota, level, umur_teks, status_baru):
    import pemilik
    import lokasi

    pesan = pemilik.validasi_komunitas(nama, aktivitas, deskripsi, kota, id_komunitas)
    if pesan != "":
        return False, pesan
    if status_baru not in STATUS_KOMUNITAS:
        return False, "Status komunitas tidak valid"
    try:
        umur_min = int(str(umur_teks).strip())
    except ValueError:
        return False, "Batas umur harus berupa angka"
    if umur_min < 0:
        return False, "Batas umur tidak boleh negatif"

    titik = lokasi.koordinat(kota)
    if titik is None:
        return False, "Kota belum dipilih"

    semua = storage.baca_komunitas()
    for kom in semua:
        if kom.id == id_komunitas:
            kom.nama = nama.strip()
            kom.kategori = kategori
            kom.aktivitas = aktivitas.strip()
            kom.deskripsi = deskripsi.strip()
            kom.kota = kota
            kom.lat = titik[0]
            kom.lon = titik[1]
            kom.level = level
            kom.umur_min = umur_min
            kom.status = status_baru
            storage.simpan_komunitas(semua)
            return True, "Data komunitas diperbarui"
    return False, "Komunitas tidak ditemukan"