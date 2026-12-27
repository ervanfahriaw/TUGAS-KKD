# Membuat grafik dari file CSV di folder hasil.
# Dijalankan di Windows dari folder proyek: python src/bench/grafik.py
import csv

import matplotlib.pyplot as plt

UKURAN_PESAN = [50, 100, 150, 200, 250]
WARNA = {"128": "#257de0", "256": "#f47230"}
PENANDA = {"128": "o", "256": "s"}
GARIS = {"128": "-", "256": "--"}


def baca(nama_file):
    with open("hasil/" + nama_file) as file:
        return list(csv.DictReader(file))


def buat_grafik(data, kolom, judul, label_y, nama_gambar):
    gambar, sumbu = plt.subplots(figsize=(8, 4.5))
    semua = []
    for bit in ["128", "256"]:
        nilai = []
        for baris in data:
            if baris["kunci_bit"] == bit:
                nilai.append(float(baris[kolom]))
        semua = semua + nilai
        sumbu.plot(UKURAN_PESAN, nilai, label="AES-" + bit, color=WARNA[bit],
                   marker=PENANDA[bit], linestyle=GARIS[bit], linewidth=2, markersize=8)

    sumbu.set_title(judul, loc="left", color="#191919")
    sumbu.set_xlabel("Ukuran pesan (byte)", color="#666666")
    sumbu.set_ylabel(label_y, color="#666666")
    sumbu.set_xticks(UKURAN_PESAN)
    sumbu.set_ylim(0, max(semua) * 1.3)   # mulai dari 0 agar selisih tidak dilebih-lebihkan
    sumbu.grid(axis="y", color="#e7e7e7")
    sumbu.tick_params(colors="#666666")
    sumbu.spines[["top", "right", "left"]].set_visible(False)
    sumbu.legend(frameon=False, loc="lower right")
    gambar.tight_layout()
    gambar.savefig("hasil/" + nama_gambar, dpi=150)
    plt.close(gambar)


komputasi = baca("komputasi.csv")
nomor = 1
for proses in ["enkripsi", "dekripsi"]:
    data = [baris for baris in komputasi if baris["proses"] == proses]
    buat_grafik(data, "median_us", f"Computational delay: {proses}",
                "Median waktu (mikrodetik)", f"grafik{nomor}_{proses}.png")
    nomor = nomor + 1

for jalur, metode in [("M01-M02", "MQTT"), ("M01-M03", "REST-API"), ("M02-M03", "REST-API")]:
    buat_grafik(baca(f"transmisi_{jalur}.csv"), "median_ms",
                f"Transmission delay: {jalur} ({metode})",
                "Median delay satu arah (milidetik)", f"grafik{nomor}_transmisi_{jalur}.png")
    nomor = nomor + 1
print("Grafik selesai.")
