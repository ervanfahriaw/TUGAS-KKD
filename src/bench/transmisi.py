# Mengukur transmission delay satu arah dengan cara RTT / 2.
# Paket dikirim, dikembalikan utuh, lalu waktunya dibagi dua.
# Cara pakai: python transmisi.py mqtt M01-M02
#             python transmisi.py rest M01-M03
import csv
import statistics
import sys
import threading
import time

import paho.mqtt.client as mqtt
import requests

import config
from kripto import enkripsi

UKURAN_PESAN = [50, 100, 150, 200, 250]   # byte
PEMANASAN = 20
ULANGAN = 200

daftar_kunci = {128: config.KUNCI_128, 256: config.KUNCI_256}
metode = sys.argv[1]
jalur = sys.argv[2]

sudah_kembali = threading.Event()
sudah_subscribe = threading.Event()
sesi = requests.Session()


def saat_pesan_masuk(client, userdata, pesan):
    sudah_kembali.set()


def saat_subscribe(client, userdata, mid, kode, properti):
    sudah_subscribe.set()


def rtt_mqtt(paket):
    # M01 subscribe ke topic yang dikirimnya sendiri: M01 -> broker M02 -> M01
    sudah_kembali.clear()
    mulai = time.perf_counter()
    client.publish(config.TOPIC_UJI, paket)
    if not sudah_kembali.wait(3):
        raise TimeoutError("Pesan MQTT tidak kembali")
    return time.perf_counter() - mulai


def rtt_rest(paket):
    mulai = time.perf_counter()
    jawaban = sesi.post(config.URL_SERVER + "/echo", data=paket, timeout=3)
    selesai = time.perf_counter()
    if jawaban.text != paket:
        raise ValueError("Isi balasan berbeda")
    return selesai - mulai


if metode == "mqtt":
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set(config.MQTT_USER, config.MQTT_PASSWORD)
    client.on_message = saat_pesan_masuk
    client.on_subscribe = saat_subscribe
    client.connect(config.IP_M02, config.PORT_MQTT)
    client.loop_start()
    time.sleep(1)
    client.subscribe(config.TOPIC_UJI)
    if not sudah_subscribe.wait(3):
        raise TimeoutError("Gagal subscribe ke broker")

with open(f"transmisi_{jalur}.csv", "w", newline="") as file:
    tulis = csv.writer(file)
    tulis.writerow(["jalur", "metode", "kunci_bit", "pesan_byte", "paket_byte",
                    "rata2_ms", "median_ms", "stdev_ms"])

    for ukuran in UKURAN_PESAN:
        waktu = {128: [], 256: []}
        for i in range(PEMANASAN + ULANGAN):
            for bit in daftar_kunci:
                # Enkripsi dilakukan sebelum waktu diukur
                paket = enkripsi("A" * ukuran, daftar_kunci[bit])
                if metode == "mqtt":
                    rtt = rtt_mqtt(paket)
                else:
                    rtt = rtt_rest(paket)
                if i >= PEMANASAN:
                    waktu[bit].append(rtt / 2 * 1000)

        for bit in daftar_kunci:
            data = waktu[bit]
            baris = [jalur, metode, bit, ukuran, len(paket), round(statistics.mean(data), 3),
                     round(statistics.median(data), 3), round(statistics.stdev(data), 3)]
            tulis.writerow(baris)
            print(baris)
