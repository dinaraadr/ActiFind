# kartu.py - kartu satu komunitas, dipakai di Jelajah, Cari, Terdekat, dan halaman lain
import customtkinter as ctk

import ilustrasi
import komponen as k
import logic

# Potong teks yang terlalu panjang dan tambahkan "..." di ujungnya
def potong(teks, maksimal):
    if len(teks) <= maksimal:
        return teks
    return teks[:maksimal - 1] + "…"


class KartuKomunitas(k.Kartu):
    # tambahan: tulisan pengganti kota, misalnya jarak "2,1 km"
    def __init__(self, induk, komunitas, app, tambahan=""):
        super().__init__(induk)
        self.komunitas = komunitas
        self.app = app

        gambar = ilustrasi.buat_ubin_kategori(komunitas.kategori, 48)
        self.foto = ctk.CTkImage(light_image=gambar, dark_image=gambar,
                                 size=(48, 48))
        ctk.CTkLabel(self, image=self.foto, text="", width=48, height=48).pack(
            side="left", padx=(14, 10), pady=14)

        ctk.CTkButton(self, text="Lihat", command=self.buka_detail, width=56,
                      height=30, corner_radius=15, fg_color=k.BIRU_MUDA,
                      hover_color=k.GARIS, text_color=k.BIRU,
                      font=k.buat_font(13, True)).pack(side="right", padx=14)

        kolom = ctk.CTkFrame(self, fg_color="transparent")
        kolom.pack(side="left", pady=12)
        if tambahan == "":
            tempat = komunitas.kota
        else:
            tempat = tambahan
        jumlah = logic.jumlah_anggota(komunitas.id)
        ctk.CTkLabel(kolom, text=potong(komunitas.nama, 24),
                     font=k.buat_font(14, True), text_color=k.TEKS, anchor="w",
                     height=20).pack(anchor="w")
        ctk.CTkLabel(kolom, text=tempat + " - " + komunitas.level,
                     font=k.buat_font(12), text_color=k.ABU, anchor="w",
                     height=16).pack(anchor="w")
        ctk.CTkLabel(kolom, text=str(jumlah) + " anggota", font=k.buat_font(12),
                     text_color=k.BIRU, anchor="w", height=16).pack(anchor="w")

    def buka_detail(self):
        self.app.buka("detail", id_komunitas=self.komunitas.id)