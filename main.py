# main.py - jendela utama ActiFind
import customtkinter as ctk

import storage
import komponen
from pages_a import HalamanMulai, HalamanNotifikasi, HalamanKelola
from pages_b import (
    HalamanJelajah, HalamanCari, HalamanDetail,
    HalamanBeranda, HalamanTerdekat, HalamanMinat
)
from pages_c import (
    HalamanGabung, HalamanKartuAnggota, HalamanKomunitasSaya,
    HalamanBuatKomunitas, HalamanDashboard
)

LEBAR = 380
TINGGI = 680

HALAMAN = {}
HALAMAN["beranda"] = HalamanBeranda
HALAMAN["notifikasi"] = HalamanNotifikasi
HALAMAN["jelajah"] = HalamanJelajah
HALAMAN["cari"] = HalamanCari
HALAMAN["detail"] = HalamanDetail
HALAMAN["terdekat"] = HalamanTerdekat
HALAMAN["minat"] = HalamanMinat
HALAMAN["kelola"] = HalamanKelola
HALAMAN["gabung"] = HalamanGabung
HALAMAN["kartu"] = HalamanKartuAnggota
HALAMAN["saya"] = HalamanKomunitasSaya
HALAMAN["buat"] = HalamanBuatKomunitas
HALAMAN["dashboard"] = HalamanDashboard


class Aplikasi(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ActiFind")
        self.geometry(f"{LEBAR}x{TINGGI}")
        self.resizable(False, False)
        self.configure(fg_color=komponen.PUTIH)

        self.akun_aktif = None   # akun yang sedang masuk
        self.halaman = None      # halaman yang sedang tampil
        self.sekarang = None     # (class, data) halaman yang sedang tampil
        self.riwayat = []        # halaman-halaman sebelumnya, untuk tombol kembali

        storage.siapkan_data()
        self.tampilkan(HalamanMulai)

    # Ganti halaman: hancurkan yang lama, buat yang baru.
    # data berisi isian tambahan untuk halaman, misalnya id komunitas.
    def tampilkan(self, kelas_halaman, **data):
        baru = (kelas_halaman, data)
        # Simpan halaman sekarang ke riwayat, kecuali yang dimuat ulang
        if self.sekarang is not None and self.sekarang != baru:
            self.riwayat.append(self.sekarang)
        self.pasang(kelas_halaman, data)

    # Pasang satu halaman: hancurkan yang lama, buat yang baru
    def pasang(self, kelas_halaman, data):
        if self.halaman is not None:
            self.halaman.destroy()
        self.sekarang = (kelas_halaman, data)
        self.halaman = kelas_halaman(self, self, **data)
        self.halaman.pack(fill="both", expand=True)

    # Kembali ke halaman sebelumnya (kalau ada)
    def kembali(self):
        if len(self.riwayat) > 0:
            kelas_halaman, data = self.riwayat.pop()
            self.pasang(kelas_halaman, data)

    # Buka halaman utama berdasarkan namanya, misalnya "beranda" atau "notifikasi"
    def buka(self, nama, **data):
        if nama in HALAMAN:
            self.tampilkan(HALAMAN[nama], **data)
        else:
            komponen.tampilkan_popup(self, "Segera hadir",
                                     "Halaman " + nama + " belum dibuat.")

    # Halaman pertama setelah masuk: Beranda kalau sudah ada, kalau belum Notifikasi
    def buka_awal(self):
        if "beranda" in HALAMAN:
            self.tampilkan(HALAMAN["beranda"])
        else:
            self.tampilkan(HALAMAN["notifikasi"])

    # Keluar dari akun, kembali ke halaman Mulai
    def keluar(self):
        self.akun_aktif = None
        self.riwayat = []
        self.tampilkan(HalamanMulai)


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    aplikasi = Aplikasi()
    aplikasi.mainloop()