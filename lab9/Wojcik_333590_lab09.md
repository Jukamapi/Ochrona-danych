Większość wygenerowanych plików jest w pliki-dla-studentow/pki

### Zadanie 1
- **Wynik weryfikacji:** `serwer.crt: OK`
- **Issuer:** `CN = Lab9 CA Jukamapi`
- **Subject:** `CN = localhost`
- **SAN:** `DNS:localhost`
- **EKU:** `TLS Web Server Authentication`
- **Dlaczego CA:FALSE?** Rozszerzenie `CA:FALSE` uniemożliwia użycie certyfikatu serwera jako urzędu certyfikacji, co chroni łańcuch zaufania.

### Zadanie 2

| Próba curl                      | Wynik curl       | Kod wyjścia | Przyczyna                                                                   |
| :------------------------------ | :--------------- | :---------- | :-------------------------------------------------------------------------- |
| **Z zaufanym CA (`--cacert`)**  | Kod HTTP: `200`  | 0           | Sukces – CA zaufane, domena zgodna z SAN                                    |
| **Bez wskazania CA**            | `000` (błąd TLS) | 60          | Błąd: `unable to get local issuer certificate` (CA nieznane dla klienta)    |
| **Z CA, ale na IP `127.0.0.1`** | `000` (błąd TLS) | 60          | Błąd: `no alternative certificate subject name matches target IPv4 address` |

- **Wersja TLS:** `TLSv1.3` (Szyfr: `TLS_AES_256_GCM_SHA384`, `Verification: OK`)
- **Wpis z logu serwera:**
  `::1 [02/Dec/2026:11:55:53 +0000] "GET / HTTP/1.1" 200 TLSv1.3 klient="-" weryfikacja=NONE`
- **Co sprawdza klient poza podpisem?** Klient weryfikuje czy CA jest zaufany, ważność certyfikatu (`notBefore`/`notAfter`), zgodność nazwy hosta z rozszerzeniem SAN i poprawne przeznaczenie klucza.


### Zadanie 3
- **Weryfikacja certyfikatu klienta:** `klient.crt: OK`

| Próba curl                   | Wynik curl       | Kod wyjścia | Przyczyna                                                                   |
| :--------------------------- | :--------------- | :---------- | :-------------------------------------------------------------------------- |
| **Bez certyfikatu klienta**  | `000` (błąd TLS) | 56          | Handshake failure: `alert certificate required` (serwer wymaga certyfikatu) |
| **Z poprawnym certyfikatem** | Kod HTTP: `200`  | 0           | Sukces – tożsamość klienta potwierdzona przez lokalne CA                    |
| **Z certyfikatem obcego CA** | `000` (błąd TLS) | 56          | Handshake failure: `alert unknown ca` (certyfikat nieznany dla serwera)     |

- **Wpis z logu (sukces):**
  `::1 [02/Dec/2026:12:03:31 +0000] "GET / HTTP/1.1" 200 TLSv1.3 klient="student-Jukamapi" weryfikacja=SUCCESS`
- **Wpisy z logu (odrzucenia):**
  - Brak certyfikatu: `SSL Library Error: error:0A0000C7:...:peer did not return a certificate`
  - Obce CA: `Certificate Verification: Error (20): unable to get local issuer certificate [subject: CN=klient-obcy / issuer: CN=Obce CA (fikcyjne)]`
- **Uwierzytelnienie a autoryzacja:** Poprawny certyfikat jedynie uwierzytelnia klienta, ale nie decyduje o autoryzacji, serwer musi osobno sprawdzić, czy dana osoba posiada uprawnienia dostępu do danego zasobu.