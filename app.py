"""CryptoBox - interface Streamlit.  Lancer : streamlit run app.py"""

import os
import streamlit as st

st.set_page_config(page_title="CryptoBox · Cryptographie",
                   layout="wide")

from ui.style import inject_css                                   # noqa: E402
from ui.home import page_home                                     # noqa: E402
from ui import symmetric as sym                                   # noqa: E402
from ui.asymmetric import page_rsa                                # noqa: E402
from ui.hashing_page import page_sha                              # noqa: E402
from ui.biometrie import page_biometrie                           # noqa: E402

inject_css()


def P(fn, titre, chemin, defaut=False):
    return st.Page(fn, title=titre, url_path=chemin, default=defaut)


MENU = {
    "": [P(page_home, "Tableau de bord", "tableau-de-bord", True)],
    "Cryptographie symétrique": [
        P(sym.page_caesar, "César", "cesar"),
        P(sym.page_substitution, "Substitution", "substitution"),
        P(sym.page_transposition, "Transposition", "transposition"),
        P(sym.page_vigenere, "Vigenère", "vigenere"),
        P(sym.page_vigenere_cracker, "Cryptanalyse de Vigenère", "vigenere-cryptanalyse"),
        P(sym.page_layers, "Chaînage de couches", "chainage"),
    ],
    "Cryptographie asymétrique": [
        P(page_rsa, "RSA", "rsa"),
    ],
    "Intégrité et hachage": [
        P(page_sha, "SHA-256", "sha-256"),
    ],
    "Biométrie": [
        P(page_biometrie, "Empreintes digitales", "empreintes"),
    ],
}

if os.environ.get("CRYPTOBOX_DIAGNOSTIC") == "1":      # page cachée, hors interface par défaut
    from ui.selftest import page_tests
    MENU["Maintenance"] = [P(page_tests, "Diagnostic", "diagnostic")]

with st.sidebar:
    st.caption("Calculs exécutés localement, aucune donnée transmise.")

st.navigation(MENU).run()
