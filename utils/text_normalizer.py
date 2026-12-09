import unicodedata


def normalize_text(text):
    """
    Normalize text for classical cryptographic algorithms.

    - Convert lowercase to uppercase.
    - Remove accents from letters.
    - Convert ligatures (Œ -> OE, Æ -> AE).
    - Preserve spaces, numbers, and punctuation.
    """

    if not isinstance(text, str):
        raise TypeError("Text must be a string.")

    # Handle ligatures before Unicode normalization
    text = text.replace("Œ", "OE").replace("œ", "oe")
    text = text.replace("Æ", "AE").replace("æ", "ae")

    # Convert to uppercase
    text = text.upper()

    # Remove accents
    normalized = unicodedata.normalize("NFD", text)

    result = "".join(
        char
        for char in normalized
        if unicodedata.category(char) != "Mn"
    )

    return result