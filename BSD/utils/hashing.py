"""Empreintes SHA-256 (TP3 partie B) avec hashlib, comme demande."""

import hashlib
import itertools
import string

CHUNK = 65536


def sha256_texte(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def sha256_octets(donnees):
    return hashlib.sha256(donnees).hexdigest()


def sha256_flux(flux):
    """Empreinte d'un objet fichier deja ouvert en binaire (lecture par blocs)."""
    h = hashlib.sha256()
    for bloc in iter(lambda: flux.read(CHUNK), b""):
        h.update(bloc)
    return h.hexdigest()


def sha256_fichier(chemin):
    """Lit le fichier par blocs (marche aussi pour les gros fichiers)."""
    with open(chemin, "rb") as f:
        return sha256_flux(f)


def comparer_empreintes(h1, h2):
    return h1.strip().lower() == h2.strip().lower()


def comparer_fichiers(chemin1, chemin2):
    """Retourne (identiques, hash1, hash2)."""
    a, b = sha256_fichier(chemin1), sha256_fichier(chemin2)
    return a == b, a, b


def bruteforce_mot_de_passe(empreinte, longueur=4, alphabet=string.ascii_uppercase):
    """Essaie AAAA, AAAB ... ZZZZ ; retourne le mot ou None."""
    cible = empreinte.strip().lower()
    for combo in itertools.product(alphabet, repeat=longueur):
        mot = "".join(combo)
        if sha256_texte(mot) == cible:
            return mot
    return None
