# M02: sensor suhu 2. Mengirim T2 terenkripsi ke M03 lewat REST-API
# dan menerima perintah pengubah nilai k dari M01 lewat MQTT.
import json
import random
import sys
import time

import paho.mqtt.client as mqtt
import requests

import config
from kripto import dekripsi, enkripsi

k = 0.5   # nilai awal k


def hitung_T2(k, ADCval):
    T2 = k * ADCval + 5
    return round(T2, 2)


def ubah_k(k, perintah):
    # Mengembalikan nilai k baru, atau None jika perintah tidak dikenal
    if perintah == "DEC01":
        k = k - 0.1
    elif perintah == "DEC02":
        k = k - 0.2
    elif perintah == "INC01":
        k = k + 0.1
    elif perintah == "INC02":
        k = k + 0.2
    else:
        return None

    if k < 0:
        k = 0.0
    return round(k, 1)


def saat_terhubung(client, userdata, flags, kode, properti):
    print("Broker MQTT:", kode)
    client.subscribe(config.TOPIC_PERINTAH)


def saat_pesan_masuk(client, userdata, pesan):
    global k
    try:
        perintah = dekripsi(pesan.payload, config.KUNCI)
    except ValueError:
        print("Perintah ditolak: gagal didekripsi")
        return

    k_baru = ubah_k(k, perintah)
    if k_baru is None:
        jawaban = "Perintah tidak dikenal"
    else:
        k = k_baru
        jawaban = f"{perintah} diterima, k = {k}"

    print(f">>> {perintah} | {jawaban}")
    client.publish(config.TOPIC_BALASAN, enkripsi(jawaban, config.KUNCI))


def main():
    # Mode demo: "python sensor2.py --adc 70" membuat ADCval tetap 70
    ADC_tetap = None
    if len(sys.argv) == 3 and sys.argv[1] == "--adc":
        ADC_tetap = int(sys.argv[2])

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set(config.MQTT_USER, config.MQTT_PASSWORD)
    client.on_connect = saat_terhubung
    client.on_message = saat_pesan_masuk
    client.connect_async(config.IP_M02, config.PORT_MQTT)
    client.loop_start()   # MQTT berjalan di latar belakang

    print("Sensor 2 berjalan. Tekan Ctrl+C untuk berhenti.")
    while True:
        if ADC_tetap is None:
            ADCval = random.randint(0, 128)
        else:
            ADCval = ADC_tetap

        T2 = hitung_T2(k, ADCval)
        teks = json.dumps({"sensor": "T2", "suhu": T2})
        paket = enkripsi(teks, config.KUNCI)

        try:
            url = config.URL_SERVER + "/api/sensor"
            jawaban = requests.post(url, json={"data": paket}, timeout=3)
            print(f"T2 = {T2} (k={k}, ADC={ADCval}) | status {jawaban.status_code} | {paket[:40]}...")
        except requests.RequestException:
            print("M03 tidak bisa dihubungi, dicoba lagi...")

        time.sleep(config.INTERVAL)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSensor 2 berhenti.")
