# notifikasi.py - aturan untuk halaman Notifikasi dan permintaan gabung
from datetime import datetime

import data_gabung
import storage

# Ubah waktu "2026-12-10 07:06" jadi tulisan seperti "5 menit lalu"
def waktu_relatif(waktu_teks):
    try:
        waktu = datetime.strptime(waktu_teks, "%Y-%m-%d %H:%M")
    except ValueError:
        return waktu_teks
    selisih = datetime.now() - waktu
    menit = int(selisih.total_seconds() // 60)
    if menit < 1:
        return "Baru saja"
    if menit < 60:
        return f"{menit} menit lalu"
    jam = menit // 60
    if jam < 24:
        return f"{jam} jam lalu"
    hari = jam // 24
    if hari == 1:
        return "Kemarin"
    if hari < 7:
        return f"{hari} hari lalu"
    return waktu_teks[:10]

# Dua huruf awal dari nama, misalnya "Rani Nur" jadi "RN"
def inisial(nama):
    hasil = ""
    for kata in nama.split():
        if len(hasil) < 2:
            hasil += kata[0].upper()
    if hasil == "":
        return "?"
    return hasil

# Daftar notifikasi satu akun (terbaru di atas).
# saringan: "semua", "belum" (belum dibaca), atau "permintaan".
def daftar_notifikasi(id_akun, saringan):
    hasil = []
    for notif in storage.baca_notifikasi(id_akun):
        tampil = True
        if saringan == "belum" and notif["dibaca"] != "0":
            tampil = False
        if saringan == "permintaan" and notif["jenis"] != "permintaan":
            tampil = False
        if tampil:
            hasil.append(notif)
    return hasil

# Buat notifikasi untuk pemilik saat ada yang meminta bergabung.
# Kalimatnya selalu "<nama pemohon> ingin bergabung ke <nama komunitas>".
def beri_tahu_pemilik(id_pemohon, id_komunitas):
    pemohon = storage.cari_akun_id(id_pemohon)
    komunitas = storage.cari_komunitas_id(id_komunitas)
    if pemohon is None or komunitas is None:
        return False
    return data_gabung.beri_tahu_pemilik(pemohon, komunitas)

# Cari permintaan yang masih menunggu untuk satu notifikasi permintaan.
# Cocok kalau komunitasnya sama dan isi notifikasi diawali nama pemohon.
def cari_permintaan(notif):
    if notif["jenis"] != "permintaan":
        return None
    for permintaan in storage.baca_permintaan():
        if permintaan["id_komunitas"] == notif["id_komunitas"] and permintaan["status"] == "menunggu":
            pemohon = storage.cari_akun_id(permintaan["id_akun"])
            if pemohon is not None and notif["isi"].startswith(pemohon.nama):
                return permintaan
    return None

# Terima atau tolak satu permintaan, lalu beri tahu pemohon. Kembalikan (berhasil, pesan).
def tangani_permintaan(id_permintaan, terima):
    permintaan = None
    for data in storage.baca_permintaan():
        if data["id"] == id_permintaan:
            permintaan = data
    if permintaan is None:
        return False, "Permintaan tidak ditemukan"
    komunitas = storage.cari_komunitas_id(permintaan["id_komunitas"])
    if komunitas is None:
        return False, "Komunitas tidak ditemukan"
    if terima:
        status = "diterima"
        kode = data_gabung.beri_kode_anggota(komunitas, permintaan["id_akun"])
        isi = f"Permintaanmu ke {komunitas.nama} diterima. Kode anggotamu: {kode}"
    else:
        status = "ditolak"
        isi = f"Permintaanmu ke {komunitas.nama} ditolak"
    storage.ubah_status_permintaan(id_permintaan, status)
    storage.tambah_notifikasi(permintaan["id_akun"], "hasil", isi, komunitas.id)
    return True, "Permintaan " + status

# Khusus uji: isi beberapa notifikasi contoh untuk akun ini.
# Kalau akun ini punya komunitas, dibuat juga satu permintaan gabung sungguhan.
def tambah_contoh_uji(id_akun):
    milik = []
    for komunitas in storage.baca_komunitas():
        if komunitas.pemilik == id_akun and komunitas.status == "disetujui":
            milik.append(komunitas)
    if len(milik) > 0:
        pemohon = "U001"
        if id_akun == "U001":
            pemohon = "U002"
        storage.tambah_permintaan(pemohon, milik[0].id, "baru", "Mau ikut kegiatan", "menunggu")
        beri_tahu_pemilik(pemohon, milik[0].id)
    storage.tambah_notifikasi(id_akun, "pengumuman", "Besok 06.00: Gowes santai alun-alun")
    storage.tambah_notifikasi(id_akun, "hasil", "Permintaanmu ke Sketch and Chill diterima")
    storage.tambah_notifikasi(id_akun, "status", "Futsal Ketintang cocok dengan minatmu")