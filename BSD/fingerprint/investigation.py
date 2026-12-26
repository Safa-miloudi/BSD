"""Enquête : comparaison avec tous les suspects, décision, déchiffrement."""

import re
from pathlib import Path

import cv2

from ciphers.vigenere import decrypt
from fingerprint.matcher import charger_image, verifier_dimensions, score, localiser

SEUIL = 0.60
DOSSIER = Path(__file__).resolve().parent / "images"
EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}


def classer_suspects(trace, dossier):
    """Score de chaque suspect, trié du plus haut au plus bas.

    Retourne (classement, erreurs). La clé est le nom du fichier.
    """
    dossier = Path(dossier)
    if not dossier.is_dir():
        raise FileNotFoundError(f"Dossier des suspects introuvable : {dossier}")
    fichiers = sorted(f for f in dossier.iterdir() if f.suffix.lower() in EXTENSIONS)
    if not fichiers:
        raise ValueError(f"Aucune image de suspect dans : {dossier}")

    classement, erreurs = [], []
    for fichier in fichiers:
        try:
            empreinte = charger_image(fichier)
            verifier_dimensions(trace, empreinte)
            classement.append((fichier.stem, float(score(trace, empreinte)), fichier))
        except ValueError as erreur:
            erreurs.append(str(erreur))
    classement.sort(key=lambda ligne: (-ligne[1], ligne[0]))
    return classement, erreurs


def decider(classement, seuil=SEUIL):
    """Toutes les clés dont le score dépasse strictement le seuil."""
    return [cle for cle, valeur, _ in classement if valeur > seuil]


def extraire_code(texte):
    trouve = re.search(r"LE\s+CODE\s+EST\s+([A-Z0-9]+)", texte)
    return trouve.group(1) if trouve else None


def enqueter(chemin_trace, dossier, message):
    """Enquête complète. Verdict : COUPABLE, INCONNU, AMBIGU ou INCOMPLET."""
    trace = charger_image(chemin_trace)
    classement, erreurs = classer_suspects(trace, dossier)
    suspects = decider(classement)
    resultat = {"classement": classement, "erreurs": erreurs, "suspects": suspects,
                "coupable": None, "texte": None, "reponse": None}

    if len(suspects) > 1:
        resultat["verdict"] = "AMBIGU"          # aucun choix arbitraire
    elif suspects:
        resultat["verdict"] = "COUPABLE"
        resultat["coupable"] = suspects[0]
        resultat["texte"] = decrypt(message, suspects[0])
        resultat["reponse"] = extraire_code(resultat["texte"])
    elif erreurs:
        resultat["verdict"] = "INCOMPLET"       # des suspects n'ont pas été testés
    else:
        resultat["verdict"] = "INCONNU"
        resultat["reponse"] = "INCONNU"
    return resultat


def dessiner(empreinte, info):
    """Image couleur (BGR) de l'empreinte avec la zone trouvée."""
    image = cv2.cvtColor(empreinte, cv2.COLOR_GRAY2BGR)
    marge = 50
    image = cv2.copyMakeBorder(image, marge, marge, marge, marge,
                               cv2.BORDER_CONSTANT, value=(255, 255, 255))
    x, y, l, h = info["fenetre"]
    cv2.polylines(image, [info["contour"] + marge], True, (255, 120, 0), 2)
    cv2.rectangle(image, (x + marge, y + marge), (x + l + marge, y + h + marge),
                  (0, 0, 255), 3)
    legendes = [(f"Rouge : zone comparee  score={info['score']:.4f}", (0, 0, 255), 22),
                (f"Bleu : cadre de la trace  rotation={info['angle']:+d} deg", (255, 120, 0), 44)]
    for texte, couleur, ligne in legendes:
        cv2.putText(image, texte, (10, ligne), cv2.FONT_HERSHEY_SIMPLEX,
                    0.55, couleur, 1, cv2.LINE_AA)
    return image


def annoter(chemin_trace, chemin_empreinte, sortie):
    """Dessine sur l'empreinte la zone où la trace a été prise (bonus)."""
    trace = charger_image(chemin_trace)
    empreinte = charger_image(chemin_empreinte)
    verifier_dimensions(trace, empreinte)
    info = localiser(trace, empreinte)

    image = dessiner(empreinte, info)

    sortie = Path(sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(sortie), image):
        raise OSError(f"Écriture impossible : {sortie}")
    return info
