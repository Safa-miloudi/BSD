"""Carnet personnel : empreintes ajoutées depuis l'interface (séparées des 49 du TP)."""

import json

import cv2
import numpy as np

from ciphers.vigenere import validate_key
from fingerprint.investigation import DOSSIER

CARNET = DOSSIER / "carnet"
SUSPECTS = DOSSIER / "suspects"


def decoder(octets):
    image = cv2.imdecode(np.frombuffer(octets, np.uint8), 0) if octets else None
    if image is None:
        raise ValueError("Fichier image illisible ou invalide.")
    return image


def descriptions(dossier=CARNET):
    fichier = dossier / "carnet.json"
    try:
        donnees = json.loads(fichier.read_text(encoding="utf-8"))
    except (OSError, ValueError):          # absent, illisible ou corrompu
        return {}
    return donnees if isinstance(donnees, dict) else {}


def _ecrire(donnees, dossier):
    fichier = dossier / "carnet.json"
    if fichier.is_file() and not descriptions(dossier):
        if fichier.read_bytes().strip() != b"{}":   # garder une copie du fichier abîmé
            fichier.replace(dossier / "carnet.json.bak")
    (dossier / "carnet.json").write_text(
        json.dumps(donnees, ensure_ascii=False, indent=2), encoding="utf-8")


def base(dossier=CARNET):
    """Toutes les empreintes connues : {clé: chemin}."""
    return {f.stem: f for d in (SUSPECTS, dossier) for f in sorted(d.glob("*.png"))}


def ajouter(octets, cle, description="", dossier=CARNET):
    cle = validate_key(cle)                     # lettres seules : sûr comme nom de fichier
    if cle in base(dossier):
        raise ValueError(f"La clé {cle} existe déjà.")
    image = decoder(octets)
    dossier.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(dossier / f"{cle}.png"), image):
        raise OSError("Impossible d'enregistrer l'image.")
    _ecrire({**descriptions(dossier), cle: description.strip()}, dossier)
    return cle


def supprimer(cle, dossier=CARNET):
    cle = validate_key(cle)
    (dossier / f"{cle}.png").unlink(missing_ok=True)
    _ecrire({k: v for k, v in descriptions(dossier).items() if k != cle}, dossier)
