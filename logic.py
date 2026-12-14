# logic.py - aturan pencarian, penyaring, dan jarak komunitas
import math
from datetime import date

import lokasi
import storage

BATAS_JARAK = [1, 2, 5, 10]    # pilihan batas jarak di halaman Terdekat (km)
RADIUS_BUMI = 6371             # jari-jari bumi dalam km


# Jarak dua titik di permukaan bumi dengan rumus Haversine, hasilnya dalam km.
# Parameter berupa lintang dan bujur dalam derajat.
def hitung_jarak(lat1, lon1, lat2, lon2):
    # Selisih lintang dan bujur diubah dari derajat ke radian
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (math.sin(d_lat / 2) ** 2
         + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2))
         * math.sin(d_lon / 2) ** 2)
    sudut = 2 * math.asin(math.sqrt(a))
    return RADIUS_BUMI * sudut

# Jarak ditulis dengan koma desimal, misalnya 2.1 jadi "2,1 km"
def tulis_jarak(km):
    return f"{km:.1f}".replace(".", ",") + " km"

# Semua komunitas yang sudah disetujui admin
def komunitas_disetujui():
    hasil = []
    for komunitas in storage.baca_komunitas():
        if komunitas.status == "disetujui":
            hasil.append(komunitas)
    return hasil

# Daftar kategori yang ada di data, tanpa pengulangan dan urut abjad
def daftar_kategori():
    hasil = []
    for komunitas in komunitas_disetujui():
        if komunitas.kategori not in hasil:
            hasil.append(komunitas.kategori)
    hasil.sort()
    return hasil

# Saring daftar komunitas. kategori atau level berisi None kalau tidak dipakai.
def saring(daftar, kategori=None, level=None):
    hasil = []
    for komunitas in daftar:
        cocok = True
        if kategori is not None and komunitas.kategori != kategori:
            cocok = False
        if level is not None and komunitas.level != level:
            cocok = False
        if cocok:
            hasil.append(komunitas)
    return hasil

# Hitung berapa kata kunci yang ada di nama, kategori, aktivitas, atau kota
def hitung_kecocokan(komunitas, kata_kunci):
    teks = (komunitas.nama + " " + komunitas.kategori + " " +
            komunitas.aktivitas + " " + komunitas.kota).lower()
    skor = 0
    for kata in kata_kunci:
        if kata in teks:
            skor += 1
    return skor

# Kunci pengurutan hasil cari: skor terbesar dulu, lalu nama sesuai abjad
def kunci_urut_cari(pasangan):
    skor, komunitas = pasangan
    return (-skor, komunitas.nama.lower())

# Cari komunitas. Kalimat dipecah per kata, tiap kata dicocokkan, lalu hasil
# diurutkan dari yang paling banyak cocok. Kembalikan daftar komunitas.
def cari(kalimat):
    kata_kunci = kalimat.lower().split()
    if len(kata_kunci) == 0:
        return []
    pasangan = []
    for komunitas in komunitas_disetujui():
        skor = hitung_kecocokan(komunitas, kata_kunci)
        if skor > 0:
            pasangan.append((skor, komunitas))
    pasangan.sort(key=kunci_urut_cari)
    hasil = []
    for (skor, komunitas) in pasangan:
        hasil.append(komunitas)
    return hasil

# Kunci pengurutan hasil terdekat: jarak paling kecil dulu
def kunci_urut_jarak(pasangan):
    return pasangan[0]

# Komunitas dalam batas_km dari satu kota, diurutkan dari yang terdekat.
# Kembalikan daftar pasangan (jarak, komunitas).
def terdekat(nama_kota, batas_km):
    titik = lokasi.koordinat(nama_kota)
    if titik is None:
        return []
    pasangan = []
    for komunitas in komunitas_disetujui():
        jarak = hitung_jarak(titik[0], titik[1], komunitas.lat, komunitas.lon)
        if jarak <= batas_km:
            pasangan.append((jarak, komunitas))
    pasangan.sort(key=kunci_urut_jarak)
    return pasangan

# Jarak satu komunitas dari satu kota, None kalau kotanya tidak dikenal
def jarak_ke(nama_kota, komunitas):
    titik = lokasi.koordinat(nama_kota)
    if titik is None:
        return None
    return hitung_jarak(titik[0], titik[1], komunitas.lat, komunitas.lon)

# Jumlah anggota satu komunitas: banyaknya kode anggota yang sudah dipakai
def jumlah_anggota(id_komunitas):
    jumlah = 0
    for data in storage.baca_anggota(id_komunitas):
        if data["dipakai_oleh"] != "-":
            jumlah += 1
    return jumlah

NAMA_HARI = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]

# Hari singkat dari tanggal TTTT-BB-HH, misalnya "2026-12-13" jadi "Min"
def hari_singkat(tanggal_teks):
    try:
        tanggal = date.fromisoformat(tanggal_teks)
    except ValueError:
        return "-"
    return NAMA_HARI[tanggal.weekday()]

# Angka tanggal saja, misalnya "2026-12-07" jadi 7
def angka_tanggal(tanggal_teks):
    bagian = tanggal_teks.split("-")
    if len(bagian) != 3 or not bagian[2].isdigit():
        return 0
    return int(bagian[2])

# Jadwal satu komunitas yang belum lewat, urut dari yang paling dekat
def jadwal_mendatang(id_komunitas):
    hari_ini = date.today().isoformat()
    hasil = []
    for jadwal in storage.baca_jadwal(id_komunitas):
        if jadwal["tanggal"] >= hari_ini:
            hasil.append(jadwal)
    return hasil