# models.py - class data untuk ActiFind

# Hapus tanda | dan baris baru supaya file .txt tidak rusak
def bersihkan(teks):
    return str(teks).replace("|", " ").replace("\n", " ").strip()

# Data satu komunitas
class Komunitas:
    def __init__(self, id, nama, kategori, aktivitas, deskripsi,
                 kota, lat, lon, level, umur_min, pemilik, status):
        self.id = id
        self.nama = nama
        self.kategori = kategori
        self.aktivitas = aktivitas
        self.deskripsi = deskripsi
        self.kota = kota
        self.lat = lat
        self.lon = lon
        self.level = level
        self.umur_min = umur_min
        self.pemilik = pemilik
        self.status = status

    # Ubah objek jadi satu baris teks untuk komunitas.txt
    def ke_baris(self):
        bagian = [self.id, self.nama, self.kategori, self.aktivitas,
                  self.deskripsi, self.kota, self.lat, self.lon,
                  self.level, self.umur_min, self.pemilik, self.status]
        hasil = []
        for b in bagian:
            hasil.append(bersihkan(b))
        return "|".join(hasil)

# Data satu akun
class Akun:
    def __init__(self, id, username, password_hash, nama, tgl_lahir, peran):
        self.id = id
        self.username = username
        self.password_hash = password_hash
        self.nama = nama
        self.tgl_lahir = tgl_lahir
        self.peran = peran

    # Ubah objek jadi satu baris teks untuk akun.txt
    def ke_baris(self):
        bagian = [self.id, self.username, self.password_hash,
                  self.nama, self.tgl_lahir, self.peran]
        hasil = []
        for b in bagian:
            hasil.append(bersihkan(b))
        return "|".join(hasil)

# Baca satu baris komunitas.txt, kembalikan None kalau barisnya rusak
def buat_komunitas_dari_baris(baris):
    bagian = baris.strip().split("|")
    if len(bagian) != 12:
        return None
    try:
        lat = float(bagian[6])
        lon = float(bagian[7])
        umur_min = int(bagian[9])
    except ValueError:
        return None
    return Komunitas(bagian[0], bagian[1], bagian[2], bagian[3], bagian[4],
                     bagian[5], lat, lon, bagian[8], umur_min,
                     bagian[10], bagian[11])

# Baca satu baris akun.txt, kembalikan None kalau barisnya rusak
def buat_akun_dari_baris(baris):
    bagian = baris.strip().split("|")
    if len(bagian) != 6:
        return None
    return Akun(bagian[0], bagian[1], bagian[2],
                bagian[3], bagian[4], bagian[5])