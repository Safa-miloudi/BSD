"""Thème visuel et composants d'interface partagés (aucune logique cryptographique ici)."""

import html
import streamlit as st

from utils.text_normalizer import normalize_text

CSS = """
<style>
#MainMenu, footer {visibility: hidden;}
.block-container {padding-top: 4rem; max-width: 1180px;}
[data-testid="stSidebar"] {border-right: 1px solid #e2ddd2;}

.cb-sym   {--acc: #2f5d8a;}
.cb-asym  {--acc: #7a4e8c;}
.cb-hash  {--acc: #a8661f;}
.cb-home  {--acc: #2e7d5b;}
.cb-bio   {--acc: #9a3b4a;}

.cb-hero {background: #ffffff; border: 1px solid #e2ddd2; border-left: 4px solid var(--acc);
          border-radius: 10px; padding: 1.2rem 1.5rem; margin-bottom: 1.3rem;}
.cb-badge {display: inline-block; font-size: 0.72rem; letter-spacing: 0.08em; font-weight: 600;
           text-transform: uppercase; color: var(--acc); margin-bottom: 0.4rem;}
.cb-title {font-size: 1.75rem; font-weight: 700; line-height: 1.2; color: #1f2933;}
.cb-sub {color: #52606d; margin-top: 0.35rem; font-size: 0.98rem;}

.cb-card {background: #ffffff; border: 1px solid #e2ddd2; border-top: 3px solid var(--acc);
          border-radius: 10px; padding: 1.1rem 1.25rem; min-height: 300px;}
.cb-card h4 {margin: 0 0 0.35rem 0; font-size: 1.05rem; color: #1f2933;}
.cb-card p {color: #52606d; font-size: 0.9rem; margin: 0 0 0.6rem 0;}
.cb-card ul {margin: 0; padding-left: 1.1rem; color: #323f4b; font-size: 0.9rem;}

.cb-note {background: #f4f1ea; border-left: 3px solid #c9c2b2; border-radius: 6px;
          padding: 0.7rem 1rem; color: #52606d; font-size: 0.9rem;}

[data-testid="stMetric"] {background: #ffffff; border: 1px solid #e2ddd2; border-radius: 8px;
                          padding: 0.7rem 1rem;}
[data-testid="stCode"] pre {font-family: Consolas, "Courier New", monospace; letter-spacing: 0.03em;}
.stTabs [data-baseweb="tab"] {font-weight: 600;}
</style>
"""

def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(titre, sous_titre, famille="sym", badge=""):
    """Bandeau de titre de page. famille : sym, asym, hash ou home."""
    pastille = f'<div class="cb-badge">{html.escape(badge)}</div>' if badge else ""
    st.markdown(
        f'<div class="cb-hero cb-{famille}">{pastille}'
        f'<div class="cb-title">{html.escape(titre)}</div>'
        f'<div class="cb-sub">{html.escape(sous_titre)}</div></div>',
        unsafe_allow_html=True)


def carte(famille, titre, description, elements):
    items = "".join(f"<li>{html.escape(x)}</li>" for x in elements)
    st.markdown(
        f'<div class="cb-card cb-{famille}"><h4>{html.escape(titre)}</h4>'
        f'<p>{html.escape(description)}</p><ul>{items}</ul></div>',
        unsafe_allow_html=True)


def note(texte):
    st.markdown(f'<div class="cb-note">{html.escape(texte)}</div>', unsafe_allow_html=True)


def erreur(e):
    st.error(str(e))


def ok(texte):
    st.success(texte)


def lettres(texte):
    """Majuscules, sans accents, uniquement A-Z."""
    return "".join(c for c in normalize_text(texte) if "A" <= c <= "Z")


def operation(cle, choix=("Chiffrer", "Déchiffrer")):
    """Sélecteur d'opération (contrôle segmenté) ; ne renvoie jamais None."""
    val = st.segmented_control("Opération", list(choix), default=choix[0], key=cle)
    return val or choix[0]


def tableau(donnees):
    """Tableau pleine largeur, compatible avec les anciennes et nouvelles versions de Streamlit."""
    try:
        st.dataframe(donnees, hide_index=True, width="stretch")
    except TypeError:
        st.dataframe(donnees, hide_index=True, use_container_width=True)
