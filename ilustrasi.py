# ilustrasi.py - gambar ilustrasi dengan Pillow, tanpa aplikasi desain.
# Semua gambar dibuat 2x lebih besar dari ukuran di layar. Saat ditampilkan,
# CTkImage memperkecilnya sehingga tepinya terlihat halus.
from PIL import Image, ImageDraw, ImageFont

import komponen as k

RAMBUT = "#2B2B33"
KULIT_1 = "#F3C39F"
KULIT_2 = "#D49F73"
BAYANGAN = "#285AD5"
SOROTAN = "#FEC58E"
PITA_1 = "#DB883A"
PITA_2 = "#DB5C87"
SUBJUDUL = "#D6E2FF"

# Separuh kanan lekuk badan pin: (jarak ke samping, jarak ke bawah) dalam kelipatan r.
# Separuh kirinya dibuat dengan mencerminkan titik-titik ini.
LEKUK_PIN = [(1.0, 0.0), (1.0, 0.23), (0.96, 0.40), (0.89, 0.58), (0.80, 0.75),
             (0.72, 0.92), (0.60, 1.10), (0.49, 1.27), (0.36, 1.45), (0.22, 1.62),
             (0.07, 1.80), (0, 1.87)]


# Ambil font Windows. Kalau tidak ada, pakai font cadangan.
def ambil_font(ukuran, tebal=False):
    if tebal:
        daftar = ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
    else:
        daftar = ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]
    for nama in daftar:
        try:
            return ImageFont.truetype(nama, ukuran)
        except OSError:
            pass
    return ImageFont.load_default()

# Lingkaran dari titik pusat (x, y) dan jari-jari r
def bulat(pena, x, y, r, warna):
    pena.ellipse((x - r, y - r, x + r, y + r), fill=warna)

# Lingkaran berongga (hanya garis tepi)
def cincin(pena, x, y, r, tebal, warna=k.PUTIH):
    pena.ellipse((x - r, y - r, x + r, y + r), outline=warna, width=tebal)

# Garis tebal dengan ujung dan sambungan yang dibulatkan
def garis(pena, titik, tebal, warna=k.PUTIH):
    pena.line(titik, fill=warna, width=tebal, joint="curve")
    for (x, y) in titik:
        bulat(pena, x, y, tebal / 2, warna)

# Bintang kecil empat sudut
def kilau(pena, x, y, r):
    d = r / 3
    titik = [(x, y - r), (x + d, y - d), (x + r, y), (x + d, y + d),
             (x, y + r), (x - d, y + d), (x - r, y), (x - d, y - d)]
    pena.polygon(titik, fill=k.PUTIH)

# Ikon putih di dalam ubin. (x, y) adalah titik tengah ikon.
# Titik-titik di bawah ini diukur dari gambar referensi.
def gambar_ikon(pena, x, y, ikon, warna_ubin):
    if ikon == "sepeda":
        bulat(pena, x + 7.5, y - 17.7, 4.3, k.PUTIH)
        garis(pena, [(x + 2.5, y - 12.1), (x - 7.5, y - 0.8), (x + 1.3, y + 4.2),
                     (x + 2.5, y + 13.3)], 4)
        garis(pena, [(x + 2.5, y - 12.1), (x + 5.8, y - 5), (x + 14.2, y - 5.7)], 4)
        cincin(pena, x - 12.9, y + 13.3, 8.3, 5)
        cincin(pena, x + 15.8, y + 8.5, 8.3, 5)
    elif ikon == "palet":
        pena.line([(x + 2, y - 20.5), (x - 10, y - 17), (x - 17, y - 5), (x - 14, y + 8),
                   (x - 7, y + 15.5), (x, y + 17), (x + 3.5, y + 14), (x + 0.5, y + 8.5),
                   (x + 6, y + 5.5), (x + 13, y + 5.5), (x + 19, y + 2), (x + 20.5, y - 6),
                   (x + 16, y - 16), (x + 10, y - 20), (x + 2, y - 20.5)],
                  fill=k.PUTIH, width=4, joint="curve")
        bulat(pena, x - 6, y - 5.5, 3.8, k.PUTIH)
        bulat(pena, x + 3.5, y - 11, 3.8, k.PUTIH)
        bulat(pena, x + 11, y - 4, 4, k.PUTIH)
    elif ikon == "kode":
        garis(pena, [(x - 9.4, y - 6.2), (x - 19.6, y), (x - 9.4, y + 6.2)], 4)
        garis(pena, [(x + 8.8, y - 6.2), (x + 19.6, y), (x + 8.8, y + 6.2)], 4)
        garis(pena, [(x - 0.8, y - 16.1), (x - 6.7, y + 16.9)], 4)
    elif ikon == "kalender":
        pena.rounded_rectangle((x - 23, y - 19, x + 23, y + 23), radius=8,
                               outline=k.PUTIH, width=4)
        garis(pena, [(x - 23, y - 7), (x + 23, y - 7)], 4)
        garis(pena, [(x - 11, y - 27), (x - 11, y - 16)], 4)
        garis(pena, [(x + 11, y - 27), (x + 11, y - 16)], 4)
        pena.rectangle((x - 15, y + 4, x - 8, y + 11), fill=k.PUTIH)
    elif ikon == "centang":
        cincin(pena, x, y, 24, 4)
        garis(pena, [(x - 10, y + 1), (x - 3, y + 9), (x + 11, y - 8)], 4)
    elif ikon == "orang":
        cincin(pena, x - 6, y - 11, 9, 4)
        pena.arc((x - 24, y + 2, x + 12, y + 38), 180, 360, fill=k.PUTIH, width=4)
        pena.arc((x + 4, y - 20, x + 22, y - 2), 270, 90, fill=k.PUTIH, width=4)
        pena.arc((x + 6, y + 3, x + 28, y + 30), 270, 360, fill=k.PUTIH, width=4) 
    elif ikon == "daun":
        garis(pena, [(x - 18, y + 18), (x - 22, y - 2), (x - 8, y - 16),
                     (x + 18, y - 18), (x + 16, y + 6), (x + 2, y + 20),
                     (x - 18, y + 18)], 4)
        garis(pena, [(x - 18, y + 18), (x + 8, y - 8)], 4)
    elif ikon == "cangkir":
        garis(pena, [(x - 16, y - 4), (x - 12, y + 18), (x + 8, y + 18),
                     (x + 12, y - 4), (x - 16, y - 4)], 4)
        pena.arc((x + 6, y - 2, x + 26, y + 14), 270, 90, fill=k.PUTIH, width=4)
        garis(pena, [(x - 7, y - 22), (x - 7, y - 12)], 4)
        garis(pena, [(x + 3, y - 22), (x + 3, y - 12)], 4)
    elif ikon == "buku":
        garis(pena, [(x - 22, y - 14), (x - 2, y - 10), (x - 2, y + 16),
                     (x - 22, y + 12), (x - 22, y - 14)], 4)
        garis(pena, [(x + 22, y - 14), (x + 2, y - 10), (x + 2, y + 16),
                     (x + 22, y + 12), (x + 22, y - 14)], 4)
    elif ikon == "bintang":
        garis(pena, [(x + 0, y - 24), (x + 6, y - 8), (x + 23, y - 7),
                     (x + 10, y + 3), (x + 14, y + 19), (x + 0, y + 10),
                     (x - 14, y + 19), (x - 10, y + 3), (x - 23, y - 7),
                     (x - 6, y - 8), (x + 0, y - 24)], 4)
    elif ikon == "bangunan":
        garis(pena, [(x - 22, y - 4), (x, y - 22), (x + 22, y - 4), (x - 22, y - 4)], 4)
        garis(pena, [(x - 14, y + 2), (x - 14, y + 16)], 4)
        garis(pena, [(x, y + 2), (x, y + 16)], 4)
        garis(pena, [(x + 14, y + 2), (x + 14, y + 16)], 4)
        garis(pena, [(x - 24, y + 22), (x + 24, y + 22)], 4)  
    elif ikon == "musik":
        cincin(pena, x - 10.5, y + 11, 8, 4)
        cincin(pena, x + 10, y + 8.5, 8, 4)
        garis(pena, [(x - 6.2, y + 9.5), (x - 6.2, y - 17)], 4)
        garis(pena, [(x + 13.5, y + 6), (x + 13.5, y - 20.5)], 4)
        garis(pena, [(x - 5.5, y - 18), (x + 13.5, y - 20.5)], 4)
        garis(pena, [(x - 4.5, y - 10.5), (x + 13, y - 11.5)], 4)

# Ubin ikon: kotak sangat bulat dengan tepi bawah lebih gelap.
# Digambar di kertas kecil, diputar sedikit (sudut), lalu ditempel ke gambar utama.
# (x, y) adalah titik tengah muka ubin, ukurannya 98 x 89.
def ubin(gambar, x, y, warna, warna_tepi, ikon, sudut, skala=1.0):
    kertas = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    pena = ImageDraw.Draw(kertas)
    pena.rounded_rectangle((51, 65, 149, 154), radius=34, fill=warna_tepi)
    pena.rounded_rectangle((51, 56, 149, 145), radius=34, fill=warna)
    gambar_ikon(pena, 100, 100, ikon, warna)
    kertas = kertas.rotate(sudut, resample=Image.BICUBIC)
    # Perkecil kalau ubin perlu lebih kecil dari ukuran dasar
    sisi = int(200 * skala)
    kertas = kertas.resize((sisi, sisi), Image.LANCZOS)
    gambar.paste(kertas, (x - sisi // 2, y - sisi // 2), kertas)

# Pin lokasi: lingkaran di atas dan badan runcing di bawah.
# (x, y) adalah pusat lingkaran, r adalah jari-jarinya.
def pin(gambar, x, y, r):
    pena = ImageDraw.Draw(gambar)
    # Bayangan di tanah
    pena.ellipse((x - 0.75 * r, y + 1.88 * r, x + 0.75 * r, y + 2.2 * r), fill=BAYANGAN)
    # Titik-titik badan pin: sisi kanan dari atas ke bawah, lalu sisi kiri dari bawah ke atas
    for (geser, warna) in [(0.17 * r, "#9E5F29"), (0, k.ORANYE)]:
        kanan = []
        kiri = []
        for (dx, dy) in LEKUK_PIN:
            kanan.append((x + dx * r, y + dy * r + geser))
            kiri.append((x - dx * r, y + dy * r + geser))
        kiri.reverse()
        bulat(pena, x, y + geser, r, warna)
        pena.polygon(kanan + kiri, fill=warna)
    # Sorotan: elips kecil yang dimiringkan, digambar di kertas kecil
    kertas = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
    ImageDraw.Draw(kertas).ellipse((50 - 0.2 * r, 50 - 0.11 * r, 50 + 0.2 * r, 50 + 0.11 * r),
                                   fill=SOROTAN)
    kertas = kertas.rotate(35, resample=Image.BICUBIC)
    gambar.paste(kertas, (int(x - 0.43 * r - 50), int(y - 0.48 * r - 50)), kertas)
    # Lingkaran putih dengan tiga titik warna
    bulat(pena, x, y + 0.01 * r, 0.55 * r, k.PUTIH)
    bulat(pena, x, y - 0.22 * r, 0.16 * r, k.BIRU)
    bulat(pena, x - 0.29 * r, y + 0.13 * r, 0.135 * r, k.MINT)
    bulat(pena, x + 0.29 * r, y + 0.13 * r, 0.135 * r, k.PINK)

# Tokoh sederhana. (x, y) adalah pusat kepala.
# Badan berbentuk kapsul, bagian bawahnya lebih gelap (pita).
def orang(gambar, x, y, warna, pita, kulit):
    pena = ImageDraw.Draw(gambar)
    pena.ellipse((x - 38, y + 99, x + 38, y + 121), fill=BAYANGAN)
    pena.rounded_rectangle((x - 36, y + 28, x + 36, y + 119), radius=36, fill=pita)
    pena.rounded_rectangle((x - 36, y + 28, x + 36, y + 96), radius=36, fill=warna,
                           corners=(True, True, False, False))
    bulat(pena, x, y, 28, kulit)
    pena.chord((x - 28, y - 28, x + 28, y + 28), 203, 337, fill=RAMBUT)
    bulat(pena, x - 10, y + 3, 3.2, RAMBUT)
    bulat(pena, x + 10, y + 3, 3.2, RAMBUT)
    pena.arc((x - 10, y + 4, x + 10, y + 18), 20, 160, fill=RAMBUT, width=3)

# Lembar putih dengan sudut atas melengkung, tempat isi halaman dimulai
def lembar(gambar, y_atas, radius):
    pena = ImageDraw.Draw(gambar)
    pena.rounded_rectangle((0, y_atas, 760, y_atas + 300), radius=radius,
                           fill=k.PUTIH, corners=(True, True, False, False))


# ---------- Gambar jadi yang dipakai halaman ----------

# Ilustrasi halaman Mulai. Tampil 380 x 338, digambar 760 x 676.
def buat_mulai():
    gambar = Image.new("RGBA", (760, 676), k.BIRU)
    pena = ImageDraw.Draw(gambar)

    bulat(pena, 82, 90, 89, k.BIRU_TERANG)
    bulat(pena, 716, 281, 78, k.BIRU_TERANG)
    bulat(pena, 91, 521, 49, k.BIRU_TERANG)
    pena.text((38, 60), "ActiFind", font=ambil_font(40), fill=k.PUTIH, anchor="lm")

    kilau(pena, 230, 150, 14)
    kilau(pena, 78, 308, 9)
    kilau(pena, 530, 311, 14)

    pin(gambar, 380, 235, 92)
    ubin(gambar, 109, 212, k.MINT, k.MINT_TUA, "sepeda", 9)
    ubin(gambar, 167, 423, k.ORANYE, k.ORANYE_TUA, "palet", -6)
    ubin(gambar, 641, 185, k.PINK, k.PINK_TUA, "kode", -8)
    ubin(gambar, 601, 405, k.MINT, k.MINT_TUA, "musik", 7)

    orang(gambar, 256, 485, k.ORANYE, PITA_1, KULIT_1)
    orang(gambar, 503, 485, k.PINK, PITA_2, KULIT_2)
    lembar(gambar, 607, 68)
    return gambar

# Kepala halaman lain (Masuk, Daftar, dan seterusnya).
# Tampil 380 x 190, digambar 760 x 380. Ukuran diukur dari desain.
def buat_header(judul, subjudul):
    gambar = Image.new("RGBA", (760, 380), k.BIRU)
    pena = ImageDraw.Draw(gambar)

    bulat(pena, 6, 4, 126, k.BIRU_TERANG)
    bulat(pena, 740, 204, 80, k.BIRU_TERANG)
    bulat(pena, 72, 260, 40, k.BIRU_TERANG)
    pena.text((50, 56), "ActiFind", font=ambil_font(28, True), fill=k.PUTIH, anchor="lm")
    pena.text((52, 168), judul, font=ambil_font(44, True), fill=k.PUTIH, anchor="ls")
    pena.text((50, 230), subjudul, font=ambil_font(26), fill=SUBJUDUL, anchor="ls")

    kilau(pena, 516, 48, 10)
    kilau(pena, 714, 190, 12)
    pin(gambar, 628, 64, 74)
    ubin(gambar, 514, 277, k.MINT, k.MINT_TUA, "sepeda", 9, 0.83)
    ubin(gambar, 689, 285, k.ORANYE, k.ORANYE_TUA, "palet", -6, 0.83)
    lembar(gambar, 318, 60)
    return gambar

# Tombol bulat bergambar panah. Tampil 65 x 65, digambar 130 x 130.
def buat_tombol_panah():
    gambar = Image.new("RGBA", (130, 130), (0, 0, 0, 0))
    pena = ImageDraw.Draw(gambar)
    pena.ellipse((0, 8, 129, 129), fill=k.BIRU_TUA)
    pena.ellipse((0, 0, 129, 121), fill=k.BIRU)
    garis(pena, [(45, 60), (84, 60)], 4)
    garis(pena, [(72, 47), (84, 60), (72, 73)], 4)
    return gambar

# Ubin ikon kecil berdiri sendiri (untuk baris notifikasi). Tampil ukuran x ukuran,
# digambar 2x. Muka ubin dan tepi bawahnya dipotong dari kertas ubin biasa.
def buat_ubin_ikon(warna, warna_tepi, ikon, ukuran=48):
    kertas = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    ubin(kertas, 100, 100, warna, warna_tepi, ikon, 0)
    potongan = kertas.crop((51, 56, 149, 154))
    return potongan.resize((ukuran * 2, ukuran * 2), Image.LANCZOS)

# Lingkaran berisi inisial (untuk notifikasi permintaan gabung). Tampil ukuran x ukuran.
def buat_avatar(inisial, warna, ukuran=48):
    sisi = ukuran * 2
    gambar = Image.new("RGBA", (sisi, sisi), (0, 0, 0, 0))
    pena = ImageDraw.Draw(gambar)
    pena.ellipse((0, 0, sisi - 1, sisi - 1), fill=warna)
    pena.text((sisi / 2, sisi / 2), inisial, font=ambil_font(int(sisi * 0.36)),
              fill=k.PUTIH, anchor="mm")
    return gambar

# Ikon menu bawah. Tampil 28 x 28, digambar 56 x 56. aktif=True berwarna biru.
def buat_ikon_bar(nama, aktif):
    if aktif:
        warna = k.BIRU
    else:
        warna = k.ABU
    gambar = Image.new("RGBA", (56, 56), (0, 0, 0, 0))
    pena = ImageDraw.Draw(gambar)
    if nama == "beranda":
        garis(pena, [(8, 28), (28, 10), (48, 28)], 4, warna)
        garis(pena, [(13, 25), (13, 46), (43, 46), (43, 25)], 4, warna)
        garis(pena, [(23, 46), (23, 35), (33, 35), (33, 46)], 4, warna)
    elif nama == "jelajah":
        cincin(pena, 28, 28, 21, 4, warna)
        pena.polygon([(37, 19), (32, 32), (19, 37), (24, 24)], outline=warna, width=3)
    elif nama == "terdekat":
        pena.arc((12, 8, 44, 40), 150, 30, fill=warna, width=4)
        garis(pena, [(14, 32), (28, 50), (42, 32)], 4, warna)
        cincin(pena, 28, 24, 6, 3, warna)
    elif nama == "notifikasi":
        pena.arc((16, 10, 40, 34), 180, 360, fill=warna, width=4)
        garis(pena, [(16, 22), (16, 34), (10, 40)], 4, warna)
        garis(pena, [(40, 22), (40, 34), (46, 40)], 4, warna)
        garis(pena, [(10, 40), (46, 40)], 4, warna)
        pena.arc((22, 38, 34, 50), 0, 180, fill=warna, width=4)
        garis(pena, [(28, 6), (28, 10)], 4, warna)
    elif nama == "simpan":
        garis(pena, [(16, 8), (40, 8), (40, 48), (28, 38), (16, 48), (16, 8)], 4, warna)
    elif nama == "cari":
        cincin(pena, 24, 24, 14, 4, warna)
        garis(pena, [(35, 35), (46, 46)], 4, warna)
    elif nama == "saya":
        cincin(pena, 28, 17, 9, 4, warna)
        pena.arc((10, 31, 46, 67), 180, 360, fill=warna, width=4)
    return gambar   

# Ikon dan warna ubin untuk tiap kategori: (nama ikon, warna, warna tepi)
IKON_KATEGORI = {
    "Olahraga": ("sepeda", k.MINT, k.MINT_TUA),
    "Teknologi": ("kode", k.BIRU, k.BIRU_TUA),
    "Seni": ("palet", k.ORANYE, k.ORANYE_TUA),
    "Musik": ("musik", k.PINK, k.PINK_TUA),
    "Budaya": ("bangunan", k.ORANYE, k.ORANYE_TUA),
    "Kuliner": ("cangkir", k.PINK, k.PINK_TUA),
    "Lingkungan": ("daun", k.MINT, k.MINT_TUA),
    "Edukasi": ("buku", k.BIRU, k.BIRU_TUA),
    "Kerajinan": ("bintang", k.ORANYE, k.ORANYE_TUA),
}

# Ubin ikon untuk satu kategori. Kategori yang tidak dikenal memakai ikon orang.
def buat_ubin_kategori(kategori, ukuran=48):
    if kategori in IKON_KATEGORI:
        ikon, warna, tepi = IKON_KATEGORI[kategori]
    else:
        ikon, warna, tepi = "orang", k.BIRU, k.BIRU_TUA
    return buat_ubin_ikon(warna, tepi, ikon, ukuran)

    # ---------- Halaman Detail komunitas ----------

# Titik bentuk hati, dinormalkan antara -1 dan 1 (dikalikan ukuran saat digambar)
HATI = [(0.0, -0.31), (0.03, -0.43), (0.2, -0.65), (0.53, -0.74), (0.86, -0.59),
        (1.0, -0.25), (0.86, 0.12), (0.53, 0.45), (0.2, 0.74), (0.03, 0.97),
        (0.0, 1.06), (-0.03, 0.97), (-0.2, 0.74), (-0.53, 0.45), (-0.86, 0.12),
        (-1.0, -0.25), (-0.86, -0.59), (-0.53, -0.74), (-0.2, -0.65), (-0.03, -0.43)]
PITA_3 = "#18A582"

# Tokoh yang bisa diperbesar: digambar di kertas, diubah ukurannya, lalu ditempel.
# (x, y) adalah pusat kepala.
def tambah_orang_skala(gambar, x, y, warna, pita, kulit, skala):
    kertas = Image.new("RGBA", (260, 300), (0, 0, 0, 0))
    orang(kertas, 130, 60, warna, pita, kulit)
    lebar = int(260 * skala)
    tinggi = int(300 * skala)
    kertas = kertas.resize((lebar, tinggi), Image.LANCZOS)
    gambar.paste(kertas, (int(x - 130 * skala), int(y - 60 * skala)), kertas)

# Kepala halaman Detail: tiga tokoh. Tampil 380 x 190, digambar 760 x 380.
def buat_header_detail():
    gambar = Image.new("RGBA", (760, 380), k.BIRU)
    pena = ImageDraw.Draw(gambar)
    bulat(pena, 758, -14, 154, k.BIRU_TERANG)
    bulat(pena, 26, 190, 56, k.BIRU_TERANG)
    kilau(pena, 77, 182, 12)
    kilau(pena, 669, 186, 10)
    tambah_orang_skala(gambar, 186, 200, k.ORANYE, PITA_1, KULIT_1, 1.0)
    tambah_orang_skala(gambar, 572, 200, k.PINK, PITA_2, KULIT_1, 1.0)
    tambah_orang_skala(gambar, 380, 172, k.MINT, PITA_3, KULIT_2, 1.17)
    lembar(gambar, 336, 60)
    return gambar

# Tombol bulat putih bergambar panah kembali atau hati. Tampil 39 x 39.
def buat_tombol_bulat(ikon):
    gambar = Image.new("RGBA", (78, 78), (0, 0, 0, 0))
    pena = ImageDraw.Draw(gambar)
    pena.ellipse((0, 0, 77, 77), fill=k.PUTIH)
    if ikon == "kembali":
        garis(pena, [(26, 39), (52, 39)], 4, k.TEKS)
        garis(pena, [(36, 29), (26, 39), (36, 49)], 4, k.TEKS)
    else:
        titik = []
        for (dx, dy) in HATI:
            titik.append((39 + dx * 17, 38 + dy * 17))
        pena.line(titik + [titik[0]], fill=k.PINK, width=4, joint="curve")
    return gambar

# Lencana terverifikasi di samping nama komunitas. Tampil 22 x 22.
def buat_lencana():
    gambar = Image.new("RGBA", (44, 44), (0, 0, 0, 0))
    pena = ImageDraw.Draw(gambar)
    cincin(pena, 22, 22, 19, 4, k.MINT)
    garis(pena, [(13, 23), (20, 30), (31, 15)], 4, k.MINT)
    return gambar

# Ubin tanggal untuk jadwal: hari singkat di atas, angka tanggal besar di bawah.
def buat_ubin_tanggal(hari, tanggal, warna, warna_tepi, ukuran=48):
    kertas = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    pena = ImageDraw.Draw(kertas)
    pena.rounded_rectangle((51, 65, 149, 154), radius=34, fill=warna_tepi)
    pena.rounded_rectangle((51, 56, 149, 145), radius=34, fill=warna)
    pena.text((100, 82), hari, font=ambil_font(26), fill=k.PUTIH, anchor="mm")
    pena.text((100, 116), str(tanggal), font=ambil_font(46, True), fill=k.PUTIH, anchor="mm")
    potongan = kertas.crop((51, 56, 149, 154))
    return potongan.resize((ukuran * 2, ukuran * 2), Image.LANCZOS)

 # Lingkaran hijau bertanda centang untuk pop up berhasil. Tampil 64 x 64, digambar 128 x 128.
def buat_lingkaran_centang():
    gambar = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    pena = ImageDraw.Draw(gambar)
    pena.ellipse((0, 8, 127, 127), fill=k.MINT_TUA)
    pena.ellipse((0, 0, 127, 119), fill=k.MINT)
    garis(pena, [(38, 60), (56, 78), (90, 42)], 9, k.PUTIH)
    return gambar