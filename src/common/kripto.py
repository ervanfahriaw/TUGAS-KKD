# Enkripsi dan dekripsi dengan AES-GCM.
# Isi paket: base64( nonce 12 byte + tag 16 byte + ciphertext )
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
