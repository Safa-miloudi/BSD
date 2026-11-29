def column_order(keyword):
    return sorted(range(len(keyword)), key=lambda i: (keyword[i], i))


def encrypt(message, keyword):
    cols = len(keyword)

    # Add X padding if necessary
    padding = (-len(message)) % cols
    message += "X" * padding

    # Write the message into rows
    rows = [
        message[i:i + cols]
        for i in range(0, len(message), cols)
    ]

    # Read columns in alphabetical keyword order
    order = column_order(keyword)

    result = ""

    for col in order:
        for row in rows:
            result += row[col]

    return result


def decrypt(ciphertext, keyword):
    cols = len(keyword)

    if len(ciphertext) % cols != 0:
        raise ValueError("Invalid ciphertext length.")

    rows_count = len(ciphertext) // cols

    order = column_order(keyword)

    # Reconstruct the original columns
    columns = [""] * cols
    position = 0

    for col in order:
        columns[col] = ciphertext[position:position + rows_count]
        position += rows_count

    # Read reconstructed rows
    result = ""

    for row in range(rows_count):
        for col in range(cols):
            result += columns[col][row]

    return result


if __name__ == "__main__":

    message = "RENDEZVOUSAMIDI"
    keyword = "PORTE"

    encrypted = encrypt(message, keyword)
    print("Encrypted:", encrypted)

    decrypted = decrypt(encrypted, keyword)
    print("Decrypted:", decrypted)