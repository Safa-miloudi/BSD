"""Chargement des images et score de ressemblance (algorithme de l'enseignant)."""

from pathlib import Path

import cv2
import numpy as np


def charger_image(chemin):
    """Charge une image en niveaux de gris, avec des erreurs explicites."""
    chemin = Path(chemin)
    if not chemin.is_file():
        raise FileNotFoundError(f"Image introuvable : {chemin}")
    image = cv2.imread(str(chemin), 0)
    if image is None:
        raise ValueError(f"Fichier image illisible ou invalide : {chemin}")
    return image


def verifier_dimensions(trace, empreinte):
    """Le gabarit (centre de la trace réduite) doit tenir dans l'empreinte réduite.

    On signale le problème sans jamais modifier l'algorithme.
    """
    if min(trace.shape) < 8 or min(empreinte.shape) < 8:
        raise ValueError("Image trop petite (8 pixels minimum par côté).")
    # Sans contraste, TM_CCOEFF_NORMED peut renvoyer 1.0 : faux coupable assuré.
    th, tw = trace.shape
    if trace[th//4:3*th//4, tw//4:3*tw//4].std() < 1 or empreinte.std() < 1:
        raise ValueError("Image sans contraste (uniforme) : comparaison impossible.")
    h, w = cv2.resize(trace, None, fx=0.5, fy=0.5).shape
    H, W = cv2.resize(empreinte, None, fx=0.5, fy=0.5).shape
    gh, gw = 3 * h // 4 - h // 4, 3 * w // 4 - w // 4
    if gh < 1 or gw < 1 or gh > H or gw > W:
        raise ValueError(
            f"Dimensions incompatibles : gabarit {gw}x{gh}, empreinte réduite {W}x{H}."
        )


# --- Code de l'enseignant, reproduit à l'identique -------------------------
def score(trace, empreinte):
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur = -1
    for angle in range(-60, 61, 3):
        M = cv2.getRotationMatrix2D((w/2, h/2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h),
                           borderMode=cv2.BORDER_REPLICATE)
        centre = r[h//4:3*h//4, w//4:3*w//4]
        res = cv2.matchTemplate(e, centre,
                                cv2.TM_CCOEFF_NORMED)
        meilleur = max(meilleur, res.max())
    return meilleur
# ---------------------------------------------------------------------------


def localiser(trace, empreinte, angles=range(-60, 61, 3)):
    """Même boucle que score(), en mémorisant aussi l'angle et la position.

    Sert uniquement à l'annotation (bonus). Les coordonnées retournées sont
    exprimées dans l'empreinte en taille réelle.
    """
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur, position, meilleur_angle = -1, (0, 0), 0
    for angle in angles:
        M = cv2.getRotationMatrix2D((w/2, h/2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h//4:3*h//4, w//4:3*w//4]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        _, maxi, _, loc = cv2.minMaxLoc(res)
        if maxi > meilleur:
            meilleur, position, meilleur_angle = maxi, loc, angle

    # Facteurs réels de retour à la taille d'origine
    sx, sy = empreinte.shape[1] / e.shape[1], empreinte.shape[0] / e.shape[0]
    x, y = position
    fenetre = (round(x * sx), round(y * sy),
               round((3*w//4 - w//4) * sx), round((3*h//4 - h//4) * sy))

    # Contour de la trace entière : rotation, puis translation vers la fenêtre
    M = cv2.getRotationMatrix2D((w/2, h/2), meilleur_angle, 1)
    coins = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype=float)
    coins = coins @ M[:, :2].T + M[:, 2]
    coins = (coins + [x - w//4, y - h//4]) * [sx, sy]

    return {"score": float(meilleur), "angle": meilleur_angle,
            "fenetre": fenetre, "contour": coins.round().astype(int)}
