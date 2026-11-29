import unittest

from ciphers.vigenere import encrypt, decrypt
from crackers.vigenere_cracker import recover_key


class TestVigenere(unittest.TestCase):

    def test_encrypt(self):
        self.assertEqual(
            encrypt("ATTAQUE A L'AUBE", "CLE"),
            "CEXCBYG L P'CFFG"
        )

    def test_decrypt(self):
        self.assertEqual(
            decrypt("CEXCBYG L P'CFFG", "CLE"),
            "ATTAQUE A L'AUBE"
        )

    def test_preserve_spaces_numbers_and_punctuation(self):
        self.assertEqual(
            encrypt("LA CLE, 14H", "TP"),
            "EP VAX, 14W"
        )


class TestVigenereCracker(unittest.TestCase):

    def test_recover_key(self):
        # Each column contains a repeated encrypted E.
        ciphertext = "HIJHIJHIJ"
        self.assertEqual(recover_key(ciphertext, 3), "DEF")


if __name__ == "__main__":
    unittest.main()