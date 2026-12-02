Nie przesyłałem na githuba klucza prywatnego, ale nie jestem pewien czy ma to jakiekolwiek znaczenie biorąc pod uwagę to że jest on dla każdego taki sam na tych laboratoriach.

Kod jest w pliki-dla-studentów/lab8.py

### Zadanie 1
* **Czynniki pierwsze modułu:** $p = 1048601$, $q = 1398107$
* **Klucz prywatny:** $d = 1396416556673$
* **Czas faktoryzacji:** $0.115405\text{ s}$
* **Odszyfrowany tekst:** `Klucz RSA o długości 41 bitów rozkładasz na czynniki w ułamku sekundy. Bezpieczne RSA ma co najmniej 2048 bitów.  `
* **Odpowiedź teoretyczna:** Dzielenie próbne ma złożoność $O(\sqrt{n})$, co oznacza, że dla klucza 2048-bitowego trzeba by sprawdzić ok. $2^{1024}$ liczb pierwszych, co jest praktycznie niemożliwe do wykonania w normalnym czasie.


### Zadanie 2
* **Weryfikacja dokumentów:**
  * `faktura.txt`: **BŁĄD**
  * `protokol.txt`: **OK**
  * `regulamin.txt`: **BŁĄD**
  * `umowa.txt`: **OK**
* **Weryfikacja własnego podpisu (`podpis.txt`):** **OK**
* **Weryfikacja zmodyfikowanego pliku (po zmianie 1 bajtu):** **BŁĄD**
* **Odpowiedź teoretyczna:** Poprawny podpis kryptograficzny potwierdza tylko integralność treśc, ale nie potwierdza tożsamości nadawcy, jeśli klucz publiczny nie był uwierzytelniony w zaufany sposób.


### Zadanie 3
* **Wartość L dla `paczka.bin`:** $256\text{ B}$ (moduł RSA 2048 bitów)
* **Wartość L dla `odpowiedz.bin`:** $384\text{ B}$ (moduł RSA 3072 bity prowadzącego)
* **Pierwszy wiersz odszyfrowanego tekstu:** `Gratulacje, paczka odszyfrowana poprawnie.`
* **Wynik testu modyfikacji:** Odszyfrowanie jest odrzucone z powodu błędu weryfikacji tagu uwierzytelniającego.
* **Odpowiedź teoretyczna:** Pliki są szyfrowane algorytmem symetrycznym AES ze względu na jego znacznie większą szybkość i brak limitu rozmiaru danych. Asymetrycznym RSA szyfrujemy krótki, 256-bitowy klucz AES, aby móc bezpiecznie dostarczyć klucz symetryczny odbiorcy.