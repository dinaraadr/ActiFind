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