# M01: menerima perintah dari keyboard lalu mengirimnya ke M02 lewat MQTT.
import time

import paho.mqtt.client as mqtt

import config
from kripto import dekripsi, enkripsi

balasan = None   # balasan terakhir dari M02


def saat_terhubung(client, userdata, flags, kode, properti):
    client.subscribe(config.TOPIC_BALASAN)


def saat_pesan_masuk(client, userdata, pesan):
    global balasan
    try:
        balasan = dekripsi(pesan.payload, config.KUNCI)
    except ValueError:
        balasan = "Balasan tidak bisa didekripsi"


def tunggu_balasan():
    # Tunggu paling lama 3 detik
    for i in range(30):
        if balasan is not None:
            return balasan
        time.sleep(0.1)
    return "Tidak ada balasan dari M02"


def main():
    global balasan
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set(config.MQTT_USER, config.MQTT_PASSWORD)
    client.on_connect = saat_terhubung
    client.on_message = saat_pesan_masuk

    try:
        client.connect(config.IP_M02, config.PORT_MQTT)
    except OSError:
        print("Broker MQTT di M02 tidak bisa dihubungi.")
        return
    client.loop_start()   # MQTT berjalan di latar belakang

    print("Perintah: INC01, INC02, DEC01, DEC02 (ketik exit untuk keluar)")
    while True:
        perintah = input("Perintah > ").strip().upper()
        if perintah == "EXIT":
            break
        if perintah == "":
            continue

        balasan = None
        paket = enkripsi(perintah, config.KUNCI)
        client.publish(config.TOPIC_PERINTAH, paket)
        print("Ciphertext :", paket)
        print("Balasan M02:", tunggu_balasan())

    client.loop_stop()
    client.disconnect()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nKontrol berhenti.")
