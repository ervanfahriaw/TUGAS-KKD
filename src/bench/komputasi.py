# Mengukur computational delay: waktu enkripsi dan dekripsi.
import csv
import statistics
import time

import config
from kripto import dekripsi, enkripsi

UKURAN_PESAN = [50, 100, 150, 200, 250]   # byte
PEMANASAN = 100
ULANGAN = 1000

daftar_kunci = {128: config.KUNCI_128, 256: config.KUNCI_256}

with open("komputasi.csv", "w", newline="") as file:
    tulis = csv.writer(file)
    tulis.writerow(["proses", "kunci_bit", "pesan_byte", "rata2_us", "median_us", "stdev_us"])

    for ukuran in UKURAN_PESAN:
        teks = "A" * ukuran
        waktu = {"enkripsi": {128: [], 256: []}, "dekripsi": {128: [], 256: []}}

        # Kedua kunci diuji bergantian agar kondisi pengujiannya sama
        for i in range(PEMANASAN + ULANGAN):
            for bit in daftar_kunci:
                kunci = daftar_kunci[bit]

                mulai = time.perf_counter()
                paket = enkripsi(teks, kunci)
                waktu_enkripsi = time.perf_counter() - mulai

                mulai = time.perf_counter()
                dekripsi(paket, kunci)
                waktu_dekripsi = time.perf_counter() - mulai

                if i >= PEMANASAN:
                    waktu["enkripsi"][bit].append(waktu_enkripsi * 1000000)
                    waktu["dekripsi"][bit].append(waktu_dekripsi * 1000000)

        for proses in waktu:
            for bit in daftar_kunci:
                data = waktu[proses][bit]
                baris = [proses, bit, ukuran, round(statistics.mean(data), 2),
                         round(statistics.median(data), 2), round(statistics.stdev(data), 2)]
                tulis.writerow(baris)
                print(baris)
