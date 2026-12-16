"""Éducation, formation et insertion — Togo : tableau de bord décisionnel (Streamlit).

Lancement :  streamlit run app.py
"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import streamlit as st
from core import config as C

st.set_page_config(page_title=C.APP_TITLE, page_icon=str(C.LOGO_EMBLEME), layout="wide", initial_sidebar_state="auto",
                   menu_items={"About": "Tableau de bord décisionnel — offre de formation, enseignement supérieur, financement et insertion des diplômés au Togo. "
                                        "Données : portail opendata.gouv.tg, traitées dans le notebook du projet."})
st.session_state.setdefault("f_dark", False)          # thème clair par défaut
st.session_state.setdefault("show_filters", False)

from ui import theme, shell, loading  # noqa: E402
from views import home, offre, superieur, financement, insertion, adequation, priorites, methodologie  # noqa: E402
from views._common import get_data, get_facts  # noqa: E402

theme.inject_css()
loading.inject_css()
splash = loading.Splash()   # écran d'accueil animé, première visite de la session uniquement
MODULES = dict(home=home, offre=offre, superieur=superieur, financement=financement, insertion=insertion, adequation=adequation, priorites=priorites, methodologie=methodologie)


def _section_page(sec: str):
    """Page de rubrique : affiche la sous-page choisie dans le sélecteur du bandeau."""
    def run():
        MODULES[shell.section(sec)].render()
    run.__name__ = f"rubrique_{sec}"
    return run


pages = {sec: st.Page(_section_page(sec), title=title, icon=icon, url_path=path, default=(sec == "accueil")) for sec, title, icon, path, _ in C.SECTIONS}
st.session_state["_pages"] = pages

nav = st.navigation(list(pages.values()), position="sidebar")   # 4 rubriques, sans en-têtes de section
shell.sidebar()
shell.topbar()
D = get_data()
splash.step("facts")
get_facts()
splash.step("charts")
shell.filter_panel(D.marts["dm_formation_etablissements"], D.marts["dm_etablissements_es"])
nav.run()
splash.finish()
