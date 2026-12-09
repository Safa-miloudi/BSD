import unittest

from utils.text_normalizer import normalize_text


class TestTextNormalizer(unittest.TestCase):

    def test_lowercase(self):
        self.assertEqual(normalize_text("bonjour"), "BONJOUR")

    def test_accents(self):
        self.assertEqual(normalize_text("Éléphant"), "ELEPHANT")

    def test_french_characters(self):
        self.assertEqual(normalize_text("Ça va ?"), "CA VA ?")

    def test_ligatures(self):
        self.assertEqual(normalize_text("Cœur et Æther"), "COEUR ET AETHER")

    def test_preserve_punctuation_and_numbers(self):
        self.assertEqual(normalize_text("Déjà 14h !"), "DEJA 14H !")

    def test_empty_string(self):
        self.assertEqual(normalize_text(""), "")

    def test_invalid_input(self):
        with self.assertRaises(TypeError):
            normalize_text(123)


if __name__ == "__main__":
    unittest.main()