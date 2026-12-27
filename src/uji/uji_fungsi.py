# Uji otomatis untuk enkripsi dan rumus. Dijalankan di M03.
import base64

import config
from kripto import dekripsi, enkripsi
from sensor1 import hitung_T1
from sensor2 import hitung_T2, ubah_k
from server import app, hitung_suhu_akhir


def cek(nama, benar):
    if benar:
        print("LULUS |", nama)
    else:
        print("GAGAL |", nama)


def ditolak(paket, kunci):
    try:
        dekripsi(paket, kunci)
        return False
    except ValueError:
        return True


def rusak(paket):
    # Mengubah 1 byte terakhir dari ciphertext
    data = bytearray(base64.b64decode(paket))
    data[-1] = data[-1] ^ 1
    return base64.b64encode(data).decode()


for bit, kunci in [(128, config.KUNCI_128), (256, config.KUNCI_256)]:
    paket = enkripsi("INC01", kunci)
    cek(f"AES-{bit}: panjang kunci benar", len(kunci) * 8 == bit)
    cek(f"AES-{bit}: hasil dekripsi sama", dekripsi(paket, kunci) == "INC01")
    cek(f"AES-{bit}: ciphertext selalu berbeda", enkripsi("INC01", kunci) != paket)
    cek(f"AES-{bit}: paket diubah 1 byte ditolak", ditolak(rusak(paket), kunci))
    cek(f"AES-{bit}: kunci salah ditolak", ditolak(paket, bytes(len(kunci))))

semua_T1 = [hitung_T1() for i in range(1000)]
cek("1000 nilai T1 di antara 35 dan 45", min(semua_T1) >= 35 and max(semua_T1) <= 45)
semua_T2 = [hitung_T2(0.5, ADCval) for ADCval in range(0, 129)]
cek("T2 (k=0.5) di antara 5 dan 69", min(semua_T2) == 5 and max(semua_T2) == 69)

k = 0.5
hasil = []
for perintah in ["INC01", "INC02", "DEC01", "DEC02"]:
    k = ubah_k(k, perintah)
    hasil.append(k)
cek("INC01, INC02, DEC01, DEC02 menghasilkan 0.6, 0.8, 0.7, 0.5", hasil == [0.6, 0.8, 0.7, 0.5])
cek("Perintah ABC tidak dikenal", ubah_k(0.5, "ABC") is None)
for i in range(5):
    k = ubah_k(k, "DEC02")
cek("DEC02 berulang berhenti di k = 0", k == 0)

cek("T1=40, T2=42: Tf=41, NORMAL", hitung_suhu_akhir(40, 42) == (-2, 41, "NORMAL"))
cek("T1=40, T2=50: Tf=0, ERROR", hitung_suhu_akhir(40, 50) == (-10, 0, "ERROR"))
cek("T1=40, T2=45: Tf=42.5, NORMAL", hitung_suhu_akhir(40, 45) == (-5, 42.5, "NORMAL"))

web = app.test_client()
paket = enkripsi('{"sensor": "T1", "suhu": 40}', config.KUNCI)
cek("REST: paket asli diterima (200)", web.post("/api/sensor", json={"data": paket}).status_code == 200)
cek("REST: paket diubah ditolak (400)", web.post("/api/sensor", json={"data": rusak(paket)}).status_code == 400)
cek("REST: data tanpa enkripsi ditolak (400)", web.post("/api/sensor", json={"sensor": "T1", "suhu": 40}).status_code == 400)
