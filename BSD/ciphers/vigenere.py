from utils.text_normalizer import normalize_text

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def validate_key(key):
    """Normalize and validate a Vigenere key."""

    if not isinstance(key, str):
        raise TypeError("Key must be a string.")

    key = normalize_text(key)

    if not key:
        raise ValueError("Key cannot be empty.")

    if any(letter not in ALPHABET for letter in key):
        raise ValueError(
            "Key must contain only alphabetic letters (A-Z)."
        )

    return key


def encrypt(message, key):
    """Encrypt a message using the Vigenere cipher."""

    message = normalize_text(message)
    key = validate_key(key)

    result = []
    key_position = 0

    for letter in message:

        if letter in ALPHABET:

            message_position = ALPHABET.index(letter)

            key_letter = key[key_position % len(key)]
            key_value = ALPHABET.index(key_letter)

            new_position = (message_position + key_value) % 26

            result.append(ALPHABET[new_position])

            key_position += 1

        else:
            result.append(letter)

    return "".join(result)


def decrypt(message, key):
    """Decrypt a message using the Vigenere cipher."""

    message = normalize_text(message)
    key = validate_key(key)

    result = []
    key_position = 0

    for letter in message:

        if letter in ALPHABET:

            message_position = ALPHABET.index(letter)

            key_letter = key[key_position % len(key)]
            key_value = ALPHABET.index(key_letter)

            new_position = (message_position - key_value) % 26

            result.append(ALPHABET[new_position])

            key_position += 1

        else:
            result.append(letter)

    return "".join(result)