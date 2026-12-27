# M01: sensor suhu 1. Mengirim T1 terenkripsi ke M03 lewat REST-API.
import json
import random
import time

import requests

import config
from kripto import enkripsi


def hitung_T1():
    rand = random.uniform(-1, 1)
    T1 = rand * 5 + 40
    return round(T1, 2)


def main():
    print("Sensor 1 berjalan. Tekan Ctrl+C untuk berhenti.")
    while True:
        T1 = hitung_T1()
        teks = json.dumps({"sensor": "T1", "suhu": T1})
        paket = enkripsi(teks, config.KUNCI)

        try:
            url = config.URL_SERVER + "/api/sensor"
            jawaban = requests.post(url, json={"data": paket}, timeout=3)
            print(f"T1 = {T1} | status {jawaban.status_code} | {paket[:40]}...")
        except requests.RequestException:
            print("M03 tidak bisa dihubungi, dicoba lagi...")

        time.sleep(config.INTERVAL)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSensor 1 berhenti.")
