import os
from datetime import datetime

from flask import Flask, render_template, request

from scoring import (
    BOBOT,
    NAMA,
    deteksi_indikator,
    hitung_risk_score,
    saran_tindak_lanjut,
    tentukan_kategori,
)

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "logs", "veriscan.log")


def tulis_log(mode, skor, kategori):
    """Menambahkan satu baris hasil analisis ke file log."""
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    baris = f"{waktu} | {mode} | {skor} | {kategori}\n"
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(baris)
    except FileNotFoundError:
        print("Folder logs belum ada. Buat dengan: mkdir logs")


def analisis(pesan):
    """Satu fungsi untuk seluruh proses: deteksi, skor, kategori, saran."""
    kode = deteksi_indikator(pesan)
    skor = hitung_risk_score(kode)
    return {
        "indikator": [{"nama": NAMA[k], "bobot": BOBOT[k]} for k in kode],
        "skor": skor,
        "kategori": tentukan_kategori(skor),
        "saran": saran_tindak_lanjut(skor),
    }


@app.route("/")
def beranda():
    return render_template("index.html")


@app.route("/scenario", methods=["GET", "POST"])
def scenario():
    if request.method == "POST":
        pesan = request.form.get("pesan", "").strip()

        if not pesan:
            return render_template("scenario.html", error="Pesan tidak boleh kosong.")

        hasil = analisis(pesan)
        tulis_log("scenario", hasil["skor"], hasil["kategori"])
        return render_template("result.html", **hasil)

    return render_template("scenario.html")


if __name__ == "__main__":
    app.run(debug=True)