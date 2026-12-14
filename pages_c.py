# pages_c.py - halaman milik Haekal: Gabung, Kartu anggota, Komunitas saya, Buat komunitas, Dashboard
import customtkinter as ctk

import data_gabung
import ilustrasi
import komponen as k
import lokasi
import logic
import notifikasi
import pemilik
import storage
from kartu import potong
from navigasi import BarNavigasi
from pages_a import buat_kepala, buat_isian, buat_label
from pages_b import TombolTab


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


# Menu pilihan (dropdown) dengan gaya yang sama di semua formulir
def buat_dropdown(induk, daftar, awal, lebar=320):
    pilihan = ctk.CTkOptionMenu(
        induk, values=daftar, width=lebar, height=40, corner_radius=14,
        fg_color=k.BIRU_MUDA, button_color=k.BIRU,
        button_hover_color=k.BIRU_TUA, text_color=k.TEKS,
        dropdown_fg_color=k.PUTIH, dropdown_text_color=k.TEKS,
        dropdown_hover_color=k.BIRU_MUDA, font=k.buat_font(14),
        dropdown_font=k.buat_font(14))
    pilihan.set(awal)
    return pilihan


# Pop up konfirmasi dengan tombol merah (misalnya Ya, hapus) dan tombol Batal
def tampilkan_konfirmasi(induk, judul, pesan, teks_ya, perintah_ya):
    jendela = ctk.CTkToplevel(induk)
    jendela.title("ActiFind")
    jendela.geometry("320x260")
    jendela.resizable(False, False)
    jendela.configure(fg_color=k.PUTIH)
    jendela.transient(induk.winfo_toplevel())

    ctk.CTkLabel(jendela, text=judul, font=k.buat_font(18, True),
                 text_color=k.TEKS).pack(pady=(26, 6))
    ctk.CTkLabel(jendela, text=pesan, font=k.buat_font(13), text_color=k.ABU,
                 wraplength=270, justify="center").pack(padx=20)

    def ya():
        jendela.destroy()
        perintah_ya()

    k.TombolTebal(jendela, teks_ya, ya, lebar=270, warna=k.MERAH,
                  warna_tepi=k.MERAH_TUA).pack(pady=(22, 0))
    ctk.CTkButton(jendela, text="Batal", command=jendela.destroy,
                  fg_color="transparent", hover_color=k.BIRU_MUDA,
                  text_color=k.ABU, font=k.buat_font(13)).pack(pady=(4, 0))
    jendela.after(150, jendela.focus_force)
    return jendela


class HalamanKartuAnggota(ctk.CTkFrame):
    def __init__(self, master, app, id_komunitas):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app
        komunitas = storage.cari_komunitas_id(id_komunitas)
        kode = "-"
        if komunitas is not None and app.akun_aktif is not None:
            kode = data_gabung.kode_anggota(app.akun_aktif.id, id_komunitas)

        buat_kepala(self, "Kartu anggota", "Tanda keanggotaanmu").place(x=0, y=0)

        if komunitas is None or kode == "-":
            ctk.CTkLabel(self, text="Kamu belum menjadi anggota komunitas ini",
                         font=k.buat_font(14), text_color=k.ABU).place(
                             relx=0.5, y=300, anchor="center")
        else:
            tanggal = data_gabung.tanggal_bergabung(app.akun_aktif.id, id_komunitas)
            kartu = ctk.CTkFrame(self, fg_color=k.BIRU, corner_radius=24,
                                 width=320, height=210)
            kartu.place(x=30, y=214)
            ctk.CTkLabel(kartu, text="ActiFind", font=k.buat_font(15, True),
                         text_color=k.PUTIH).place(x=22, y=18)
            ctk.CTkLabel(kartu, text="KARTU ANGGOTA", font=k.buat_font(11, True),
                         text_color="#D6E2FF").place(x=298, y=20, anchor="ne")
            ctk.CTkLabel(kartu, text=potong(app.akun_aktif.nama, 22),
                         font=k.buat_font(22, True), text_color=k.PUTIH).place(x=22, y=62)
            ctk.CTkLabel(kartu, text=potong(komunitas.nama, 32),
                         font=k.buat_font(14), text_color="#D6E2FF").place(x=22, y=98)
            ctk.CTkLabel(kartu, text=kode, width=150, height=40, corner_radius=12,
                         fg_color=k.PUTIH, text_color=k.BIRU,
                         font=k.buat_font(18, True)).place(x=22, y=146)
            ctk.CTkLabel(kartu, text="Bergabung\n" + tanggal, font=k.buat_font(12),
                         text_color="#D6E2FF", justify="right").place(
                             x=298, y=148, anchor="ne")

        ctk.CTkButton(self, text="Kembali", command=self.app.kembali,
                      fg_color="transparent", hover_color=k.BIRU_MUDA,
                      text_color=k.ABU, font=k.buat_font(14, True)).place(
                          relx=0.5, y=470, anchor="center")


# Satu komunitas di halaman Komunitas saya: ubin, nama, status berwarna, dan satu tombol
class KartuSaya(k.Kartu):
    def __init__(self, induk, komunitas, status, app, milik):
        super().__init__(induk)
        self.komunitas = komunitas
        self.app = app
        self.milik = milik
        self.status = status

        gambar = ilustrasi.buat_ubin_kategori(komunitas.kategori, 48)
        self.foto = ctk.CTkImage(light_image=gambar, dark_image=gambar, size=(48, 48))
        ctk.CTkLabel(self, image=self.foto, text="", width=48, height=48).pack(
            side="left", padx=(14, 10), pady=14)

        if milik:
            teks_tombol = "Kelola"
        elif status == "anggota":
            teks_tombol = "Kartu"
        else:
            teks_tombol = "Lihat"
        ctk.CTkButton(self, text=teks_tombol, command=self.tekan, width=60,
                      height=30, corner_radius=15, fg_color=k.BIRU_MUDA,
                      hover_color=k.GARIS, text_color=k.BIRU,
                      font=k.buat_font(13, True)).pack(side="right", padx=14)

        if status == "anggota" or status == "disetujui":
            latar = "#D9F7EE"
            warna = k.MINT_TUA
        elif status == "menunggu":
            latar = "#FFF0DC"
            warna = k.ORANYE_TUA
        else:
            latar = k.MERAH_MUDA
            warna = k.MERAH
        kolom = ctk.CTkFrame(self, fg_color="transparent")
        kolom.pack(side="left", pady=12)
        ctk.CTkLabel(kolom, text=potong(komunitas.nama, 22), font=k.buat_font(14, True),
                     text_color=k.TEKS, anchor="w", height=20).pack(anchor="w")
        ctk.CTkLabel(kolom, text=komunitas.kota + " - " + komunitas.level,
                     font=k.buat_font(12), text_color=k.ABU, anchor="w",
                     height=16).pack(anchor="w")
        ctk.CTkLabel(kolom, text=status, width=len(status) * 7 + 22, height=20,
                     corner_radius=10, fg_color=latar, text_color=warna,
                     font=k.buat_font(11, True)).pack(anchor="w", pady=(4, 0))

    def tekan(self):
        if self.milik:
            self.app.buka("dashboard", id_komunitas=self.komunitas.id)
        elif self.status == "anggota":
            self.app.buka("kartu", id_komunitas=self.komunitas.id)
        else:
            self.app.buka("detail", id_komunitas=self.komunitas.id)


class HalamanKomunitasSaya(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app

        ctk.CTkLabel(self, text="Komunitas saya", font=k.buat_font(24, semi=True),
                     text_color=k.TEKS).place(x=19, y=40, anchor="w")
        ctk.CTkButton(self, text="+ Buat", command=self.tekan_buat, width=84,
                      height=34, corner_radius=17, fg_color=k.BIRU,
                      hover_color=k.BIRU_TUA, text_color=k.PUTIH,
                      font=k.buat_font(14, True)).place(x=362, y=40, anchor="e")
        ctk.CTkButton(self, text="Keluar", command=self.app.keluar, width=60,
                      height=34, corner_radius=17, fg_color="transparent",
                      hover_color=k.BIRU_MUDA, text_color=k.ABU,
                      font=k.buat_font(14, True)).place(x=270, y=40, anchor="e")
        ctk.CTkButton(
                      self, text="Minat", command=lambda: self.app.buka("minat"), width=62,
                      height=34, corner_radius=17, fg_color=k.BIRU_MUDA,
                      hover_color=k.GARIS, text_color=k.BIRU,
                      font=k.buat_font(13, True)
        ).place(x=206, y=40, anchor="e")
        isi = ctk.CTkScrollableFrame(
            self, width=364, height=520, fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG)
        isi.place(x=0, y=82)

        milik = pemilik.komunitas_milik(app.akun_aktif.id)
        diikuti = pemilik.komunitas_diikuti(app.akun_aktif.id)
        if len(milik) == 0 and len(diikuti) == 0:
            ctk.CTkLabel(isi, text="Kamu belum punya atau mengikuti komunitas.\n"
                         "Jelajahi komunitas, atau buat sendiri\ndengan tombol + Buat.",
                         font=k.buat_font(13), text_color=k.ABU,
                         justify="center").pack(pady=(90, 0))
        if len(milik) > 0:
            ctk.CTkLabel(isi, text="Milikmu", font=k.buat_font(13, True),
                         text_color=k.ABU, anchor="w").pack(anchor="w", padx=18, pady=(4, 8))
        for komunitas in milik:
            KartuSaya(isi, komunitas, komunitas.status, app, True).pack(
                fill="x", padx=(18, 6), pady=(0, 10))
        if len(diikuti) > 0:
            ctk.CTkLabel(isi, text="Yang kuikuti", font=k.buat_font(13, True),
                         text_color=k.ABU, anchor="w").pack(anchor="w", padx=18, pady=(4, 8))
        for (komunitas, status) in diikuti:
            KartuSaya(isi, komunitas, status, app, False).pack(
                fill="x", padx=(18, 6), pady=(0, 10))

        BarNavigasi(self, app, "saya").place(x=0, y=621)

    def tekan_buat(self):
        self.app.buka("buat")


class HalamanBuatKomunitas(ctk.CTkFrame):
    # id_komunitas kosong artinya membuat baru, berisi artinya mengubah yang sudah ada
    def __init__(self, master, app, id_komunitas=""):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app
        self.komunitas = None
        if id_komunitas != "":
            self.komunitas = storage.cari_komunitas_id(id_komunitas)
        if self.komunitas is None:
            judul = "Buat komunitas"
            subjudul = "Ajukan komunitasmu"
        else:
            judul = "Ubah komunitas"
            subjudul = "Perbarui datanya"
        buat_kepala(self, judul, subjudul).place(x=0, y=0)

        self.isi = ctk.CTkScrollableFrame(
            self, width=364, height=490, fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG)
        self.isi.place(x=0, y=190)

        self.isi_nama = self.tambah_kolom("Nama komunitas (5 sampai 40 karakter)")
        self.pilih_kategori = self.tambah_dropdown("Kategori", pemilik.KATEGORI, "Olahraga")
        self.isi_aktivitas = self.tambah_kolom("Jenis aktivitas")

        buat_label(self.isi, "Deskripsi (minimal 30 karakter)").pack(
            anchor="w", padx=(30, 0), pady=(13, 0))
        self.isi_deskripsi = ctk.CTkTextbox(
            self.isi, width=320, height=84, corner_radius=16, border_width=2,
            border_color=k.GARIS, fg_color=k.PUTIH, text_color=k.TEKS,
            font=k.buat_font(14))
        self.isi_deskripsi.pack(anchor="w", padx=(30, 0), pady=(8, 0))

        self.pilih_kota = self.tambah_dropdown("Pilih kota (koordinat terisi otomatis)",
                                               lokasi.daftar_kota(), "Surabaya")
        self.pilih_level = self.tambah_dropdown("Level", pemilik.LEVEL, "Pemula")
        self.pilih_umur = self.tambah_dropdown("Batas umur minimal", pemilik.PILIHAN_UMUR, "13")

        self.pesan = ctk.CTkLabel(self.isi, text="", font=k.buat_font(12),
                                  text_color=k.MERAH, height=18)
        self.pesan.pack(pady=(10, 0))
        if self.komunitas is None:
            teks_tombol = "Ajukan komunitas"
        else:
            teks_tombol = "Simpan perubahan"
        k.TombolTebal(self.isi, teks_tombol, self.tekan_simpan,
                      lebar=320).pack(anchor="w", padx=(30, 0), pady=(8, 0))
        ctk.CTkButton(self.isi, text="Batal", command=self.app.kembali,
                      fg_color="transparent", hover_color=k.BIRU_MUDA,
                      text_color=k.ABU, font=k.buat_font(14, True)).pack(pady=(8, 24))

        # Saat mengubah, isian diisi dengan data yang ada
        if self.komunitas is not None:
            self.isi_nama.insert(0, self.komunitas.nama)
            self.pilih_kategori.set(self.komunitas.kategori)
            self.isi_aktivitas.insert(0, self.komunitas.aktivitas)
            self.isi_deskripsi.insert("1.0", self.komunitas.deskripsi)
            self.pilih_kota.set(self.komunitas.kota)
            self.pilih_level.set(self.komunitas.level)
            self.pilih_umur.set(str(self.komunitas.umur_min))

    def tambah_kolom(self, teks_label):
        buat_label(self.isi, teks_label).pack(anchor="w", padx=(30, 0), pady=(13, 0))
        kolom = buat_isian(self.isi)
        kolom.pack(anchor="w", padx=(30, 0), pady=(8, 0))
        return kolom

    def tambah_dropdown(self, teks_label, daftar, awal):
        buat_label(self.isi, teks_label).pack(anchor="w", padx=(30, 0), pady=(13, 0))
        pilihan = buat_dropdown(self.isi, daftar, awal)
        pilihan.pack(anchor="w", padx=(30, 0), pady=(8, 0))
        return pilihan

    def tekan_simpan(self):
        nama = self.isi_nama.get()
        kategori = self.pilih_kategori.get()
        aktivitas = self.isi_aktivitas.get()
        deskripsi = self.isi_deskripsi.get("1.0", "end")
        kota = self.pilih_kota.get()
        level = self.pilih_level.get()
        umur = self.pilih_umur.get()
        if self.komunitas is None:
            berhasil, pesan = pemilik.buat_komunitas(
                self.app.akun_aktif, nama, kategori, aktivitas, deskripsi,
                kota, level, umur)
        else:
            berhasil, pesan = pemilik.ubah_komunitas(
                self.komunitas.id, nama, kategori, aktivitas, deskripsi,
                kota, level, umur)
        if berhasil:
            k.tampilkan_popup(self, "Berhasil", pesan, perintah=self.app.kembali)
        else:
            self.pesan.configure(text=pesan)


# Kartu satu permintaan gabung di Dashboard: nama pemohon, alasan, tombol Terima dan Tolak
class KartuPermintaan(k.Kartu):
    def __init__(self, induk, permintaan, pemohon, halaman):
        super().__init__(induk)
        self.permintaan = permintaan
        self.halaman = halaman
        ctk.CTkLabel(self, text=pemohon.nama, font=k.buat_font(15, True),
                     text_color=k.TEKS, anchor="w", height=20).pack(
                         anchor="w", padx=15, pady=(14, 0))
        jumlah_baris = len(permintaan["alasan"]) // 40 + 1
        ctk.CTkLabel(self, text=permintaan["alasan"], font=k.buat_font(13),
                     text_color=k.ABU, anchor="w", justify="left",
                     wraplength=290, height=19 * jumlah_baris).pack(
                         anchor="w", padx=15, pady=(4, 0))
        baris = ctk.CTkFrame(self, fg_color="transparent", width=290, height=44)
        baris.pack(pady=(12, 12))
        baris.pack_propagate(False)
        k.TombolTebal(baris, "Terima", self.tekan_terima, lebar=140, tinggi=38,
                      warna=k.MINT, warna_tepi=k.MINT_TUA).pack(side="left", padx=(0, 10))
        k.TombolTebal(baris, "Tolak", self.tekan_tolak, lebar=140, tinggi=38,
                      warna=k.MERAH, warna_tepi=k.MERAH_TUA).pack(side="left")

    def tekan_terima(self):
        notifikasi.tangani_permintaan(self.permintaan["id"], True)
        self.halaman.after(50, self.halaman.segarkan)

    def tekan_tolak(self):
        notifikasi.tangani_permintaan(self.permintaan["id"], False)
        self.halaman.after(50, self.halaman.segarkan)


# Satu jadwal di Dashboard dengan tombol Hapus
class BarisJadwalPemilik(k.Kartu):
    def __init__(self, induk, jadwal, halaman):
        super().__init__(induk)
        self.jadwal = jadwal
        self.halaman = halaman
        ctk.CTkButton(self, text="Hapus", command=self.tekan_hapus, width=56,
                      height=30, corner_radius=15, fg_color=k.MERAH_MUDA,
                      hover_color="#F6CDCF", text_color=k.MERAH,
                      font=k.buat_font(13, True)).pack(side="right", padx=14)
        kolom = ctk.CTkFrame(self, fg_color="transparent")
        kolom.pack(side="left", padx=15, pady=12)
        ctk.CTkLabel(kolom, text=potong(jadwal["judul"], 24), font=k.buat_font(14, True),
                     text_color=k.TEKS, anchor="w", height=20).pack(anchor="w")
        ctk.CTkLabel(kolom, text=jadwal["tanggal"] + "  " + jadwal["jam"] + " - " +
                     potong(jadwal["tempat"], 14), font=k.buat_font(12),
                     text_color=k.ABU, anchor="w", height=16).pack(anchor="w")

    def tekan_hapus(self):
        storage.hapus_jadwal(self.jadwal["id"])
        self.halaman.after(50, self.halaman.segarkan)


class HalamanDashboard(ctk.CTkFrame):
    # Susunan tab: (nama, tulisan, x, lebar)
    TAB = [("permintaan", "Permintaan", 18, 96), ("kode", "Kode", 114, 60),
           ("jadwal", "Jadwal", 174, 76), ("pengumuman", "Pengumuman", 250, 112)]

    def __init__(self, master, app, id_komunitas):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app
        self.komunitas = storage.cari_komunitas_id(id_komunitas)
        self.tab = "permintaan"

        if (self.komunitas is None or app.akun_aktif is None
                or self.komunitas.pemilik != app.akun_aktif.id):
            ctk.CTkLabel(self, text="Dashboard ini hanya untuk pemilik komunitas",
                         font=k.buat_font(14), text_color=k.ABU).place(
                             relx=0.5, y=300, anchor="center")
            ctk.CTkButton(self, text="Kembali", command=self.app.kembali,
                          width=100, height=34, corner_radius=17,
                          fg_color=k.BIRU_MUDA, hover_color=k.GARIS,
                          text_color=k.BIRU, font=k.buat_font(13, True)).place(
                              relx=0.5, y=350, anchor="center")
            return

        buat_kepala(self, "Dashboard", "Status: " + self.komunitas.status).place(x=0, y=0)
        ctk.CTkLabel(self, text=potong(self.komunitas.nama, 24), font=k.buat_font(16, True),
                     text_color=k.TEKS, anchor="w").place(x=19, y=200, anchor="w")
        ctk.CTkLabel(self, text=str(logic.jumlah_anggota(self.komunitas.id)) + " anggota",
                     font=k.buat_font(13), text_color=k.BIRU, anchor="w").place(
                         x=19, y=222, anchor="w")
        ctk.CTkButton(self, text="Ubah", command=self.tekan_ubah, width=56,
                      height=30, corner_radius=15, fg_color=k.BIRU_MUDA,
                      hover_color=k.GARIS, text_color=k.BIRU,
                      font=k.buat_font(13, True)).place(x=300, y=210, anchor="e")
        ctk.CTkButton(self, text="Hapus", command=self.tekan_hapus, width=56,
                      height=30, corner_radius=15, fg_color=k.MERAH_MUDA,
                      hover_color="#F6CDCF", text_color=k.MERAH,
                      font=k.buat_font(13, True)).place(x=362, y=210, anchor="e")

        self.tombol_tab = {}
        for (nama, tulisan, x, lebar) in self.TAB:
            tombol = TombolTab(self, tulisan, nama, self, lebar)
            tombol.place(x=x, y=244)
            self.tombol_tab[nama] = tombol
        ctk.CTkFrame(self, width=344, height=1, corner_radius=0,
                     fg_color=k.GARIS).place(x=18, y=279)
        self.garis_aktif = ctk.CTkFrame(self, width=60, height=3, corner_radius=2,
                                        fg_color=k.BIRU)

        self.isi = ctk.CTkScrollableFrame(
            self, width=364, height=396, fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG)
        self.isi.place(x=0, y=286)
        self.pilih_tab("permintaan")

    # Ganti tab, geser garis biru, lalu isi ulang bagian bawah
    def pilih_tab(self, nama_tab):
        self.tab = nama_tab
        for (nama, tulisan, x, lebar) in self.TAB:
            self.tombol_tab[nama].set_aktif(nama == nama_tab)
            if nama == nama_tab:
                self.garis_aktif.configure(width=lebar - 24)
                self.garis_aktif.place(x=x + 12, y=277)
        self.muat_tab()

    def muat_tab(self):
        for anak in self.isi.winfo_children():
            anak.destroy()
        if self.tab == "permintaan":
            self.tampilkan_permintaan()
        elif self.tab == "kode":
            self.tampilkan_kode()
        elif self.tab == "jadwal":
            self.tampilkan_jadwal()
        else:
            self.tampilkan_pengumuman()

    # Muat ulang seluruh halaman (jumlah anggota ikut diperbarui), tetap di tab yang sama
    def segarkan(self):
        tab_sekarang = self.tab
        self.app.tampilkan(HalamanDashboard, id_komunitas=self.komunitas.id)
        self.app.halaman.pilih_tab(tab_sekarang)

    def tampilkan_permintaan(self):
        daftar = pemilik.permintaan_menunggu(self.komunitas.id)
        if len(daftar) == 0:
            ctk.CTkLabel(self.isi, text="Belum ada permintaan gabung baru",
                         font=k.buat_font(13), text_color=k.ABU).pack(pady=(50, 0))
        for (permintaan, pemohon) in daftar:
            KartuPermintaan(self.isi, permintaan, pemohon, self).pack(
                fill="x", padx=(18, 6), pady=(10, 0))

    def tampilkan_kode(self):
        k.TombolTebal(self.isi, "Buat kode", self.tekan_buat_kode, lebar=320,
                      tinggi=40).pack(anchor="w", padx=(18, 0), pady=(12, 6))
        daftar = pemilik.daftar_kode(self.komunitas.id)
        if len(daftar) == 0:
            ctk.CTkLabel(self.isi, text="Belum ada kode. Buat kode lalu bagikan\n"
                         "kepada anggota offline-mu.", font=k.buat_font(13),
                         text_color=k.ABU, justify="center").pack(pady=(30, 0))
        for (kode, pemakai) in daftar:
            baris = k.Kartu(self.isi)
            baris.pack(fill="x", padx=(18, 6), pady=(8, 0))
            ctk.CTkLabel(baris, text=kode, font=k.buat_font(15, True), text_color=k.BIRU,
                         width=90, anchor="w").pack(side="left", padx=(15, 0), pady=12)
            if pemakai == "":
                keterangan = "Belum dipakai"
                warna = k.ABU
            else:
                keterangan = "Dipakai oleh " + potong(pemakai, 18)
                warna = k.TEKS
            ctk.CTkLabel(baris, text=keterangan, font=k.buat_font(13),
                         text_color=warna, anchor="w").pack(side="left", padx=(10, 0))

    def tekan_buat_kode(self):
        data_gabung.buat_kode(self.komunitas)
        self.after(50, self.segarkan)

    def tampilkan_jadwal(self):
        buat_label(self.isi, "Tanggal (TTTT-BB-HH)").pack(anchor="w", padx=(18, 0), pady=(12, 0))
        self.isi_tanggal = buat_isian(self.isi)
        self.isi_tanggal.pack(anchor="w", padx=(18, 0), pady=(6, 0))
        buat_label(self.isi, "Jam (JJ.MM)").pack(anchor="w", padx=(18, 0), pady=(10, 0))
        self.isi_jam = buat_isian(self.isi)
        self.isi_jam.pack(anchor="w", padx=(18, 0), pady=(6, 0))
        buat_label(self.isi, "Judul kegiatan").pack(anchor="w", padx=(18, 0), pady=(10, 0))
        self.isi_judul = buat_isian(self.isi)
        self.isi_judul.pack(anchor="w", padx=(18, 0), pady=(6, 0))
        buat_label(self.isi, "Tempat").pack(anchor="w", padx=(18, 0), pady=(10, 0))
        self.isi_tempat = buat_isian(self.isi)
        self.isi_tempat.pack(anchor="w", padx=(18, 0), pady=(6, 0))
        self.pesan_jadwal = ctk.CTkLabel(self.isi, text="", font=k.buat_font(12),
                                         text_color=k.MERAH, height=18)
        self.pesan_jadwal.pack(pady=(8, 0))
        k.TombolTebal(self.isi, "Tambah jadwal", self.tekan_tambah_jadwal,
                      lebar=320, tinggi=40).pack(anchor="w", padx=(18, 0), pady=(4, 10))
        for jadwal in storage.baca_jadwal(self.komunitas.id):
            BarisJadwalPemilik(self.isi, jadwal, self).pack(
                fill="x", padx=(18, 6), pady=(8, 0))

    def tekan_tambah_jadwal(self):
        berhasil, pesan = pemilik.tambah_jadwal(
            self.komunitas.id, self.isi_tanggal.get(), self.isi_jam.get(),
            self.isi_judul.get(), self.isi_tempat.get())
        if berhasil:
            self.after(50, self.segarkan)
        else:
            self.pesan_jadwal.configure(text=pesan)

    def tampilkan_pengumuman(self):
        buat_label(self.isi, "Tulis pengumuman (minimal 5 karakter)").pack(
            anchor="w", padx=(18, 0), pady=(12, 0))
        self.isi_pengumuman = buat_isian(self.isi)
        self.isi_pengumuman.pack(anchor="w", padx=(18, 0), pady=(6, 0))
        self.pesan_pengumuman = ctk.CTkLabel(self.isi, text="", font=k.buat_font(12),
                                             text_color=k.MERAH, height=18)
        self.pesan_pengumuman.pack(pady=(8, 0))
        k.TombolTebal(self.isi, "Kirim pengumuman", self.tekan_kirim_pengumuman,
                      lebar=320, tinggi=40).pack(anchor="w", padx=(18, 0), pady=(4, 10))
        for data in storage.baca_pengumuman(self.komunitas.id):
            kartu = k.Kartu(self.isi)
            kartu.pack(fill="x", padx=(18, 6), pady=(8, 0))
            jumlah_baris = len(data["isi"]) // 40 + 1
            ctk.CTkLabel(kartu, text=data["isi"], font=k.buat_font(13), text_color=k.TEKS,
                         anchor="w", justify="left", wraplength=290,
                         height=19 * jumlah_baris).pack(anchor="w", padx=14, pady=(12, 0))
            ctk.CTkLabel(kartu, text=notifikasi.waktu_relatif(data["waktu"]),
                         font=k.buat_font(12), text_color=k.ABU, anchor="w",
                         height=18).pack(anchor="w", padx=14, pady=(2, 12))

    def tekan_kirim_pengumuman(self):
        berhasil, pesan = pemilik.tambah_pengumuman(self.komunitas, self.isi_pengumuman.get())
        if berhasil:
            self.after(50, self.segarkan)
        else:
            self.pesan_pengumuman.configure(text=pesan)

    def tekan_ubah(self):
        self.app.buka("buat", id_komunitas=self.komunitas.id)

    def tekan_hapus(self):
        tampilkan_konfirmasi(
            self, "Hapus komunitas?",
            "\"" + self.komunitas.nama + "\" beserta kode, jadwal, dan "
            "pengumumannya akan dihapus permanen.", "Ya, hapus", self.hapus)

    def hapus(self):
        pemilik.hapus_komunitas(self.komunitas.id)
        self.app.buka("saya")