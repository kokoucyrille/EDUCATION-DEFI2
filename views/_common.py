"""Éléments partagés par les pages : données en cache, faits clés, navigation, détails."""
from __future__ import annotations
import zlib
import streamlit as st
from core.data_loader import load_data, Data
from core.content import facts
from core.details import details
from core.formatting import years_compact


@st.cache_resource(show_spinner=False)  # progression affichée par l'écran d'accueil (ui/loading.py)
def get_data() -> Data:
    return load_data()


@st.cache_data(show_spinner=False)
def get_facts() -> dict:
    return facts(get_data())


def get_details(page: str):
    return details(page, get_facts())


def link(page_key: str, label: str, icon: str | None = None) -> None:
    """Lien vers une sous-page (ouvre la bonne rubrique sur le bon onglet)."""
    if not st.session_state.get("_pages"):
        return
    if st.button(label, icon=icon, key=f"lnk_{page_key}_{zlib.crc32(label.encode())}", type="tertiary"):
        from ui.shell import go_to
        go_to(page_key)


def span(series) -> str:
    s = series.dropna()
    return years_compact(s.index) if len(s) else "—"
