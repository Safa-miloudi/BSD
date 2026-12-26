import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np

from challenges.tp4_challenge import MESSAGE
from ciphers.vigenere import encrypt
from fingerprint import carnet
from fingerprint.investigation import (DOSSIER, SEUIL, classer_suspects, decider,
                                       enqueter, extraire_code)
from fingerprint.matcher import charger_image, localiser, score, verifier_dimensions


def bruit(graine, forme=(400, 400)):
    image = np.random.default_rng(graine).integers(0, 256, forme, dtype=np.uint8)
    return cv2.GaussianBlur(image, (9, 9), 2)


class TestChargement(unittest.TestCase):

    def test_trace_en_niveaux_de_gris(self):
        self.assertEqual(charger_image(DOSSIER / "trace.png").shape, (300, 300))

    def test_image_absente(self):
        with self.assertRaises(FileNotFoundError):
            charger_image(DOSSIER / "absente.png")

    def test_image_invalide(self):
        with tempfile.TemporaryDirectory() as dossier:
            faux = Path(dossier) / "faux.png"
            faux.write_text("ceci n'est pas une image")
            with self.assertRaises(ValueError):
                charger_image(faux)

    def test_dimensions_incompatibles(self):
        with self.assertRaises(ValueError):
            verifier_dimensions(bruit(1), bruit(2, (80, 80)))


class TestCasLimites(unittest.TestCase):

    def test_images_refusees(self):
        for trace in (np.full((300, 300), 128, np.uint8), np.zeros((1, 1), np.uint8)):
            with self.assertRaises(ValueError):
                verifier_dimensions(trace, bruit(1))

    def test_carnet_corrompu(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "carnet.json").write_text("{abime", encoding="utf-8")
            self.assertEqual(carnet.descriptions(Path(d)), {})

    def test_mode_360_retrouve_le_coupable(self):
        trace = charger_image(DOSSIER / "trace.png")
        empreinte = charger_image(DOSSIER / "suspects" / "CORIANDRE.png")
        info = localiser(trace, empreinte, range(-180, 180, 3))
        self.assertEqual(info["angle"], -36)


class TestScore(unittest.TestCase):

    def test_morceau_de_la_meme_image(self):
        empreinte = bruit(1)
        self.assertGreater(score(empreinte[50:350, 50:350], empreinte), 0.95)

    def test_image_differente(self):
        self.assertLess(score(bruit(1)[50:350, 50:350], bruit(2)), SEUIL)

    def test_localiser_donne_le_meme_score(self):
        trace = charger_image(DOSSIER / "trace.png")
        empreinte = charger_image(DOSSIER / "suspects" / "CORIANDRE.png")
        self.assertAlmostEqual(localiser(trace, empreinte)["score"],
                               float(score(trace, empreinte)), places=6)


class TestDecision(unittest.TestCase):

    def test_seuil_strict(self):
        classement = [("A", 0.61, None), ("B", 0.60, None), ("C", 0.2, None)]
        self.assertEqual(decider(classement), ["A"])

    def test_extraction_du_code(self):
        self.assertEqual(extraire_code("LE CODE EST CROISSANT."), "CROISSANT")
        self.assertIsNone(extraire_code("RIEN ICI"))

    def test_inconnu_et_ambigu(self):
        empreinte = bruit(1)
        with tempfile.TemporaryDirectory() as dossier:
            racine = Path(dossier)
            suspects = racine / "suspects"
            suspects.mkdir()
            cv2.imwrite(str(racine / "trace.png"), empreinte[50:350, 50:350])
            cv2.imwrite(str(suspects / "AUTRE.png"), bruit(2))

            r = enqueter(racine / "trace.png", suspects, MESSAGE)
            self.assertEqual((r["verdict"], r["reponse"], r["texte"]),
                             ("INCONNU", "INCONNU", None))

            cv2.imwrite(str(suspects / "UN.png"), empreinte)
            cv2.imwrite(str(suspects / "DEUX.png"), empreinte)
            r = enqueter(racine / "trace.png", suspects, MESSAGE)
            self.assertEqual(r["verdict"], "AMBIGU")
            self.assertIsNone(r["texte"])

    def test_dossier_vide(self):
        with tempfile.TemporaryDirectory() as dossier:
            with self.assertRaises(ValueError):
                classer_suspects(bruit(1), dossier)


class TestCarnet(unittest.TestCase):

    def test_ajout_refus_et_suppression(self):
        octets = cv2.imencode(".png", bruit(3))[1].tobytes()
        with tempfile.TemporaryDirectory() as d:
            dossier = Path(d)
            self.assertEqual(carnet.ajouter(octets, "essai", "test", dossier), "ESSAI")
            self.assertIn("ESSAI", carnet.base(dossier))
            for cle in ("ESSAI", "CORIANDRE", "../X"):
                with self.assertRaises(ValueError):
                    carnet.ajouter(octets, cle, "", dossier)
            carnet.supprimer("ESSAI", dossier)
            self.assertNotIn("ESSAI", carnet.base(dossier))


class TestEnqueteGroupe33(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.r = enqueter(DOSSIER / "trace.png", DOSSIER / "suspects", MESSAGE)

    def test_tous_les_suspects_sont_compares(self):
        self.assertEqual(len(self.r["classement"]), 49)
        self.assertEqual(self.r["erreurs"], [])

    def test_coupable(self):
        self.assertEqual(self.r["suspects"], ["CORIANDRE"])

    def test_dechiffrement(self):
        self.assertEqual(self.r["reponse"], "CROISSANT")
        self.assertIn("VOUS AVEZ EU DU FLAIR", self.r["texte"])
        self.assertEqual(encrypt(self.r["texte"], "CORIANDRE"), MESSAGE)


if __name__ == "__main__":
    unittest.main()
