"""TP4 - enquête du groupe 33. Lancer : python -m challenges.tp4_challenge"""

from pathlib import Path

from fingerprint.investigation import SEUIL, DOSSIER, enqueter, annoter

MESSAGE = """XCLA AIHQ IW RL NLNLI. HQADIGR TLI NS JCJRW
RMV RVRA RWV GJOEOE. YH TSFS VAT PUFMUGRVT."""

CARNET = {"SAFRAN": 2, "GINGEMBRE": 13, "LAVANDE": 10, "ORCHIDEE": 35, "TULIPE": 33}

RACINE = Path(__file__).resolve().parent.parent


def main():
    trace = DOSSIER / "trace.png"
    r = enqueter(trace, DOSSIER / "suspects", MESSAGE)

    print(f"{len(r['classement'])} suspects comparés, seuil : score > {SEUIL:.2f}\n")
    print(f"{'Rang':>4}  {'Clé':<12}{'Score':>8}  Résultat")
    for rang, (cle, valeur, _) in enumerate(r["classement"], 1):
        etat = "COUPABLE" if valeur > SEUIL else "écarté"
        note = f" (carnet, team {CARNET[cle]})" if cle in CARNET else ""
        print(f"{rang:>4}  {cle:<12}{valeur:>8.4f}  {etat}{note}")
    for erreur in r["erreurs"]:
        print("ERREUR :", erreur)

    print("\nVerdict :", r["verdict"])
    if r["verdict"] == "AMBIGU":
        print("Plusieurs scores dépassent le seuil :", ", ".join(r["suspects"]))
    if r["coupable"]:
        print("Clé de Vigenère :", r["coupable"])
        print("\nTexte déchiffré :\n" + r["texte"])
        fichier = next(f for c, _, f in r["classement"] if c == r["coupable"])
        sortie = RACINE / "docs" / "tp4_empreinte_annotee.png"
        info = annoter(trace, fichier, sortie)
        print(f"\nAnnotation : rotation {info['angle']:+d} degrés, "
              f"fenêtre (x, y, l, h) = {info['fenetre']}")
        print("Image :", sortie.relative_to(RACINE).as_posix())
    if r["reponse"]:
        print("\nRéponse à saisir sur la plateforme :", r["reponse"])


if __name__ == "__main__":
    main()
