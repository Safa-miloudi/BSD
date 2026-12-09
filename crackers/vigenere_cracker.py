from collections import Counter

from utils.text_normalizer import normalize_text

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


def clean_text(ciphertext):
    """Normalize text and retain only A-Z letters."""

    normalized = normalize_text(ciphertext)

    return "".join(
        char for char in normalized
        if char in ALPHABET
    )


def validate_key_length(ciphertext, key_length):
    """Validate the requested key length."""

    if not isinstance(key_length, int) or isinstance(key_length, bool):
        raise TypeError("Key length must be an integer.")

    if key_length <= 0:
        raise ValueError("Key length must be positive.")

    if len(ciphertext) < key_length:
        raise ValueError("Ciphertext is too short for this key length.")


# ==========================================
# ORIGINAL TP METHOD
# Most frequent letter assumed to be E
# ==========================================

def recover_key(ciphertext, key_length):

    letters = clean_text(ciphertext)

    validate_key_length(letters, key_length)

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

    validate_key_length(letters, key_length)

    key = ""

    for i in range(key_length):

        column = letters[i::key_length]

        frequencies = Counter(column)

        best_shift = 0
        best_score = float("inf")

        n = len(column)

        for shift in range(26):

            score = 0

            for p in range(26):

                expected = n * FRENCH_FREQUENCIES[p]

                encrypted_letter = ALPHABET[(p + shift) % 26]

                observed = frequencies[encrypted_letter]

                if expected > 0:
                    score += ((observed - expected) ** 2) / expected

            if score < best_score:
                best_score = score
                best_shift = shift

        key += ALPHABET[best_shift]

    return key

def calculate_ic(text):
    """Calculate the Index of Coincidence of a text."""

    n = len(text)

    if n < 2:
        return 0.0

    frequencies = Counter(text)

    numerator = sum(
        count * (count - 1)
        for count in frequencies.values()
    )

    return numerator / (n * (n - 1))


def average_column_ic(ciphertext, key_length):
    """Calculate the average IC of Vigenere columns."""

    letters = clean_text(ciphertext)

    validate_key_length(letters, key_length)

    columns = [
        letters[i::key_length]
        for i in range(key_length)
    ]

    return sum(
        calculate_ic(column)
        for column in columns
    ) / key_length
def rank_key_lengths(ciphertext, min_length=2, max_length=15):
    """
    Rank possible Vigenere key lengths using
    the average Index of Coincidence.
    """

    letters = clean_text(ciphertext)

    if not letters:
        raise ValueError("Ciphertext must contain letters.")

    if (
        not isinstance(min_length, int)
        or isinstance(min_length, bool)
        or not isinstance(max_length, int)
        or isinstance(max_length, bool)
    ):
        raise TypeError("Key-length limits must be integers.")

    if min_length <= 0 or max_length < min_length:
        raise ValueError("Invalid key-length range.")

    results = []

    for length in range(min_length, max_length + 1):

        if length > len(letters) // 2:
            continue

        ic = average_column_ic(letters, length)

        results.append({
            "length": length,
            "ic": ic
        })

    return sorted(
        results,
        key=lambda item: item["ic"],
        reverse=True
    )
def reduce_repeated_key(key):
    """Return the shortest repeating pattern of a key."""

    for length in range(1, len(key) + 1):

        if len(key) % length == 0:

            candidate = key[:length]

            if candidate * (len(key) // length) == key:
                return candidate

    return key
def detect_key_length(ciphertext, min_length=2, max_length=15):
    """
    Automatically estimate the Vigenere key length.

    Uses Index of Coincidence to rank candidates and
    repeated-key reduction to identify the shortest key.
    """

    candidates = rank_key_lengths(
        ciphertext,
        min_length,
        max_length
    )

    if not candidates:
        raise ValueError("No valid key-length candidates found.")

    best_ic = candidates[0]["ic"]

    # Keep candidates with an IC close to the highest score.
    plausible_candidates = [
        candidate
        for candidate in candidates
        if candidate["ic"] >= best_ic * 0.90
    ]

    recovered_keys = []

    for candidate in plausible_candidates:

        length = candidate["length"]

        key = recover_key_improved(ciphertext, length)

        reduced_key = reduce_repeated_key(key)

        recovered_keys.append({
            "length": length,
            "key": key,
            "reduced_key": reduced_key,
            "ic": candidate["ic"]
        })

    # Select the shortest recovered key.
    best = min(
        recovered_keys,
        key=lambda item: len(item["reduced_key"])
    )

    return {
        "key_length": len(best["reduced_key"]),
        "key": best["reduced_key"],
        "detected_from": best["length"],
        "candidates": recovered_keys
    }
# ==========================================
# KEY-LENGTH CANDIDATE TESTING
# ==========================================

def test_key_lengths(ciphertext, min_length=2, max_length=10):

    letters = clean_text(ciphertext)

    if not letters:
        raise ValueError("Ciphertext must contain letters.")

    if (
        not isinstance(min_length, int)
        or isinstance(min_length, bool)
        or not isinstance(max_length, int)
        or isinstance(max_length, bool)
    ):
        raise TypeError("Key-length limits must be integers.")

    if min_length <= 0 or max_length < min_length:
        raise ValueError("Invalid key-length range.")

    results = []

    for length in range(min_length, max_length + 1):

        if length > len(letters):
            continue

        key = recover_key_improved(letters, length)

        results.append({
            "length": length,
            "key": key
        })

    return results