# Tugas Project-2 Keamanan Komunikasi Data

| Nama | NIM |
|---|---|
| Ervan Fahri Adriansyah Wahab | 101012300308 |
| Rafhan Mazaya Fathurrahman | 101012300238 |

Komunikasi terenkripsi (AES-GCM) antara 3 VM: dua sensor suhu dan satu server.

| Jalur | Metode |
|---|---|
| M01 - M02 | MQTT |
| M01 - M03 | REST-API |
| M02 - M03 | REST-API |

Mulai dari [PANDUAN.md](PANDUAN.md): cara menjalankan, praktik demo, dan presentasi.

## Urutan belajar

1. [execution-plan.md](execution-plan.md): rancangan dan tahapan pengerjaan
2. [src/common/kripto.py](src/common/kripto.py): enkripsi dan dekripsi
3. [src/m01](src/m01), [src/m02](src/m02), [src/m03](src/m03): program tiap VM
4. [src/README.md](src/README.md): cara menjalankan
5. [hasil/evaluasi-performa.md](hasil/evaluasi-performa.md): hasil pengukuran dan analisis

File `kunci.json` tidak disertakan. Buat sendiri dengan `src/common/buat_kunci.py`.

Kode ini untuk dipelajari. Tugas mensyaratkan source code tiap mahasiswa/kelompok berbeda.
