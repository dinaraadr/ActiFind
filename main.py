# main.py - jendela utama ActiFind
import customtkinter as ctk

import storage
import komponen
from pages_a import HalamanMulai, HalamanNotifikasi
from pages_b import HalamanJelajah, HalamanCari

LEBAR = 380
TINGGI = 680

# Daftar halaman utama: nama halaman -> class halamannya.
# Tiap anggota menambahkan halamannya di sini, misalnya HALAMAN["beranda"] = HalamanBeranda.
HALAMAN = {}
HALAMAN["notifikasi"] = HalamanNotifikasi
HALAMAN["jelajah"] = HalamanJelajah
HALAMAN["cari"] = HalamanCari


class Aplikasi(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ActiFind")
        self.geometry(f"{LEBAR}x{TINGGI}")
        self.resizable(False, False)
        self.configure(fg_color=komponen.PUTIH)

        self.akun_aktif = None   # akun yang sedang masuk
        self.halaman = None      # halaman yang sedang tampil

        storage.siapkan_data()
        self.tampilkan(HalamanMulai)

    # Ganti halaman: hancurkan yang lama, buat yang baru.
    # data berisi isian tambahan untuk halaman, misalnya id komunitas.
    def tampilkan(self, kelas_halaman, **data):
        if self.halaman is not None:
            self.halaman.destroy()
        self.halaman = kelas_halaman(self, self, **data)
        self.halaman.pack(fill="both", expand=True)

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
        self.tampilkan(HalamanMulai)


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    aplikasi = Aplikasi()
    aplikasi.mainloop()