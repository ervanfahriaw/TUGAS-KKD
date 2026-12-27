# Execution Plan: Project-2 Keamanan Komunikasi Data

**Anggota:**
- Ervan Fahri Adriansyah Wahab / 101012300308
- Rafhan Mazaya Fathurrahman / 101012300238

**Lingkungan:** 3 VM Ubuntu Server di VirtualBox (host Windows 11)
**Sumber:** `Project-2.pdf`

## Cara memakai dokumen ini

- Kerjakan fase secara berurutan. Lanjut hanya jika semua **Kriteria selesai** fase itu terpenuhi.
- Penanda pelaksana: **[ANDA]** dikerjakan manual, **[AGENT]** dikerjakan agent AI (lewat SSH atau di PC ini).
- Untuk memulai fase, cukup tulis ke agent: `Kerjakan Fase N sesuai execution-plan.md`.
- Di akhir tiap fase, agent melaporkan hasil uji dan mencentang checklist di dokumen ini.

| Fase | Isi | Pelaksana | Target |
|---|---|---|---|
| 0 | Konfirmasi ke dosen dan keputusan desain | ANDA (selesai) | 23 Des |
| 1 | Perancangan sistem | Sudah ada di dokumen ini, ANDA review | 23 Des |
| 2 | Membuat 3 VM | ANDA (selesai) | 25 Des |
| 3 | Akses SSH untuk agent | AGENT (selesai) | 25 Des |
| 4 | Instalasi software di VM | AGENT (selesai) | 26 Des |
| 5 | Modul enkripsi | AGENT (selesai) | 26 Des |
| 6 | Program M03, M02, M01 | AGENT (selesai) | 28 Des |
| 7 | Uji fungsi dan bukti ciphertext | AGENT (selesai), sisa screenshot di Fase 11 | 29 Des |
| 8 | Evaluasi performa | AGENT (selesai) | 30 Des |
| 9 | Memahami kode dan persiapan tanya jawab (berjalan paralel) | ANDA | 4 Jan |
| 10 | Identitas kelompok | AGENT (selesai) | 28 Des |
| 11 | Gambar dan bukti dari layar | AGENT mengendalikan PC | 28 Des |
| 12 | Presentasi PPT dan dokumen Word + PDF | AGENT | 30 Des |
| 13 | Video demo dan subtitle | AGENT mengendalikan PC | 2 Jan |
| 14 | Unggah dan pengumpulan | ANDA + AGENT | 4 Jan |

Target di atas menyisakan 2 hari cadangan sebelum 6 Januari.

---

## Fase 0: Konfirmasi dan keputusan

### 0.1 Hasil konfirmasi dosen

| No | Hal | Keputusan | Sumber |
|---|---|---|---|
| 1 | Batas waktu | **6 Januari** | Dosen |
| 2 | Jalur M01 ke M03 | **REST-API**, ciphertext | Dosen, gambar `1.png` |
| 3 | Jalur M01 ke M02 | Socket atau MQTT, dipilih **MQTT**, ciphertext | Dosen, pilihan Anda |
| 4 | Kasus \|Td\| tepat 5 | Dianggap valid (Tf = rata-rata) | Asumsi, PDF tidak menyebutkan |
| 5 | Batas nilai k | Minimum 0, tanpa batas atas | Asumsi, PDF tidak menyebutkan |

Teks PDF hal. 5 menulis M01 mengirim ke M03 lewat MQTT. Arahan dosen di atas yang dipakai.

### 0.2 Keputusan teknis

| Hal | Pilihan | Alasan |
|---|---|---|
| Bahasa | Python 3 | Sintaks mudah dipahami |
| Kriptografi | **AES-GCM**, kunci **128 dan 256 bit** | Memenuhi syarat minimal 2 ukuran kunci. GCM tidak butuh padding dan bisa mendeteksi data yang diubah |
| M01 ke M02 | **MQTT** (broker Mosquitto di M02) | Pilihan Anda. Broker di M02 membuat data hanya lewat jalur M01-M02, sesuai gambar |
| M01 ke M03 | REST-API (Flask, HTTP POST) | Arahan dosen |
| M02 ke M03 | REST-API (Flask, HTTP POST) | Sesuai PDF |
| Library | `pycryptodome`, `paho-mqtt`, `flask`, `requests` | Umum dan terdokumentasi baik |

**Kriteria selesai**
- [x] Batas waktu dan jalur M01 ke M03 sudah ditanyakan ke dosen
- [ ] Keputusan teknis 0.2 disetujui

---

## Fase 1: Perancangan sistem

### 1.1 Topologi

```
   M01 (Sensor 1)  ------ MQTT :1883, perintah ----->  M02 (Sensor 2 + broker MQTT)
   192.168.1.26    <----- MQTT :1883, balasan k -----  192.168.1.27
            \                                         /
   REST POST \                                       / REST POST
       :8080  \                                     /  :8080
               v                                   v
                    M03 (Server Flask)
                      192.168.1.28
              Dashboard: http://192.168.1.28:8080

   Data sensor dan perintah di ketiga jalur dikirim sebagai ciphertext (AES-GCM).
```

Setiap VM memakai satu adapter **Bridged** (`enp0s3`), jadi satu jaringan dengan PC dan router.

IP ini diberikan otomatis oleh router (DHCP), sehingga **bisa berubah**, terutama saat pindah Wi-Fi. Semua alamat hanya ditulis di `config.py`, jadi jika berubah cukup edit satu file lalu deploy ulang. Persiapan demo di kampus ada di Fase 9.

### 1.2 Tugas tiap mesin

| Mesin | Logika |
|---|---|
| M01 | `T1 = rand * 5 + 40`, dengan rand acak dari -1 sampai 1. Hasilnya 35 sampai 45. Kirim ke M03 tiap 2 detik |
| M01 | Terima perintah dari keyboard, enkripsi, kirim ke M02 |
| M02 | `T2 = k * ADCval + 5`, k awal 0.5, ADCval bulat acak 0 sampai 128. Kirim ke M03 tiap 2 detik |
| M02 | `DEC01` k-0.1, `DEC02` k-0.2, `INC01` k+0.1, `INC02` k+0.2, lalu balas nilai k terbaru |
| M03 | `Td = T1 - T2`. Jika \|Td\| > 5: notifikasi error dan Tf = 0. Selain itu: Tf = (T1+T2)/2. Tampilkan di halaman web |

### 1.3 Format data

Semua jalur memakai fungsi enkripsi yang sama dan satu bentuk paket:

```
Plaintext : {"sensor": "T1", "suhu": 41.25}   (perintah: teks biasa, misalnya INC01)
Paket     : base64( nonce 12 byte + tag 16 byte + ciphertext )
```

| Jalur | Bentuk kiriman |
|---|---|
| MQTT, M01 ke M02 | Paket sebagai payload, topic `kkd/101012300308/perintah` |
| MQTT, M02 ke M01 | Paket sebagai payload, topic `kkd/101012300308/balasan` |
| REST, M01 dan M02 ke M03 | JSON `{"data": "<paket>"}` ke `POST /api/sensor` |

### 1.4 Struktur folder

```
TUBES KKD/
├── execution-plan.md
├── src/
│   ├── common/
│   │   ├── config.py          # IP, port, topic, ukuran kunci aktif
│   │   ├── kunci.json         # rahasia, tidak dikumpulkan
│   │   └── kripto.py          # enkripsi, dekripsi
│   ├── m01/
│   │   ├── sensor1.py         # kirim T1 ke M03
│   │   └── kontrol.py         # input perintah untuk M02
│   ├── m02/
│   │   └── sensor2.py         # kirim T2, terima perintah
│   ├── m03/
│   │   ├── server.py          # REST + hitung Tf + dashboard
│   │   └── templates/index.html
│   ├── uji/uji_fungsi.py      # uji otomatis
│   ├── README.md
│   └── bench/
│       ├── komputasi.py       # computational delay
│       ├── transmisi.py       # transmission delay 3 jalur
│       └── grafik.py          # CSV menjadi grafik (dijalankan di Windows)
├── hasil/                     # CSV, grafik, screenshot, capture
└── presentasi/
```

### 1.5 Aturan penulisan kode

- Pakai fungsi biasa, `if/else`, dan `for/while`. Hindari class, decorator buatan sendiri, dan one-liner rumit. Decorator bawaan Flask (`@app.route`) tetap dipakai.
- Nama variabel mengikuti PDF: `T1`, `T2`, `Td`, `Tf`, `k`, `ADCval`.
- Komentar singkat berbahasa Indonesia, menjelaskan alasan tiap bagian.
- Satu file untuk satu tugas, sebisa mungkin di bawah 100 baris.
- PDF mensyaratkan kode berbeda antar mahasiswa. Jangan membagikan folder ini.

**Kriteria selesai**
- [ ] Anda bisa menjelaskan diagram 1.1 tanpa melihat catatan

---

## Fase 2: Membuat 3 VM [ANDA] (selesai)

Kondisi hasil pemeriksaan agent pada 23 Desember 2026:

| VM VirtualBox | Peran | IP | OS | RAM |
|---|---|---|---|---|
| Ubuntu KKD m01 | M01 | 192.168.1.26 | Ubuntu 22.04.5 | 2 GB |
| Ubuntu KKD m02 | M02 | 192.168.1.27 | Ubuntu 22.04.5 | 2 GB |
| Ubuntu KKD m03 | M03 | 192.168.1.28 | Ubuntu 22.04.5 | 2 GB |

Temuan dan tindakan (disetujui Anda):

1. **MicroK8s (Kubernetes) aktif di ketiga VM**, bawaan VM asal clone. Proyek ini tidak memakainya, dan bebannya bisa mengganggu pengukuran Fase 8. **Sudah dimatikan** dan tidak ikut hidup saat boot. Bisa dihidupkan lagi dengan `sudo microk8s start`.
2. **Hostname ketiga VM sama** (`aquaq-server`), sehingga terminal sulit dibedakan saat demo. **Sudah diganti** menjadi `m01`, `m02`, `m03`. Kembalikan hostname lama sebelum menghidupkan MicroK8s, karena MicroK8s memakai hostname sebagai nama node.

**Kriteria selesai**
- [x] Ketiga VM berjalan dan bisa saling ping
- [x] Ketiga VM bisa diakses dari Windows
- [x] Tiap VM bisa mengakses internet
- [x] Keputusan MicroK8s dan hostname

---

## Fase 3: Akses SSH untuk agent (selesai)

- Agent login dengan user `aquaq-server` dan password yang Anda berikan. Password tidak ditulis di dokumen ini.
- `sudo` memakai password yang sama, jadi aturan sudo di VM tidak diubah.
- VM bridged bisa dijangkau perangkat lain di Wi-Fi yang sama. Password dibiarkan sesuai keputusan Anda.

**Kriteria selesai**
- [x] Agent bisa login ke 3 VM
- [x] `sudo` berhasil di 3 VM

---

## Fase 4: Instalasi software [AGENT]

| VM | Paket apt | Paket Python (di venv `~/kkd/venv`) |
|---|---|---|
| Semua | `python3-venv`, `tcpdump` | `pycryptodome`, `requests`, `paho-mqtt` 2.x |
| M02 | tambah `mosquitto`, `mosquitto-clients` | - |
| M03 | - | tambah `flask` |

Konfigurasi broker di M02:

```
# /etc/mosquitto/conf.d/kkd.conf
listener 1883
allow_anonymous false
password_file /etc/mosquitto/passwd
```

User MQTT adalah `kkd`. Password-nya dibuat acak dan disimpan di `src/common/kunci.json`.

**Kriteria selesai**
- [x] `import Crypto, requests, paho.mqtt` berhasil di 3 VM, `import flask` berhasil di M03
- [x] M01 bisa publish dan subscribe ke broker di M02 dengan user dan password
- [x] Koneksi MQTT tanpa password ditolak
- [x] Mosquitto tetap berjalan setelah M02 di-reboot
- [x] Snapshot 3 VM dengan nama `siap-coding` sebagai titik kembali

---

## Fase 5: Modul enkripsi [AGENT]

Ini inti proyek, jadi dibuat dan diuji sebelum program lain.

### 5.1 Isi `kripto.py`

```python
import base64
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes


def enkripsi(teks, kunci):
    # Nonce harus selalu baru untuk setiap pesan
    nonce = get_random_bytes(12)
    cipher = AES.new(kunci, AES.MODE_GCM, nonce=nonce)
    ciphertext, tag = cipher.encrypt_and_digest(teks.encode())
    return base64.b64encode(nonce + tag + ciphertext).decode()


def dekripsi(paket, kunci):
    data = base64.b64decode(paket)
    nonce = data[:12]
    tag = data[12:28]
    ciphertext = data[28:]
    cipher = AES.new(kunci, AES.MODE_GCM, nonce=nonce)
    # Muncul ValueError jika data diubah atau kunci salah
    return cipher.decrypt_and_verify(ciphertext, tag).decode()
```

### 5.2 Kunci

- Buat dua kunci acak sekali saja: 16 byte (AES-128) dan 32 byte (AES-256).
- Tambahkan ke `kunci.json` (sudah berisi password MQTT) dan salin ke ketiga VM lewat `scp`. Metode ini disebut **pre-shared key**.
- `config.py` menentukan kunci aktif lewat `UKURAN_KUNCI = 128` atau `256`. Nilainya harus sama di ketiga VM.
- `kunci.json` tidak ikut dikumpulkan. Sertakan petunjuk pembuatannya di README.

**Kriteria selesai**
- [x] Hasil dekripsi sama dengan teks asli untuk 128 dan 256 bit
- [x] Teks yang sama dienkripsi dua kali menghasilkan paket berbeda
- [x] Paket yang diubah 1 byte ditolak (`ValueError`)
- [x] Kunci yang salah ditolak (`ValueError`)

---

## Fase 6: Program M03, M02, M01 [AGENT]

M03 dibuat lebih dulu karena menjadi tujuan data M01 dan M02.

### 6.1 M03: `server.py`

1. Simpan `T1` dan `T2` terakhir di variabel (awalnya `None`).
2. Flask menyediakan:

   | Endpoint | Fungsi |
   |---|---|
   | `POST /api/sensor` | Terima T1 dari M01 dan T2 dari M02 (terenkripsi). Paket rusak dibalas status 400 |
   | `GET /api/status` | T1, T2, Td, Tf, dan status dalam JSON untuk dashboard |
   | `GET /` | Halaman dashboard |
   | `POST /echo` | Mengembalikan data apa adanya, untuk uji Fase 8 |

3. Fungsi inti:

   ```python
   def hitung_suhu_akhir(T1, T2):
       Td = T1 - T2
       if abs(Td) > 5:
           return Td, 0, "ERROR: selisih suhu lebih dari 5 derajat"
       Tf = (T1 + T2) / 2
       return Td, Tf, "NORMAL"
   ```

4. Dashboard memuat T1, T2, Td, Tf, status (hijau/merah), contoh ciphertext terakhir, dan nama serta NIM. Data diperbarui tiap 2 detik.

Jalur browser ke dashboard memakai HTTP biasa. Syarat ciphertext di PDF hanya untuk tiga jalur antar-VM.

### 6.2 M02: `sensor2.py`

- Client MQTT berjalan di latar belakang (`loop_start`) dan subscribe topic `perintah`.
- Program utama menghitung T2 dan mengirimnya ke M03 lewat REST tiap 2 detik.
- `k` adalah variabel global yang dipakai keduanya. Hasil perubahan k dibulatkan 1 desimal.
- Perintah tidak dikenal dibalas `Perintah tidak dikenal` dan k tidak berubah.
- Balasan dikirim ke topic `balasan`, juga dienkripsi.
- Opsi `--adc 70` mengunci ADCval untuk demo (lihat 7.3).

### 6.3 M01: `sensor1.py` dan `kontrol.py`

Dibuat dua program terpisah agar input pengguna tidak tercampur dengan log sensor.

- `sensor1.py`: hitung T1, enkripsi, kirim ke M03 lewat REST tiap 2 detik.
- `kontrol.py`: `input()` dalam loop, enkripsi, publish ke M02 lewat MQTT, tampilkan balasan. Ketik `exit` untuk keluar.

### 6.4 Deploy

Kode ditulis di `src/` di PC ini, lalu disalin dengan `scp` ke `~/kkd` di tiap VM. Folder `src/` adalah versi utama. Jangan mengedit langsung di VM agar versinya tidak berbeda.

**Kriteria selesai**
- [x] T1 dan T2 tampil di dashboard dan terus berubah
- [x] Empat perintah mengubah k dengan benar
- [x] Jika salah satu program mati, program lain tidak crash

---

## Fase 7: Uji fungsi dan bukti ciphertext

### 7.1 Tabel uji [AGENT]

| No | Uji | Hasil yang diharapkan |
|---|---|---|
| 1 | 1000 nilai T1 | Semua di antara 35 dan 45 |
| 2 | T2 saat k=0.5 | Semua di antara 5 dan 69 |
| 3 | INC01, INC02, DEC01, DEC02 berurutan dari k=0.5 | 0.6, 0.8, 0.7, 0.5 |
| 4 | Perintah `ABC` | Ditolak, k tetap |
| 5 | DEC02 berulang | k berhenti di 0 |
| 6 | T1=40, T2=42 | Td=-2, Tf=41, NORMAL |
| 7 | T1=40, T2=50 | Td=-10, Tf=0, ERROR |
| 8 | T1=40, T2=45 | Td=-5, Tf=42.5, NORMAL |
| 9 | Kirim paket yang diubah ke REST | Ditolak, status 400 |
| 10 | Ulangi uji sistem dengan kunci 256 bit | Semua tetap berjalan |

### 7.2 Bukti data terenkripsi [AGENT + ANDA]

Jalankan di M03 dan M02 saat sistem aktif:

```bash
sudo tcpdump -i enp0s3 -A port 1883                         # M01-M02 (MQTT), di M02
sudo tcpdump -i enp0s3 -A port 8080 and host 192.168.1.26   # M01-M03 (REST), di M03
sudo tcpdump -i enp0s3 -A port 8080 and host 192.168.1.27   # M02-M03 (REST), di M03
```

Isi data yang terlihat harus berupa teks base64 acak, bukan nilai suhu atau tulisan `INC01`. Header HTTP, nama topic, serta user dan password MQTT memang tetap terbaca karena yang dienkripsi adalah isi pesan. Mulai capture setelah program tersambung agar password MQTT tidak ikut terekam. Simpan screenshot di `hasil/`.

### 7.3 Catatan penting untuk demo

Dengan rumus PDF, T1 ada di 35 sampai 45 sedangkan T2 acak dari 5 sampai 69. Akibatnya hanya **sekitar 15%** data yang berstatus NORMAL dan sisanya ERROR. Ini perilaku rumus, bukan bug.

Agar efek perintah terlihat jelas, demo memakai dua tahap:

1. **Mode asli** (`sensor2.py`): ADCval acak penuh sesuai PDF.
2. **Mode demo** (`sensor2.py --adc 70`): ADCval tetap 70, sehingga T2 hanya bergantung pada k.

| k | T2 | Status |
|---|---|---|
| 0.5 | 40 | Selalu NORMAL |
| 0.7 (setelah INC02) | 54 | Selalu ERROR |
| 0.5 (setelah DEC02) | 40 | NORMAL kembali |

Jelaskan saat presentasi bahwa mode kedua hanya untuk mempermudah pengamatan.

**Kriteria selesai**
- [x] 10 uji lulus dan hasilnya tersimpan di `hasil/uji-fungsi.md`
- [ ] Ada 3 screenshot ciphertext, satu untuk tiap jalur (diambil di Fase 11)

---

## Fase 8: Evaluasi performa [AGENT]

Variasi: pesan **50, 100, 150, 200, 250 byte** × kunci **128 dan 256 bit** = 10 kombinasi. Ukuran pesan adalah ukuran plaintext.

### 8.1 Computational delay (`komputasi.py`)

- Dijalankan di M01, dengan program lain dan MicroK8s dimatikan.
- Tiap kombinasi diulang 1000 kali setelah pemanasan 100 kali.
- Waktu enkripsi dan dekripsi dicatat terpisah dengan `time.perf_counter()`.
- Catat rata-rata, median, dan standar deviasi dalam mikrodetik.

### 8.2 Transmission delay (`transmisi.py`)

Jam antar-VM tidak sinkron sampai mikrodetik, sehingga mengurangkan waktu terima dengan waktu kirim akan memberi hasil yang salah. Karena itu dipakai **RTT/2**: paket dikirim, dikembalikan utuh, lalu waktunya dibagi dua. Semua waktu diukur dari satu jam yang sama.

| Jalur | Cara memantulkan paket |
|---|---|
| MQTT M01-M02 | M01 subscribe ke topic yang ia publish sendiri, sehingga pesan pergi ke broker di M02 lalu kembali |
| REST M01-M03 | `POST /echo` di M03, memakai `requests.Session` |
| REST M02-M03 | Sama, dikirim dari M02. Memakai `requests.Session` agar koneksi TCP tidak dibuka ulang tiap pesan |

- Tiap kombinasi diulang 200 kali per jalur, satu pesan dalam satu waktu.
- Enkripsi dilakukan sebelum pengukuran dimulai, sehingga waktu komputasi tidak ikut terhitung.
- Hasil adalah delay satu arah ujung-ke-ujung, termasuk pemrosesan protokol. Tulis definisi ini di presentasi.

### 8.3 Keluaran

- `hasil/komputasi.csv` dan `hasil/transmisi_<jalur>.csv`. Pengulangannya di `hasil/putaran2/`, ringkasan dan analisis di `hasil/evaluasi-performa.md`
- Grafik garis (sumbu X ukuran pesan, satu garis per ukuran kunci):
  1. Waktu enkripsi
  2. Waktu dekripsi
  3. Transmission delay MQTT M01-M02
  4. Transmission delay REST M01-M03
  5. Transmission delay REST M02-M03

### 8.4 Dugaan awal

Hasil sebenarnya ada di `hasil/evaluasi-performa.md`. Pakai angka di sana untuk presentasi.

- AES-256 (14 putaran) secara teori lebih lambat dari AES-128 (10 putaran), tetapi selisihnya bisa sangat kecil untuk pesan pendek.
- Ukuran kunci seharusnya tidak memengaruhi transmission delay, karena panjang paket AES-128 dan AES-256 sama.
- REST kemungkinan lebih lambat dari MQTT karena ada header HTTP dan pemrosesan Flask.
- Jaringan virtual sangat cepat, sehingga pengaruh ukuran pesan bisa tertutup noise.

**Kriteria selesai**
- [x] CSV lengkap untuk 10 kombinasi (transmisi: 10 × 3 jalur)
- [x] 5 grafik selesai
- [x] Pengukuran diulang sekali lagi dan polanya konsisten

---

## Fase 9: Memahami kode dan persiapan tanya jawab [ANDA]

Presentasi dan demo bernilai **50**, tanya jawab **20**. Total 70 dari 100 bergantung pada pemahaman Anda, jadi jangan lewati fase ini.

1. Minta agent menjelaskan tiap file baris per baris, mulai dari `kripto.py`.
2. Ubah sesuatu sendiri, misalnya interval kirim atau perintah baru `INC03`, lalu jalankan.
3. Latih demo dari kondisi semua VM mati, tanpa bantuan agent.
4. Siapkan demo di kampus: Wi-Fi kampus bisa memberi IP berbeda atau memblokir komunikasi antar-VM. Pilihan paling aman adalah menambah adapter **Host-only** di tiap VM agar IP tetap di mana pun. Minta agent mengaturnya sebelum hari demo.
5. Jawab pertanyaan ini dengan kata-kata sendiri:

| Pertanyaan | Inti jawaban |
|---|---|
| Mengapa AES, bukan RSA? | AES simetris dan cepat, cocok untuk data sensor yang dikirim terus-menerus |
| Apa fungsi nonce? | Membuat ciphertext selalu berbeda. Memakai nonce yang sama dengan kunci yang sama merusak keamanan GCM |
| Apa fungsi tag? | Mendeteksi data yang diubah atau kunci yang salah |
| Bagaimana kunci dibagikan? | Pre-shared key lewat `scp` (SSH). Kelemahannya: jika satu VM bocor, semua jalur bocor |
| Mengapa RTT/2? | Jam antar-VM tidak sinkron |
| Apa beda MQTT dan REST? | MQTT publish/subscribe lewat broker, REST request/response langsung lewat HTTP |
| Mengapa broker ada di M02? | Agar perintah hanya melewati jalur M01-M02 dan M03 tetap murni server REST |
| Mengapa status sering ERROR? | Rentang T2 (5 sampai 69) jauh lebih lebar dari T1 (35 sampai 45) |
| Apa kelemahan sistem? | Belum ada perlindungan replay attack, pertukaran kunci otomatis, dan enkripsi dashboard |

**Kriteria selesai**
- [ ] Demo penuh berhasil 2 kali berturut-turut tanpa bantuan
- [ ] Semua pertanyaan bisa dijawab tanpa melihat catatan

---

## Fase 10: Identitas kelompok [AGENT]

Dikerjakan paling dulu, karena nama tampil di dashboard yang nanti difoto dan direkam.

**Anggota (dipakai di semua aset):**

| Nama | NIM |
|---|---|
| Ervan Fahri Adriansyah Wahab | 101012300308 |
| Rafhan Mazaya Fathurrahman | 101012300238 |

Ejaan sudah dikonfirmasi. Sebelumnya agent salah menulis "Aervan" di beberapa file.

Langkah:

1. Ubah `config.py` agar memuat daftar kedua anggota, lalu tampilkan keduanya di dashboard.
2. Ubah identitas di `src/README.md` dan `README.md`.
3. Biarkan topic MQTT `kkd/101012300308/...` apa adanya. Itu alamat topic, dan capture yang sudah tersimpan memakainya.
4. Tambahkan ke `.gitignore`: file referensi `FTE-CD-1`, folder `demo-recorder/`, dan rekaman mentah. Repo bersifat public, jadi file ini tidak boleh ikut terunggah.
5. Deploy ke 3 VM, jalankan ulang uji otomatis, lalu push ke GitHub.

**Kriteria selesai**
- [x] Pencarian kata "Aervan" di folder proyek dan di 3 VM tidak menemukan apa pun (selain catatan di fase ini)
- [x] Dashboard menampilkan kedua nama dan NIM
- [x] 21 uji otomatis tetap lulus
- [x] Perubahan sudah ada di GitHub

---

## Fase 11: Gambar dan bukti dari layar [AGENT mengendalikan PC]

Agent membuka jendela, mengetik perintah, dan mengambil screenshot langsung dari layar. Semua yang terlihat adalah eksekusi asli.

### 11.1 Persiapan [ANDA]

- Nyalakan 3 VM.
- Tutup jendela pribadi (chat, email) dan aktifkan **Do Not Disturb**.
- Jangan sentuh mouse dan keyboard selama agent bekerja.
- **Berhenti darurat:** `Ctrl+Alt+Q`, atau geser mouse ke pojok kiri atas.

### 11.2 Menyiapkan alat [AGENT]

Salin alat dari `C:\Users\vanne\Documents\TUBES CC\demo-recorder` ke `demo-recorder/` di folder ini. Folder aslinya tidak diubah.

| File | Dipakai untuk | Perubahan |
|---|---|---|
| `gerak.py`, `sampel/mouse.json` | Gerakan mouse dari sampel Anda | Tidak ada |
| `ketik.py`, `sampel/ketik.json` | Ritme ketikan dari sampel Anda | Tidak ada |
| `kendali.py` | Mouse, keyboard, jendela, tombol darurat | Tidak ada |
| `caption.py` | Subtitle lewat ffmpeg | Tidak ada, kecuali ada masalah tampilan |
| `peraga.py`, `rekam.py`, `terminal.ps1` | Terminal dan browser | Disesuaikan untuk 4 terminal SSH |
| `adegan.py` | Urutan demo | Ditulis baru untuk proyek ini |

Profil Chrome lama tidak ikut disalin. Password VM dimasukkan saat program berjalan dan tidak ditulis di file. Terminal Linux juga tidak menampilkan password yang diketik.

### 11.3 Daftar gambar

Disimpan di `hasil/bukti/`, resolusi 1920x1080 atau dipotong ke jendela terkait.

| No | File | Isi |
|---|---|---|
| 1 | `01_vm.png` | VirtualBox dengan 3 VM berjalan |
| 2 | `02_ip.png` | Hostname dan IP ketiga VM |
| 3 | `03_program.png` | 4 terminal: server, sensor 2, sensor 1, kontrol |
| 4 | `04_dashboard_normal.png` | Status NORMAL |
| 5 | `05_dashboard_error.png` | Status ERROR |
| 6 | `06_perintah.png` | INC01, INC02, DEC01, DEC02, dan ABC beserta balasannya |
| 7 | `07_cipher_m01_m02.png` | tcpdump MQTT |
| 8 | `08_cipher_m01_m03.png` | tcpdump REST dari M01 |
| 9 | `09_cipher_m02_m03.png` | tcpdump REST dari M02 |
| 10 | `10_aes256.png` | Dashboard dengan AES-256 |
| 11 | `11_uji.png` | Hasil 21 uji otomatis |

**Kriteria selesai**
- [ ] 11 gambar tersimpan, terbaca jelas, dan sudah diperiksa satu per satu oleh agent
- [ ] Tidak ada password, isi `kunci.json`, notifikasi, atau jendela pribadi di gambar
- [ ] Semua VM kembali ke AES-128

---

## Fase 12: Presentasi PPT dan dokumen Word [AGENT]

Dibuat dalam dua bentuk dengan isi, angka, dan gambar yang sama:

| File di `presentasi/` | Fungsi |
|---|---|
| `presentasi.pptx` | Slide untuk presentasi di kelas |
| `laporan.docx` | Dokumen lengkap, bisa diedit |
| `laporan.pdf` | Hasil ekspor Word, untuk dikumpulkan |

### 12.1 Gaya

Berlaku untuk keduanya: Times New Roman, **semua teks hitam** di atas putih, penekanan dengan huruf tebal, dan bahasa formal tetapi tidak kaku. Warna hanya ada di screenshot, logo, dan garis grafik.

- **PPT:** 16:9, satu slide satu gagasan, teks pendek, penjelasan di catatan pembicara.
- **Word:** A4, mengikuti `FTE-CD-1`: sampul dengan logo dan nama anggota, Heading 1 14 pt tebal, Heading 2 12 pt tebal, isi 12 pt rata kiri-kanan, daftar isi, nomor halaman, serta tabel dan gambar bernomor.

### 12.2 Isi PPT

| No | Slide | Isi utama | Bukti |
|---|---|---|---|
| 1 | Sampul | Judul, 2 anggota, prodi, tahun | Logo |
| 2 | Latar belakang dan tujuan | Mengapa data sensor perlu dienkripsi | - |
| 3 | Arsitektur sistem | 3 VM, IP, dan metode tiap jalur | Diagram |
| 4 | Tugas tiap VM | Rumus T1, T2, Td, Tf | Tabel |
| 5 | Perintah kontrol | Arti k, ADC, INC, DEC | Gambar 6 |
| 6 | Cara kerja AES-GCM | Nonce, tag, ciphertext, kunci | Diagram alur |
| 7 | Potongan kode enkripsi | Fungsi `enkripsi` dan `dekripsi` | Kode |
| 8 | Sistem berjalan | VM dan 4 terminal | Gambar 1, 3 |
| 9 | Dashboard | NORMAL dan ERROR | Gambar 4, 5 |
| 10 | Bukti ciphertext | 3 jalur | Gambar 7, 8, 9 |
| 11 | Hasil uji fungsi | 21 uji dan uji sistem | Gambar 11 |
| 12 | Metode pengukuran | RTT/2, jumlah ulangan, alasan memakai median | - |
| 13 | Computational delay | Tabel dan grafik | Grafik 1, 2 |
| 14 | Transmission delay | Tabel dan grafik | Grafik 3, 4, 5 |
| 15 | Analisis | Mengapa hasilnya demikian | - |
| 16 | Kesimpulan dan keterbatasan | Temuan utama dan kelemahan sistem | - |
| 17 | Video demo | Link YouTube, diisi di Fase 14 | - |

### 12.3 Isi dokumen Word

1. Pendahuluan: latar belakang, tujuan, batasan
2. Perancangan: arsitektur, tugas tiap VM, format paket, AES-GCM
3. Implementasi: lingkungan, program tiap VM, potongan kode inti
4. Pengujian: uji fungsi, demo perintah, bukti ciphertext
5. Evaluasi performa: metode, computational delay, transmission delay, analisis
6. Kesimpulan dan keterbatasan
7. Link video YouTube dan daftar pustaka

### 12.4 Aturan isi

Semua angka diambil dari `hasil/`, tidak ditulis dari ingatan. Setiap slide memiliki catatan pembicara 2 sampai 4 kalimat yang bisa langsung diucapkan.

**Kriteria selesai**
- [ ] Setiap slide dan halaman sudah dilihat agent sebagai gambar: tidak ada teks terpotong atau bertumpuk
- [ ] Tidak ada teks berwarna selain hitam
- [ ] Kedua nama dan NIM benar
- [ ] Angka di slide dan dokumen sama dengan file CSV
- [ ] [ANDA] Isi sudah dibaca dan disetujui

---

## Fase 13: Video demo [AGENT mengendalikan PC]

Hasil: `video/demo-final.mp4`, 1920x1080, 30 fps, target 6 sampai 8 menit, dengan subtitle dan tanpa suara.

Aturan persiapan sama dengan Fase 11.1. Siapkan waktu untuk 2 sampai 3 kali pengambilan.

### 13.1 Tampilan

- Area kerja di atas, pita subtitle 140 piksel di bawah, sama seperti video TUBES CC.
- 4 terminal ditata 2x2 dan diberi judul M03, M02, M01 Sensor, M01 Kontrol.
- Dashboard dibuka di Chrome dengan profil khusus demo.

### 13.2 Adegan dan contoh subtitle

| No | Adegan | Yang dilakukan di layar | Contoh subtitle |
|---|---|---|---|
| 1 | Pembuka | Slide sampul | "Pada video ini, kami menunjukkan komunikasi terenkripsi antara tiga virtual machine." |
| 2 | Lingkungan | VirtualBox dan IP tiap VM | "Sistem terdiri dari dua sensor suhu dan satu server." |
| 3 | Menjalankan sistem | Jalankan server, sensor 2, dan sensor 1 | "Server dijalankan lebih dulu agar siap menerima data." |
| 4 | Dashboard | Tampilkan data berubah | "Status ERROR muncul karena selisih kedua suhu lebih dari 5 derajat." |
| 5 | Perintah | `--adc 70`, lalu INC01, DEC01, INC02, DEC02, ABC | "Nilai ADC dibuat tetap agar pengaruh k mudah diamati." |
| 6 | Bukti ciphertext | tcpdump pada 3 jalur | "Isi pesan yang tertangkap berupa teks acak, sehingga tidak dapat dibaca." |
| 7 | AES-256 | Ganti ukuran kunci lalu jalankan ulang | "Selanjutnya, ukuran kunci kami ubah menjadi 256 bit." |
| 8 | Performa | Jalankan `komputasi.py`, lalu tampilkan grafik | "Waktu enkripsi kedua ukuran kunci hampir sama pada pesan pendek." |
| 9 | Penutup | Nama dan NIM anggota | "Terima kasih telah menyaksikan video ini." |

Saat merekam, PC bekerja lebih berat, sehingga angka di adegan 8 bisa berbeda dari laporan. Subtitle akan menyebutkan hal ini.

### 13.3 Alur kerja

1. Tulis `adegan.py`, lalu jalankan `rekam.py --latihan` (tanpa merekam) sampai semua adegan lancar.
2. Rekam satu kali penuh. Jika satu adegan gagal, rekam ulang dari awal, bukan menyambung hasil yang berbeda.
3. Bagian menunggu dipercepat 4x dan diberi label "dipercepat 4x".
4. Waktu subtitle diambil dari catatan kejadian saat merekam, lalu dibakar ke video dengan ffmpeg.
5. Periksa cuplikan setiap adegan: subtitle sesuai gambar, teks terbaca, dan tidak ada data rahasia.

**Kriteria selesai**
- [ ] 9 adegan lengkap dalam satu pengambilan
- [ ] Subtitle sinkron dan bebas salah ketik
- [ ] Tidak ada password, isi `kunci.json`, atau notifikasi di video
- [ ] VM kembali ke AES-128
- [ ] [ANDA] Video sudah ditonton penuh dan disetujui

---

## Fase 14: Unggah dan pengumpulan [ANDA + AGENT]

1. **[ANDA]** Unggah `video/demo-final.mp4` ke YouTube sebagai **Unlisted** atau **Public**, lalu kirim link-nya ke agent.
2. **[AGENT]** Pastikan link bisa dibuka tanpa login, masukkan ke slide 17, dokumen Word, dan README, lalu ekspor ulang PDF.
3. **[AGENT]** Susun ZIP:

   ```
   101012300308_101012300238_Project2.zip
   ├── source-code/      # isi src/ + README.md (tanpa kunci.json, __pycache__, dan venv)
   ├── presentasi.pptx
   └── laporan.pdf       # memuat link YouTube
   ```

4. **[AGENT]** Ekstrak ZIP ke folder kosong, periksa isinya, lalu push versi akhir ke GitHub.
5. **[ANDA]** Kumpulkan sebelum **6 Januari** dan simpan bukti pengumpulan.

**Kriteria selesai**
- [ ] PDF memuat 2 anggota, hasil performa, dan link YouTube yang bisa dibuka
- [ ] ZIP berhasil diekstrak dan tidak memuat kunci atau password
- [ ] Dikumpulkan sebelum batas waktu
- [ ] VM disimpan sampai nilai keluar, karena demo langsung bisa diminta kapan saja

---

## Lampiran A: Pemetaan syarat PDF

| Syarat PDF | Fase |
|---|---|
| 3 VM | 2 |
| M01: sensor 1, REST ke M03 (arahan dosen), input pengguna ke M02 lewat MQTT | 6.3 |
| M02: sensor 2, REST ke M03, 4 kode perintah | 6.2 |
| M03: Td, Tf, notifikasi error, halaman server | 6.1 |
| Komunikasi dalam ciphertext | 5, 7.2 |
| Transmission dan computational delay, 5 ukuran pesan, 2 ukuran kunci | 8 |
| Source code, PDF presentasi, video YouTube | 12, 13, 14 |

## Lampiran B: Masalah umum

| Gejala | Pemeriksaan |
|---|---|
| VM tidak bisa saling ping | Cek IP dengan `ip a`. Jika berubah, perbarui `config.py` |
| Peringatan `REMOTE HOST IDENTIFICATION HAS CHANGED` | Wajar setelah VM dibuat ulang: `ssh-keygen -R <IP>` di Windows |
| MQTT `Connection refused` | Cek listener di `kkd.conf` dan `systemctl status mosquitto` |
| `ValueError: MAC check failed` | `UKURAN_KUNCI` atau `kunci.json` tidak sama antar-VM |
| `Address already in use` | Program lama masih berjalan: `sudo ss -tlnp` |
| Dashboard tidak terbuka dari Windows | Flask harus memakai `host="0.0.0.0"` |
