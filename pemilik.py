# pemilik.py - aturan untuk pemilik komunitas: buat, ubah, hapus, jadwal, pengumuman, dan kode
import akun
import data_gabung
import lokasi
import storage
from models import Komunitas

KATEGORI = ["Olahraga", "Teknologi", "Seni", "Musik", "Budaya",
            "Kuliner", "Lingkungan", "Edukasi", "Kerajinan"]
LEVEL = ["Pemula", "Menengah"]
PILIHAN_UMUR = ["13", "15", "17", "18", "21"]
MAKS_KOMUNITAS = 3
UMUR_PEMILIK_MINIMAL = 18
NAMA_MINIMAL = 5
NAMA_MAKSIMAL = 40
DESKRIPSI_MINIMAL = 30
JUDUL_MINIMAL = 3
PENGUMUMAN_MINIMAL = 5

# Komunitas yang dimiliki satu akun
def komunitas_milik(id_akun):
    hasil = []
    for komunitas in storage.baca_komunitas():
        if komunitas.pemilik == id_akun:
            hasil.append(komunitas)
    return hasil

# Komunitas yang diikuti atau dimintai bergabung oleh satu akun.
# Kembalikan daftar pasangan (komunitas, status) dengan status "anggota", "menunggu", atau "ditolak".
def komunitas_diikuti(id_akun):
    hasil = []
    for komunitas in storage.baca_komunitas():
        if komunitas.pemilik != id_akun and komunitas.status == "disetujui":
            status = data_gabung.status_pengguna(id_akun, komunitas.id)
            if status != "belum":
                hasil.append((komunitas, status))
    return hasil

# Cek isian formulir komunitas, urut dari atas ke bawah.
# id_pengecualian dipakai saat mengubah (nama komunitas itu sendiri tidak dihitung kembar).
# Kembalikan pesan kesalahan, atau "" kalau semuanya benar.
def validasi_komunitas(nama, aktivitas, deskripsi, kota, id_pengecualian=""):
    nama = nama.strip()
    aktivitas = aktivitas.strip()
    deskripsi = deskripsi.strip()
    if nama == "":
        return "Nama komunitas belum diisi"
    if len(nama) < NAMA_MINIMAL:
        return f"Nama komunitas minimal {NAMA_MINIMAL} karakter, baru {len(nama)} karakter"
    if len(nama) > NAMA_MAKSIMAL:
        return f"Nama komunitas maksimal {NAMA_MAKSIMAL} karakter, sekarang {len(nama)} karakter"
    if "|" in nama:
        return "Nama komunitas tidak boleh memuat tanda |"
    for lain in storage.baca_komunitas():
        if lain.id != id_pengecualian and lain.nama.strip().lower() == nama.lower():
            return "Nama komunitas sudah dipakai"
    if aktivitas == "":
        return "Jenis aktivitas belum diisi"
    if "|" in aktivitas:
        return "Jenis aktivitas tidak boleh memuat tanda |"
    if deskripsi == "":
        return "Deskripsi belum diisi"
    if len(deskripsi) < DESKRIPSI_MINIMAL:
        return f"Deskripsi minimal {DESKRIPSI_MINIMAL} karakter, baru {len(deskripsi)} karakter"
    if "|" in deskripsi:
        return "Deskripsi tidak boleh memuat tanda |"
    if lokasi.koordinat(kota) is None:
        return "Kota belum dipilih"
    return ""

# Cek apakah satu akun boleh membuat komunitas baru. Kembalikan pesan, atau "" kalau boleh.
def cek_boleh_membuat(pemilik):
    umur = akun.umur_akun(pemilik)
    if umur is None or umur < UMUR_PEMILIK_MINIMAL:
        return f"Umur pemilik minimal {UMUR_PEMILIK_MINIMAL} tahun untuk membuat komunitas"
    jumlah = 0
    for komunitas in komunitas_milik(pemilik.id):
        if komunitas.status != "ditolak":
            jumlah += 1
    if jumlah >= MAKS_KOMUNITAS:
        return f"Satu akun maksimal memiliki {MAKS_KOMUNITAS} komunitas"
    return ""

# Buat komunitas baru berstatus menunggu persetujuan admin. Kembalikan (berhasil, pesan).
def buat_komunitas(pemilik, nama, kategori, aktivitas, deskripsi, kota, level, umur_teks):
    pesan = cek_boleh_membuat(pemilik)
    if pesan != "":
        return False, pesan
    pesan = validasi_komunitas(nama, aktivitas, deskripsi, kota)
    if pesan != "":
        return False, pesan
    titik = lokasi.koordinat(kota)
    baru = Komunitas(storage.id_berikutnya("komunitas.txt", "K"), nama.strip(), kategori,
                     aktivitas.strip(), deskripsi.strip(), kota, titik[0], titik[1],
                     level, int(umur_teks), pemilik.id, "menunggu")
    if storage.tambah_baris("komunitas.txt", baru.ke_baris()):
        return True, "Komunitas diajukan. Admin akan memeriksanya dulu."
    return False, "Komunitas gagal disimpan, coba lagi"

# Ubah data komunitas (status tidak berubah). Kembalikan (berhasil, pesan).
def ubah_komunitas(id_komunitas, nama, kategori, aktivitas, deskripsi, kota, level, umur_teks):
    pesan = validasi_komunitas(nama, aktivitas, deskripsi, kota, id_komunitas)
    if pesan != "":
        return False, pesan
    semua = storage.baca_komunitas()
    for komunitas in semua:
        if komunitas.id == id_komunitas:
            titik = lokasi.koordinat(kota)
            komunitas.nama = nama.strip()
            komunitas.kategori = kategori
            komunitas.aktivitas = aktivitas.strip()
            komunitas.deskripsi = deskripsi.strip()
            komunitas.kota = kota
            komunitas.lat = titik[0]
            komunitas.lon = titik[1]
            komunitas.level = level
            komunitas.umur_min = int(umur_teks)
            storage.simpan_komunitas(semua)
            return True, "Perubahan disimpan"
    return False, "Komunitas tidak ditemukan"

# Hapus komunitas beserta kode, permintaan, jadwal, pengumuman, dan minat yang terkait
def hapus_komunitas(id_komunitas):
    sisa = []
    for komunitas in storage.baca_komunitas():
        if komunitas.id != id_komunitas:
            sisa.append(komunitas)
    storage.simpan_komunitas(sisa)
    for nama_file in ["anggota.txt", "permintaan.txt", "jadwal.txt", "pengumuman.txt", "minat.txt"]:
        tersisa = []
        for data in storage.baca_tabel(nama_file):
            if data["id_komunitas"] != id_komunitas:
                tersisa.append(data)
        storage.simpan_tabel(nama_file, tersisa)

# Permintaan gabung yang menunggu untuk satu komunitas, berupa pasangan (permintaan, pemohon)
def permintaan_menunggu(id_komunitas):
    hasil = []
    for permintaan in storage.baca_permintaan():
        if permintaan["id_komunitas"] == id_komunitas and permintaan["status"] == "menunggu":
            pemohon = storage.cari_akun_id(permintaan["id_akun"])
            if pemohon is not None:
                hasil.append((permintaan, pemohon))
    return hasil

# Semua kode anggota satu komunitas, berupa pasangan (kode, nama pemakai atau "")
def daftar_kode(id_komunitas):
    hasil = []
    for data in storage.baca_anggota(id_komunitas):
        nama_pemakai = ""
        if data["dipakai_oleh"] != "-":
            pemakai = storage.cari_akun_id(data["dipakai_oleh"])
            if pemakai is not None:
                nama_pemakai = pemakai.nama
        hasil.append((data["kode"], nama_pemakai))
    return hasil

# Cek tanggal berformat TTTT-BB-HH. Kembalikan pesan kesalahan, atau "" kalau benar.
def cek_tanggal_jadwal(teks):
    bagian = teks.strip().split("-")
    if len(bagian) != 3 or len(bagian[0]) != 4 or len(bagian[1]) != 2 or len(bagian[2]) != 2:
        return "Format tanggal harus TTTT-BB-HH, contoh 2026-12-20"
    if not (bagian[0].isdigit() and bagian[1].isdigit() and bagian[2].isdigit()):
        return "Tanggal hanya boleh berisi angka, contoh 2026-12-20"
    return akun.cek_tanggal(bagian[0], bagian[1], bagian[2])

# Cek jam berformat JJ.MM. Kembalikan pesan kesalahan, atau "" kalau benar.
def cek_jam(teks):
    bagian = teks.strip().split(".")
    if len(bagian) != 2 or len(bagian[0]) != 2 or len(bagian[1]) != 2:
        return "Format jam harus JJ.MM, contoh 06.30"
    if not (bagian[0].isdigit() and bagian[1].isdigit()):
        return "Jam hanya boleh berisi angka, contoh 06.30"
    if int(bagian[0]) > 23 or int(bagian[1]) > 59:
        return "Jam tidak valid, jam 00 sampai 23 dan menit 00 sampai 59"
    return ""

# Tambah satu jadwal setelah dicek. Kembalikan (berhasil, pesan).
def tambah_jadwal(id_komunitas, tanggal, jam, judul, tempat):
    pesan = cek_tanggal_jadwal(tanggal)
    if pesan != "":
        return False, pesan
    pesan = cek_jam(jam)
    if pesan != "":
        return False, pesan
    judul = judul.strip()
    tempat = tempat.strip()
    if len(judul) < JUDUL_MINIMAL:
        return False, f"Judul minimal {JUDUL_MINIMAL} karakter, baru {len(judul)} karakter"
    if tempat == "":
        return False, "Tempat belum diisi"
    if storage.tambah_jadwal(id_komunitas, tanggal.strip(), jam.strip(), judul, tempat):
        return True, "Jadwal ditambahkan"
    return False, "Jadwal gagal disimpan, coba lagi"

# Tulis pengumuman dan beri tahu semua anggota. Kembalikan (berhasil, pesan).
def tambah_pengumuman(komunitas, isi):
    isi = isi.strip()
    if isi == "":
        return False, "Pengumuman belum diisi"
    if len(isi) < PENGUMUMAN_MINIMAL:
        return False, f"Pengumuman minimal {PENGUMUMAN_MINIMAL} karakter, baru {len(isi)} karakter"
    if not storage.tambah_pengumuman(komunitas.id, isi):
        return False, "Pengumuman gagal disimpan, coba lagi"
    for data in storage.baca_anggota(komunitas.id):
        if data["dipakai_oleh"] != "-":
            storage.tambah_notifikasi(data["dipakai_oleh"], "pengumuman",
                                      komunitas.nama + ": " + isi, komunitas.id)
    return True, "Pengumuman dikirim"