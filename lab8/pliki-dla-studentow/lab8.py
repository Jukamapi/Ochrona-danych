import os
import re
import time
import glob
import struct
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


GITHUB_LOGIN = "Jukamapi"

# ZADANIE 1
def modular_pow(base: int, exp: int, mod: int) -> int:
    if mod == 1:
        return 0
    result = 1
    base = base % mod
    while exp > 0:
        if exp % 2 == 1:
            result = (result * base) % mod
        base = (base * base) % mod
        exp //= 2
    return result


def factorize_trial_division(n: int):
    if n % 2 == 0:
        return 2, n // 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return d, n // d
        d += 2
    return n, 1


def zadanie_1():
    print("ZADANIE 1")

    # 1.1 test
    assert modular_pow(4, 13, 497) == 445, "Błąd testu 4^13 mod 497"
    assert modular_pow(12345, 0, 999) == 1, "Błąd testu a^0 mod n"

    with open("male_rsa.txt", "r", encoding="utf-8") as f:
        content = f.read()

    numbers = [int(x) for x in re.findall(r'\d+', content)]

    n = numbers[0]
    e = numbers[1]
    cipher_blocks = numbers[2:]

    # 1.2 faktoryzacja
    t_start = time.perf_counter()
    p, q = factorize_trial_division(n)
    t_end = time.perf_counter()
    duration = t_end - t_start

    # 1.3
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)

    # 1.3 test
    assert (e * d) % phi == 1, "Błąd odwrotności modularnej"

    decrypted_bytes = bytearray()
    for c in cipher_blocks:
        m = modular_pow(c, d, n)
        decrypted_bytes.extend(m.to_bytes(4, byteorder="big"))

    decrypted_text = decrypted_bytes.decode("utf-8")

    print(f"p: {p}")
    print(f"q: {q}")
    print(f"d: {d}")
    print(f"Czas faktoryzacji: {duration:.6f} s")
    print(f"Odszyfrowany tekst: {decrypted_text}")

    return p, q, d, duration, decrypted_text


# ZADANIE 2
def zadanie_2():
    print("ZADANIE 2")

    # 2.1
    with open("klucz_podpisu.pem", "rb") as f:
        pubkey_signer = serialization.load_pem_public_key(f.read())

    doc_files = sorted(glob.glob("dokumenty/*.txt"))
    doc_results = {}

    pss_padding = padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=32
    )

    for doc_path in doc_files:
        sig_path = doc_path + ".sig"
        try:
            with open(doc_path, "rb") as f:
                data = f.read()
            with open(sig_path, "rb") as f:
                sig = f.read()

            pubkey_signer.verify(sig, data, pss_padding, hashes.SHA256())
            status = "OK"
        except Exception:
            status = "BŁĄD"

        doc_results[os.path.basename(doc_path)] = status
        print(f"Dokument {os.path.basename(doc_path)}: {status}")

    # 2.2
    my_private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=3072
    )
    my_public_key = my_private_key.public_key()

    with open("moj_klucz_publiczny.pem", "wb") as f:
        f.write(my_public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))

    podpis_content = f"Laboratorium 8: {GITHUB_LOGIN}".encode("utf-8")
    with open("podpis.txt", "wb") as f:
        f.write(podpis_content)

    signature = my_private_key.sign(podpis_content, pss_padding, hashes.SHA256())
    with open("podpis.txt.sig", "wb") as f:
        f.write(signature)

    try:
        my_public_key.verify(signature, podpis_content, pss_padding, hashes.SHA256())
        status_own = "OK"
    except Exception:
        status_own = "BŁĄD"
    print(f"Weryfikacja własnego podpisu: {status_own}")

    # 2.3
    corrupted_content = bytearray(podpis_content)
    corrupted_content[0] ^= 0x01
    try:
        my_public_key.verify(signature, bytes(corrupted_content), pss_padding, hashes.SHA256())
        status_tampered = "OK"
    except Exception:
        status_tampered = "BŁĄD"
    print(f"Weryfikacja zmodyfikowanego pliku: {status_tampered}")

    return doc_results, status_own, status_tampered


# ZADANIE 3
def zadanie_3():
    print("ZADANIE 3")

    # 3.1
    with open("klucz_prywatny.pem", "rb") as f:
        priv_key = serialization.load_pem_private_key(
            f.read(),
            password=b"Lab8-cwiczenie"
        )

    with open("paczka.bin", "rb") as f:
        data = f.read()

    # 3.1 test
    if len(data) < 2:
        raise ValueError("Plik zbyt krótki (brak nagłówka L).")
    L = struct.unpack(">H", data[:2])[0]
    expected_L = priv_key.key_size // 8

    if L != expected_L:
        raise ValueError(f"Niepoprawne L: oczekiwano {expected_L}, otrzymano {L}")
    if len(data) < L + 30:  # 2 + L + 12 + 16
        raise ValueError("Plik paczka.bin jest ucięty.")

    enc_aes_key = data[2:2 + L]
    nonce = data[2 + L:2 + L + 12]
    ciphertext_and_tag = data[2 + L + 12:]

    oaep_padding = padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
    aes_key = priv_key.decrypt(enc_aes_key, oaep_padding)

    aesgcm = AESGCM(aes_key)
    try:
        plaintext = aesgcm.decrypt(nonce, ciphertext_and_tag, associated_data=None)
    except Exception as e:
        raise ValueError("Błąd weryfikacji tagu GCM!") from e

    plaintext_str = plaintext.decode("utf-8")
    lines = plaintext_str.splitlines()
    first_line = lines[0] if lines else ""
    control_word = lines[0].strip() if lines else ""

    print(f"L dla paczka.bin: {L} B")
    print(f"Pierwszy wiersz odszyfrowanego tekstu: {first_line}")

    # 3.2
    with open("klucz_prowadzacego.pem", "rb") as f:
        instructor_pubkey = serialization.load_pem_public_key(f.read())

    instructor_L = instructor_pubkey.key_size // 8

    response_text = f"{control_word}\n{GITHUB_LOGIN}\n".encode("utf-8")
    new_aes_key = os.urandom(32)
    new_nonce = os.urandom(12)

    new_enc_key = instructor_pubkey.encrypt(new_aes_key, oaep_padding)
    new_aesgcm = AESGCM(new_aes_key)
    new_ciphertext = new_aesgcm.encrypt(new_nonce, response_text, associated_data=None)

    odpowiedz_data = struct.pack(">H", instructor_L) + new_enc_key + new_nonce + new_ciphertext
    with open("odpowiedz.bin", "wb") as f:
        f.write(odpowiedz_data)

    print(f"L dla odpowiedz.bin: {instructor_L} B (plik odpowiedz.bin utworzony poprawnie)")

    # 3.3
    corrupted_data = bytearray(data)
    corrupted_data[-1] ^= 0x01
    corrupted_ciphertext = corrupted_data[2 + L + 12:]

    tamper_result = "ODRZUCONO"
    try:
        aesgcm.decrypt(nonce, bytes(corrupted_ciphertext), associated_data=None)
        tamper_result = "ZAAKCEPTOWANO (BŁĄD!)"
    except Exception:
        tamper_result = "ODRZUCONO (POPRAWNIE: błąd weryfikacji tagu)"

    print(f"Wynik modyfikacji paczka.bin: {tamper_result}")

    return L, instructor_L, first_line, tamper_result


if __name__ == "__main__":
    zadanie_1()
    zadanie_2()
    zadanie_3()
    print("\nKoniec")