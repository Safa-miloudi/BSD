import unittest
from ciphers.rsa_toy import *
from utils.hashing import *


class TestRSA(unittest.TestCase):
    def test_cles(self):
        self.assertEqual(generer_cles(5, 11, 3), (55, 40, 27))
        self.assertEqual(generer_cles(61, 53, 17)[0::2], (3233, 2753))

    def test_chiffrement(self):
        self.assertEqual(chiffrer_nombre(9, 3, 55), 14)
        self.assertEqual(dechiffrer_nombre(14, 27, 55), 9)
        self.assertEqual(chiffrer_nombre(65, 17, 3233), 2790)
        self.assertEqual(chiffrer_mot("BSD", 3, 55), [1, 2, 27])

    def test_aller_retour_mot(self):
        n, phi, d = generer_cles(61, 53, 17)
        self.assertEqual(dechiffrer_mot(chiffrer_mot("cryptée", 17, n), d, n), "CRYPTEE")

    def test_erreurs(self):
        with self.assertRaises(ValueError):
            generer_cles(2, 3, 3)       # n = 6 <= 25
        with self.assertRaises(ValueError):
            generer_cles(5, 11, 4)      # e non premier avec phi
        with self.assertRaises(ValueError):
            parser_nombres("12 abc")

    def test_validation_rsa(self):
        for args in [(4, 11, 3), (5, 9, 3), (5, 5, 3), (5, 11, 1), (5, 11, 40), (5, 11, 0)]:
            with self.assertRaises(ValueError, msg=args):
                generer_cles(*args)
        with self.assertRaises(TypeError):
            generer_cles(5.0, 11, 3)
        self.assertFalse(est_premier(1))
        self.assertTrue(est_premier(2))

    def test_casse_n_invalide(self):
        with self.assertRaises(ValueError):
            casser_rsa(29, 3, [1])      # n premier
        with self.assertRaises(ValueError):
            casser_rsa(100, 3, [1])     # 2 x 50 : 50 non premier

    def test_rapide_identique(self):
        for m, e, n in [(9, 3, 55), (65, 17, 3233), (7, 14087, 27331), (0, 5, 55)]:
            self.assertEqual(puissance_mod_rapide(m, e, n), puissance_mod(m, e, n))

    def test_nombres(self):
        self.assertEqual(chiffrer_nombres([9, 65], 17, 3233), [chiffrer_nombre(9, 17, 3233), 2790])
        n, phi, d = generer_cles(61, 53, 17)
        liste = [0, 1, 25, 100, 3232]
        self.assertEqual(dechiffrer_nombres(chiffrer_nombres(liste, 17, n), d, n), liste)
        with self.assertRaises(ValueError):
            chiffrer_nombre(n, 17, n)       # m >= n
        with self.assertRaises(ValueError):
            chiffrer_nombre(-1, 17, n)
        with self.assertRaises(ValueError):
            dechiffrer_nombre(n + 5, d, n)

    def test_texte_libre(self):
        n, phi, d = generer_cles(61, 53, 17)
        for txt in ["Bonjour 123 !", "@#$%^&*()", "é à ç œ €", "2026", "😀 ok", "a\nb\tc"]:
            self.assertEqual(dechiffrer_texte(chiffrer_texte(txt, 17, n), d, n), txt)
        with self.assertRaises(ValueError):
            chiffrer_texte("abc", 3, 55)    # n <= 255
        with self.assertRaises(ValueError):
            chiffrer_texte("", 17, n)

    def test_mot_ignore_non_lettres(self):
        self.assertEqual(chiffrer_mot("b-s d!", 3, 55), [1, 2, 27])
        with self.assertRaises(ValueError):
            chiffrer_mot("123 !!", 3, 55)

    def test_source_sans_pow(self):
        import re, inspect, ciphers.rsa_toy as m
        self.assertIsNone(re.search(r"(?<![\w.])pow\(", inspect.getsource(m)))

    def test_casse(self):
        n, phi, d = generer_cles(151, 181, 23)
        nombres = chiffrer_mot("HELLO", 23, n)
        self.assertEqual(casser_rsa(n, 23, nombres)["mot"], "HELLO")


class TestSHA(unittest.TestCase):
    def test_vecteurs(self):
        self.assertEqual(sha256_texte("abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertEqual(sha256_texte(""),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
        self.assertEqual(sha256_texte("BSD"),
            "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93")

    def test_fichiers(self):
        import tempfile, os
        with tempfile.TemporaryDirectory() as d:
            a, b, c = (os.path.join(d, x) for x in "abc")
            for p, s in ((a, b"abc"), (b, b"abc"), (c, b"abd")):
                with open(p, "wb") as f:
                    f.write(s)
            self.assertTrue(comparer_fichiers(a, b)[0])
            self.assertFalse(comparer_fichiers(a, c)[0])
            self.assertEqual(sha256_fichier(a), sha256_texte("abc"))

    def test_flux(self):
        import io
        self.assertEqual(sha256_flux(io.BytesIO(b"abc")), sha256_texte("abc"))

    def test_bruteforce(self):
        self.assertEqual(bruteforce_mot_de_passe(sha256_texte("AABC")), "AABC")
