# Panduan Menjalankan, Praktik Demo, dan Presentasi

Panduan ini memakai VM yang sudah terpasang dan terkonfigurasi. Untuk memasang dari nol di komputer lain, lihat [src/README.md](src/README.md).

---

## A. Menjalankan dari awal

### 1. Nyalakan VM

Buka VirtualBox, lalu Start `Ubuntu KKD m01`, `m02`, dan `m03`. Tunggu sampai muncul layar login.

### 2. Buka 4 terminal di Windows

Buka PowerShell 4 kali (atau 4 tab Windows Terminal), lalu login:

| Terminal | Perintah login |
|---|---|
| 1 (Server) | `ssh aquaq-server@192.168.1.28` |
| 2 (Sensor 2) | `ssh aquaq-server@192.168.1.27` |
| 3 (Sensor 1) | `ssh aquaq-server@192.168.1.26` |
| 4 (Kontrol) | `ssh aquaq-server@192.168.1.26` |

Jika SSH gagal, login di jendela VM, ketik `ip a`, dan lihat apakah IP-nya berubah. Jika berubah, ubah `IP_M01`, `IP_M02`, `IP_M03` di `~/kkd/config.py` pada **ketiga** VM.

Di **setiap** terminal, jalankan:

```bash
cd ~/kkd
source venv/bin/activate
```

### 3. Jalankan program sesuai urutan

| Urutan | Terminal | Perintah | Tanda berhasil |
|---|---|---|---|
| 1 | 1 | `python server.py` | `Server berjalan di http://192.168.1.28:8080` |
| 2 | 2 | `python sensor2.py` | `Broker MQTT: Success`, lalu baris `T2 = ... status 200` |
| 3 | 3 | `python sensor1.py` | Baris `T1 = ... status 200` |
| 4 | 4 | `python kontrol.py` | Muncul `Perintah >` |

### 4. Buka dashboard

Di browser Windows: http://192.168.1.28:8080

### 5. Berhenti

Tekan `Ctrl+C` di terminal 1, 2, dan 3, ketik `exit` di terminal 4, lalu matikan VM dengan `sudo poweroff`.

---

## B. Praktik demo

### Demo 1: sensor berjalan
Tunjukkan terminal 2 dan 3 mengirim data, lalu terminal 1 menerimanya. Status di dashboard akan sering **ERROR**. Ini wajar karena T2 acak dari 5 sampai 69, sedangkan T1 hanya 35 sampai 45.

### Demo 2: perintah dari M01 ke M02
Hentikan `sensor2.py` (Ctrl+C), lalu jalankan mode demo:

```bash
python sensor2.py --adc 70
```

Di terminal 4, ketik perintah berikut satu per satu. Tunggu sekitar 3 detik sebelum melihat dashboard.

| Ketik | k menjadi | T2 | Dashboard |
|---|---|---|---|
| (awal) | 0.5 | 40 | NORMAL |
| `INC01` | 0.6 | 47 | NORMAL atau ERROR, tergantung T1 |
| `INC02` | 0.8 | 61 | ERROR |
| `DEC01` | 0.7 | 54 | ERROR |
| `DEC02` | 0.5 | 40 | NORMAL |
| `ABC` | tetap | tetap | Balasan: Perintah tidak dikenal |

Mode demo mengasumsikan k masih 0.5. Menjalankan ulang `sensor2.py` mengembalikan k ke 0.5.

### Demo 3: bukti data terenkripsi
Buka terminal baru, login, lalu jalankan salah satu. **Tutup dulu tab dashboard.**

| Jalur | Login ke | Perintah |
|---|---|---|
| M01 ke M02 | M02 | `sudo tcpdump -i enp0s3 -A port 1883` |
| M01 ke M03 | M03 | `sudo tcpdump -i enp0s3 -A port 8080 and host 192.168.1.26` |
| M02 ke M03 | M03 | `sudo tcpdump -i enp0s3 -A port 8080 and host 192.168.1.27` |

Untuk jalur M01 ke M02, ketik perintah di terminal 4 saat tcpdump berjalan. Yang terlihat hanya teks acak, bukan `INC01` atau nilai suhu. Ambil screenshot ketiganya dan simpan di folder `hasil/`.

### Demo 4: ganti ukuran kunci
Hentikan semua program. Di **ketiga** VM jalankan:

```bash
sed -i 's/^UKURAN_KUNCI = 128/UKURAN_KUNCI = 256/' ~/kkd/config.py
```

Jalankan ulang program. Dashboard akan menampilkan `AES-256`. Untuk kembali, tukar angka 128 dan 256 pada perintah tersebut.

---

## C. Presentasi

### Susunan slide dan naskah singkat (sekitar 10 menit)

| Slide | Isi | Yang diucapkan | Menit |
|---|---|---|---|
| 1 | Judul, nama, NIM | Perkenalan diri dan judul proyek | 0,5 |
| 2 | Masalah dan tujuan | "Data sensor yang dikirim polos bisa disadap dan diubah, jadi semua jalur dienkripsi" | 1 |
| 3 | Topologi 3 VM | Peran M01, M02, M03 dan metode tiap jalur | 1 |
| 4 | Rumus dan logika | T1, T2, perintah INC/DEC, Td dan Tf | 1 |
| 5 | AES-GCM | Kunci sama di kedua sisi, nonce selalu baru, tag mendeteksi perubahan | 1,5 |
| 6 | Bukti ciphertext | Tunjukkan screenshot tcpdump | 0,5 |
| 7 | Computational delay | Grafik 1 dan 2 | 1 |
| 8 | Transmission delay | Grafik 3, 4, dan 5 | 1 |
| 9 | Kesimpulan dan kelemahan | MQTT lebih cepat dari REST; belum ada anti-replay dan pertukaran kunci otomatis | 0,5 |
| 10 | Link video dan demo | Lanjut ke demo langsung (bagian B) | 2 |

### Cara menjelaskan alur data

> "Sensor membuat nilai suhu, mengubahnya menjadi teks JSON, lalu mengenkripsinya dengan AES-GCM. Hasilnya berupa nonce, tag, dan ciphertext yang diubah ke base64. Data itu dikirim lewat REST-API ke server. Server mendekripsi, memeriksa tag, lalu menghitung selisih suhu."

### Angka yang perlu diingat

| Pengukuran | Median |
|---|---|
| Enkripsi dan dekripsi | sekitar 0,07 ms |
| Transmisi MQTT | sekitar 0,45 sampai 0,5 ms |
| Transmisi REST | sekitar 2,7 sampai 3,1 ms |

**Jika ditanya "kenapa AES-128 dan AES-256 hampir sama?"**
Pada pesan 50 sampai 250 byte, waktu paling banyak dipakai untuk menyiapkan cipher, bukan mengenkripsi data. Pada data 1 MB, AES-256 terukur sekitar 14% lebih lambat.

### Sebelum hari presentasi
- Latih demo bagian B dua kali tanpa melihat panduan.
- Pelajari daftar tanya jawab di [execution-plan.md](execution-plan.md) Fase 9.
- Wi-Fi kampus bisa memberi IP berbeda atau memblokir komunikasi antar-VM. Siapkan adapter Host-only sebelum hari demo, atau siapkan video sebagai cadangan.
