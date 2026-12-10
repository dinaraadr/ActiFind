# navigasi.py - bar menu bawah yang dipakai semua halaman utama
import customtkinter as ctk

import ilustrasi
import komponen as k
import storage

# Urutan menu: (nama halaman, titik tengah ikon dari kiri jendela)
MENU = [("beranda", 46), ("jelajah", 118), ("terdekat", 191),
        ("notifikasi", 263), ("saya", 335)]


# Satu tombol menu bergambar ikon. Saat diklik, membuka halaman bernama nama.
class TombolMenu(ctk.CTkButton):
    def __init__(self, induk, app, nama, aktif):
        gambar = ilustrasi.buat_ikon_bar(nama, aktif)
        foto = ctk.CTkImage(light_image=gambar, dark_image=gambar, size=(28, 28))
        if aktif:
            warna = k.BIRU_MUDA
        else:
            warna = "transparent"
        super().__init__(induk, image=foto, text="", command=self.buka,
                         width=52, height=44, corner_radius=22,
                         fg_color=warna, hover_color=k.BIRU_MUDA)
        self.foto = foto
        self.app = app
        self.nama = nama

    def buka(self):
        self.app.buka(self.nama)


# Bar menu: lima ikon, yang aktif berlatar biru muda, dan angka merah di ikon notifikasi
class BarNavigasi(ctk.CTkFrame):
    def __init__(self, induk, app, halaman_aktif):
        super().__init__(induk, fg_color=k.PUTIH, corner_radius=0,
                         width=380, height=59)
        # Garis tipis di atas bar
        ctk.CTkFrame(self, fg_color="#ECEFF6", width=380, height=1,
                     corner_radius=0).place(x=0, y=0)

        for (nama, tengah) in MENU:
            tombol = TombolMenu(self, app, nama, nama == halaman_aktif)
            tombol.place(x=tengah - 26, y=10)

        # Angka merah: jumlah notifikasi yang belum dibaca
        if app.akun_aktif is not None:
            jumlah = storage.jumlah_belum_dibaca(app.akun_aktif.id)
            if jumlah > 0:
                if jumlah < 10:
                    teks = str(jumlah)
                else:
                    teks = "9+"
                ctk.CTkLabel(self, text=teks, width=17, height=17,
                             corner_radius=8, fg_color=k.MERAH,
                             text_color=k.PUTIH,
                             font=k.buat_font(10, True)).place(x=270, y=9)