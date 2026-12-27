# Semua pengaturan sistem ada di file ini.
# Jika IP VM berubah, cukup ubah di sini lalu salin ulang ke semua VM.
import json
import os

IP_M01 = "192.168.1.26"
IP_M02 = "192.168.1.27"   # broker MQTT ada di M02
IP_M03 = "192.168.1.28"   # server REST-API ada di M03

PORT_MQTT = 1883
PORT_REST = 8080
URL_SERVER = f"http://{IP_M03}:{PORT_REST}"

ANGGOTA = [
    {"nama": "Ervan Fahri Adriansyah Wahab", "nim": "101012300308"},
    {"nama": "Rafhan Mazaya Fathurrahman", "nim": "101012300238"},
]
NIM = "101012300308"   # dipakai sebagai alamat topic MQTT
TOPIC_PERINTAH = f"kkd/{NIM}/perintah"   # M01 ke M02
TOPIC_BALASAN = f"kkd/{NIM}/balasan"     # M02 ke M01
TOPIC_UJI = f"kkd/{NIM}/uji"             # untuk mengukur delay

INTERVAL = 2          # jeda kirim data sensor (detik)
UKURAN_KUNCI = 128    # pilih 128 atau 256, harus sama di semua VM

# Kunci rahasia dibaca dari file terpisah, tidak ditulis di kode
lokasi = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kunci.json")
with open(lokasi) as file:
    rahasia = json.load(file)

MQTT_USER = rahasia["mqtt_user"]
MQTT_PASSWORD = rahasia["mqtt_password"]
KUNCI_128 = bytes.fromhex(rahasia["kunci_128"])   # 16 byte
KUNCI_256 = bytes.fromhex(rahasia["kunci_256"])   # 32 byte

if UKURAN_KUNCI == 128:
    KUNCI = KUNCI_128
else:
    KUNCI = KUNCI_256
