# Membuat kunci.json sekali saja, lalu file itu disalin ke ketiga VM.
import json
import os
import secrets

if os.path.exists("kunci.json"):
    print("kunci.json sudah ada, tidak ditimpa.")
else:
    rahasia = {
        "mqtt_user": "kkd",
        "mqtt_password": secrets.token_urlsafe(16),
        "kunci_128": secrets.token_hex(16),   # 16 byte = 128 bit
        "kunci_256": secrets.token_hex(32),   # 32 byte = 256 bit
    }
    with open("kunci.json", "w") as file:
        json.dump(rahasia, file, indent=2)
    print("kunci.json berhasil dibuat.")
