# M03: server. Menerima T1 dan T2 lewat REST-API, menghitung suhu akhir,
# lalu menampilkannya di halaman web.
import json
import logging
import time

from flask import Flask, jsonify, render_template, request
from werkzeug.serving import WSGIRequestHandler

import config
from kripto import dekripsi

app = Flask(__name__)

# Data terakhir dari tiap sensor
suhu = {"T1": None, "T2": None}
waktu = {"T1": None, "T2": None}
ciphertext = {"T1": "-", "T2": "-"}


def hitung_suhu_akhir(T1, T2):
    Td = T1 - T2
    if abs(Td) > 5:
        return Td, 0, "ERROR"
    Tf = (T1 + T2) / 2
    return Td, Tf, "NORMAL"


@app.route("/api/sensor", methods=["POST"])
def terima_sensor():
    try:
        paket = request.get_json(silent=True)["data"]
        isi = json.loads(dekripsi(paket, config.KUNCI))
        nama = isi["sensor"]
        nilai = float(isi["suhu"])
    except (ValueError, TypeError, KeyError):
        print("Data ditolak: paket rusak atau kunci salah")
        return jsonify({"pesan": "data ditolak"}), 400

    if nama not in suhu:
        return jsonify({"pesan": "sensor tidak dikenal"}), 400

    suhu[nama] = nilai
    waktu[nama] = time.time()
    ciphertext[nama] = paket
    print(f"{nama} = {nilai} | ciphertext: {paket[:40]}...")
    return jsonify({"pesan": "ok"})


@app.route("/api/status")
def status():
    hasil = {
        "T1": suhu["T1"], "T2": suhu["T2"],
        "Td": None, "Tf": None, "status": "MENUNGGU",
        "ciphertext": ciphertext,
        "umur": {"T1": None, "T2": None},
        "ukuran_kunci": config.UKURAN_KUNCI,
    }
    # Umur data (detik), untuk mengetahui sensor yang mati
    for nama in waktu:
        if waktu[nama] is not None:
            hasil["umur"][nama] = round(time.time() - waktu[nama])

    if suhu["T1"] is not None and suhu["T2"] is not None:
        Td, Tf, keadaan = hitung_suhu_akhir(suhu["T1"], suhu["T2"])
        hasil["Td"] = round(Td, 2)
        hasil["Tf"] = round(Tf, 2)
        hasil["status"] = keadaan
    return jsonify(hasil)


@app.route("/")
def halaman():
    return render_template("index.html", nama=config.NAMA, nim=config.NIM)


@app.route("/echo", methods=["POST"])
def echo():
    # Mengembalikan data apa adanya, untuk mengukur transmission delay
    return request.get_data()


if __name__ == "__main__":
    # Matikan log tiap request agar terminal mudah dibaca
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    # Koneksi TCP dipakai ulang dan data langsung dikirim tanpa ditunda
    WSGIRequestHandler.protocol_version = "HTTP/1.1"
    WSGIRequestHandler.disable_nagle_algorithm = True

    print(f"Server berjalan di {config.URL_SERVER} (AES-{config.UKURAN_KUNCI})")
    app.run(host="0.0.0.0", port=config.PORT_REST)
