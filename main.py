from caesar import encrypt as caesar_encrypt, decrypt as caesar_decrypt, brute_force
from substitution import encrypt as substitution_encrypt, decrypt as substitution_decrypt
from transposition import encrypt as transposition_encrypt, decrypt as transposition_decrypt


ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def validate_message(message):
    if not message or any(letter not in ALPHABET for letter in message):
        raise ValueError("Message must contain uppercase letters A-Z only.")


def main():

    while True:

        print("\n========== CRYPTOBOX ==========")
        print("1. Caesar Cipher")
        print("2. Substitution Cipher")
        print("3. Columnar Transposition")
        print("0. Exit")

        choice = input("\nChoose a cipher: ")

        if choice == "0":
            print("Goodbye!")
            break

        if choice not in ["1", "2", "3"]:
            print("Invalid choice.")
            continue

        print("\n1. Encrypt")
        print("2. Decrypt")
        print("3. Caesar brute force (Caesar only)")

        operation = input("Choose an operation: ")

        if operation not in ["1", "2", "3"]:
            print("Invalid operation.")
            continue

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

        message = input("Enter your message: ").strip()

        try:
            validate_message(message)

            if choice == "1":

                key = int(input("Enter Caesar key: "))

                if operation == "1":
                    result = caesar_encrypt(message, key)
                else:
                    result = caesar_decrypt(message, key)

            elif choice == "2":

                key = input("Enter 26-letter substitution key: ").strip()

                if operation == "1":
                    result = substitution_encrypt(message, key)
                else:
                    result = substitution_decrypt(message, key)

            else:

                keyword = input("Enter transposition keyword: ").strip()
                validate_message(keyword)

                if operation == "1":
                    result = transposition_encrypt(message, keyword)
                else:
                    result = transposition_decrypt(message, keyword)

            print("\nResult:", result)

        except ValueError as error:
            print("Error:", error)


if __name__ == "__main__":
    main()