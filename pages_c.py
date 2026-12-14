# pages_c.py - halaman milik Haekal: Gabung, Komunitas saya, Kartu anggota, Buat komunitas, Dashboard
import customtkinter as ctk

import data_gabung
import ilustrasi
import komponen as k
import storage
from kartu import potong
from pages_a import buat_kepala, buat_isian, buat_label


# Pop up Berhasil bergabung! berisi kode anggota, dengan tombol Lihat kartu anggota
def tampilkan_berhasil(induk, komunitas, kode, perintah_kartu, perintah_nanti):
    jendela = ctk.CTkToplevel(induk)
    jendela.title("ActiFind")
    jendela.geometry("320x400")
    jendela.resizable(False, False)
    jendela.configure(fg_color=k.PUTIH)
    jendela.transient(induk.winfo_toplevel())

    gambar = ilustrasi.buat_lingkaran_centang()
    foto = ctk.CTkImage(light_image=gambar, dark_image=gambar, size=(64, 64))
    gambar_label = ctk.CTkLabel(jendela, image=foto, text="", width=64, height=64)
    gambar_label.foto = foto
    gambar_label.pack(pady=(28, 10))
    ctk.CTkLabel(jendela, text="Berhasil bergabung!", font=k.buat_font(20, True),
                 text_color=k.TEKS).pack()
    ctk.CTkLabel(jendela, text="Selamat datang di " + potong(komunitas.nama, 26) +
                 ".\nKode anggotamu sudah aktif.", font=k.buat_font(13),
                 text_color=k.ABU, justify="center").pack(pady=(8, 0))
    ctk.CTkLabel(jendela, text=kode, width=200, height=40, corner_radius=14,
                 fg_color=k.BIRU_MUDA, text_color=k.BIRU,
                 font=k.buat_font(16, True)).pack(pady=(16, 0))

    def lihat():
        jendela.destroy()
        perintah_kartu()

    def nanti():
        jendela.destroy()
        perintah_nanti()

    k.TombolTebal(jendela, "Lihat kartu anggota", lihat, lebar=260).pack(pady=(20, 0))
    ctk.CTkButton(jendela, text="Nanti saja", command=nanti, fg_color="transparent",
                  hover_color=k.BIRU_MUDA, text_color=k.ABU,
                  font=k.buat_font(13)).pack(pady=(6, 0))
    jendela.protocol("WM_DELETE_WINDOW", nanti)
    jendela.after(150, jendela.focus_force)
    return jendela


# Satu pilihan cara bergabung (seperti tombol radio): yang terpilih berbingkai biru
class PilihanCara(ctk.CTkButton):
    def __init__(self, induk, teks, nilai, halaman):
        super().__init__(induk, text=teks, command=self.dipilih, width=320,
                         height=52, corner_radius=16, fg_color=k.PUTIH,
                         hover_color=k.BIRU_MUDA, text_color=k.TEKS,
                         border_width=2, border_color=k.GARIS, anchor="w",
                         font=k.buat_font(14, True))
        self.teks_dasar = teks
        self.nilai = nilai
        self.halaman = halaman

    def dipilih(self):
        self.halaman.pilih_cara(self.nilai)

    def set_aktif(self, aktif):
        if aktif:
            self.configure(border_color=k.BIRU, fg_color=k.BIRU_MUDA,
                           text_color=k.BIRU, text="●  " + self.teks_dasar)
        else:
            self.configure(border_color=k.GARIS, fg_color=k.PUTIH,
                           text_color=k.TEKS, text="○  " + self.teks_dasar)


class HalamanGabung(ctk.CTkFrame):
    def __init__(self, master, app, id_komunitas):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app
        self.komunitas = storage.cari_komunitas_id(id_komunitas)
        self.cara = "kode"

        if self.komunitas is None:
            ctk.CTkLabel(self, text="Komunitas tidak ditemukan",
                         font=k.buat_font(15), text_color=k.ABU).place(
                             relx=0.5, y=300, anchor="center")
            ctk.CTkButton(self, text="Kembali", command=self.app.kembali,
                          width=100, height=34, corner_radius=17,
                          fg_color=k.BIRU_MUDA, hover_color=k.GARIS,
                          text_color=k.BIRU, font=k.buat_font(13, True)).place(
                              relx=0.5, y=350, anchor="center")
            return

        buat_kepala(self, "Gabung", potong(self.komunitas.nama, 32)).place(x=0, y=0)

        self.pilih_kode = PilihanCara(self, "Saya sudah anggota offline", "kode", self)
        self.pilih_kode.place(x=30, y=204)
        self.pilih_baru = PilihanCara(self, "Saya mau jadi anggota baru", "baru", self)
        self.pilih_baru.place(x=30, y=264)

        self.label_isi = buat_label(self, "Kode anggota")
        self.label_isi.place(x=30, y=333)
        self.isi_kolom = buat_isian(self)
        self.isi_kolom.place(x=30, y=358)
        self.isi_kolom.bind("<Return>", self.tekan_enter)
        self.petunjuk = ctk.CTkLabel(self, text="", font=k.buat_font(12),
                                     text_color=k.ABU, anchor="w", height=16)
        self.petunjuk.place(x=30, y=408)

        # Pesan kesalahan berwarna merah, kosong saat awal
        self.pesan = ctk.CTkLabel(self, text="", font=k.buat_font(12),
                                  text_color=k.MERAH, height=18)
        self.pesan.place(relx=0.5, y=441, anchor="center")

        self.tombol = k.TombolTebal(self, "Gabung sekarang", self.tekan_gabung, lebar=320)
        self.tombol.place(x=30, y=462)
        ctk.CTkButton(self, text="Batal", command=self.app.kembali,
                      fg_color="transparent", hover_color=k.BIRU_MUDA,
                      text_color=k.ABU, font=k.buat_font(14, True)).place(
                          relx=0.5, y=545, anchor="center")
        self.pilih_cara("kode")

    # Ganti cara bergabung: ubah tampilan pilihan, label, petunjuk, dan tulisan tombol
    def pilih_cara(self, cara):
        self.cara = cara
        self.pilih_kode.set_aktif(cara == "kode")
        self.pilih_baru.set_aktif(cara == "baru")
        self.isi_kolom.delete(0, "end")
        self.pesan.configure(text="")
        if cara == "kode":
            self.label_isi.configure(text="Kode anggota")
            self.petunjuk.configure(text="Kode dibagikan pengurus komunitas, contoh: SCC-001")
            self.tombol.depan.configure(text="Gabung sekarang")
        else:
            self.label_isi.configure(text="Alasan bergabung")
            self.petunjuk.configure(text="Tulis minimal 5 karakter, pemilik akan meninjaunya")
            self.tombol.depan.configure(text="Kirim permintaan")

    def tekan_enter(self, event):
        self.tekan_gabung()

    def tekan_gabung(self):
        teks = self.isi_kolom.get()
        pengguna = self.app.akun_aktif
        if self.cara == "kode":
            berhasil, hasil = data_gabung.gabung_dengan_kode(pengguna, self.komunitas, teks)
            if berhasil:
                tampilkan_berhasil(self, self.komunitas, hasil, self.lihat_kartu,
                                   self.app.kembali)
            else:
                self.pesan.configure(text=hasil)
        else:
            berhasil, hasil = data_gabung.ajukan_permintaan(pengguna, self.komunitas, teks)
            if berhasil:
                k.tampilkan_popup(self, "Permintaan terkirim", hasil,
                                  perintah=self.app.kembali)
            else:
                self.pesan.configure(text=hasil)

    def lihat_kartu(self):
        self.app.buka("kartu", id_komunitas=self.komunitas.id)