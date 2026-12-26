"""Page TP4 : identification d'empreintes, carnet et déchiffrement."""

import cv2
import streamlit as st

from challenges.tp4_challenge import MESSAGE
from ciphers.vigenere import decrypt
from fingerprint import carnet
from fingerprint.investigation import DOSSIER, SEUIL, extraire_code, dessiner
from fingerprint.matcher import charger_image, localiser, verifier_dimensions
from ui.style import hero, note, tableau

OFFICIEL = range(-60, 61, 3)
TOUS = range(-180, 180, 3)


@st.cache_data(show_spinner="Comparaison avec toutes les empreintes…")
def comparer(octets, fichiers, tour_complet):
    """fichiers : ((clé, chemin, date), ...) ; la date invalide le cache."""
    trace = carnet.decoder(octets)
    resultats, erreurs = [], []
    for cle, chemin, _ in fichiers:
        try:
            empreinte = charger_image(chemin)
            verifier_dimensions(trace, empreinte)
            info = localiser(trace, empreinte, TOUS if tour_complet else OFFICIEL)
            resultats.append((cle, chemin, info))
        except ValueError as e:
            erreurs.append(f"{cle} : {e}")
    resultats.sort(key=lambda r: -r[2]["score"])
    return resultats, erreurs


def diagnostic(resultats, tour_complet):
    if tour_complet:
        st.info("Mode 360° exploratoire : aucun verdict officiel. "
                "Désactivez-le pour obtenir la réponse du TP.")
        return
    cle, score = resultats[0][0], resultats[0][2]["score"]
    retenus = [r[0] for r in resultats if r[2]["score"] > SEUIL]
    voisin = ""
    if len(resultats) > 1:
        c2, s2 = resultats[1][0], resultats[1][2]["score"]
        voisin = f" Sosie le plus proche : {c2} ({s2:.4f}, écart {score - s2:.4f})."
    if len(retenus) > 1:
        st.warning(f"Doute, faux jumeau possible : {', '.join(retenus)} dépassent {SEUIL:.2f}. "
                   "Comparez leurs zones avant de conclure.")
    elif not retenus:
        st.error(f"Faux doigt : aucun score ne dépasse {SEUIL:.2f}. Réponse officielle : INCONNU. "
                 f"Le moins mauvais est {cle} ({score:.4f}), ce n'est pas un coupable.")
    elif score - SEUIL < 0.05:
        st.warning(f"Coupable selon la règle : {cle} ({score:.4f}), mais de justesse. "
                   "Vérifiez la zone." + voisin)
    else:
        st.success(f"Coupable : {cle} ({score:.4f}). Un seul score dépasse le seuil." + voisin)


def examiner(trace, chemin, info):
    empreinte = charger_image(chemin)
    h, w = trace.shape
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    th, tw = t.shape
    M = cv2.getRotationMatrix2D((tw / 2, th / 2), info["angle"], 1)
    redressee = cv2.warpAffine(t, M, (tw, th), borderMode=cv2.BORDER_REPLICATE)
    x, y, lf, hf = info["fenetre"]
    c1, c2 = st.columns([3, 2])
    c1.image(dessiner(empreinte, info), channels="BGR", caption="Où la trace a été trouvée")
    c2.image(redressee[th//4:3*th//4, tw//4:3*tw//4], width=260,
             caption=f"Centre de la trace, tourné de {info['angle']:+d}°")
    c2.image(empreinte[y:y + hf, x:x + lf], width=260, caption="Zone correspondante")


def onglet_enquete():
    source = st.radio("Trace", ["Trace du groupe 33", "Téléverser une trace"], horizontal=True)
    if source == "Trace du groupe 33":
        octets = (DOSSIER / "trace.png").read_bytes()
    else:
        fichier = st.file_uploader("Image de la trace", type=["png", "jpg", "jpeg", "webp", "bmp"])
        if not fichier:
            note("Choisissez une image pour lancer la comparaison.")
            return
        octets = fichier.getvalue()
    try:
        trace = carnet.decoder(octets)
    except ValueError as e:
        st.error(str(e))
        return
    st.image(trace, width=220)

    tour = st.toggle("Chercher sur 360° (hors consigne)",
                     help="La consigne impose −60° à +60°. Le 360° sert à explorer.")
    fichiers = tuple((c, str(p), p.stat().st_mtime_ns) for c, p in carnet.base().items())
    resultats, erreurs = comparer(octets, fichiers, tour)
    for e in erreurs:
        st.warning(e)
    if not resultats:
        st.error("Aucune empreinte comparable.")
        return
    diagnostic(resultats, tour)

    perso = carnet.descriptions()
    tableau([{"Rang": i, "Clé": c, "Score": round(r["score"], 4), "Rotation (°)": r["angle"],
              "Au-dessus du seuil": "oui" if r["score"] > SEUIL else "non",
              "Description": perso.get(c, "")}
             for i, (c, _, r) in enumerate(resultats, 1)])

    st.subheader("Examiner un suspect")
    rang = st.selectbox("Votre choix de coupable", range(len(resultats)),
                        format_func=lambda i: f"{resultats[i][0]}  ({resultats[i][2]['score']:.4f})")
    cle, chemin, info = resultats[rang]
    examiner(trace, chemin, info)

    st.subheader("Déchiffrement Vigenère")
    if info["score"] <= SEUIL:
        st.warning(f"{cle} ne dépasse pas le seuil : essai libre, pas une réponse valable.")
    defaut = MESSAGE if source == "Trace du groupe 33" else ""
    message = st.text_area("Message chiffré", defaut, height=110, key=f"bio_msg_{source}")
    if message.strip():
        try:
            texte = decrypt(message, cle)
        except ValueError as e:
            st.error(str(e))
            return
        st.markdown(f"**Texte déchiffré avec la clé {cle}**")
        st.code(texte, language=None)
        code = extraire_code(texte)
        if code and info["score"] > SEUIL and not tour:
            st.success(f"Code à saisir : {code}")


def onglet_carnet():
    with st.form("bio_ajout", clear_on_submit=True):
        fichier = st.file_uploader("Empreinte complète", type=["png", "jpg", "jpeg", "webp", "bmp"])
        cle = st.text_input("Clé (lettres uniquement, ex. TULIPE)")
        description = st.text_input("Description (nom, team, doigt…)")
        if st.form_submit_button("Ajouter au carnet"):
            try:
                nom = carnet.ajouter(fichier.getvalue() if fichier else b"", cle, description)
                st.success(f"{nom} ajouté au carnet.")
            except (ValueError, OSError) as e:
                st.error(str(e))

    ajoutees = {c: p for c, p in carnet.base().items() if p.parent == carnet.CARNET}
    st.caption(f"{len(carnet.base())} empreintes au total, dont {len(ajoutees)} ajoutées par vous.")
    for c, p in ajoutees.items():
        c1, c2, c3 = st.columns([1, 4, 1])
        c1.image(str(p), width=80)
        c2.markdown(f"**{c}**")
        c2.text(carnet.descriptions().get(c, ""))
        if c3.button("Supprimer", key=f"bio_del_{c}"):
            carnet.supprimer(c)
            st.rerun()


def page_biometrie():
    hero("Reconnaissance d'empreintes",
         "Retrouver à qui appartient une trace, puis ouvrir le message avec sa clé.",
         "bio", "Biométrie, identification 1 contre N")
    t1, t2 = st.tabs(["Enquête", "Mon carnet"])
    with t2:                      # d'abord : un ajout est ainsi pris en compte aussitôt
        onglet_carnet()
    with t1:
        onglet_enquete()
