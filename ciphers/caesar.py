ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def encrypt(message, k):
    result = ""

    for letter in message:
        position = ALPHABET.index(letter)
        new_position = (position + k) % 26
        result += ALPHABET[new_position]

    return result


def decrypt(message, k):
    return encrypt(message, -k)


def brute_force(message):
    for k in range(1, 26):
        decrypted = decrypt(message, k)
        print(f"Key {k}: {decrypted}")


if __name__ == "__main__":
    message = "BONJOUR"

    encrypted = encrypt(message, 3)
    print("Encrypted:", encrypted)

    decrypted = decrypt(encrypted, 3)
    print("Decrypted:", decrypted)

    print("\nBrute force:")
    brute_force(encrypted)