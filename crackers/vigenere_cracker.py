from collections import Counter

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# Approximate French letter frequencies
FRENCH_FREQUENCIES = [
    0.07636, 0.00901, 0.03260, 0.03669, 0.14715,
    0.01066, 0.00866, 0.00737, 0.07529, 0.00613,
    0.00049, 0.05456, 0.02968, 0.07095, 0.05796,
    0.02521, 0.01362, 0.06693, 0.07948, 0.07244,
    0.06311, 0.01838, 0.00074, 0.00427, 0.00128,
    0.00326
]


# ==========================================
# TEXT CLEANING
# ==========================================

def clean_text(ciphertext):

    return "".join(
        char for char in ciphertext.upper()
        if char in ALPHABET
    )


# ==========================================
# ORIGINAL TP METHOD
# Most frequent letter assumed to be E
# ==========================================

def recover_key(ciphertext, key_length):

    letters = clean_text(ciphertext)

    if key_length <= 0:
        raise ValueError("Key length must be positive.")

    if len(letters) < key_length:
        raise ValueError("Ciphertext is too short.")

    key = ""

    for i in range(key_length):

        column = letters[i::key_length]

        frequency = Counter(column)

        most_frequent = frequency.most_common(1)[0][0]

        encrypted_value = ALPHABET.index(most_frequent)

        shift = (encrypted_value - 4) % 26

        key += ALPHABET[shift]

    return key


# ==========================================
# IMPROVED METHOD
# Chi-square frequency analysis
# ==========================================

def recover_key_improved(ciphertext, key_length):

    letters = clean_text(ciphertext)

    if key_length <= 0:
        raise ValueError("Key length must be positive.")

    if len(letters) < key_length:
        raise ValueError("Ciphertext is too short.")

    key = ""

    for i in range(key_length):

        column = letters[i::key_length]

        best_shift = 0
        best_score = float("inf")

        n = len(column)

        for shift in range(26):

            score = 0

            for p in range(26):

                expected = n * FRENCH_FREQUENCIES[p]

                encrypted_letter = ALPHABET[(p + shift) % 26]

                observed = column.count(encrypted_letter)

                if expected > 0:

                    score += (
                        (observed - expected) ** 2
                    ) / expected

            if score < best_score:

                best_score = score
                best_shift = shift

        key += ALPHABET[best_shift]

    return key


# ==========================================
# AUTOMATIC KEY-LENGTH TESTING
# Tests lengths from 2 to 10
# ==========================================

def test_key_lengths(ciphertext, min_length=2, max_length=10):

    letters = clean_text(ciphertext)

    if not letters:
        raise ValueError("Ciphertext must contain letters.")

    if min_length <= 0 or max_length < min_length:
        raise ValueError("Invalid key-length range.")

    results = []

    for length in range(min_length, max_length + 1):

        if length > len(letters):
            continue

        key = recover_key_improved(ciphertext, length)

        results.append({
            "length": length,
            "key": key
        })

    return results