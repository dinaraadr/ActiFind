# data_gabung.py - aturan bergabung ke komunitas, kode anggota, dan status pengguna
import storage
import akun

ALASAN_MINIMAL = 5

# Awalan kode dari huruf pertama tiap kata, misalnya "Sidoarjo Cycling Club" jadi "SCC"
def awalan_kode(nama_komunitas):
    hasil = ""
    for kata in nama_komunitas.split():
        if kata[0].isalpha():
            hasil += kata[0].upper()
    if hasil == "":
        return "KOM"
    return hasil[:4]

# Buat kode baru yang belum dipakai untuk satu komunitas, misalnya "SCC-001"
def buat_kode(komunitas):
    awalan = awalan_kode(komunitas.nama)
    nomor = len(storage.baca_anggota(komunitas.id)) + 1
    kode = f"{awalan}-{nomor:03d}"
    while storage.cari_kode(kode) is not None:
        nomor += 1
        kode = f"{awalan}-{nomor:03d}"
    storage.tambah_kode(kode, komunitas.id)
    return kode

# Buat kode baru lalu langsung diberikan kepada satu akun (untuk permintaan yang diterima)
def beri_kode_anggota(komunitas, id_akun):
    kode = buat_kode(komunitas)
    storage.pakai_kode(kode, id_akun)
    return kode

# Kode anggota milik satu akun di satu komunitas, "-" kalau belum punya
def kode_anggota(id_akun, id_komunitas):
    for data in storage.baca_anggota(id_komunitas):
        if data["dipakai_oleh"] == id_akun:
            return data["kode"]
    return "-"

# Status pengguna terhadap satu komunitas: "anggota", "menunggu", "ditolak", atau "belum"
def status_pengguna(id_akun, id_komunitas):
    if kode_anggota(id_akun, id_komunitas) != "-":
        return "anggota"
    status = "belum"
    for permintaan in storage.baca_permintaan():
        if permintaan["id_akun"] == id_akun and permintaan["id_komunitas"] == id_komunitas:
            if permintaan["status"] == "menunggu":
                return "menunggu"
            if permintaan["status"] == "ditolak":
                status = "ditolak"
    return status

# Tanggal bergabung (TTTT-BB-HH) dari permintaan yang diterima, "-" kalau tidak ada
def tanggal_bergabung(id_akun, id_komunitas):
    hasil = "-"
    for permintaan in storage.baca_permintaan():
        if (permintaan["id_akun"] == id_akun and permintaan["id_komunitas"] == id_komunitas
                and permintaan["status"] == "diterima"):
            hasil = permintaan["waktu"][:10]
    return hasil

# Cek aturan umum bergabung. Kembalikan pesan kesalahan, atau "" kalau boleh.
def cek_boleh_gabung(pengguna, komunitas):
    if komunitas.status != "disetujui":
        return "Komunitas ini belum disetujui admin"
    if komunitas.pemilik == pengguna.id:
        return "Ini komunitas milikmu sendiri"
    status = status_pengguna(pengguna.id, komunitas.id)
    if status == "anggota":
        return "Kamu sudah menjadi anggota komunitas ini"
    if status == "menunggu":
        return "Permintaanmu masih menunggu persetujuan pemilik"
    umur = akun.umur_akun(pengguna)
    if umur is not None and umur < komunitas.umur_min:
        return f"Komunitas ini untuk umur {komunitas.umur_min} tahun ke atas"
    return ""

# Beri tahu pemilik bahwa ada yang ingin bergabung. Kalimatnya dipakai halaman
# Notifikasi untuk mencocokkan permintaan, jadi jangan diubah-ubah.
def beri_tahu_pemilik(pengguna, komunitas):
    isi = f"{pengguna.nama} ingin bergabung ke {komunitas.nama}"
    return storage.tambah_notifikasi(komunitas.pemilik, "permintaan", isi, komunitas.id)

# Gabung dengan kode anggota dari pengurus (langsung menjadi anggota).
# Kembalikan (True, kode) kalau berhasil, atau (False, pesan kesalahan).
def gabung_dengan_kode(pengguna, komunitas, kode):
    pesan = cek_boleh_gabung(pengguna, komunitas)
    if pesan != "":
        return False, pesan
    kode = kode.strip().upper()
    if kode == "":
        return False, "Kode anggota belum diisi"
    data = storage.cari_kode(kode)
    if data is None:
        return False, "Kode anggota tidak ditemukan"
    if data["id_komunitas"] != komunitas.id:
        return False, "Kode ini bukan untuk komunitas ini"
    if data["dipakai_oleh"] != "-":
        return False, "Kode ini sudah dipakai orang lain"
    storage.pakai_kode(kode, pengguna.id)
    storage.tambah_permintaan(pengguna.id, komunitas.id, "kode", "-", "diterima")
    isi = f"{pengguna.nama} bergabung ke {komunitas.nama} dengan kode anggota {kode}"
    storage.tambah_notifikasi(komunitas.pemilik, "status", isi, komunitas.id)
    return True, kode

# Ajukan permintaan sebagai anggota baru (menunggu persetujuan pemilik).
# Kembalikan (berhasil, pesan).
def ajukan_permintaan(pengguna, komunitas, alasan):
    pesan = cek_boleh_gabung(pengguna, komunitas)
    if pesan != "":
        return False, pesan
    alasan = alasan.strip()
    if alasan == "":
        return False, "Alasan bergabung belum diisi"
    if len(alasan) < ALASAN_MINIMAL:
        return False, f"Alasan minimal {ALASAN_MINIMAL} karakter, baru {len(alasan)} karakter"
    id_baru = storage.tambah_permintaan(pengguna.id, komunitas.id, "baru", alasan, "menunggu")
    if id_baru is None:
        return False, "Permintaan gagal disimpan, coba lagi"
    beri_tahu_pemilik(pengguna, komunitas)
    return True, "Permintaan terkirim. Tunggu persetujuan dari pemilik."