"""TP3 - challenges du groupe 33. Lancer : python -m challenges.tp3_challenge"""

from ciphers.rsa_toy import dechiffrer_mot, casser_rsa, parser_nombres
from utils.hashing import bruteforce_mot_de_passe


def main():
    print("--- Flag RSA (cle privee connue) ---")
    msg = parser_nombres("4440 4298 126 4298 2102 6739 1609 2102")
    print("BSD{" + dechiffrer_mot(msg, 9391, 11623) + "}")

    print("--- Flag casse RSA (cle publique seule) ---")
    msg = parser_nombres("23952 20761 18424 18791 9258 13089 17707 6859")
    r = casser_rsa(27331, 23, msg)
    print(f"p={r['p']} q={r['q']} phi={r['phi']} d={r['d']}")
    print("BSD{" + r["mot"] + "}")

    print("--- Bonus mot de passe (brute force SHA-256) ---")
    h = "fbf36a6a286f560e45225444b35ea235fed4d59d08a0b230065a1f1148e71b66"
    print("BSD{" + str(bruteforce_mot_de_passe(h)) + "}")


if __name__ == "__main__":
    main()
