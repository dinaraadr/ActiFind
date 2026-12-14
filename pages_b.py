# pages_b.py - halaman milik Naren: Jelajah, Cari, Beranda, Terdekat, Detail, Daftar minat
import customtkinter as ctk

import data_gabung
import ilustrasi
import komponen as k
import logic
import notifikasi
import storage
from kartu import KartuKomunitas, potong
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

# Tombol bulat putih bergambar (panah kembali atau hati). latar = warna di belakang tombol.
def buat_tombol_bulat(induk, ikon, perintah, latar):
    gambar = ilustrasi.buat_tombol_bulat(ikon)
    foto = ctk.CTkImage(light_image=gambar, dark_image=gambar, size=(39, 39))
    tombol = ctk.CTkButton(induk, image=foto, text="", command=perintah,
                           width=39, height=39, corner_radius=0, border_spacing=0,
                           hover=False, fg_color="transparent", bg_color=latar)
    tombol.foto = foto
    return tombol

# Label bulat kecil yang bukan tombol (level, batas umur, kategori)
def buat_label_chip(induk, teks, aktif):
    if aktif:
        warna = k.BIRU
        tulisan = k.PUTIH
    else:
        warna = k.BIRU_MUDA
        tulisan = k.BIRU
    return ctk.CTkLabel(induk, text=teks, width=len(teks) * 8 + 30, height=34,
                        corner_radius=17, fg_color=warna, text_color=tulisan,
                        font=k.buat_font(13, True))


# Satu tab (Info, Jadwal, atau Pengumuman) yang memberi tahu halaman saat diklik
class TombolTab(ctk.CTkButton):
    def __init__(self, induk, teks, nilai, halaman, lebar):
        super().__init__(induk, text=teks, command=self.dipilih, width=lebar,
                         height=30, corner_radius=0, fg_color="transparent",
                         hover_color=k.PUTIH, text_color=k.ABU,
                         font=k.buat_font(15))
        self.nilai = nilai
        self.halaman = halaman

    def dipilih(self):
        self.halaman.pilih_tab(self.nilai)

    def set_aktif(self, aktif):
        if aktif:
            self.configure(text_color=k.BIRU, font=k.buat_font(15, True))
        else:
            self.configure(text_color=k.ABU, font=k.buat_font(15))


# Satu kegiatan di tab Jadwal: ubin tanggal, judul, lalu jam dan tempat
class BarisJadwal(ctk.CTkFrame):
    def __init__(self, induk, jadwal, nomor):
        super().__init__(induk, fg_color="transparent")
        hari = logic.hari_singkat(jadwal["tanggal"])
        tanggal = logic.angka_tanggal(jadwal["tanggal"])
        if nomor % 2 == 0:
            gambar = ilustrasi.buat_ubin_tanggal(hari, tanggal, k.ORANYE, k.ORANYE_TUA)
        else:
            gambar = ilustrasi.buat_ubin_tanggal(hari, tanggal, k.BIRU, k.BIRU_TUA)
        self.foto = ctk.CTkImage(light_image=gambar, dark_image=gambar, size=(48, 48))
        ctk.CTkLabel(self, image=self.foto, text="", width=48, height=48).pack(
            side="left", padx=(18, 12), pady=8)
        kolom = ctk.CTkFrame(self, fg_color="transparent")
        kolom.pack(side="left")
        ctk.CTkLabel(kolom, text=potong(jadwal["judul"], 28),
                     font=k.buat_font(15, True), text_color=k.TEKS, anchor="w",
                     height=22).pack(anchor="w")
        ctk.CTkLabel(kolom, text=jadwal["jam"] + " - " + jadwal["tempat"],
                     font=k.buat_font(12), text_color=k.ABU, anchor="w",
                     height=18).pack(anchor="w")


class HalamanDetail(ctk.CTkFrame):
    # Posisi dan lebar garis biru di bawah tab yang aktif: (x, lebar)
    POSISI_GARIS = {"info": (45, 30), "jadwal": (130, 52), "pengumuman": (238, 94)}

    def __init__(self, master, app, id_komunitas):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app
        self.komunitas = storage.cari_komunitas_id(id_komunitas)
        self.tab = "info"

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
        komunitas = self.komunitas

        # Kepala bergambar tiga tokoh, dengan tombol kembali dan hati
        gambar = ilustrasi.buat_header_detail()
        self.foto_kepala = ctk.CTkImage(light_image=gambar, dark_image=gambar,
                                        size=(380, 190))
        ctk.CTkLabel(self, image=self.foto_kepala, text="", width=380,
                     height=190).place(x=0, y=0)
        buat_tombol_bulat(self, "kembali", self.app.kembali, k.BIRU).place(x=13, y=13)
        buat_tombol_bulat(self, "hati", self.tekan_simpan, k.BIRU_TERANG).place(x=328, y=13)

        # Nama dengan lencana terverifikasi, lalu kategori dan kota
        baris_nama = ctk.CTkFrame(self, fg_color="transparent")
        baris_nama.place(x=18, y=186)
        ctk.CTkLabel(baris_nama, text=potong(komunitas.nama, 26),
                     font=k.buat_font(20, True), text_color=k.TEKS,
                     height=26).pack(side="left")
        gambar_lencana = ilustrasi.buat_lencana()
        self.foto_lencana = ctk.CTkImage(light_image=gambar_lencana,
                                         dark_image=gambar_lencana, size=(22, 22))
        ctk.CTkLabel(baris_nama, image=self.foto_lencana, text="", width=22,
                     height=22).pack(side="left", padx=(6, 0))
        ctk.CTkLabel(self, text=komunitas.kategori + " - " + komunitas.kota,
                     font=k.buat_font(13), text_color=k.ABU, anchor="w",
                     height=18).place(x=18, y=216)

        # Tiga label kecil: level, batas umur, kategori
        baris_chip = ctk.CTkFrame(self, fg_color="transparent")
        baris_chip.place(x=18, y=245)
        buat_label_chip(baris_chip, komunitas.level, True).pack(side="left", padx=(0, 8))
        buat_label_chip(baris_chip, "Umur " + str(komunitas.umur_min) + "+",
                        False).pack(side="left", padx=(0, 8))
        buat_label_chip(baris_chip, komunitas.kategori, False).pack(side="left")

        ctk.CTkLabel(self, text=str(logic.jumlah_anggota(komunitas.id)) + " anggota",
                     font=k.buat_font(13, True), text_color=k.TEKS, anchor="w",
                     height=20).place(x=18, y=294)

        # Tombol utama mengikuti status pengguna terhadap komunitas ini
        status = "belum"
        if self.app.akun_aktif is not None:
            if komunitas.pemilik == self.app.akun_aktif.id:
                status = "pemilik"
            else:
                status = data_gabung.status_pengguna(self.app.akun_aktif.id, komunitas.id)
        teks_tombol = "Gabung"
        perintah = self.tekan_gabung
        warna = k.BIRU
        warna_tepi = k.BIRU_TUA
        if status == "pemilik":
            teks_tombol = "Kelola komunitas"
            perintah = self.tekan_kelola
            warna = k.ORANYE
            warna_tepi = k.ORANYE_TUA
        elif status == "menunggu":
            teks_tombol = "Menunggu persetujuan"
            perintah = self.tekan_menunggu
            warna = k.ABU
            warna_tepi = "#4A506B"
        elif status == "anggota":
            teks_tombol = "Lihat kartu anggota"
            perintah = self.tekan_kartu
            warna = k.MINT
            warna_tepi = k.MINT_TUA
        elif status == "ditolak":
            teks_tombol = "Ajukan lagi"
        # Tombol utama (besar) dan Simpan (kotak bergambar penanda buku)
        k.TombolTebal(self, teks_tombol, perintah, lebar=282, tinggi=48, tepi=6,
                      warna=warna, warna_tepi=warna_tepi).place(x=18, y=326)
        gambar_simpan = ilustrasi.buat_ikon_bar("simpan", True)
        self.foto_simpan = ctk.CTkImage(light_image=gambar_simpan,
                                        dark_image=gambar_simpan, size=(24, 24))
        ctk.CTkButton(self, image=self.foto_simpan, text="",
                      command=self.tekan_simpan, width=52, height=52,
                      corner_radius=16, fg_color=k.PUTIH, border_width=2,
                      border_color=k.GARIS, hover_color=k.BIRU_MUDA).place(x=310, y=326)

        # Tiga tab, garis tipis di bawahnya, dan garis biru di bawah tab yang aktif
        self.tab_info = TombolTab(self, "Info", "info", self, 84)
        self.tab_info.place(x=18, y=392)
        self.tab_jadwal = TombolTab(self, "Jadwal", "jadwal", self, 108)
        self.tab_jadwal.place(x=102, y=392)
        self.tab_pengumuman = TombolTab(self, "Pengumuman", "pengumuman", self, 150)
        self.tab_pengumuman.place(x=210, y=392)
        ctk.CTkFrame(self, width=344, height=1, corner_radius=0,
                     fg_color=k.GARIS).place(x=18, y=427)
        self.garis_aktif = ctk.CTkFrame(self, width=30, height=3, corner_radius=2,
                                        fg_color=k.BIRU)

        self.isi = ctk.CTkScrollableFrame(
            self, width=364, height=246, fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG)
        self.isi.place(x=0, y=434)
        self.pilih_tab("info")

    # Ganti tab yang tampil dan perbarui garis birunya
    def pilih_tab(self, nama_tab):
        self.tab = nama_tab
        self.tab_info.set_aktif(nama_tab == "info")
        self.tab_jadwal.set_aktif(nama_tab == "jadwal")
        self.tab_pengumuman.set_aktif(nama_tab == "pengumuman")
        x, lebar = self.POSISI_GARIS[nama_tab]
        self.garis_aktif.configure(width=lebar)
        self.garis_aktif.place(x=x, y=425)

        for anak in self.isi.winfo_children():
            anak.destroy()
        if nama_tab == "info":
            self.tampilkan_info()
        elif nama_tab == "jadwal":
            self.tampilkan_jadwal()
        else:
            self.tampilkan_pengumuman()

    # Tab Info: deskripsi dan rincian komunitas
    def tampilkan_info(self):
        komunitas = self.komunitas
        pemilik = storage.cari_akun_id(komunitas.pemilik)
        if pemilik is None:
            nama_pemilik = "-"
        else:
            nama_pemilik = pemilik.nama
        jumlah_baris = len(komunitas.deskripsi) // 46 + 1
        ctk.CTkLabel(self.isi, text=komunitas.deskripsi, font=k.buat_font(13),
                     text_color=k.TEKS, anchor="w", justify="left",
                     wraplength=320, height=19 * jumlah_baris).pack(
                         anchor="w", padx=18, pady=(10, 8))
        rincian = [("Kategori", komunitas.kategori), ("Aktivitas", komunitas.aktivitas),
                   ("Kota", komunitas.kota), ("Level", komunitas.level),
                   ("Umur minimal", str(komunitas.umur_min) + " tahun"),
                   ("Pemilik", nama_pemilik)]
        for (judul, isi) in rincian:
            baris = ctk.CTkFrame(self.isi, fg_color="transparent")
            baris.pack(fill="x", padx=18, pady=(0, 6))
            ctk.CTkLabel(baris, text=judul, width=110, anchor="w", height=20,
                         font=k.buat_font(13), text_color=k.ABU).pack(side="left")
            ctk.CTkLabel(baris, text=potong(isi, 30), anchor="w", height=20,
                         font=k.buat_font(13, True), text_color=k.TEKS).pack(side="left")

    # Tab Jadwal: kegiatan yang belum lewat, dari yang paling dekat
    def tampilkan_jadwal(self):
        daftar = logic.jadwal_mendatang(self.komunitas.id)
        if len(daftar) == 0:
            ctk.CTkLabel(self.isi, text="Belum ada jadwal mendatang",
                         font=k.buat_font(13), text_color=k.ABU).pack(pady=(40, 0))
        nomor = 0
        for jadwal in daftar:
            BarisJadwal(self.isi, jadwal, nomor).pack(fill="x")
            nomor += 1

    # Tab Pengumuman: yang terbaru di atas
    def tampilkan_pengumuman(self):
        daftar = storage.baca_pengumuman(self.komunitas.id)
        if len(daftar) == 0:
            ctk.CTkLabel(self.isi, text="Belum ada pengumuman",
                         font=k.buat_font(13), text_color=k.ABU).pack(pady=(40, 0))
        for data in daftar:
            kartu = k.Kartu(self.isi)
            kartu.pack(fill="x", padx=(18, 6), pady=(8, 0))
            jumlah_baris = len(data["isi"]) // 40 + 1
            ctk.CTkLabel(kartu, text=data["isi"], font=k.buat_font(13),
                         text_color=k.TEKS, anchor="w", justify="left",
                         wraplength=290, height=19 * jumlah_baris).pack(
                             anchor="w", padx=14, pady=(12, 0))
            ctk.CTkLabel(kartu, text=notifikasi.waktu_relatif(data["waktu"]),
                         font=k.buat_font(12), text_color=k.ABU, anchor="w",
                         height=18).pack(anchor="w", padx=14, pady=(2, 12))

    def tekan_gabung(self):
        self.app.buka("gabung", id_komunitas=self.komunitas.id)
    def tekan_kelola(self):
        self.app.buka("dashboard", id_komunitas=self.komunitas.id)
    def tekan_kartu(self):
        self.app.buka("kartu", id_komunitas=self.komunitas.id)
    def tekan_menunggu(self):
        k.tampilkan_popup(self, "Menunggu persetujuan",
                          "Permintaanmu sedang ditinjau pemilik komunitas.")

    # Simpan ke daftar minat; komunitas yang sama tidak bisa disimpan dua kali
    def tekan_simpan(self):
        if self.app.akun_aktif is None:
            return
        berhasil = storage.tambah_minat(self.app.akun_aktif.id, self.komunitas.id)
        if berhasil:
            k.tampilkan_popup(self, "Tersimpan",
                              self.komunitas.nama + " masuk ke daftar minatmu.")
        else:
            k.tampilkan_popup(self, "Sudah tersimpan",
                              self.komunitas.nama + " sudah ada di daftar minatmu.")

KATEGORI_BERANDA = [
    ("Olahraga", "Olahraga", k.MINT, k.MINT_TUA, "sepeda"),
    ("Coding", "Teknologi", k.BIRU, k.BIRU_TUA, "kode"),
    ("Seni", "Seni", k.ORANYE, k.ORANYE_TUA, "palet"),
    ("Musik", "Musik", k.PINK, k.PINK_TUA, "musik"),
    ("Game", "Game", k.BIRU, k.BIRU_TUA, "bintang"),
]


def _ambil_nama_sapaan(app):
    if app.akun_aktif is not None and app.akun_aktif.nama.strip() != "":
        bagian = app.akun_aktif.nama.strip().split()
        # Jika nama awal "Pemilik" atau "Anggota", pakai nama lengkap/kata kedua bila ada
        if bagian[0].lower() in ("pemilik", "anggota", "admin") and len(bagian) > 1:
            return bagian[1]
        return bagian[0]
    return "Teman"


class HalamanBeranda(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app

        nama_sapaan = _ambil_nama_sapaan(app)

        ctk.CTkLabel(
            self, text="Halo, " + potong(nama_sapaan, 18),
            font=k.buat_font(22, semi=True), text_color=k.TEKS, anchor="w"
        ).place(x=19, y=24, anchor="w")
        ctk.CTkLabel(
            self, text="Mau cari circle apa hari ini?",
            font=k.buat_font(13), text_color=k.ABU, anchor="w"
        ).place(x=19, y=47, anchor="w")

        self.kolom_cari = buat_kolom_cari(self, self.tekan_enter_cari, self.tekan_tombol_cari)

        self.isi = ctk.CTkScrollableFrame(
            self, width=364, height=495, fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG
        )
        self.isi.place(x=0, y=118)

        # Banner utama dengan jarak elemen yang lebih lega
        banner = ctk.CTkFrame(self.isi, fg_color=k.BIRU, corner_radius=18, height=106)
        banner.pack(fill="x", padx=(18, 6), pady=(2, 14))
        banner.pack_propagate(False)

        jumlah_disetujui = len(logic.komunitas_disetujui())
        jumlah_minat = len(storage.baca_minat(app.akun_aktif.id)) if app.akun_aktif is not None else 0

        ctk.CTkLabel(
            banner, text=str(jumlah_disetujui) + " komunitas aktif",
            font=k.buat_font(16, True), text_color=k.PUTIH, anchor="w"
        ).place(x=16, y=14)
        ctk.CTkLabel(
            banner,
            text="Sekitarmu siap gabung  •  " + str(jumlah_minat) + " tersimpan",
            font=k.buat_font(11), text_color="#DCE7FF", anchor="w"
        ).place(x=16, y=38)

        ctk.CTkButton(
            banner, text="Terdekat", command=self.buka_terdekat, width=82, height=28,
            corner_radius=14, fg_color=k.PUTIH, hover_color=k.BIRU_MUDA,
            text_color=k.BIRU, font=k.buat_font(12, True)
        ).place(x=16, y=66)

        ctk.CTkButton(
            banner, text="Jelajah", command=self.buka_jelajah, width=76, height=28,
            corner_radius=14, fg_color="#2B5CE6", hover_color="#214AC2",
            text_color=k.PUTIH, font=k.buat_font(12, True)
        ).place(x=106, y=66)

        # Baris 5 ubin kategori pas tanpa scrollbar horizontal
        ctk.CTkLabel(
            self.isi, text="Kategori", font=k.buat_font(14, True),
            text_color=k.TEKS, anchor="w"
        ).pack(anchor="w", padx=18, pady=(0, 6))

        baris_kat = ctk.CTkFrame(self.isi, fg_color="transparent", height=76)
        baris_kat.pack(fill="x", padx=(18, 6), pady=(0, 12))
        baris_kat.pack_propagate(False)

        self.foto_kategori = []
        for idx, (label_tampil, nilai_kat, warna, tepi, ikon) in enumerate(KATEGORI_BERANDA):
            item = ctk.CTkFrame(baris_kat, fg_color="transparent", width=66, height=74)
            item.place(x=idx * 67, y=0)
            item.pack_propagate(False)

            gbr = ilustrasi.buat_ubin_ikon(warna, tepi, ikon, 44)
            foto = ctk.CTkImage(light_image=gbr, dark_image=gbr, size=(44, 44))
            self.foto_kategori.append(foto)

            ctk.CTkButton(
                item, image=foto, text="", width=46, height=46, corner_radius=14,
                fg_color="transparent", hover_color=k.BIRU_MUDA,
                command=lambda kat=nilai_kat: self.pilih_kategori(kat)
            ).pack()
            ctk.CTkLabel(
                item, text=label_tampil, font=k.buat_font(11),
                text_color=k.TEKS, height=16
            ).pack(pady=(2, 0))

        # Bagian Dekat kamu
        header_dekat = ctk.CTkFrame(self.isi, fg_color="transparent", height=24)
        header_dekat.pack(fill="x", padx=(18, 6), pady=(0, 6))
        ctk.CTkLabel(
            header_dekat, text="Dekat kamu", font=k.buat_font(15, True),
            text_color=k.TEKS, anchor="w"
        ).pack(side="left")
        ctk.CTkButton(
            header_dekat, text="Lihat semua", command=self.buka_terdekat,
            width=76, height=22, corner_radius=11, fg_color="transparent",
            hover_color=k.BIRU_MUDA, text_color=k.BIRU, font=k.buat_font(11, True)
        ).pack(side="right")

        daftar_dekat = logic.terdekat("Surabaya", 10)
        if len(daftar_dekat) == 0:
            cadangan = logic.komunitas_disetujui()[:4]
            for kom in cadangan:
                KartuKomunitas(self.isi, kom, self.app).pack(
                    fill="x", padx=(18, 6), pady=(0, 10)
                )
        else:
            for (jarak, kom) in daftar_dekat[:4]:
                KartuKomunitas(
                    self.isi, kom, self.app, tambahan=logic.tulis_jarak(jarak)
                ).pack(fill="x", padx=(18, 6), pady=(0, 10))

        # Bagian Komunitas pilihan agar beranda lebih kaya isi
        ctk.CTkLabel(
            self.isi, text="Komunitas pilihan", font=k.buat_font(15, True),
            text_color=k.TEKS, anchor="w"
        ).pack(anchor="w", padx=18, pady=(6, 6))

        id_terpakai = [kom.id for (_, kom) in daftar_dekat[:4]]
        pilihan = []
        for kom in logic.komunitas_disetujui():
            if kom.id not in id_terpakai:
                pilihan.append(kom)
            if len(pilihan) == 3:
                break

        for kom in pilihan:
            KartuKomunitas(self.isi, kom, self.app, tambahan=kom.kota).pack(
                fill="x", padx=(18, 6), pady=(0, 10)
            )

        BarNavigasi(self, app, "beranda").place(x=0, y=621)

    def tekan_enter_cari(self, event):
        self.tekan_tombol_cari()

    def tekan_tombol_cari(self):
        kalimat = self.kolom_cari.get().strip()
        if kalimat != "":
            self.app.buka("cari", kalimat=kalimat)

    def buka_terdekat(self):
        self.app.buka("terdekat")

    def buka_jelajah(self):
        self.app.buka("jelajah")

    def pilih_kategori(self, nama_kategori):
        self.app.buka("cari", kalimat=nama_kategori)


class KartuMinat(k.Kartu):
    def __init__(self, induk, komunitas, halaman):
        super().__init__(induk)
        self.komunitas = komunitas
        self.halaman = halaman

        gambar = ilustrasi.buat_ubin_kategori(komunitas.kategori, 48)
        self.foto = ctk.CTkImage(light_image=gambar, dark_image=gambar, size=(48, 48))
        ctk.CTkLabel(self, image=self.foto, text="", width=48, height=48).pack(
            side="left", padx=(14, 10), pady=14
        )

        panel_tombol = ctk.CTkFrame(self, fg_color="transparent")
        panel_tombol.pack(side="right", padx=(4, 12))

        ctk.CTkButton(
            panel_tombol, text="Lihat", command=self.buka_detail, width=58, height=28,
            corner_radius=14, fg_color=k.BIRU_MUDA, hover_color=k.GARIS,
            text_color=k.BIRU, font=k.buat_font(12, True)
        ).pack(pady=(0, 5))
        ctk.CTkButton(
            panel_tombol, text="Hapus", command=self.tekan_hapus, width=58, height=28,
            corner_radius=14, fg_color=k.MERAH_MUDA, hover_color="#F6CDCF",
            text_color=k.MERAH, font=k.buat_font(12, True)
        ).pack()

        kolom = ctk.CTkFrame(self, fg_color="transparent")
        kolom.pack(side="left", pady=12)
        ctk.CTkLabel(
            kolom, text=potong(komunitas.nama, 20), font=k.buat_font(14, True),
            text_color=k.TEKS, anchor="w", height=20
        ).pack(anchor="w")
        ctk.CTkLabel(
            kolom, text=komunitas.kategori + "  •  " + komunitas.level,
            font=k.buat_font(12), text_color=k.ABU, anchor="w", height=16
        ).pack(anchor="w")
        ctk.CTkLabel(
            kolom, text=komunitas.kota + "  •  Min. " + str(komunitas.umur_min) + " th",
            font=k.buat_font(11), text_color=k.BIRU, anchor="w", height=16
        ).pack(anchor="w")

    def buka_detail(self):
        self.halaman.app.buka("detail", id_komunitas=self.komunitas.id)

    def tekan_hapus(self):
        akun_aktif = self.halaman.app.akun_aktif
        if akun_aktif is not None:
            storage.hapus_minat(akun_aktif.id, self.komunitas.id)
            self.halaman.after(50, self.halaman.segarkan)


class HalamanMinat(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app

        ctk.CTkLabel(
            self, text="Daftar minat", font=k.buat_font(24, semi=True),
            text_color=k.TEKS
        ).place(x=19, y=40, anchor="w")

        ctk.CTkButton(
            self, text="Kembali", command=self.app.kembali, width=74, height=30,
            corner_radius=15, fg_color=k.BIRU_MUDA, hover_color=k.GARIS,
            text_color=k.BIRU, font=k.buat_font(13, True)
        ).place(x=362, y=40, anchor="e")

        daftar_komunitas = []
        if app.akun_aktif is not None:
            for id_kom in storage.baca_minat(app.akun_aktif.id):
                kom = storage.cari_komunitas_id(id_kom)
                if kom is not None:
                    daftar_komunitas.append(kom)

        ctk.CTkLabel(
            self, text=str(len(daftar_komunitas)) + " komunitas tersimpan",
            width=185, height=28, corner_radius=14, fg_color=k.BIRU_MUDA,
            text_color=k.BIRU, font=k.buat_font(12, True)
        ).place(x=19, y=72)

        self.isi = ctk.CTkScrollableFrame(
            self, width=364, height=502, fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG
        )
        self.isi.place(x=0, y=112)

        if len(daftar_komunitas) == 0:
            ctk.CTkLabel(
                self.isi,
                text="Belum ada komunitas di daftar minat.\nSimpan komunitas favorit dari halaman detail.",
                font=k.buat_font(13), text_color=k.ABU, justify="center"
            ).pack(pady=(65, 12))
            ctk.CTkButton(
                self.isi, text="Jelajah komunitas",
                command=lambda: self.app.buka("jelajah"),
                width=140, height=34, corner_radius=17,
                fg_color=k.BIRU, hover_color=k.BIRU_TUA,
                text_color=k.PUTIH, font=k.buat_font(12, True)
            ).pack()

        for kom in daftar_komunitas:
            KartuMinat(self.isi, kom, self).pack(
                fill="x", padx=(18, 6), pady=(0, 10)
            )

        BarNavigasi(self, app, "saya").place(x=0, y=621)

    def segarkan(self):
        self.app.tampilkan(HalamanMinat)


class HalamanTerdekat(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app

        import lokasi
        daftar_kota = lokasi.daftar_kota()
        kota_awal = "Surabaya" if "Surabaya" in daftar_kota else (daftar_kota[0] if daftar_kota else "")
        self.kota = kota_awal
        self.batas_km = logic.BATAS_JARAK[3] if len(logic.BATAS_JARAK) > 3 else 10

        ctk.CTkLabel(
            self, text="Terdekat", font=k.buat_font(24, semi=True),
            text_color=k.TEKS
        ).place(x=19, y=40, anchor="w")

        ctk.CTkLabel(
            self, text="Pilih kota", font=k.buat_font(12, True),
            text_color=k.ABU, anchor="w"
        ).place(x=19, y=66)

        self.pilihan_kota = ctk.CTkOptionMenu(
            self, values=daftar_kota if daftar_kota else ["-"],
            command=self.ganti_kota, width=342, height=38, corner_radius=14,
            fg_color=k.BIRU_MUDA, button_color=k.BIRU,
            button_hover_color=k.BIRU_TUA, text_color=k.TEKS,
            dropdown_fg_color=k.PUTIH, dropdown_text_color=k.TEKS,
            dropdown_hover_color=k.BIRU_MUDA, font=k.buat_font(14),
            dropdown_font=k.buat_font(14)
        )
        self.pilihan_kota.set(self.kota)
        self.pilihan_kota.place(x=19, y=88)

        self.chip_jarak = []
        x = 19
        for km in logic.BATAS_JARAK:
            teks = str(km) + " km"
            lebar = 76
            chip = k.Chip(
                self, teks, lambda batas=km: self.pilih_jarak(batas),
                aktif=(km == self.batas_km), lebar=lebar
            )
            chip.place(x=x, y=138)
            self.chip_jarak.append((km, chip))
            x += lebar + 12

        self.isi = ctk.CTkScrollableFrame(
            self, width=364, height=432, fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG
        )
        self.isi.place(x=0, y=182)

        self.muat_daftar()
        BarNavigasi(self, app, "terdekat").place(x=0, y=621)

    def ganti_kota(self, kota_baru):
        self.kota = kota_baru
        self.muat_daftar()

    def pilih_jarak(self, batas):
        self.batas_km = batas
        for (km, chip) in self.chip_jarak:
            chip.set_aktif(km == self.batas_km)
        self.muat_daftar()

    def muat_daftar(self):
        for anak in self.isi.winfo_children():
            anak.destroy()

        hasil = logic.terdekat(self.kota, self.batas_km)

        bar_info = ctk.CTkFrame(self.isi, fg_color="transparent", height=24)
        bar_info.pack(fill="x", padx=(18, 6), pady=(2, 8))
        ctk.CTkLabel(
            bar_info,
            text=str(len(hasil)) + " komunitas dalam " + str(self.batas_km) + " km di " + self.kota,
            font=k.buat_font(12, True), text_color=k.ABU, anchor="w"
        ).pack(side="left")

        if len(hasil) == 0:
            ctk.CTkLabel(
                self.isi,
                text="Belum ada komunitas dalam radius " + str(self.batas_km) + " km\ndi " + self.kota + ".",
                font=k.buat_font(13), text_color=k.ABU, justify="center"
            ).pack(pady=(55, 10))
            if self.batas_km < 10:
                ctk.CTkButton(
                    self.isi, text="Coba radius 10 km",
                    command=lambda: self.pilih_jarak(10),
                    width=136, height=32, corner_radius=16,
                    fg_color=k.BIRU_MUDA, hover_color=k.GARIS,
                    text_color=k.BIRU, font=k.buat_font(12, True)
                ).pack()
            return

        for (jarak, kom) in hasil:
            KartuKomunitas(
                self.isi, kom, self.app, tambahan=logic.tulis_jarak(jarak)
            ).pack(fill="x", padx=(18, 6), pady=(0, 10))

        BarNavigasi(self, app, "saya").place(x=0, y=621)

    def segarkan(self):
        self.app.tampilkan(HalamanMinat)


class HalamanTerdekat(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.PUTIH, corner_radius=0)
        self.app = app

        import lokasi
        daftar_kota = lokasi.daftar_kota()
        kota_awal = "Surabaya" if "Surabaya" in daftar_kota else (daftar_kota[0] if daftar_kota else "")
        self.kota = kota_awal
        self.batas_km = logic.BATAS_JARAK[3] if len(logic.BATAS_JARAK) > 3 else 10

        ctk.CTkLabel(
            self, text="Terdekat", font=k.buat_font(24, semi=True),
            text_color=k.TEKS
        ).place(x=19, y=40, anchor="w")

        ctk.CTkLabel(
            self, text="Pilih kota", font=k.buat_font(12, True),
            text_color=k.ABU, anchor="w"
        ).place(x=19, y=66)

        self.pilihan_kota = ctk.CTkOptionMenu(
            self, values=daftar_kota if daftar_kota else ["-"],
            command=self.ganti_kota, width=342, height=38, corner_radius=14,
            fg_color=k.BIRU_MUDA, button_color=k.BIRU,
            button_hover_color=k.BIRU_TUA, text_color=k.TEKS,
            dropdown_fg_color=k.PUTIH, dropdown_text_color=k.TEKS,
            dropdown_hover_color=k.BIRU_MUDA, font=k.buat_font(14),
            dropdown_font=k.buat_font(14)
        )
        self.pilihan_kota.set(self.kota)
        self.pilihan_kota.place(x=19, y=88)

        self.chip_jarak = []
        x = 19
        for km in logic.BATAS_JARAK:
            teks = str(km) + " km"
            lebar = 76
            chip = k.Chip(
                self, teks, lambda batas=km: self.pilih_jarak(batas),
                aktif=(km == self.batas_km), lebar=lebar
            )
            chip.place(x=x, y=138)
            self.chip_jarak.append((km, chip))
            x += lebar + 12

        self.isi = ctk.CTkScrollableFrame(
            self, width=364, height=432, fg_color=k.PUTIH, corner_radius=0,
            scrollbar_button_color=k.GARIS,
            scrollbar_button_hover_color=k.BIRU_TERANG
        )
        self.isi.place(x=0, y=182)

        self.muat_daftar()
        BarNavigasi(self, app, "terdekat").place(x=0, y=621)

    def ganti_kota(self, kota_baru):
        self.kota = kota_baru
        self.muat_daftar()

    def pilih_jarak(self, batas):
        self.batas_km = batas
        for (km, chip) in self.chip_jarak:
            chip.set_aktif(km == self.batas_km)
        self.muat_daftar()

    def muat_daftar(self):
        for anak in self.isi.winfo_children():
            anak.destroy()

        hasil = logic.terdekat(self.kota, self.batas_km)
        ctk.CTkLabel(
            self.isi,
            text=str(len(hasil)) + " komunitas dalam " + str(self.batas_km) + " km",
            font=k.buat_font(12, True), text_color=k.ABU, anchor="w"
        ).pack(anchor="w", padx=18, pady=(2, 8))

        if len(hasil) == 0:
            ctk.CTkLabel(
                self.isi,
                text="Belum ada komunitas dalam radius " + str(self.batas_km) + " km\ndi " + self.kota + ".",
                font=k.buat_font(13), text_color=k.ABU, justify="center"
            ).pack(pady=(65, 0))
            return

        for (jarak, kom) in hasil:
            KartuKomunitas(
                self.isi, kom, self.app, tambahan=logic.tulis_jarak(jarak)
            ).pack(fill="x", padx=(18, 6), pady=(0, 10))