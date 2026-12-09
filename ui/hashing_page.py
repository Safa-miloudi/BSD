"""Page d'intégrité : empreintes SHA-256 (bibliothèque standard hashlib)."""

import streamlit as st

from utils.hashing import (sha256_texte, sha256_flux, comparer_empreintes,
                           bruteforce_mot_de_passe)
from ui.style import hero, erreur, ok, note

BADGE = "Intégrité · fonction de hachage"


def page_sha():
    hero("Empreintes SHA-256",
         "Une empreinte de 256 bits (64 caractères hexadécimaux) : déterministe, de taille fixe, "
         "à sens unique.", "hash", BADGE)
    t1, t2, t3, t4 = st.tabs(["Texte", "Fichier", "Comparaison de fichiers",
                              "Audit de mot de passe"])

    with t1:
        txt = st.text_area("Texte", "abc", key="h_txt", height=110)
        st.markdown("**Empreinte SHA-256**")
        st.code(sha256_texte(txt), language=None)
        st.caption("Une seule lettre modifiée change complètement l'empreinte (effet avalanche).")

    with t2:
        f = st.file_uploader("Fichier", key="h_f")
        attendue = st.text_input("Empreinte attendue (facultatif, pour vérifier l'intégrité)", key="h_exp")
        if f:
            h = sha256_flux(f)
            st.markdown("**Empreinte SHA-256**")
            st.code(h, language=None)
            if attendue.strip():
                if comparer_empreintes(h, attendue):
                    ok("L'empreinte correspond : le fichier est intègre.")
                else:
                    st.error("L'empreinte ne correspond pas : le fichier a été modifié.")

    with t3:
        c1, c2 = st.columns(2)
        a = c1.file_uploader("Fichier 1", key="h_a")
        b = c2.file_uploader("Fichier 2", key="h_b")
        if a and b:
            ha, hb = sha256_flux(a), sha256_flux(b)
            c1.code(ha, language=None)
            c2.code(hb, language=None)
            if ha == hb:
                ok("Fichiers identiques.")
            else:
                st.warning("Fichiers différents : le contenu a été modifié.")

    with t4:
        note("Un site ne stocke que l'empreinte du mot de passe. Un mot de passe court reste "
             "pourtant fragile : 26⁴ = 456 976 combinaisons sont testées en quelques secondes. "
             "En pratique, on ajoute un sel et on utilise une fonction de hachage lente.")
        h = st.text_input("Empreinte SHA-256 cible", key="h_target")
        if st.button("Tester AAAA → ZZZZ", type="primary") and h:
            with st.spinner("Recherche parmi 456 976 mots de passe…"):
                mot = bruteforce_mot_de_passe(h)
            if mot:
                ok(f"Mot de passe retrouvé : {mot}")
            else:
                st.error("Aucun mot de 4 lettres majuscules ne correspond à cette empreinte.")
