import unittest

from ciphers.caesar import encrypt as caesar_encrypt, decrypt as caesar_decrypt
from ciphers.substitution import encrypt as substitution_encrypt, decrypt as substitution_decrypt
from ciphers.transposition import encrypt as transposition_encrypt, decrypt as transposition_decrypt


class TestCaesar(unittest.TestCase):

    def test_encrypt(self):
        self.assertEqual(caesar_encrypt("BONJOUR", 3), "ERQMRXU")

    def test_decrypt(self):
        self.assertEqual(caesar_decrypt("ERQMRXU", 3), "BONJOUR")


class TestSubstitution(unittest.TestCase):

    def test_encrypt(self):
        key = "QWERTYUIOPASDFGHJKLZXCVBNM"
        self.assertEqual(substitution_encrypt("ATTAQUE", key), "QZZQJXT")

    def test_decrypt(self):
        key = "QWERTYUIOPASDFGHJKLZXCVBNM"
        self.assertEqual(substitution_decrypt("QZZQJXT", key), "ATTAQUE")


class TestTransposition(unittest.TestCase):

    def test_encrypt(self):
        self.assertEqual(
            transposition_encrypt("RENDEZVOUSAMIDI", "PORTE"),
            "ESIEVMRZANOIDUD"
        )

    def test_decrypt(self):
        self.assertEqual(
            transposition_decrypt("ESIEVMRZANOIDUD", "PORTE"),
            "RENDEZVOUSAMIDI"
        )


if __name__ == "__main__":
    unittest.main()