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
    test_key_lengths
)


ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


# ==========================================
# INPUT VALIDATION
# ==========================================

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

        candidates = test_key_lengths(ciphertext, 2, 10)

        print("\n========== AUTOMATIC KEY-LENGTH ANALYSIS ==========")

        for candidate in candidates:

            length = candidate["length"]
            key = candidate["key"]

            plaintext = vigenere_decrypt(ciphertext, key)

            print("\n--------------------------------")
            print("Key length:", length)
            print("Recovered key:", key)
            print("Decrypted message:", plaintext)

        print("\n================================")
        print("Analysis completed.")

    except ValueError as error:

        print("Error:", error)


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
        print("0. Exit")

        choice = input("\nChoose a cipher: ").strip()

        if choice == "0":

            print("Goodbye!")
            break

        if choice not in ["1", "2", "3", "4", "5", "6"]:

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

            message = input("Enter ciphertext: ").strip()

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