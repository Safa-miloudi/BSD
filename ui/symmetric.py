"""Pages de la famille symétrique : une seule clé, partagée par l'émetteur et le destinataire."""

import random
from collections import Counter

import streamlit as st

from ciphers import caesar, substitution, transposition, vigenere
from crackers.vigenere_cracker import (clean_text, recover_key, recover_key_improved,
                                       detect_key_length, test_key_lengths, rank_key_lengths)
from ui.style import hero, erreur, ok, note, lettres, operation, tableau

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
BADGE = "Symétrique · clé partagée"


def _retenues(brut, txt):
    st.caption(f"{len(txt)} lettre(s) retenue(s) sur {len(brut)} caractère(s) saisi(s) "
               "(majuscules A–Z, sans accents ni espaces).")


# ------------------------------------------------------------------ César

def page_caesar():
    hero("Chiffre de César", "Décalage constant de k positions : C = (M + k) mod 26.",
         "sym", BADGE)
    t1, t2 = st.tabs(["Chiffrement / déchiffrement", "Cryptanalyse · force brute"])

    with t1:
        c1, c2 = st.columns([3, 1])
        with c1:
            mode = operation("c_mode")
            brut = st.text_area("Message", key="c_msg", height=120)
        with c2:
            k = st.slider("Clé k", 0, 25, 3, key="c_k")
        txt = lettres(brut)
        if txt:
            _retenues(brut, txt)
            f = caesar.encrypt if mode == "Chiffrer" else caesar.decrypt
            st.markdown("**Résultat**")
            st.code(f(txt, k), language=None)
        with st.expander("Table de correspondance"):
            st.code("Clair   : " + ALPHABET + "\nChiffré : " + ALPHABET[k:] + ALPHABET[:k],
                    language=None)

    with t2:
        note("Un chiffre de César n'a que 25 clés non triviales : un attaquant les essaie toutes "
             "et repère le texte lisible.")
        brut = st.text_area("Message intercepté", key="c_bf", height=100)
        txt = lettres(brut)
        if txt:
            tableau([{"Clé k": k, "Texte candidat": caesar.decrypt(txt, k)}
                          for k in range(1, 26)])


# ------------------------------------------------------------------ Substitution

def _generer_cle():
    lettres_ = list(ALPHABET)
    random.SystemRandom().shuffle(lettres_)
    st.session_state["sub_key"] = "".join(lettres_)


def page_substitution():
    hero("Substitution monoalphabétique",
         "Chaque lettre est remplacée par une lettre fixe d'un alphabet mélangé (26! clés).",
         "sym", BADGE)
    st.session_state.setdefault("sub_key", "QWERTYUIOPASDFGHJKLZXCVBNM")
    t1, t2 = st.tabs(["Chiffrement / déchiffrement", "Analyse de fréquences"])

    with t1:
        mode = operation("s_mode")
        c1, c2 = st.columns([4, 1], vertical_alignment="bottom")
        key = lettres(c1.text_input("Clé (alphabet de 26 lettres)", key="sub_key"))
        c2.button("Générer", on_click=_generer_cle)
        brut = st.text_area("Message", key="s_msg", height=120)
        txt = lettres(brut)
        valide = len(key) == 26 and len(set(key)) == 26
        if valide:
            ok("Clé valide : 26 lettres distinctes.")
        else:
            erreur("La clé doit contenir exactement les 26 lettres de l'alphabet, chacune une fois "
                   f"({len(key)} lettre(s), {len(set(key))} distincte(s)).")
        if txt and valide:
            _retenues(brut, txt)
            f = substitution.encrypt if mode == "Chiffrer" else substitution.decrypt
            st.markdown("**Résultat**")
            st.code(f(txt, key), language=None)
        if valide:
            with st.expander("Table de correspondance"):
                st.code("Clair   : " + ALPHABET + "\nChiffré : " + key, language=None)

    with t2:
        note("La substitution conserve les fréquences : la lettre la plus fréquente du chiffré "
             "correspond probablement à E (puis S, A, I, T, N en français).")
        brut = st.text_area("Texte chiffré à analyser", key="s_freq", height=140)
        txt = lettres(brut)
        if txt:
            cnt = Counter(txt)
            st.bar_chart({c: cnt.get(c, 0) for c in ALPHABET}, height=240)
            top = cnt.most_common(5)
            st.write("Lettres les plus fréquentes : " + ", ".join(f"**{c}** ({n})" for c, n in top))


# ------------------------------------------------------------------ Transposition

def page_transposition():
    hero("Transposition en colonnes",
         "Les lettres ne changent pas : seul leur ordre dépend d'un mot-clé.", "sym", BADGE)
    mode = operation("t_mode")
    c1, c2 = st.columns([1, 3])
    kw = lettres(c1.text_input("Mot-clé", "PORTE", key="t_kw"))
    brut = c2.text_area("Message", key="t_msg", height=100)
    txt = lettres(brut)
    if not kw:
        erreur("Le mot-clé doit contenir au moins une lettre.")
        return
    if not txt:
        return
    _retenues(brut, txt)
    try:
        f = transposition.encrypt if mode == "Chiffrer" else transposition.decrypt
        st.markdown("**Résultat**")
        st.code(f(txt, kw), language=None)
    except ValueError as e:
        erreur(e)
        return
    if mode == "Chiffrer":
        with st.expander("Grille d'écriture (rang des colonnes entre parenthèses)", expanded=True):
            ordre = transposition.column_order(kw)
            rang = {col: i + 1 for i, col in enumerate(ordre)}
            plein = txt + "X" * ((-len(txt)) % len(kw))
            entetes = [f"{kw[i]} ({rang[i]})" for i in range(len(kw))]
            lignes = [dict(zip(entetes, plein[i:i + len(kw)])) for i in range(0, len(plein), len(kw))]
            tableau(lignes)
            st.caption("Lecture colonne par colonne, dans l'ordre alphabétique des lettres du mot-clé ; "
                       "la dernière ligne est complétée par des X.")


# ------------------------------------------------------------------ Vigenère

def page_vigenere():
    hero("Chiffre de Vigenère",
         "Un César dont le décalage change à chaque lettre, selon une clé répétée.", "sym", BADGE)
    note("Texte normalisé en majuscules sans accents ; espaces, chiffres et ponctuation sont "
         "conservés ; la clé n'avance que sur les lettres.")
    mode = operation("v_mode")
    c1, c2 = st.columns([1, 3])
    key = c1.text_input("Clé", "CLE", key="v_key")
    txt = c2.text_area("Message", "Attaque à l'aube", key="v_msg", height=100)
    if txt:
        try:
            f = vigenere.encrypt if mode == "Chiffrer" else vigenere.decrypt
            st.markdown("**Résultat**")
            st.code(f(txt, key), language=None)
        except (ValueError, TypeError) as e:
            erreur(e)
            return
        decalages = [f"{c} → +{ALPHABET.index(c)}" for c in lettres(key)]
        with st.expander("Décalages dérivés de la clé"):
            st.write("  ·  ".join(decalages))


# ------------------------------------------------------------------ Cryptanalyse de Vigenère

def page_vigenere_cracker():
    hero("Cryptanalyse de Vigenère",
         "Retrouver la clé d'un texte français sans la connaître, par analyse statistique.",
         "sym", "Symétrique · cryptanalyse")
    txt = st.text_area("Texte chiffré (français, assez long)", height=220, key="k_msg")
    n = len(clean_text(txt))
    st.caption(f"{n} lettre(s) analysable(s)")
    if n < 20:
        return
    t1, t2 = st.tabs(["Longueur de clé connue", "Longueur de clé inconnue"])

    with t1:
        L = int(st.number_input("Longueur de la clé", 1, 30, 8))
        try:
            k1, k2 = recover_key(txt, L), recover_key_improved(txt, L)
        except (ValueError, TypeError) as e:
            erreur(e)
        else:
            c1, c2 = st.columns(2)
            c1.metric("Clé · lettre la plus fréquente (E)", k1)
            c2.metric("Clé · test du χ² (fréquences françaises)", k2)
            st.text_area("Texte déchiffré (clé χ²)", vigenere.decrypt(txt, k2), height=200)

    with t2:
        try:
            res = detect_key_length(txt, 2, 10)
            c1, c2 = st.columns(2)
            c1.metric("Clé détectée", res["key"])
            c2.metric("Longueur", res["key_length"])
            st.text_area("Texte déchiffré", vigenere.decrypt(txt, res["key"]), height=200)
            st.markdown("**Indice de coïncidence par longueur**")
            rank = sorted(rank_key_lengths(txt, 2, 10), key=lambda r: r["length"])
            st.bar_chart({str(r["length"]): r["ic"] for r in rank}, height=220)
            st.markdown("**Clé obtenue pour chaque longueur L = 2 … 10**")
            tableau([{"L": r["length"], "Clé": r["key"],
                           "Début du texte déchiffré": vigenere.decrypt(txt, r["key"])[:70]}
                          for r in test_key_lengths(txt, 2, 10)])
        except (ValueError, TypeError) as e:
            erreur(e)


# ------------------------------------------------------------------ Chaînage de chiffrements

COUCHES = ["César", "Substitution", "Transposition"]


def _etape(type_, cle, mode):
    """Retourne la fonction texte -> texte d'une couche."""
    if type_ == "César":
        k = int(cle)
        return (lambda t: caesar.encrypt(t, k)) if mode == "Chiffrer" else (lambda t: caesar.decrypt(t, k))
    if type_ == "Substitution":
        c = lettres(cle)
        f = substitution.encrypt if mode == "Chiffrer" else substitution.decrypt
        return lambda t: f(t, c)
    c = lettres(cle)
    if not c:
        raise ValueError("Mot-clé de transposition vide.")
    f = transposition.encrypt if mode == "Chiffrer" else transposition.decrypt
    return lambda t: f(t, c)


def page_layers():
    hero("Chaînage de chiffrements",
         "Superposer plusieurs couches (César, substitution, transposition) et les retirer "
         "dans l'ordre inverse.", "sym", BADGE)
    mode = operation("l_mode")
    brut = st.text_area("Message", key="l_msg", height=100)
    nb = st.number_input("Nombre de couches", 1, 5, 3, key="l_nb")
    note("Chiffrement : les couches sont appliquées de 1 à N. Déchiffrement : la dernière couche "
         "appliquée est la première retirée (de N à 1).")

    couches = []
    for i in range(int(nb)):
        c1, c2, c3 = st.columns([1.2, 2.5, 1.3], vertical_alignment="bottom")
        t = c1.selectbox(f"Couche {i + 1}", COUCHES, key=f"l_t{i}")
        if t == "César":
            inconnue = mode == "Déchiffrer" and c3.checkbox("Clé inconnue", key=f"l_u{i}")
            if inconnue:
                c2.text_input("Clé k", "Recherche exhaustive (1–25)", disabled=True, key=f"l_kd{i}")
                couches.append((t, None, True))
            else:
                couches.append((t, c2.number_input("Clé k", 0, 25, 3, key=f"l_k{i}"), False))
        elif t == "Substitution":
            couches.append((t, c2.text_input("Clé (26 lettres)", "QWERTYUIOPASDFGHJKLZXCVBNM",
                                            key=f"l_s{i}").upper(), False))
        else:
            couches.append((t, c2.text_input("Mot-clé", "ORANGE", key=f"l_m{i}").upper(), False))

    txt = lettres(brut)
    if not txt:
        return
    inconnues = [i for i, c in enumerate(couches) if c[2]]
    if len(inconnues) > 1:
        erreur("Une seule clé César inconnue à la fois.")
        return

    ordre = list(range(len(couches))) if mode == "Chiffrer" else list(range(len(couches) - 1, -1, -1))

    def executer(k_inconnue=None):
        t, trace = txt, []
        for i in ordre:
            type_, cle, inc = couches[i]
            t = _etape(type_, k_inconnue if inc else cle, mode)(t)
            trace.append((i + 1, type_, t))
        return t, trace

    try:
        if inconnues:
            st.markdown("**Candidats (une ligne par clé César possible)**")
            tableau([{"Clé k": k, "Texte obtenu": executer(k)[0]} for k in range(1, 26)])
        else:
            final, trace = executer()
            st.markdown("**Résultat**")
            st.code(final, language=None)
            with st.expander("Détail des étapes"):
                for num, type_, t in trace:
                    st.markdown(f"Couche {num} · {type_}")
                    st.code(t, language=None)
    except (ValueError, TypeError) as e:
        erreur(e)
