# pages_b.py - halaman milik Naren: Jelajah, Cari, Beranda, Terdekat, Detail, Daftar minat
import customtkinter as ctk

import ilustrasi
import komponen as k
import logic
from kartu import KartuKomunitas
from navigasi import BarNavigasi


# Kolom cari dengan tombol kaca pembesar di kanan. Enter atau tombol memanggil perintah.
def buat_kolom_cari(induk, perintah_enter, perintah_tombol, teks_awal=""):
    kolom = ctk.CTkEntry(induk, width=342, height=44, corner_radius=16,
                         border_width=2, border_color=k.GARIS,
                         fg_color=k.BARIS_BELUM, text_color=k.TEKS,
                         placeholder_text="Cari sepeda, futsal, coding",
                         placeholder_text_color=k.ABU, font=k.buat_font(14))
    kolom.place(x=19, y=66)
    kolom.bind("<Return>", perintah_enter)
    if teks_awal != "":
        kolom.insert(0, teks_awal)

    gambar = ilustrasi.buat_ikon_bar("cari", False)
    foto = ctk.CTkImage(light_image=gambar, dark_image=gambar, size=(22, 22))
    tombol = ctk.CTkButton(induk, image=foto, text="", command=perintah_tombol,
                           width=34, height=34, corner_radius=12,
                           fg_color=k.BARIS_BELUM, hover_color=k.GARIS,
                           bg_color=k.BARIS_BELUM)
    tombol.foto = foto
    tombol.place(x=318, y=71)
    return kolom


# Chip yang tahu nilainya sendiri dan memberi tahu halaman saat diklik
class ChipPilihan(k.Chip):
    def __init__(self, induk, teks, nilai, halaman, jenis):
        super().__init__(induk, teks, self.dipilih)
        self.nilai = nilai
        self.halaman = halaman
        self.jenis = jenis

    def dipilih(self):
        self.halaman.pilih(self.jenis, self.nilai)


class HalamanJelajah(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app
        self.kategori = None    # None artinya semua kategori
        self.level = None       # None artinya semua level

        ctk.CTkLabel(self, text="Jelajah", font=k.buat_font(24, semi=True),
                     text_color=k.TEKS).place(x=19, y=40, anchor="w")
        self.kolom = buat_kolom_cari(self, self.tekan_enter, self.tekan_cari)

        # Baris chip kategori, bisa digeser ke samping
        baris_kategori = ctk.CTkScrollableFrame(
            self, orientation="horizontal", width=342, height=40,
            fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG)
        baris_kategori.place(x=19, y=120)
        self.chip_kategori = []
        pilihan = [("Semua", None)]
        for nama in logic.daftar_kategori():
            pilihan.append((nama, nama))
        for (teks, nilai) in pilihan:
            chip = ChipPilihan(baris_kategori, teks, nilai, self, "kategori")
            chip.pack(side="left", padx=(0, 8))
            self.chip_kategori.append(chip)

        # Baris chip level
        self.chip_level = []
        x = 19
        for (teks, nilai, lebar) in [("Semua level", None, 108), ("Pemula", "Pemula", 82),
                                     ("Menengah", "Menengah", 98)]:
            chip = ChipPilihan(self, teks, nilai, self, "level")
            chip.configure(width=lebar)
            chip.place(x=x, y=186)
            self.chip_level.append(chip)
            x += lebar + 8
        self.chip_kategori[0].set_aktif(True)
        self.chip_level[0].set_aktif(True)

        self.isi = ctk.CTkScrollableFrame(
            self, width=364, height=389, fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG)
        self.isi.place(x=0, y=228)
        self.muat_daftar()

        BarNavigasi(self, app, "jelajah").place(x=0, y=621)

    # Ubah pilihan kategori atau level, lalu perbarui chip dan daftarnya
    def pilih(self, jenis, nilai):
        if jenis == "kategori":
            self.kategori = nilai
        else:
            self.level = nilai
        for chip in self.chip_kategori:
            chip.set_aktif(chip.nilai == self.kategori)
        for chip in self.chip_level:
            chip.set_aktif(chip.nilai == self.level)
        self.muat_daftar()

    def muat_daftar(self):
        for anak in self.isi.winfo_children():
            anak.destroy()
        daftar = logic.saring(logic.komunitas_disetujui(), self.kategori,
                              self.level)
        ctk.CTkLabel(self.isi, text=str(len(daftar)) + " komunitas",
                     font=k.buat_font(12, True), text_color=k.ABU,
                     anchor="w").pack(anchor="w", padx=18, pady=(2, 8))
        if len(daftar) == 0:
            ctk.CTkLabel(self.isi, text="Belum ada komunitas untuk pilihan ini",
                         font=k.buat_font(13), text_color=k.ABU).pack(pady=(60, 0))
        for komunitas in daftar:
            KartuKomunitas(self.isi, komunitas, self.app).pack(
                fill="x", padx=(18, 6), pady=(0, 10))

    # Enter atau tombol kaca pembesar membuka halaman Cari dengan kata kunci ini
    def tekan_enter(self, event):
        self.tekan_cari()

    def tekan_cari(self):
        kalimat = self.kolom.get().strip()
        if kalimat != "":
            self.app.buka("cari", kalimat=kalimat)


class HalamanCari(ctk.CTkFrame):
    def __init__(self, master, app, kalimat=""):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app

        ctk.CTkLabel(self, text="Cari komunitas", font=k.buat_font(24, semi=True),
                     text_color=k.TEKS).place(x=19, y=40, anchor="w")
        self.kolom = buat_kolom_cari(self, self.tekan_enter, self.cari, kalimat)

        self.isi = ctk.CTkScrollableFrame(
            self, width=364, height=490, fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG)
        self.isi.place(x=0, y=122)

        BarNavigasi(self, app, "jelajah").place(x=0, y=621)
        self.cari()

    def tekan_enter(self, event):
        self.cari()

    # Cari sesuai isi kolom, lalu tampilkan hasil atau pesan ramah kalau tidak ada
    def cari(self):
        for anak in self.isi.winfo_children():
            anak.destroy()
        kalimat = self.kolom.get().strip()
        if kalimat == "":
            ctk.CTkLabel(self.isi, text="Ketik kata kunci di atas untuk\nmulai mencari komunitas.",
                         font=k.buat_font(13), text_color=k.ABU,
                         justify="center").pack(pady=(80, 0))
            return
        hasil = logic.cari(kalimat)
        if len(hasil) == 0:
            ctk.CTkLabel(self.isi, text="Belum ada yang cocok dengan \"" + kalimat +
                         "\".\nCoba kata kunci yang lebih umum, misalnya\n"
                         "nama kota, kategori, atau jenis kegiatan.",
                         font=k.buat_font(13), text_color=k.ABU,
                         justify="center").pack(pady=(80, 0))
            return
        ctk.CTkLabel(self.isi, text=str(len(hasil)) + " hasil, paling cocok di atas",
                     font=k.buat_font(12, True), text_color=k.ABU,
                     anchor="w").pack(anchor="w", padx=18, pady=(2, 8))
        for komunitas in hasil:
            KartuKomunitas(self.isi, komunitas, self.app).pack(
                fill="x", padx=(18, 6), pady=(0, 10))