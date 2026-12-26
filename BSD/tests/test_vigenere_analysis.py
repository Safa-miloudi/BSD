import unittest

from crackers.vigenere_cracker import (
    calculate_ic,
    average_column_ic,
    rank_key_lengths,
    reduce_repeated_key,
    detect_key_length
)
from ciphers.vigenere import encrypt, decrypt


class TestIndexOfCoincidence(unittest.TestCase):

    def test_calculate_ic(self):
        # A: 2 occurrences, B: 2 occurrences
        self.assertAlmostEqual(calculate_ic("AABB"), 1 / 3)

    def test_calculate_ic_short_text(self):
        self.assertEqual(calculate_ic("A"), 0.0)

    def test_average_column_ic(self):
        self.assertEqual(average_column_ic("AABB", 2), 0.0)

    def test_rank_key_lengths(self):
        results = rank_key_lengths("ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 4, 2, 5)

        self.assertTrue(len(results) > 0)
        self.assertIn("length", results[0])
        self.assertIn("ic", results[0])


class TestRepeatedKeyReduction(unittest.TestCase):

    def test_reduce_repeated_key(self):
        self.assertEqual(reduce_repeated_key("ABCJABCJ"), "ABCJ")

    def test_non_repeated_key(self):
        self.assertEqual(reduce_repeated_key("LEMON"), "LEMON")

    def test_single_letter_key(self):
        self.assertEqual(reduce_repeated_key("A"), "A")


class TestAutomaticKeyDetection(unittest.TestCase):

    def test_empty_ciphertext(self):
        with self.assertRaises(ValueError):
            detect_key_length("", 2, 10)

    def test_invalid_key_length_range(self):
        with self.assertRaises(ValueError):
            detect_key_length("SOME CIPHERTEXT", 5, 2)
    def test_detect_real_key(self):

        plaintext = (
            "LE CRYPTAGE EST UNE TECHNIQUE IMPORTANTE "
            "POUR PROTEGER LES INFORMATIONS. "
            "LES MATHEMATIQUES ET LES STATISTIQUES "
            "PERMETTENT D ANALYSER LES MESSAGES. "
            "LA FREQUENCE DES LETTRES AIDE A RETROUVER "
            "UNE CLE DE CHIFFREMENT."
        ) * 20

        key = "ABCJ"

        ciphertext = encrypt(plaintext, key)

        result = detect_key_length(ciphertext, 2, 10)

        self.assertEqual(result["key"], key)
        self.assertEqual(result["key_length"], len(key))

        recovered_plaintext = decrypt(ciphertext, result["key"])

        self.assertEqual(recovered_plaintext, plaintext)


if __name__ == "__main__":
    unittest.main()