"""Tableau de bord : vue d'ensemble et classification des modules."""

import streamlit as st

from ui.style import hero, carte, tableau


def page_home():
    hero("CryptoBox", "Plateforme de cryptographie : chiffrement symétrique et asymétrique, "
         "cryptanalyse et intégrité des données.", "home", "Tableau de bord")
    c1, c2, c3 = st.columns(3)
    with c1:
        carte("sym", "Cryptographie symétrique",
              "Une seule clé, partagée entre l'émetteur et le destinataire. Rapide ; il reste "
              "à transmettre la clé en sécurité.",
              ["César (+ force brute)", "Substitution (+ analyse de fréquences)",
               "Transposition en colonnes", "Vigenère (+ cryptanalyse)",
               "Chaînage de plusieurs couches"])
    with c2:
        carte("asym", "Cryptographie asymétrique",
              "Une clé publique pour chiffrer, une clé privée pour déchiffrer. Aucun secret à "
              "partager, mais plus lent.",
              ["Génération des clés RSA", "Chiffrement / déchiffrement",
               "Cryptanalyse par factorisation"])
    with c3:
        carte("hash", "Intégrité et hachage",
              "Une empreinte courte qui permet de vérifier qu'une donnée n'a pas changé. "
              "Hacher n'est pas chiffrer.",
              ["SHA-256 d'un texte ou d'un fichier", "Comparaison de deux fichiers",
               "Audit de robustesse d'un mot de passe"])
    st.write("")
    st.markdown("#### Objectifs de sécurité couverts")
    tableau([
        {"Objectif": "Confidentialité", "Principe": "Seul le destinataire peut lire le message",
         "Modules": "Symétrique, RSA"},
        {"Objectif": "Intégrité", "Principe": "Personne n'a modifié la donnée en route",
         "Modules": "SHA-256"},
    ])
    st.caption("Principe de Kerckhoffs : l'algorithme est public, seule la clé est secrète. "
               "Tous les calculs sont exécutés localement.")
