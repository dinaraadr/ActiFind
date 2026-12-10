# komponen.py - warna dan komponen yang dipakai berulang di semua halaman
import customtkinter as ctk

# Warna tema: biru ceria dengan aksen oranye, mint, dan pink
BIRU = "#2F6BFF"
BIRU_TUA = "#1C45AF"
BIRU_TERANG = "#6993FF"
BIRU_MUDA = "#E6EDFF"
GARIS = "#D7E3FF"
ORANYE = "#FE9F43"
ORANYE_TUA = "#A5672A"
MINT = "#1EC99F"
MINT_TUA = "#128067"
PINK = "#FF6B9D"
PINK_TUA = "#B3436B"
MERAH = "#E5484D"
MERAH_TUA = "#B72F34"
MERAH_MUDA = "#FBE3E4"
BARIS_BELUM = "#EEF2FF"
PUTIH = "#FFFFFF"
TEKS = "#1B2140"
ABU = "#666C86"

# Buat font. Dipanggil saat halaman dibuat, bukan di luar fungsi.
def buat_font(ukuran=14, tebal=False, semi=False):
    if semi:
        return ctk.CTkFont(family="Segoe UI Semibold", size=ukuran)
    if tebal:
        return ctk.CTkFont(family="Segoe UI", size=ukuran, weight="bold")
    return ctk.CTkFont(family="Segoe UI", size=ukuran)

# Tombol dengan tepi bawah lebih gelap supaya terlihat timbul (efek 3D).
# Dua tombol ditumpuk: yang gelap di belakang, yang berwarna di depan.
class TombolTebal(ctk.CTkFrame):
    def __init__(self, master, teks, perintah, lebar=300, tinggi=44, tepi=6,
                 warna=BIRU, warna_tepi=BIRU_TUA, warna_teks=PUTIH,
                 latar=PUTIH, ukuran_huruf=15):
        super().__init__(master, fg_color="transparent",
                         width=lebar, height=tinggi + tepi)
        belakang = ctk.CTkButton(
            self, text="", width=lebar, height=tinggi, corner_radius=16,
            fg_color=warna_tepi, hover=False, bg_color=latar)
        belakang.place(x=0, y=tepi)
        self.depan = ctk.CTkButton(
            self, text=teks, command=perintah, width=lebar, height=tinggi,
            corner_radius=16, fg_color=warna, hover_color=warna,
            text_color=warna_teks, bg_color=latar,
            font=buat_font(ukuran_huruf, True))
        self.depan.place(x=0, y=0)

# Tombol kecil bulat untuk penyaring (kategori, level, dan lain-lain)
class Chip(ctk.CTkButton):
    def __init__(self, master, teks, perintah, aktif=False, lebar=None):
        if lebar is None:
            lebar = len(teks) * 9 + 30
        super().__init__(master, text=teks, command=perintah, height=34,
                         width=lebar, corner_radius=17,
                         font=buat_font(13, True))
        self.set_aktif(aktif)

    # Ganti tampilan chip sesuai terpilih atau tidak
    def set_aktif(self, aktif):
        if aktif:
            self.configure(fg_color=BIRU, hover_color=BIRU_TUA,
                           text_color=PUTIH)
        else:
            self.configure(fg_color=BIRU_MUDA, hover_color=GARIS,
                           text_color=BIRU)

# Kotak putih bertepi untuk menampung isi satu item (komunitas, notifikasi, dll)
class Kartu(ctk.CTkFrame):
    def __init__(self, master, warna_tepi=GARIS):
        super().__init__(master, fg_color=PUTIH, corner_radius=18,
                         border_width=2, border_color=warna_tepi)

# Batang progres, nilai antara 0 sampai 1
class BatangProgres(ctk.CTkProgressBar):
    def __init__(self, master, nilai=0, warna=MINT):
        super().__init__(master, height=10, corner_radius=5,
                         progress_color=warna, fg_color=BIRU_MUDA)
        self.set(nilai)

# Jendela pop up kecil berisi judul, pesan, dan satu tombol.
# perintah (kalau ada) dijalankan setelah tombol ditekan.
def tampilkan_popup(induk, judul, pesan, teks_tombol="OK", perintah=None):
    jendela = ctk.CTkToplevel(induk)
    jendela.title("ActiFind")
    jendela.geometry("300x210")
    jendela.resizable(False, False)
    jendela.configure(fg_color=PUTIH)
    jendela.transient(induk.winfo_toplevel())

    ctk.CTkLabel(jendela, text=judul, font=buat_font(18, True),
                 text_color=TEKS).pack(pady=(26, 6))
    ctk.CTkLabel(jendela, text=pesan, font=buat_font(13), text_color=ABU,
                 wraplength=250, justify="center").pack(padx=20)

    def tutup():
        jendela.destroy()
        if perintah is not None:
            perintah()

    TombolTebal(jendela, teks_tombol, tutup, lebar=220).pack(pady=(20, 0))
    jendela.after(150, jendela.focus_force)
    return jendela

# Pop up dengan satu kolom isian (misalnya alasan penolakan).
# proses(teks) harus mengembalikan (berhasil, pesan). Kalau berhasil pop up menutup,
# kalau gagal pesannya ditampilkan berwarna merah.
def tampilkan_isian(induk, judul, petunjuk, teks_tombol, proses):
    jendela = ctk.CTkToplevel(induk)
    jendela.title("ActiFind")
    jendela.geometry("320x310")
    jendela.resizable(False, False)
    jendela.configure(fg_color=PUTIH)
    jendela.transient(induk.winfo_toplevel())

    ctk.CTkLabel(jendela, text=judul, font=buat_font(18, True),
                 text_color=TEKS).pack(pady=(22, 4))
    ctk.CTkLabel(jendela, text=petunjuk, font=buat_font(13), text_color=ABU,
                 wraplength=270, justify="center").pack(padx=20)
    isian = ctk.CTkEntry(jendela, width=270, height=40, corner_radius=14,
                         border_width=2, border_color=GARIS, fg_color=PUTIH,
                         text_color=TEKS, font=buat_font(14))
    isian.pack(pady=(14, 0))
    pesan = ctk.CTkLabel(jendela, text="", font=buat_font(12),
                         text_color=MERAH, height=18)
    pesan.pack(pady=(6, 0))

    def kirim():
        berhasil, hasil = proses(isian.get())
        if berhasil:
            jendela.destroy()
        else:
            pesan.configure(text=hasil)

    TombolTebal(jendela, teks_tombol, kirim, lebar=270, warna=MERAH,
                warna_tepi=MERAH_TUA).pack(pady=(10, 0))
    ctk.CTkButton(jendela, text="Batal", command=jendela.destroy,
                  fg_color="transparent", hover_color=BIRU_MUDA, text_color=ABU,
                  font=buat_font(13)).pack(pady=(4, 0))
    jendela.after(150, jendela.focus_force)
    return jendela