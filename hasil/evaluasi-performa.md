# Evaluasi Performa

Semua angka adalah **median**, karena rata-rata mudah terganggu lonjakan sesaat pada VM. Rata-rata dan standar deviasi ada di file CSV.

## Computational delay (mikrodetik)

Diukur di M01, 1000 ulangan per kombinasi. Mencakup pembuatan nonce, AES-GCM, dan base64.

### Enkripsi

| Pesan (byte) | AES-128, putaran 1 | AES-256, putaran 1 | AES-128, putaran 2 | AES-256, putaran 2 |
|---|---|---|---|---|
| 50 | 74.97 | 75.19 | 73.34 | 73.48 |
| 100 | 72.97 | 73.1 | 73.15 | 73.27 |
| 150 | 71.64 | 71.66 | 72.88 | 73.03 |
| 200 | 72.03 | 72.15 | 72.66 | 72.88 |
| 250 | 73.53 | 73.95 | 73.77 | 74.01 |

### Dekripsi

| Pesan (byte) | AES-128, putaran 1 | AES-256, putaran 1 | AES-128, putaran 2 | AES-256, putaran 2 |
|---|---|---|---|---|
| 50 | 74.14 | 74.34 | 72.46 | 72.6 |
| 100 | 71.89 | 72.21 | 72.02 | 72.22 |
| 150 | 70.68 | 70.87 | 72.14 | 72.38 |
| 200 | 70.97 | 71.19 | 71.69 | 71.88 |
| 250 | 72.71 | 72.91 | 72.99 | 72.91 |

## Transmission delay satu arah (milidetik)

Dihitung dari RTT/2, 200 ulangan per kombinasi. Mencakup jaringan dan pemrosesan protokol (broker atau Flask), tidak termasuk enkripsi.

### M01-M02 (MQTT)

| Pesan (byte) | AES-128, putaran 1 | AES-256, putaran 1 | AES-128, putaran 2 | AES-256, putaran 2 |
|---|---|---|---|---|
| 50 | 0.449 | 0.449 | 0.451 | 0.452 |
| 100 | 0.452 | 0.452 | 0.453 | 0.46 |
| 150 | 0.444 | 0.448 | 0.455 | 0.456 |
| 200 | 0.444 | 0.444 | 0.518 | 0.521 |
| 250 | 0.472 | 0.481 | 0.455 | 0.465 |

### M01-M03 (REST-API)

| Pesan (byte) | AES-128, putaran 1 | AES-256, putaran 1 | AES-128, putaran 2 | AES-256, putaran 2 |
|---|---|---|---|---|
| 50 | 2.697 | 2.713 | 2.771 | 2.819 |
| 100 | 2.748 | 2.868 | 2.878 | 2.917 |
| 150 | 2.857 | 2.856 | 2.792 | 2.864 |
| 200 | 2.834 | 2.865 | 2.875 | 2.825 |
| 250 | 2.812 | 2.873 | 2.996 | 3.077 |

### M02-M03 (REST-API)

| Pesan (byte) | AES-128, putaran 1 | AES-256, putaran 1 | AES-128, putaran 2 | AES-256, putaran 2 |
|---|---|---|---|---|
| 50 | 2.848 | 2.788 | 2.803 | 2.902 |
| 100 | 2.848 | 2.853 | 2.754 | 2.664 |
| 150 | 2.87 | 2.885 | 2.935 | 2.936 |
| 200 | 2.886 | 2.803 | 2.818 | 2.863 |
| 250 | 2.804 | 2.838 | 2.867 | 2.85 |

## Analisis

1. **Ukuran pesan 50 sampai 250 byte tidak berpengaruh jelas pada waktu komputasi**, yang selalu sekitar 71 sampai 75 mikrodetik. Sebagian besar waktu dipakai untuk menyiapkan cipher (sekitar 46 mikrodetik), bukan mengenkripsi datanya.
2. **AES-128 dan AES-256 hampir sama cepat pada pesan pendek.** Selisihnya di bawah 1 mikrodetik. Pada uji tambahan dengan data 1 MB, enkripsi AES-256 lebih lambat sekitar 14% (561 dibanding 492 mikrodetik), sesuai teori 14 putaran dibanding 10 putaran.
3. **Ukuran kunci tidak memengaruhi ukuran paket.** Pesan 250 byte menjadi 372 byte untuk kedua kunci, jadi tidak ada alasan delay transmisinya berbeda. Selisih kecil yang terukur berasal dari noise.
4. **MQTT (sekitar 0,45 sampai 0,5 ms) lebih cepat dari REST (sekitar 2,7 sampai 3,1 ms).** REST membawa header HTTP dan diproses oleh Flask, sedangkan broker Mosquitto lebih ringan.
5. **Waktu komputasi jauh lebih kecil dari transmisi.** Enkripsi sekitar 0,07 ms, jadi beban keamanan pada sistem ini kecil.

Kedua putaran menunjukkan pola yang sama. Putaran 2 memiliki noise lebih besar pada REST M01-M03 250 byte (standar deviasi sekitar 1,5 ms).

Batasan: ketiga VM berada di satu PC, jadi hasil ini tidak mewakili jaringan fisik.
