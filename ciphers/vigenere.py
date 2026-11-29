ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def encrypt(message, key):

    result = ""
    key_position = 0

    for letter in message:

        if letter in ALPHABET:

            message_position = ALPHABET.index(letter)

            key_letter = key[key_position % len(key)]
            key_value = ALPHABET.index(key_letter)

            new_position = (message_position + key_value) % 26

            result += ALPHABET[new_position]

            key_position += 1

        else:
            result += letter

    return result


def decrypt(message, key):

    result = ""
    key_position = 0

    for letter in message:

        if letter in ALPHABET:

            message_position = ALPHABET.index(letter)

            key_letter = key[key_position % len(key)]
            key_value = ALPHABET.index(key_letter)

            new_position = (message_position - key_value) % 26

            result += ALPHABET[new_position]

            key_position += 1

        else:
            result += letter

    return result