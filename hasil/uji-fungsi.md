# Hasil Uji Fungsi

Tanggal: 23 Desember 2026, di VM M01, M02, dan M03.

## Uji otomatis (`uji_fungsi.py`)

| Hasil | Uji |
|---|---|
| LULUS | AES-128: panjang kunci benar |
| LULUS | AES-128: hasil dekripsi sama |
| LULUS | AES-128: ciphertext selalu berbeda |
| LULUS | AES-128: paket diubah 1 byte ditolak |
| LULUS | AES-128: kunci salah ditolak |
| LULUS | AES-256: panjang kunci benar |
| LULUS | AES-256: hasil dekripsi sama |
| LULUS | AES-256: ciphertext selalu berbeda |
| LULUS | AES-256: paket diubah 1 byte ditolak |
| LULUS | AES-256: kunci salah ditolak |
| LULUS | 1000 nilai T1 di antara 35 dan 45 |
| LULUS | T2 (k=0.5) di antara 5 dan 69 |
| LULUS | INC01, INC02, DEC01, DEC02 menghasilkan 0.6, 0.8, 0.7, 0.5 |
| LULUS | Perintah ABC tidak dikenal |
| LULUS | DEC02 berulang berhenti di k = 0 |
| LULUS | T1=40, T2=42: Tf=41, NORMAL |
| LULUS | T1=40, T2=50: Tf=0, ERROR |
| LULUS | T1=40, T2=45: Tf=42.5, NORMAL |
| LULUS | REST: paket asli diterima (200) |
| LULUS | REST: paket diubah ditolak (400) |
| LULUS | REST: data tanpa enkripsi ditolak (400) |

## Uji sistem lengkap (diulang dengan AES-128 dan AES-256)

| Hasil | Uji |
|---|---|
| LULUS | T1 dan T2 diterima M03, dashboard terbuka dari Windows |
| LULUS | INC01, INC02, DEC01, DEC02 dari M01 mengubah k di M02: 0.6, 0.8, 0.7, 0.5 |
| LULUS | Perintah ABC dijawab "Perintah tidak dikenal" |
| LULUS | M03 dimatikan: sensor tetap berjalan, lalu tersambung lagi setelah M03 hidup |
| LULUS | tcpdump di 3 jalur: tidak ada nilai suhu atau perintah yang terbaca |

Capture lalu lintas data AES-128 ada di folder `capture/`.
