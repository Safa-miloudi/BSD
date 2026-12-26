ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def validate_key(key):
    if len(key) != 26 or set(key) != set(ALPHABET):
        raise ValueError("Invalid key: must contain all 26 letters exactly once.")


def encrypt(message, key):
    validate_key(key)

    result = ""

    for letter in message:
        position = ALPHABET.index(letter)
        result += key[position]

    return result


def decrypt(message, key):
    validate_key(key)

    result = ""

    for letter in message:
        position = key.index(letter)
        result += ALPHABET[position]

    return result


if __name__ == "__main__":

    key = "QWERTYUIOPASDFGHJKLZXCVBNM"
    message = "ATTAQUE"

    encrypted = encrypt(message, key)
    print("Encrypted:", encrypted)

    decrypted = decrypt(encrypted, key)
    print("Decrypted:", decrypted)