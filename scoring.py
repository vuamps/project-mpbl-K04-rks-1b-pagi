# Bobot indikator (tabel di proposal)
BOBOT = {
    "minta_otp_pin_password": 5,
    "minta_transfer_biaya_muka": 5,
    "tawaran_tidak_masuk_akal": 4,
    "link_mencurigakan": 4,
    "pengirim_tidak_terverifikasi": 4,
    "pembayaran_luar_platform": 4,
    "tekanan_waktu": 3,
    "pindah_wa_telegram": 3,
    "identitas_tidak_jelas": 2,
    "testimoni_mencurigakan": 2,
    "tata_bahasa_janggal": 1,
}

NAMA = {
    "minta_otp_pin_password": "Meminta OTP / PIN / password",
    "minta_transfer_biaya_muka": "Meminta transfer atau biaya di muka",
    "tawaran_tidak_masuk_akal": "Tawaran tidak masuk akal",
    "link_mencurigakan": "Link atau domain mencurigakan",
    "pengirim_tidak_terverifikasi": "Pengirim tidak terverifikasi / mengaku pihak resmi",
    "pembayaran_luar_platform": "Pembayaran di luar platform resmi",
    "tekanan_waktu": "Tekanan waktu / urgensi",
    "pindah_wa_telegram": "Diminta pindah ke WA / Telegram",
    "identitas_tidak_jelas": "Identitas atau kontak tidak jelas",
    "testimoni_mencurigakan": "Testimoni atau bukti sosial mencurigakan",
    "tata_bahasa_janggal": "Tata bahasa janggal",
}

# Kata kunci pendeteksi indikator (lengkapi dari contoh SMS scam nyata)
KATA_KUNCI = {
    "minta_otp_pin_password": ["otp", "pin", "password", "kata sandi", "kode verifikasi"],
    "minta_transfer_biaya_muka": ["transfer", "biaya admin", "biaya pendaftaran", "bayar dulu"],
    "tawaran_tidak_masuk_akal": ["hadiah", "menang", "undian", "gaji 10 juta", "jutaan"],
    "link_mencurigakan": ["bit.ly", "tinyurl", "http://", ".xyz", ".top", ".click"],
    "pengirim_tidak_terverifikasi": ["mengaku", "petugas", "pihak bank", "customer service"],
    "pembayaran_luar_platform": ["rekening pribadi", "bayar langsung", "luar aplikasi"],
    "tekanan_waktu": ["segera", "sekarang juga", "24 jam", "terakhir", "diblokir"],
    "pindah_wa_telegram": ["wa.me", "whatsapp", "telegram", "t.me"],
    "identitas_tidak_jelas": ["tanpa interview", "tanpa syarat"],
    "testimoni_mencurigakan": ["testimoni", "sudah terbukti", "ribuan orang"],
    "tata_bahasa_janggal": ["anda telah di pilih", "selamat anda"],
}


def deteksi_indikator(pesan):
    """Mengembalikan daftar indikator yang ditemukan di pesan."""
    pesan = pesan.lower()
    ditemukan = []
    for indikator, daftar_kata in KATA_KUNCI.items():
        for kata in daftar_kata:
            if kata in pesan:
                ditemukan.append(indikator)
                break  # satu indikator dihitung sekali
    return ditemukan


def hitung_risk_score(indikator_ditemukan):
    """Rumus proposal: min(100, jumlah bobot / 20 * 100)."""
    total_bobot = sum(BOBOT[i] for i in indikator_ditemukan)
    return min(100, total_bobot / 20 * 100)


def tentukan_kategori(skor):
    """Percabangan if-else sesuai tabel kategori di proposal."""
    if skor == 0:
        return "Indikator risiko tidak ditemukan"
    elif skor < 30:
        return "Berpotensi scam tingkat rendah"
    elif skor < 60:
        return "Berpotensi scam tingkat sedang"
    else:
        return "Berpotensi scam tingkat tinggi"


def saran_tindak_lanjut(skor):
    """Saran aman sesuai tingkat risiko."""
    if skor == 0:
        return ["Tetap waspada dan verifikasi pengirim sebelum membalas."]
    saran = [
        "Jangan membagikan OTP, PIN, atau password kepada siapa pun.",
        "Jangan klik tautan sebelum memastikan pengirimnya.",
        "Verifikasi lewat kontak resmi instansi yang bersangkutan.",
    ]
    if skor >= 60:
        saran.append("Blokir nomor pengirim dan laporkan ke operator seluler.")
        saran.append("Jika terlanjur memberi data atau transfer, segera hubungi bank.")
    return saran


if __name__ == "__main__":
    contoh = "Selamat! Anda menang hadiah. Kirim OTP dan transfer biaya admin segera."
    hasil = deteksi_indikator(contoh)
    skor = hitung_risk_score(hasil)
    print("Indikator:", hasil)
    print("Skor     :", skor)
    print("Kategori :", tentukan_kategori(skor))