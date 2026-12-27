# Project-2 Keamanan Komunikasi Data

| Nama | NIM |
|---|---|
| Ervan Fahri Adriansyah Wahab | 101012300308 |
| Rafhan Mazaya Fathurrahman | 101012300238 |

| VM | IP | Peran | Program |
|---|---|---|---|
| M01 | 192.168.1.26 | Sensor 1 dan input perintah | `sensor1.py`, `kontrol.py` |
| M02 | 192.168.1.27 | Sensor 2 dan broker MQTT | `sensor2.py` |
| M03 | 192.168.1.28 | Server dan dashboard | `server.py` |

M01-M02 memakai MQTT. M01-M03 dan M02-M03 memakai REST-API. Isi pesan dienkripsi dengan AES-GCM.

## Persiapan

1. Di folder `common`, jalankan `python buat_kunci.py` untuk membuat `kunci.json`.
2. Di semua VM: `python3 -m venv ~/kkd/venv`, lalu `~/kkd/venv/bin/pip install pycryptodome requests paho-mqtt flask`.
3. Di M02, instal `mosquitto`, lalu atur (ganti `PASSWORD` dengan `mqtt_password` dari `kunci.json`):

   ```bash
   printf 'listener 1883\nallow_anonymous false\npassword_file /etc/mosquitto/passwd\n' | sudo tee /etc/mosquitto/conf.d/kkd.conf
   sudo mosquitto_passwd -b -c /etc/mosquitto/passwd kkd PASSWORD
   sudo chown root:mosquitto /etc/mosquitto/passwd
   sudo chmod 640 /etc/mosquitto/passwd
   sudo systemctl restart mosquitto
   ```
4. Salin isi `common` dan folder VM masing-masing ke `~/kkd` (semua file dalam satu folder).

## Menjalankan

Login ke tiap VM, lalu:

```bash
cd ~/kkd
source venv/bin/activate
python server.py      # M03, jalankan lebih dulu
python sensor2.py     # M02
python sensor1.py     # M01, terminal 1
python kontrol.py     # M01, terminal 2
```

- Dashboard: http://192.168.1.28:8080
- Mode demo dengan ADC tetap: `python sensor2.py --adc 70`
- Berhenti: Ctrl+C

## Mengganti ukuran kunci

Ubah `UKURAN_KUNCI` di `config.py` menjadi 128 atau 256 di **ketiga** VM, lalu jalankan ulang semua program.

## Mengukur performa

Matikan `sensor1.py`, `sensor2.py`, dan `kontrol.py`. Biarkan `server.py` berjalan.

```bash
python komputasi.py                 # M01
python transmisi.py mqtt M01-M02    # M01
python transmisi.py rest M01-M03    # M01
python transmisi.py rest M02-M03    # M02
```
