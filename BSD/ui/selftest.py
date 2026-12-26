"""Auto-vérification des exemples de référence du TP3 (attendu / obtenu).

Conservée dans le code mais absente de l'interface par défaut :
elle n'apparaît que si la variable d'environnement CRYPTOBOX_DIAGNOSTIC=1 est définie.
"""

import io
import streamlit as st

from ciphers import rsa_toy as rsa
from utils.hashing import sha256_texte, sha256_flux, bruteforce_mot_de_passe


def page_tests():
    st.header("Diagnostic : exemples de référence")
    S = sha256_texte
    cas = []

    def ajouter(nom, attendu, obtenu):
        cas.append({"Test": nom, "Attendu": str(attendu), "Obtenu": str(obtenu),
                    "Résultat": "✅ PASS" if attendu == obtenu else "❌ FAIL"})

    ajouter("p=5, q=11, e=3 → (n, φ, d)", (55, 40, 27), rsa.generer_cles(5, 11, 3))
    ajouter("Chiffrer 9 (n=55, e=3)", 14, rsa.chiffrer_nombre(9, 3, 55))
    ajouter("Déchiffrer 14 (n=55, d=27)", 9, rsa.dechiffrer_nombre(14, 27, 55))
    ajouter("Chiffrer BSD (n=55, e=3)", [1, 2, 27], rsa.chiffrer_mot("BSD", 3, 55))
    n, phi, d = rsa.generer_cles(61, 53, 17)
    ajouter("p=61, q=53, e=17 → (n, d)", (3233, 2753), (n, d))
    ajouter("Chiffrer 65 (n=3233, e=17)", 2790, rsa.chiffrer_nombre(65, 17, 3233))
    ajouter("SHA-256 de « abc »",
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad", S("abc"))
    ajouter("SHA-256 du texte vide",
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", S(""))
    ajouter("SHA-256 de « BSD »",
            "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93", S("BSD"))
    a, b, c = b"meme contenu", b"meme contenu", b"meme contenU"
    ajouter("Deux fichiers identiques", True, sha256_flux(io.BytesIO(a)) == sha256_flux(io.BytesIO(b)))
    ajouter("Un fichier modifié d'un octet", False, sha256_flux(io.BytesIO(a)) == sha256_flux(io.BytesIO(c)))
    ajouter("Brute force sur l'empreinte de « ABCD »", "ABCD", bruteforce_mot_de_passe(S("ABCD")))
    st.table(cas)
    if all(x["Résultat"].endswith("PASS") for x in cas):
        st.success("Tous les exemples passent.")
    else:
        st.error("Au moins un exemple échoue.")
