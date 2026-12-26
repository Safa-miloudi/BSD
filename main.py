from ciphers.caesar import (
    encrypt as caesar_encrypt,
    decrypt as caesar_decrypt,
    brute_force
)

from ciphers.substitution import (
    encrypt as substitution_encrypt,
    decrypt as substitution_decrypt
)

from ciphers.transposition import (
    encrypt as transposition_encrypt,
    decrypt as transposition_decrypt
)

from ciphers.vigenere import (
    encrypt as vigenere_encrypt,
    decrypt as vigenere_decrypt
)

from crackers.vigenere_cracker import (
    recover_key,
    recover_key_improved,
    detect_key_length
)

from utils.text_normalizer import normalize_text

from ciphers import rsa_toy as rsa

from utils.hashing import (
    sha256_texte,
    sha256_fichier,
    comparer_fichiers,
    bruteforce_mot_de_passe
)

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


# ==========================================
# INPUT VALIDATION
# ==========================================

def to_letters(text):
    """Majuscules, sans accents, uniquement A-Z (TP1)."""
    return "".join(c for c in normalize_text(text) if c in ALPHABET)


def validate_message(message):

    if not message or any(letter not in ALPHABET for letter in message):

        raise ValueError(
            "Message must contain uppercase letters A-Z only."
        )


# ==========================================
# VIGENERE CRACKER
# ==========================================

def vigenere_cracker_interface():

    ciphertext = input("Enter ciphertext: ").strip()

    try:

        key_length = int(input("Enter key length: "))

        # Original TP method
        original_key = recover_key(ciphertext, key_length)

        original_plaintext = vigenere_decrypt(
            ciphertext, original_key
        )

        # Improved Chi-square method
        improved_key = recover_key_improved(
            ciphertext, key_length
        )

        improved_plaintext = vigenere_decrypt(
            ciphertext, improved_key
        )

        print("\n========== ORIGINAL TP METHOD ==========")

        print("Recovered key:", original_key)
        print("Decrypted message:", original_plaintext)

        print("\n========== IMPROVED CHI-SQUARE METHOD ==========")

        print("Recovered key:", improved_key)
        print("Decrypted message:", improved_plaintext)

    except ValueError as error:

        print("Error:", error)


# ==========================================
# AUTOMATIC KEY-LENGTH DETECTION
# ==========================================

def automatic_key_length_interface():

    ciphertext = input("Enter ciphertext: ").strip()

    try:

        result = detect_key_length(ciphertext, 2, 10)

        key_length = result["key_length"]
        key = result["key"]

        plaintext = vigenere_decrypt(ciphertext, key)

        print("\n========== AUTOMATIC KEY DETECTION ==========")

        print("Detected key length:", key_length)
        print("Recovered key:", key)
        print("Decrypted message:")
        print(plaintext)

        print("\n========== STATISTICAL ANALYSIS ==========")

        for candidate in result["candidates"]:

            print(
                f"Candidate length: {candidate['length']} | "
                f"Key: {candidate['key']} | "
                f"Reduced key: {candidate['reduced_key']} | "
                f"IC: {candidate['ic']:.5f}"
            )

        print("\nAnalysis completed.")

    except (ValueError, TypeError) as error:

        print("Error:", error)
# ==========================================
# TP3 : RSA (TOY VERSION)
# ==========================================

def show_suggestions(name, values, note=""):

    if not values:

        return

    shown = ", ".join(str(v) for v in values[:30])
    more = " ..." if len(values) > 30 else ""

    print(f"\nValid values for {name} {note}".rstrip())
    print(f"{shown}{more}")

    if len(values) > 30:

        print(f"({len(values)} possible values in total)")


def rsa_keys_interface():

    try:

        first = input("Enter prime p (leave empty to choose q first): ").strip()

        if first:

            p = int(first)
            show_suggestions("q", rsa.partenaires_valides(p))
            q = int(input("Enter prime q: "))

        else:

            q = int(input("Enter prime q: "))
            show_suggestions("p", rsa.partenaires_valides(q))
            p = int(input("Enter prime p: "))

        if rsa.est_premier(p) and rsa.est_premier(q) and p != q:

            phi_value = (p - 1) * (q - 1)
            show_suggestions("e", rsa.exposants_valides(phi_value, 30),
                             f"(phi = {phi_value}, first values)")

        e = int(input("Enter public exponent e: "))

        n, phi, d = rsa.generer_cles(p, q, e)

        print("\n========== RSA KEYS ==========")

        print(f"n = p x q = {n}")
        print(f"phi = (p-1)(q-1) = {phi}")
        print(f"d = {d}   (e x d mod phi = 1)")
        print(f"Public key : (n, e) = ({n}, {e})")
        print(f"Private key: (n, d) = ({n}, {d})")

    except (ValueError, TypeError) as error:

        print("Error:", error)


def rsa_crypt_interface():

    print("\n1. Encrypt")
    print("2. Decrypt")

    operation = input("Choose an operation: ").strip()

    if operation not in ["1", "2"]:

        print("Invalid operation.")
        return

    print("\n1. Word (A=0 ... Z=25, one number per letter)")
    print("2. Numbers")

    kind = input("Choose the content type: ").strip()

    if kind not in ["1", "2"]:

        print("Invalid content type.")
        return

    try:

        n = int(input("Enter n: "))

        if operation == "1":

            e = int(input("Enter public exponent e: "))

            if kind == "1":

                result = rsa.chiffrer_mot(input("Enter word: "), e, n)

            else:

                numbers = rsa.parser_nombres(input("Enter numbers: "))
                result = rsa.chiffrer_nombres(numbers, e, n)

            print("\nEncrypted:", " ".join(map(str, result)))

        else:

            d = int(input("Enter private exponent d: "))
            numbers = rsa.parser_nombres(
                input("Enter encrypted numbers: ")
            )

            if kind == "1":

                print("\nDecrypted word:", rsa.dechiffrer_mot(numbers, d, n))

            else:

                result = rsa.dechiffrer_nombres(numbers, d, n)
                print("\nDecrypted:", " ".join(map(str, result)))

    except (ValueError, TypeError) as error:

        print("Error:", error)


def rsa_break_interface():

    try:

        n = int(input("Enter n (public key): "))
        e = int(input("Enter e (public key): "))

        p, q, phi, d = rsa.retrouver_cle_privee(n, e)

        print("\n========== RSA BREAK ==========")

        print(f"n = {p} x {q}")
        print(f"phi = {phi}")
        print(f"d = {d}")

        text = input("\nEncrypted numbers (empty to skip): ").strip()

        if text:

            numbers = rsa.parser_nombres(text)
            print("Decrypted word:", rsa.dechiffrer_mot(numbers, d, n))

    except (ValueError, TypeError) as error:

        print("Error:", error)


# ==========================================
# TP3 : SHA-256
# ==========================================

def sha256_interface():

    print("\n1. Hash a text")
    print("2. Hash a file")
    print("3. Compare two files")

    operation = input("Choose an operation: ").strip()

    try:

        if operation == "1":

            print("SHA-256:", sha256_texte(input("Enter text: ")))

        elif operation == "2":

            path = input("Enter file path: ").strip().strip('"')
            print("SHA-256:", sha256_fichier(path))

        elif operation == "3":

            first = input("Enter first file path: ").strip().strip('"')
            second = input("Enter second file path: ").strip().strip('"')

            same, h1, h2 = comparer_fichiers(first, second)

            print("File 1:", h1)
            print("File 2:", h2)
            print("Result:", "identical" if same else "modified (different)")

        else:

            print("Invalid operation.")

    except OSError as error:

        print("Error:", error)


def password_bruteforce_interface():

    target = input("Enter the target SHA-256 hash: ").strip()

    print("Testing AAAA ... ZZZZ (456976 candidates)...")

    word = bruteforce_mot_de_passe(target)

    if word:

        print("Password found:", word)

    else:

        print("No 4-letter uppercase password matches this hash.")


# ==========================================
# MAIN INTERFACE
# ==========================================

def main():

    while True:

        print("\n========== CRYPTOBOX ==========")
        print("1. Caesar Cipher")
        print("2. Substitution Cipher")
        print("3. Columnar Transposition")
        print("4. Vigenere Cipher")
        print("5. Vigenere Cracker")
        print("6. Vigenere Automatic Key-Length Detection")
        print("7. RSA key generation")
        print("8. RSA encrypt / decrypt")
        print("9. RSA break (factor n)")
        print("10. SHA-256 (text, file, comparison)")
        print("11. SHA-256 password brute force")
        print("12. TP4: fingerprint investigation")
        print("0. Exit")

        choice = input("\nChoose a cipher: ").strip()

        if choice == "0":

            print("Goodbye!")
            break

        if choice not in [str(i) for i in range(1, 13)]:

            print("Invalid choice.")
            continue

        # ==================================
        # VIGENERE CRACKER
        # ==================================

        if choice == "5":

            vigenere_cracker_interface()
            continue

        # ==================================
        # AUTOMATIC KEY-LENGTH DETECTION
        # ==================================

        if choice == "6":

            automatic_key_length_interface()
            continue

        # ==================================
        # TP4 : FINGERPRINT INVESTIGATION
        # ==================================

        if choice == "12":

            # Imported here so TP1-TP3 still run without OpenCV
            from challenges.tp4_challenge import main as tp4_main

            tp4_main()
            continue

        # ==================================
        # TP3 : RSA AND SHA-256
        # ==================================

        tp3 = {
            "7": rsa_keys_interface,
            "8": rsa_crypt_interface,
            "9": rsa_break_interface,
            "10": sha256_interface,
            "11": password_bruteforce_interface,
        }

        if choice in tp3:

            tp3[choice]()
            continue

        # ==================================
        # ENCRYPTION / DECRYPTION MENU
        # ==================================

        print("\n1. Encrypt")
        print("2. Decrypt")

        if choice == "1":
            print("3. Caesar brute force")

        operation = input("Choose an operation: ").strip()

        if operation not in ["1", "2", "3"]:

            print("Invalid operation.")
            continue

        # ==================================
        # CAESAR BRUTE FORCE
        # ==================================

        if operation == "3":

            if choice != "1":

                print("Brute force is only available for Caesar.")
                continue

            message = to_letters(input("Enter ciphertext: "))

            try:

                validate_message(message)
                brute_force(message)

            except ValueError as error:

                print("Error:", error)

            continue

        # ==================================
        # GET MESSAGE
        # ==================================

        message = input("Enter your message: ").strip()

        try:

            # TP1: uppercase letters only
            # TP2: spaces, digits and punctuation are allowed

            if choice != "4":

                message = to_letters(message)
                validate_message(message)

            # ==================================
            # CAESAR
            # ==================================

            if choice == "1":

                key = int(input("Enter Caesar key: "))

                if operation == "1":

                    result = caesar_encrypt(message, key)

                else:

                    result = caesar_decrypt(message, key)

            # ==================================
            # SUBSTITUTION
            # ==================================

            elif choice == "2":

                key = input(
                    "Enter 26-letter substitution key: "
                ).strip()

                if operation == "1":

                    result = substitution_encrypt(message, key)

                else:

                    result = substitution_decrypt(message, key)

            # ==================================
            # COLUMNAR TRANSPOSITION
            # ==================================

            elif choice == "3":

                keyword = input(
                    "Enter transposition keyword: "
                ).strip()

                validate_message(keyword)

                if operation == "1":

                    result = transposition_encrypt(
                        message, keyword
                    )

                else:

                    result = transposition_decrypt(
                        message, keyword
                    )

            # ==================================
            # VIGENERE
            # ==================================

            elif choice == "4":

                key = input("Enter Vigenere key: ").strip()

                if operation == "1":

                    result = vigenere_encrypt(message, key)

                else:

                    result = vigenere_decrypt(message, key)

            print("\nResult:", result)

        except ValueError as error:

            print("Error:", error)


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":

    main()