# pages_a.py - halaman milik Dinara: Mulai, Masuk, Daftar, Admin, Notifikasi
import customtkinter as ctk

import admin
import akun
import komponen as k
import ilustrasi
import notifikasi
import storage
from navigasi import BarNavigasi


# Daftar angka berupa teks, misalnya "01", "02", ... untuk pilihan tanggal lahir
def daftar_tahun():
    hasil = []
    tahun = 2013
    while tahun >= 1940:
        hasil.append(str(tahun))
        tahun -= 1
    return hasil

def daftar_angka(sampai):
    hasil = []
    for i in range(1, sampai + 1):
        hasil.append(f"{i:02d}")
    return hasil

# Kolom isian dengan gaya yang sama di semua halaman
def buat_isian(induk, tampil=None):
    return ctk.CTkEntry(induk, width=320, height=44, corner_radius=16,
                        border_width=2, border_color=k.GARIS, fg_color=k.PUTIH,
                        text_color=k.TEKS, font=k.buat_font(14), show=tampil)

# Tulisan kecil tebal di atas kolom isian
def buat_label(induk, teks):
    return ctk.CTkLabel(induk, text=teks, font=k.buat_font(13, tebal=True),
                        text_color=k.ABU, anchor="w", height=18)

# Gambar kepala halaman (biru dengan pin, ubin, dan judul)
def buat_kepala(induk, judul, subjudul):
    gambar = ilustrasi.buat_header(judul, subjudul)
    foto = ctk.CTkImage(light_image=gambar, dark_image=gambar, size=(380, 190))
    label = ctk.CTkLabel(induk, image=foto, text="", width=380, height=190)
    label.foto = foto   # disimpan supaya gambar tidak hilang dari memori
    return label


class HalamanMulai(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app

        # Gambar atas: pin, ubin ikon, tokoh, dan lengkungan lembar putih
        gambar = ilustrasi.buat_mulai()
        self.foto_atas = ctk.CTkImage(light_image=gambar, dark_image=gambar,
                                      size=(380, 338))
        ctk.CTkLabel(self, image=self.foto_atas, text="", width=380,
                     height=338).place(x=0, y=0)

        # Tulisan Lewati di pojok kanan atas, berlatar sama dengan gambar
        ctk.CTkButton(self, text="Lewati", command=self.ke_masuk, width=56,
                      height=26, corner_radius=0, fg_color=k.BIRU,
                      hover_color=k.BIRU, bg_color=k.BIRU, text_color=k.PUTIH,
                      font=k.buat_font(15)).place(x=367, y=30, anchor="e")

        # Tiga titik penanda halaman
        ctk.CTkFrame(self, width=22, height=6, corner_radius=3,
                     fg_color=k.BIRU).place(x=166, y=328)
        ctk.CTkFrame(self, width=6, height=6, corner_radius=3,
                     fg_color=k.GARIS).place(x=195, y=328)
        ctk.CTkFrame(self, width=6, height=6, corner_radius=3,
                     fg_color=k.GARIS).place(x=207, y=328)

        # Judul dan deskripsi (baris dipatahkan dengan \n agar sama dengan desain)
        ctk.CTkLabel(self, text="Temukan circle-mu bareng\nActiFind",
                     font=k.buat_font(22, semi=True), text_color=k.TEKS,
                     justify="center").place(relx=0.5, y=388, anchor="center")
        ctk.CTkLabel(self, text="Cari komunitas dan kegiatan di sekitarmu, dari\n"
                     "sepeda sampai coding. Yuk, temukan teman\n"
                     "baru dan berkegiatan seru bersama!",
                     font=k.buat_font(14), text_color=k.ABU,
                     justify="center").place(relx=0.5, y=472, anchor="center")
        # Tombol panah bulat bergambar
        panah = ilustrasi.buat_tombol_panah()
        self.foto_panah = ctk.CTkImage(light_image=panah, dark_image=panah,
                                       size=(65, 65))
        ctk.CTkButton(self, image=self.foto_panah, text="",
                      command=self.ke_daftar, width=65, height=65,
                      corner_radius=0, border_spacing=0, hover=False,
                      fg_color="transparent").place(x=157, y=538)

        # Tautan Masuk
        baris = ctk.CTkFrame(self, fg_color="transparent")
        baris.place(relx=0.5, y=643, anchor="center")
        ctk.CTkLabel(baris, text="Sudah punya akun?", font=k.buat_font(16),
                     text_color=k.ABU).pack(side="left")
        ctk.CTkButton(baris, text="Masuk", command=self.ke_masuk, width=50,
                      fg_color="transparent", hover_color=k.PUTIH,
                      text_color=k.BIRU,
                      font=k.buat_font(16, semi=True)).pack(side="left")

    def ke_daftar(self):
        self.app.tampilkan(HalamanDaftar)

    def ke_masuk(self):
        self.app.tampilkan(HalamanMasuk)


class HalamanMasuk(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app

        buat_kepala(self, "Selamat datang",
                    "Masuk untuk lanjut menjelajah").place(x=0, y=0)

        buat_label(self, "Username").place(x=30, y=203)
        self.isi_username = buat_isian(self)
        self.isi_username.place(x=30, y=228)

        buat_label(self, "Password").place(x=30, y=284)
        self.isi_password = buat_isian(self, tampil="•")
        self.isi_password.place(x=30, y=310)
        self.isi_password.bind("<Return>", self.tekan_enter)

        # Pesan kesalahan berwarna merah, kosong saat awal
        self.pesan = ctk.CTkLabel(self, text="", font=k.buat_font(12),
                                  text_color=k.MERAH, height=18)
        self.pesan.place(relx=0.5, y=374, anchor="center")

        k.TombolTebal(self, "Masuk", self.tekan_masuk,
                      lebar=320).place(x=30, y=394)

        baris = ctk.CTkFrame(self, fg_color="transparent")
        baris.place(relx=0.5, y=472, anchor="center")
        ctk.CTkLabel(baris, text="Belum punya akun?", font=k.buat_font(13),
                     text_color=k.ABU).pack(side="left")
        ctk.CTkButton(baris, text="Daftar", command=self.ke_daftar, width=40,
                      fg_color="transparent", hover_color=k.PUTIH,
                      text_color=k.BIRU,
                      font=k.buat_font(13, tebal=True)).pack(side="left")

        ctk.CTkLabel(self, text="Dengan masuk, kamu setuju mengikuti aturan\n"
                     "komunitas ActiFind.", font=k.buat_font(11),
                     text_color=k.ABU, justify="center").place(
                         relx=0.5, y=644, anchor="center")

    # Dipanggil saat tombol Enter ditekan di kolom password
    def tekan_enter(self, event):
        self.tekan_masuk()

    def tekan_masuk(self):
        username = self.isi_username.get().strip()
        password = self.isi_password.get()
        if username == "":
            self.pesan.configure(text="Username belum diisi")
        elif password == "":
            self.pesan.configure(text="Password belum diisi")
        else:
            pengguna = akun.masuk(username, password)
            if pengguna is None:
                self.pesan.configure(text="Username atau password salah")
            else:
                self.app.akun_aktif = pengguna
                if akun.adalah_admin(pengguna):
                    self.app.tampilkan(HalamanAdmin)
                else:
                    self.app.buka_awal()

    def ke_daftar(self):
        self.app.tampilkan(HalamanDaftar)


class HalamanDaftar(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app

        buat_kepala(self, "Buat akun", "Gratis dan cuma semenit").place(x=0, y=0)

        # Bagian formulir bisa digulir karena isinya lebih tinggi dari jendela
        self.isi = ctk.CTkScrollableFrame(
            self, width=364, height=490, fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG)
        self.isi.place(x=0, y=190)

        self.isi_nama = self.tambah_kolom("Nama lengkap")
        self.isi_username = self.tambah_kolom("Username")

        # Tanggal lahir: tiga pilihan (tahun, bulan, tanggal)
        buat_label(self.isi, "Tanggal lahir").pack(anchor="w", padx=(30, 0),
                                                   pady=(13, 0))
        baris = ctk.CTkFrame(self.isi, fg_color="transparent", width=320,
                             height=40)
        baris.pack(anchor="w", padx=(30, 0), pady=(7, 0))
        baris.pack_propagate(False)
        self.pilih_tahun = self.buat_pilihan(baris, daftar_tahun(), "2005", 120)
        self.pilih_bulan = self.buat_pilihan(baris, daftar_angka(12), "01", 92)
        self.pilih_hari = self.buat_pilihan(baris, daftar_angka(31), "01", 92)

        self.isi_password = self.tambah_kolom("Password (minimal 6 karakter)",
                                              tampil="•")
        self.isi_ulangi = self.tambah_kolom("Ulangi password", tampil="•")

        # Pesan kesalahan berwarna merah di bawah formulir
        self.pesan = ctk.CTkLabel(self.isi, text="", font=k.buat_font(12),
                                  text_color=k.MERAH, height=18)
        self.pesan.pack(pady=(8, 0))

        k.TombolTebal(self.isi, "Daftar", self.tekan_daftar,
                      lebar=320).pack(anchor="w", padx=(30, 0), pady=(10, 0))

        baris_masuk = ctk.CTkFrame(self.isi, fg_color="transparent")
        baris_masuk.pack(pady=(16, 24))
        ctk.CTkLabel(baris_masuk, text="Sudah punya akun?",
                     font=k.buat_font(13), text_color=k.ABU).pack(side="left")
        ctk.CTkButton(baris_masuk, text="Masuk", command=self.ke_masuk,
                      width=40, fg_color="transparent", hover_color=k.PUTIH,
                      text_color=k.BIRU,
                      font=k.buat_font(13, tebal=True)).pack(side="left")

    # Satu kolom isian lengkap dengan labelnya, dikembalikan agar bisa dibaca nanti
    def tambah_kolom(self, teks_label, tampil=None):
        buat_label(self.isi, teks_label).pack(anchor="w", padx=(30, 0),
                                              pady=(13, 0))
        kolom = buat_isian(self.isi, tampil)
        kolom.pack(anchor="w", padx=(30, 0), pady=(8, 0))
        return kolom

    # Satu menu pilihan (dropdown) untuk tanggal lahir
    def buat_pilihan(self, induk, daftar, awal, lebar):
        pilihan = ctk.CTkOptionMenu(
            induk, values=daftar, width=lebar, height=40, corner_radius=14,
            fg_color=k.BIRU_MUDA, button_color=k.BIRU,
            button_hover_color=k.BIRU_TUA, text_color=k.TEKS,
            dropdown_fg_color=k.PUTIH, dropdown_text_color=k.TEKS,
            dropdown_hover_color=k.BIRU_MUDA, font=k.buat_font(14),
            dropdown_font=k.buat_font(14))
        pilihan.set(awal)
        pilihan.pack(side="left", padx=(0, 8))
        return pilihan

    def tekan_daftar(self):
        berhasil, pesan = akun.daftar_akun(
            self.isi_nama.get(), self.isi_username.get(),
            self.pilih_tahun.get(), self.pilih_bulan.get(),
            self.pilih_hari.get(), self.isi_password.get(),
            self.isi_ulangi.get())
        if berhasil:
            k.tampilkan_popup(self, "Akun berhasil dibuat!",
                              "Silakan masuk dengan akun barumu.",
                              teks_tombol="Masuk sekarang",
                              perintah=self.ke_masuk)
        else:
            self.pesan.configure(text=pesan)

    def ke_masuk(self):
        self.app.tampilkan(HalamanMasuk)

# Kartu satu komunitas yang menunggu persetujuan, lengkap dengan pengecekan dan tombol
class KartuAdmin(k.Kartu):
    def __init__(self, induk, komunitas, halaman):
        super().__init__(induk)
        self.komunitas = komunitas
        self.halaman = halaman

        ctk.CTkLabel(self, text=komunitas.nama, font=k.buat_font(15, True),
                     text_color=k.TEKS, anchor="w", height=20).pack(
                         anchor="w", padx=15, pady=(18, 0))
        ctk.CTkLabel(self, text=komunitas.kategori + " - " + komunitas.kota +
                     " - " + komunitas.level, font=k.buat_font(12),
                     text_color=k.ABU, anchor="w", height=16).pack(
                         anchor="w", padx=15, pady=(11, 0))
        ctk.CTkLabel(self, text="Pemilik: " + komunitas.pemilik,
                     font=k.buat_font(12), text_color=k.BIRU, anchor="w",
                     height=16).pack(anchor="w", padx=15, pady=(10, 0))

        # Tinggi deskripsi diperkirakan dari panjang teksnya (sekitar 44 huruf per baris)
        jumlah_baris = len(komunitas.deskripsi) // 44 + 1
        ctk.CTkLabel(self, text=komunitas.deskripsi, font=k.buat_font(13),
                     text_color=k.TEKS, anchor="w", justify="left",
                     wraplength=295, height=18 * jumlah_baris).pack(
                         anchor="w", padx=15, pady=(19, 0))

        # Empat pengecekan otomatis: tanda centang hijau atau silang merah
        jarak = 15
        for (tulisan, lolos) in admin.cek_komunitas(komunitas):
            self.buat_baris_cek(tulisan, lolos, jarak)
            jarak = 10

        baris_tombol = ctk.CTkFrame(self, fg_color="transparent", width=290,
                                    height=44)
        baris_tombol.pack(pady=(15, 14))
        baris_tombol.pack_propagate(False)
        k.TombolTebal(baris_tombol, "Setujui", self.tekan_setujui, lebar=140,
                      tinggi=38, warna=k.MINT,
                      warna_tepi=k.MINT_TUA).pack(side="left", padx=(0, 10))
        k.TombolTebal(baris_tombol, "Tolak", self.tekan_tolak, lebar=140,
                      tinggi=38, warna=k.MERAH,
                      warna_tepi=k.MERAH_TUA).pack(side="left")

    # Satu baris pengecekan: tanda di kiri, tulisan di kanan
    def buat_baris_cek(self, tulisan, lolos, jarak):
        baris = ctk.CTkFrame(self, fg_color="transparent", height=18)
        baris.pack(anchor="w", padx=15, pady=(jarak, 0))
        if lolos:
            tanda = "✓"
            warna = k.MINT_TUA
        else:
            tanda = "✕"
            warna = k.MERAH
        ctk.CTkLabel(baris, text=tanda, font=k.buat_font(13, True),
                     text_color=warna, width=20, height=18).pack(side="left")
        ctk.CTkLabel(baris, text=tulisan, font=k.buat_font(12),
                     text_color=k.TEKS, height=18).pack(side="left")

    def tekan_setujui(self):
        admin.setujui(self.komunitas.id)
        self.halaman.after(50, self.halaman.segarkan)

    # Tolak harus disertai alasan, jadi membuka pop up isian dulu
    def tekan_tolak(self):
        k.tampilkan_isian(
            self, "Tolak komunitas",
            "Tulis alasan penolakan untuk \"" + self.komunitas.nama +
            "\". Alasan akan dikirim ke pemilik.",
            "Kirim penolakan", self.proses_tolak)

    def proses_tolak(self, alasan):
        berhasil, pesan = admin.tolak(self.komunitas.id, alasan)
        if berhasil:
            self.halaman.after(150, self.halaman.segarkan)
        return berhasil, pesan


class HalamanAdmin(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app

        buat_kepala(self, "Panel admin", "Periksa komunitas baru").place(x=0, y=0)
        daftar = admin.komunitas_menunggu()
        ctk.CTkButton(
            self, text="Kelola semua",
            command=lambda: self.app.tampilkan(HalamanKelola),
            width=106, height=28, corner_radius=14,
            fg_color=k.BIRU_MUDA, hover_color=k.GARIS,
            text_color=k.BIRU, font=k.buat_font(12, True)
        ).place(x=370, y=204, anchor="e")
        # Daftar kartu, bisa digulir
        self.isi = ctk.CTkScrollableFrame(
            self, width=356, height=416, fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG)
        self.isi.place(x=0, y=224)

        if len(daftar) == 0:
            ctk.CTkLabel(self.isi, text="Tidak ada komunitas yang menunggu.\n"
                         "Semua sudah diperiksa!", font=k.buat_font(13),
                         text_color=k.ABU, justify="center").pack(pady=(90, 0))
        for komunitas in daftar:
            kartu = KartuAdmin(self.isi, komunitas, self)
            kartu.pack(fill="x", padx=(18, 6), pady=(10, 3))

        # Penghitung, tombol Keluar, dan tombol uji di atas daftar
        ctk.CTkLabel(self, text=str(len(daftar)) + " menunggu persetujuan",
                     width=194, height=28, corner_radius=14,
                     fg_color=k.BIRU_MUDA, text_color=k.BIRU,
                     font=k.buat_font(13, True)).place(relx=0.5, y=204,
                                                       anchor="center")
        ctk.CTkButton(self, text="Keluar", command=self.app.keluar, width=54,
                      height=28, fg_color="transparent", hover_color=k.BIRU_MUDA,
                      text_color=k.BIRU,
                      font=k.buat_font(13, True)).place(x=372, y=204, anchor="e")
        ctk.CTkButton(self, text="Tambah 2 contoh (khusus uji)",
                      command=self.tambah_contoh, width=182, height=28,
                      corner_radius=14, fg_color=k.BIRU_MUDA,
                      hover_color=k.GARIS, text_color=k.BIRU,
                      font=k.buat_font(12)).place(relx=0.5, y=639, anchor="center")

    # Muat ulang halaman supaya daftar dan angka penghitung diperbarui
    def segarkan(self):
        self.app.tampilkan(HalamanAdmin)

    def tambah_contoh(self):
        admin.tambah_contoh_uji()
        self.after(50, self.segarkan)

 # Satu baris notifikasi: gambar di kiri, teks dan waktu di tengah, titik biru kalau belum dibaca
class BarisNotifikasi(ctk.CTkFrame):
    def __init__(self, induk, notif, halaman):
        sudah_dibaca = notif["dibaca"] != "0"
        if sudah_dibaca:
            warna = k.PUTIH
        else:
            warna = k.BARIS_BELUM
        super().__init__(induk, fg_color=warna, corner_radius=0)
        self.sudah_dibaca = sudah_dibaca
        self.notif = notif
        self.halaman = halaman
        self.id_permintaan = None

        # Gambar kiri: avatar inisial untuk permintaan, ubin ikon untuk jenis lain
        jenis = notif["jenis"]
        if jenis == "permintaan":
            nama_pemohon = notif["isi"].split(" ingin")[0]
            gambar = ilustrasi.buat_avatar(notifikasi.inisial(nama_pemohon), k.PINK)
        elif jenis == "hasil":
            gambar = ilustrasi.buat_ubin_ikon(k.MINT, k.MINT_TUA, "centang")
        elif jenis == "pengumuman":
            gambar = ilustrasi.buat_ubin_ikon(k.ORANYE, k.ORANYE_TUA, "kalender")
        else:
            gambar = ilustrasi.buat_ubin_ikon(k.BIRU, k.BIRU_TUA, "orang")
        self.foto = ctk.CTkImage(light_image=gambar, dark_image=gambar,
                                 size=(48, 48))
        ctk.CTkLabel(self, image=self.foto, text="", width=48, height=48).pack(
            side="left", anchor="n", padx=(18, 9), pady=(16, 0))

        # Teks, waktu, dan (untuk permintaan yang masih menunggu) tombol Terima dan Tolak
        kolom = ctk.CTkFrame(self, fg_color="transparent")
        kolom.pack(side="left", anchor="n", pady=(14, 14))
        jumlah_baris = len(notif["isi"]) // 32 + 1
        ctk.CTkLabel(kolom, text=notif["isi"], font=k.buat_font(14),
                     text_color=k.TEKS, anchor="w", justify="left",
                     wraplength=250, height=20 * jumlah_baris).pack(anchor="w")
        ctk.CTkLabel(kolom, text=notifikasi.waktu_relatif(notif["waktu"]),
                     font=k.buat_font(12), text_color=k.ABU, anchor="w",
                     height=18).pack(anchor="w", pady=(2, 0))

        permintaan = notifikasi.cari_permintaan(notif)
        if permintaan is not None:
            self.id_permintaan = permintaan["id"]
            baris_tombol = ctk.CTkFrame(kolom, fg_color="transparent",
                                        width=170, height=36)
            baris_tombol.pack(anchor="w", pady=(10, 0))
            baris_tombol.pack_propagate(False)
            k.TombolTebal(baris_tombol, "Terima", self.tekan_terima, lebar=83,
                          tinggi=32, tepi=4, ukuran_huruf=13,
                          latar=warna).pack(side="left", padx=(0, 10))
            ctk.CTkButton(baris_tombol, text="Tolak", command=self.tekan_tolak,
                          width=75, height=32, corner_radius=14,
                          fg_color=k.PUTIH, border_width=2,
                          border_color=k.GARIS, hover_color=k.BIRU_MUDA,
                          text_color=k.TEKS, bg_color=warna,
                          font=k.buat_font(13, True)).pack(side="left")

        if not self.sudah_dibaca:
            ctk.CTkFrame(self, width=8, height=8, corner_radius=4,
                         fg_color=k.BIRU).place(relx=1.0, x=-24, y=26, anchor="ne")

    def tekan_terima(self):
        notifikasi.tangani_permintaan(self.id_permintaan, True)
        self.halaman.after(50, self.halaman.muat_daftar)

    def tekan_tolak(self):
        notifikasi.tangani_permintaan(self.id_permintaan, False)
        self.halaman.after(50, self.halaman.muat_daftar)


class HalamanNotifikasi(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app
        self.saringan = "semua"

        ctk.CTkLabel(self, text="Notifikasi", font=k.buat_font(24, semi=True),
                     text_color=k.TEKS).place(x=19, y=40, anchor="w")
        ctk.CTkButton(self, text="Tandai dibaca", command=self.tandai_dibaca,
                      width=100, height=28, fg_color="transparent",
                      hover_color=k.BIRU_MUDA, text_color=k.BIRU,
                      font=k.buat_font(14, semi=True)).place(x=366, y=40,
                                                            anchor="e")

        # Tiga chip penyaring
        self.chip_semua = k.Chip(self, "Semua", self.pilih_semua, aktif=True,
                                 lebar=78)
        self.chip_semua.place(x=18, y=71)
        self.chip_belum = k.Chip(self, "Belum dibaca", self.pilih_belum,
                                 lebar=124)
        self.chip_belum.place(x=106, y=71)
        self.chip_permintaan = k.Chip(self, "Permintaan", self.pilih_permintaan,
                                      lebar=111)
        self.chip_permintaan.place(x=240, y=71)

        # Daftar notifikasi, bisa digulir
        self.isi = ctk.CTkScrollableFrame(
            self, width=364, height=499, fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG)
        self.isi.place(x=0, y=114)
        self.muat_daftar()

        BarNavigasi(self, app, "notifikasi").place(x=0, y=621)

    # Isi ulang daftar sesuai chip yang terpilih
    def muat_daftar(self):
        for anak in self.isi.winfo_children():
            anak.destroy()
        daftar = notifikasi.daftar_notifikasi(self.app.akun_aktif.id,
                                              self.saringan)
        if len(daftar) == 0:
            ctk.CTkLabel(self.isi, text="Belum ada notifikasi",
                         font=k.buat_font(13), text_color=k.ABU).pack(pady=(90, 0))
        for notif in daftar:
            BarisNotifikasi(self.isi, notif, self).pack(fill="x")
        ctk.CTkButton(self.isi, text="Tambah contoh (khusus uji)",
                      command=self.tambah_contoh, width=182, height=28,
                      corner_radius=14, fg_color=k.BIRU_MUDA,
                      hover_color=k.GARIS, text_color=k.BIRU,
                      font=k.buat_font(12)).pack(pady=(18, 18))

    def pilih(self, saringan):
        self.saringan = saringan
        self.chip_semua.set_aktif(saringan == "semua")
        self.chip_belum.set_aktif(saringan == "belum")
        self.chip_permintaan.set_aktif(saringan == "permintaan")
        self.muat_daftar()

    def pilih_semua(self):
        self.pilih("semua")

    def pilih_belum(self):
        self.pilih("belum")

    def pilih_permintaan(self):
        self.pilih("permintaan")

    # Tandai semua dibaca, lalu muat ulang halaman supaya angka merah di menu ikut hilang
    def tandai_dibaca(self):
        storage.tandai_dibaca(self.app.akun_aktif.id)
        self.after(50, self.segarkan)

    def tambah_contoh(self):
        notifikasi.tambah_contoh_uji(self.app.akun_aktif.id)
        self.after(50, self.segarkan)

    def segarkan(self):
        self.app.tampilkan(HalamanNotifikasi)       

class KartuKelolaAdmin(k.Kartu):
    def __init__(self, induk, komunitas, halaman):
        super().__init__(induk)
        self.komunitas = komunitas
        self.halaman = halaman

        if komunitas.status == "disetujui":
            latar_badge, warna_badge = "#D9F7EE", k.MINT_TUA
        elif komunitas.status == "menunggu":
            latar_badge, warna_badge = "#FFF0DC", k.ORANYE_TUA
        else:
            latar_badge, warna_badge = k.MERAH_MUDA, k.MERAH

        ctk.CTkLabel(
            self, text=komunitas.nama, font=k.buat_font(14, True),
            text_color=k.TEKS, anchor="w", height=20
        ).pack(anchor="w", padx=14, pady=(12, 0))

        ctk.CTkLabel(
            self, text=komunitas.kategori + " - " + komunitas.kota + " - " + komunitas.level,
            font=k.buat_font(12), text_color=k.ABU, anchor="w", height=16
        ).pack(anchor="w", padx=14, pady=(2, 6))

        ctk.CTkLabel(
            self, text=komunitas.status, width=len(komunitas.status) * 7 + 22,
            height=20, corner_radius=10, fg_color=latar_badge,
            text_color=warna_badge, font=k.buat_font(11, True)
        ).pack(anchor="w", padx=14)

        baris_tombol = ctk.CTkFrame(self, fg_color="transparent")
        baris_tombol.pack(anchor="w", padx=14, pady=(10, 12))

        ctk.CTkButton(
            baris_tombol, text="Ubah", command=self.tekan_ubah, width=76, height=30,
            corner_radius=15, fg_color=k.BIRU_MUDA, hover_color=k.GARIS,
            text_color=k.BIRU, font=k.buat_font(12, True)
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            baris_tombol, text="Hapus", command=self.tekan_hapus, width=76, height=30,
            corner_radius=15, fg_color=k.MERAH_MUDA, hover_color="#F6CDCF",
            text_color=k.MERAH, font=k.buat_font(12, True)
        ).pack(side="left")

    def tekan_ubah(self):
        self.halaman.buka_form_ubah(self.komunitas)

    def tekan_hapus(self):
        from pages_c import tampilkan_konfirmasi
        tampilkan_konfirmasi(
            self, "Hapus komunitas?",
            'Hapus "' + self.komunitas.nama + '" beserta data terkaitnya?',
            "Ya, hapus", self.proses_hapus
        )

    def proses_hapus(self):
        import pemilik
        pemilik.hapus_komunitas(self.komunitas.id)
        self.halaman.after(50, self.halaman.segarkan)


class HalamanKelola(ctk.CTkFrame):
    def __init__(self, master, app, status_awal="semua"):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app
        self.status_filter = status_awal

        buat_kepala(self, "Kelola komunitas", "Ubah atau hapus komunitas").place(x=0, y=0)

        ctk.CTkButton(
            self, text="Panel persetujuan", command=self.ke_admin, width=116, height=28,
            corner_radius=14, fg_color=k.BIRU_MUDA, hover_color=k.GARIS,
            text_color=k.BIRU, font=k.buat_font(12, True)
        ).place(x=370, y=204, anchor="e")

        self.chips = {}
        x = 18
        for (kode_st, label_st, lebar) in [
            ("semua", "Semua", 68),
            ("disetujui", "Disetujui", 82),
            ("menunggu", "Menunggu", 86),
            ("ditolak", "Ditolak", 72),
        ]:
            chip = k.Chip(
                self, label_st, lambda st=kode_st: self.pilih_status(st),
                aktif=(kode_st == self.status_filter), lebar=lebar
            )
            chip.place(x=x, y=226)
            self.chips[kode_st] = chip
            x += lebar + 6

        self.isi = ctk.CTkScrollableFrame(
            self, width=364, height=405, fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG
        )
        self.isi.place(x=0, y=268)
        self.muat_daftar()

    def pilih_status(self, st):
        self.status_filter = st
        for (kode_st, chip) in self.chips.items():
            chip.set_aktif(kode_st == st)
        self.muat_daftar()

    def muat_daftar(self):
        for anak in self.isi.winfo_children():
            anak.destroy()
        daftar = admin.semua_komunitas_filter(self.status_filter)
        if len(daftar) == 0:
            ctk.CTkLabel(
                self, text="Tidak ada komunitas dengan status ini.",
                font=k.buat_font(13), text_color=k.ABU
            ).pack(pady=(70, 0))
            return
        for kom in daftar:
            KartuKelolaAdmin(self.isi, kom, self).pack(
                fill="x", padx=(18, 6), pady=(0, 10)
            )

    def buka_form_ubah(self, komunitas):
        import pemilik
        import lokasi

        jendela = ctk.CTkToplevel(self)
        jendela.title("Ubah Komunitas")
        jendela.geometry("340x520")
        jendela.resizable(False, False)
        jendela.configure(fg_color=k.PUTIH)
        jendela.transient(self.winfo_toplevel())

        scroll = ctk.CTkScrollableFrame(jendela, width=324, height=500, fg_color=k.PUTIH)
        scroll.pack(fill="both", expand=True, padx=8, pady=8)

        buat_label(scroll, "Nama komunitas").pack(anchor="w", pady=(6, 0))
        e_nama = buat_isian(scroll)
        e_nama.configure(width=295)
        e_nama.insert(0, komunitas.nama)
        e_nama.pack(anchor="w", pady=(4, 0))

        buat_label(scroll, "Kategori").pack(anchor="w", pady=(8, 0))
        m_kat = ctk.CTkOptionMenu(scroll, values=pemilik.KATEGORI, width=295)
        m_kat.set(komunitas.kategori)
        m_kat.pack(anchor="w", pady=(4, 0))

        buat_label(scroll, "Aktivitas").pack(anchor="w", pady=(8, 0))
        e_akt = buat_isian(scroll)
        e_akt.configure(width=295)
        e_akt.insert(0, komunitas.aktivitas)
        e_akt.pack(anchor="w", pady=(4, 0))

        buat_label(scroll, "Deskripsi").pack(anchor="w", pady=(8, 0))
        e_desk = buat_isian(scroll)
        e_desk.configure(width=295)
        e_desk.insert(0, komunitas.deskripsi)
        e_desk.pack(anchor="w", pady=(4, 0))

        buat_label(scroll, "Kota (koordinat otomatis)").pack(anchor="w", pady=(8, 0))
        m_kota = ctk.CTkOptionMenu(scroll, values=lokasi.daftar_kota(), width=295)
        m_kota.set(komunitas.kota)
        m_kota.pack(anchor="w", pady=(4, 0))

        buat_label(scroll, "Level").pack(anchor="w", pady=(8, 0))
        m_lvl = ctk.CTkOptionMenu(scroll, values=pemilik.LEVEL, width=295)
        m_lvl.set(komunitas.level)
        m_lvl.pack(anchor="w", pady=(4, 0))

        buat_label(scroll, "Batas umur minimal").pack(anchor="w", pady=(8, 0))
        e_umur = buat_isian(scroll)
        e_umur.configure(width=295)
        e_umur.insert(0, str(komunitas.umur_min))
        e_umur.pack(anchor="w", pady=(4, 0))

        buat_label(scroll, "Status").pack(anchor="w", pady=(8, 0))
        m_st = ctk.CTkOptionMenu(scroll, values=admin.STATUS_KOMUNITAS, width=295)
        m_st.set(komunitas.status)
        m_st.pack(anchor="w", pady=(4, 0))

        lbl_err = ctk.CTkLabel(scroll, text="", font=k.buat_font(12), text_color=k.MERAH)
        lbl_err.pack(pady=(6, 0))

        def simpan():
            ok, msg = admin.ubah_komunitas_admin(
                komunitas.id, e_nama.get(), m_kat.get(), e_akt.get(),
                e_desk.get(), m_kota.get(), m_lvl.get(), e_umur.get(), m_st.get()
            )
            if ok:
                jendela.destroy()
                self.after(50, self.segarkan)
            else:
                lbl_err.configure(text=msg)

        k.TombolTebal(scroll, "Simpan", simpan, lebar=295).pack(pady=(8, 12))
        jendela.after(150, jendela.focus_force)

    def ke_admin(self):
        self.app.tampilkan(HalamanAdmin)

    def segarkan(self):
        self.app.tampilkan(HalamanKelola, status_awal=self.status_filter)