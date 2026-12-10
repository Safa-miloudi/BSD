"""Page de la famille asymétrique : clé publique pour chiffrer, clé privée pour déchiffrer."""

import streamlit as st

from ciphers import rsa_toy as rsa
from ciphers.rsa_toy import parser_nombres
from ui.style import hero, erreur, ok, note, tableau

PHI_MAX = 5_000_000     # au-delà, la recherche de d (d = 1, 2, 3...) devient trop lente
TYPES = ["Mot (A–Z)", "Texte libre (UTF-8)", "Nombres"]
BADGE = "Asymétrique · clé publique / clé privée"


@st.cache_data(show_spinner=False)
def cles_rsa(p, q, e):
    if (p - 1) * (q - 1) > PHI_MAX:
        raise ValueError(f"φ dépasse {PHI_MAX:,} : choisissez des nombres plus petits "
                         "(la recherche de d par essais serait trop lente).")
    return rsa.generer_cles(p, q, e)


def _controles(p, q, e):
    """Liste (réussi, libellé) des conditions de validité des paramètres RSA."""
    res = [(rsa.est_premier(p), f"p = {p} est premier"),
           (rsa.est_premier(q), f"q = {q} est premier"),
           (p != q, "p et q sont distincts"),
           (p * q > 25, f"n = {p * q} > 25 (codage des lettres A–Z)")]
    phi = (p - 1) * (q - 1)
    res.append((1 < e < phi, f"1 < e < φ = {phi}"))
    if 1 < e < phi:
        res.append((rsa.verifier_e(e, phi), "e est premier avec φ (aucun diviseur commun de 2 à e)"))
    return res


@st.cache_data(show_spinner=False)
def _partenaires(x):
    return rsa.partenaires_valides(x, PHI_MAX)


def _appliquer(cle_etat, cle_widget):
    st.session_state[cle_etat] = st.session_state[cle_widget]


def _apercu(valeurs, n=60):
    txt = ", ".join(map(str, valeurs[:n]))
    return txt + (" …" if len(valeurs) > n else "")


def _aide():
    """Suggestions de valeurs valides pour p, q et e."""
    ss = st.session_state
    p, q = ss.get("rsa_p", 61), ss.get("rsa_q", 53)
    with st.expander("Aide au choix des paramètres"):
        choix = st.segmented_control("J'ai choisi", ["p", "q", "p et q"], default="p",
                                     key="rsa_aide") or "p"
        if choix in ("p", "q"):
            x = p if choix == "p" else q
            autre, cle_autre = ("q", "rsa_q") if choix == "p" else ("p", "rsa_p")
            if not rsa.est_premier(x):
                st.warning(f"{choix} = {x} n'est pas premier : choisissez d'abord un nombre premier.")
            elif (x - 1) * 2 > PHI_MAX:
                st.warning(f"{choix} = {x} est trop grand pour ce simulateur.")
            else:
                liste = _partenaires(x)
                st.markdown(f"**{len(liste)} valeur(s) possible(s) pour {autre}** avec {choix} = {x} "
                            f"(premier, différent de {choix}, n > 25, φ ≤ {PHI_MAX:,}).")
                st.code(_apercu(liste), language=None)
                if liste:
                    st.selectbox(f"Choisir {autre}", liste[:500], key=f"aide_sel_{autre}")
                    st.button(f"Utiliser comme {autre}", on_click=_appliquer,
                              args=(cle_autre, f"aide_sel_{autre}"), key=f"aide_btn_{autre}")
        else:
            if not (rsa.est_premier(p) and rsa.est_premier(q) and p != q and p * q > 25):
                st.warning("Choisissez d'abord deux nombres premiers distincts p et q (n > 25).")
            elif (p - 1) * (q - 1) > PHI_MAX:
                st.warning("φ est trop grand pour ce simulateur.")
            else:
                phi = (p - 1) * (q - 1)
                liste = rsa.exposants_valides(phi, 500)
                complet = len(liste) < 500
                total = f"{len(liste)} valeur(s)" if complet else "au moins 500 valeurs"
                st.markdown(f"**e possibles pour φ = {phi}** ({total} : 1 < e < φ et aucun "
                            "diviseur commun avec φ).")
                st.code(_apercu(liste), language=None)
                st.selectbox("Choisir e", liste, key="aide_sel_e")
                st.button("Utiliser comme e", on_click=_appliquer, args=("rsa_e", "aide_sel_e"),
                          key="aide_btn_e")


def _onglet_cles():
    ss = st.session_state
    _aide()
    c = st.columns(3)
    p = int(c[0].number_input("p (premier)", 2, value=ss.get("rsa_p", 61), step=1))
    q = int(c[1].number_input("q (premier)", 2, value=ss.get("rsa_q", 53), step=1))
    e = int(c[2].number_input("e (exposant public)", 2, value=ss.get("rsa_e", 17), step=1))
    ss["rsa_p"], ss["rsa_q"], ss["rsa_e"] = p, q, e

    if (p - 1) * (q - 1) > PHI_MAX:
        ss.pop("rsa_keys", None)
        erreur(f"φ dépasse {PHI_MAX:,} : choisissez des nombres plus petits.")
        return
    with st.expander("Contrôles de validité", expanded=True):
        for reussi, libelle in _controles(p, q, e):
            etat = ":green[Valide]" if reussi else ":red[Invalide]"
            st.markdown(f"{etat} · {libelle}")
    try:
        n, phi, d = cles_rsa(p, q, e)
    except (ValueError, TypeError) as ex:
        ss.pop("rsa_keys", None)
        erreur(ex)
        return
    ss["rsa_keys"] = {"n": n, "phi": phi, "e": e, "d": d}
    m = st.columns(3)
    m[0].metric("n = p × q", n)
    m[1].metric("φ = (p−1)(q−1)", phi)
    m[2].metric("d  (e·d mod φ = 1)", d)
    k1, k2 = st.columns(2)
    with k1:
        st.markdown("**Clé publique** · peut être diffusée")
        st.code(f"(n, e) = ({n}, {e})", language=None)
    with k2:
        st.markdown("**Clé privée** · ne doit jamais quitter son propriétaire")
        st.code(f"(n, d) = ({n}, {d})", language=None)


def _onglet_chiffrer():
    ss = st.session_state
    keys = ss.get("rsa_keys")
    if keys:
        st.info(f"Clés de l'onglet « Génération » appliquées par défaut : n = {keys['n']}, "
                f"e = {keys['e']}, d = {keys['d']} (modifiables ci-dessous).")
    else:
        st.warning("Aucune clé valide générée : saisissez n et la clé à la main.")
    c0, c1 = st.columns(2)
    with c0:
        op = st.segmented_control("Opération", ["Chiffrer", "Déchiffrer"], default="Chiffrer",
                                  key="rsa_op") or "Chiffrer"
    with c1:
        typ = st.segmented_control("Type de contenu", TYPES, default=TYPES[0], key="rsa_typ") or TYPES[0]
    with st.expander("Options avancées"):
        rapide = st.checkbox("Puissance modulaire rapide (carrés successifs) : même résultat, "
                             "recommandée pour de grandes clés", value=False)
    chiffre = op == "Chiffrer"
    n_def = keys["n"] if keys else 3233
    k_def = (keys["e"] if chiffre else keys["d"]) if keys else (17 if chiffre else 2753)
    tag = f"{op}_{n_def}_{k_def}"          # le widget est recréé si les clés changent
    a, b = st.columns(2)
    n = int(a.number_input("n (module)", 26, value=n_def, step=1, key=f"rsa_n_{tag}"))
    k = int(b.number_input("e (clé publique)" if chiffre else "d (clé privée)",
                           1, value=k_def, step=1, key=f"rsa_k_{tag}"))

    if chiffre:
        if typ == TYPES[0]:
            entree = st.text_input("Mot", key="rsa_in_mot")
        elif typ == TYPES[1]:
            entree = st.text_area("Texte (tous caractères acceptés)", key="rsa_in_txt")
        else:
            entree = st.text_input("Nombres (0 ≤ m < n) séparés par des espaces", key="rsa_in_num")
    else:
        entree = st.text_input("Nombres chiffrés séparés par des espaces", key="rsa_in_dec")
    if entree == "":
        return

    try:
        if chiffre:
            if typ == TYPES[0]:
                lettres_ = rsa.lettres_du_mot(entree)
                ignores = [ch for ch in entree if ch.upper() not in lettres_ and not ch.isalpha()]
                res = rsa.chiffrer_mot(entree, k, n, rapide)
                lignes = [{"lettre": l, "valeur": rsa.ALPHABET.index(l), "chiffré": r}
                          for l, r in zip(lettres_, res)]
                if ignores:
                    st.caption("Caractères ignorés (hors A–Z) : "
                               + " ".join(repr(x) for x in dict.fromkeys(ignores)))
            elif typ == TYPES[1]:
                res = rsa.chiffrer_texte(entree, k, n, rapide)
                lignes = [{"octet UTF-8": o, "chiffré": r}
                          for o, r in zip(entree.encode("utf-8"), res)]
            else:
                valeurs = parser_nombres(entree)
                res = rsa.chiffrer_nombres(valeurs, k, n, rapide)
                lignes = [{"m": m, "chiffré": r} for m, r in zip(valeurs, res)]
            st.markdown("**Message chiffré**")
            st.code(" ".join(map(str, res)), language=None)
        else:
            chiffres = parser_nombres(entree)
            clairs = rsa.dechiffrer_nombres(chiffres, k, n, rapide)
            lignes = [{"chiffré": c_, "déchiffré": m} for c_, m in zip(chiffres, clairs)]
            if typ == TYPES[0]:
                if any(m > 25 for m in clairs):
                    raise ValueError(f"Valeur déchiffrée {max(clairs)} hors de 0–25 : mauvaise clé, "
                                     "ou le message n'a pas été chiffré en mode « Mot ».")
                sortie = "".join(rsa.ALPHABET[m] for m in clairs)
            elif typ == TYPES[1]:
                sortie = rsa.dechiffrer_texte(chiffres, k, n, rapide)
            else:
                sortie = " ".join(map(str, clairs))
            st.markdown("**Message déchiffré**")
            st.code(sortie, language=None)
        with st.expander("Détail élément par élément"):
            tableau(lignes)
        if typ == TYPES[1]:
            st.caption("Chaque caractère est converti en octet(s) UTF-8 (0–255) puis chiffré seul : il faut n > 255.")
    except (ValueError, TypeError) as ex:
        erreur(ex)


def _onglet_cryptanalyse():
    keys = st.session_state.get("rsa_keys")
    note("Casser une petite clé publique revient à factoriser n : on cherche p en testant les "
         "diviseurs 2, 3, 4…, puis on recalcule φ et d. Avec un n de 2048 bits (617 chiffres), "
         "cette recherche est irréalisable : c'est ce qui fait la sécurité de RSA.")
    n_def, e_def = (keys["n"], keys["e"]) if keys else (3233, 17)
    tag = f"{n_def}_{e_def}"
    a, b = st.columns(2)
    n = int(a.number_input("n (clé publique)", 26, value=n_def, step=1, key=f"cn_{tag}"))
    e = int(b.number_input("e (clé publique)", 2, value=e_def, step=1, key=f"ce_{tag}"))
    typ = st.segmented_control("Type de contenu", TYPES, default=TYPES[0], key="rsa_typ3") or TYPES[0]
    msg = st.text_input("Message chiffré (facultatif)", placeholder="Nombres séparés par des espaces",
                        key="rsa_msg3")
    if not st.button("Lancer la factorisation", type="primary"):
        return
    try:
        p_, q_, phi_, d_ = rsa.retrouver_cle_privee(n, e)
    except (ValueError, TypeError) as ex:
        erreur(ex)
        return
    ok(f"Clé privée reconstruite après {p_ - 1} essai(s) de diviseurs (de 2 à {p_}).")
    m = st.columns(4)
    m[0].metric("p", p_)
    m[1].metric("q", q_)
    m[2].metric("φ", phi_)
    m[3].metric("d", d_)
    if msg.strip():
        try:
            nb = parser_nombres(msg)
            if typ == TYPES[0]:
                sortie = rsa.dechiffrer_mot(nb, d_, n)
            elif typ == TYPES[1]:
                sortie = rsa.dechiffrer_texte(nb, d_, n)
            else:
                sortie = " ".join(map(str, rsa.dechiffrer_nombres(nb, d_, n)))
            st.markdown("**Message retrouvé**")
            st.code(sortie, language=None)
        except (ValueError, TypeError) as ex:
            erreur(ex)


def page_rsa():
    hero("RSA", "Chiffrement à clé publique : c = mᵉ mod n  ·  m = cᵈ mod n. "
         "Sa sécurité repose sur la difficulté de factoriser n.", "asym", BADGE)
    t1, t2, t3 = st.tabs(["Génération des clés", "Chiffrement / déchiffrement",
                          "Cryptanalyse · factorisation"])
    with t1:
        _onglet_cles()
    with t2:
        _onglet_chiffrer()
    with t3:
        _onglet_cryptanalyse()
