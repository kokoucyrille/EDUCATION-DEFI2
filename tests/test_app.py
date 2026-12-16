"""Tests d'interface : rendu sans erreur de chaque page, filtres globaux persistants, portée des filtres, état vide,
fenêtre « Détails », thème sombre, panneau des filtres, application complète."""
import html
import pytest
from streamlit.testing.v1 import AppTest
from tests.conftest import ROOT

PAGES = ["home", "offre", "superieur", "financement", "insertion", "adequation", "priorites", "methodologie"]


def page(key, state=None):
    code = f"""
import sys; sys.path.insert(0, {str(ROOT)!r})
import streamlit as st
from ui import theme; theme.inject_css()
from views import {key}
st.session_state.setdefault('_pages', {{}})
{key}.render()
"""
    at = AppTest.from_string(code, default_timeout=120)
    for k, v in (state or {}).items():
        at.session_state[k] = v
    return at.run()


def md(at):
    return html.unescape(" ".join(m.value for m in at.markdown))


@pytest.mark.parametrize("key", PAGES)
def test_page_renders_without_exception(key):
    at = page(key)
    assert not at.exception, [e.value for e in at.exception]
    t = md(at)
    assert "bn-title" in t                                  # bandeau de page sur chaque page
    assert 'class="scope"' not in t                         # aucun filtre actif : pas de ligne de filtres
    assert any(b.label == "Détails" for b in at.button)      # bouton Détails présent


@pytest.mark.parametrize("key", PAGES)
def test_page_renders_in_dark_theme(key):
    at = page(key, {"f_dark": True})
    assert not at.exception, [e.value for e in at.exception]
    assert "color-scheme: dark" in md(at)


@pytest.mark.parametrize("key", PAGES)
def test_every_page_has_template_kpi_column(key):
    t = md(page(key))
    assert t.count('<div class="kpis">') == 1                           # colonne d'indicateurs du gabarit (col-kpi), sur chaque page
    assert t.count('class="kpi kpi-') >= 4 and 'class="kpi-val"' in t and 'kpi-ico' in t
    assert 'class="viz-foot"' not in t                                 # aucune ligne de source sous les visuels


def test_home_has_kpi_column_and_recommendation():
    at = page("home"); t = md(at).replace("\u00a0", " ")
    assert t.count('class="kpi kpi-') == 5
    assert "99 820" in t and "Recommandation" in t and "Priorité 1" in t
    assert "OBSERVATION" in t                                # statut de preuve conservé dans les infobulles


def test_details_dialog_opens():
    at = page("home")
    next(b for b in at.button if b.label == "Détails").click().run()
    assert not at.exception
    t = md(at)
    for head in ("Contexte et objectif", "Résultats clés", "Méthode et définitions", "Sources, périodes et niveaux géographiques", "Limites d'interprétation", "Décisions ou actions suggérées"):
        assert head in t
    assert "99 820" in t.replace(" ", " ")


def test_offre_global_filters_apply_and_persist():
    t = md(page("offre")).replace(" ", " ")
    assert "254" in t and "Ministère de l’Éducation nationale" in t     # sous-titre du bandeau = ministère, comme le gabarit
    t = md(page("offre", {"f_g_reg": ["Maritime"]})).replace(" ", " ")
    assert "153 / 254 établissements" in t and "Région : Maritime" in t
    t = md(page("offre", {"f_g_reg": ["Maritime"], "f_g_pref": ["Golfe"]})).replace(" ", " ")
    assert "96 / 254 établissements" in t
    t = md(page("offre", {"f_g_reg": ["Kara"]})).replace(" ", " ")
    assert "36 / 254 établissements" in t


def test_offre_empty_state():
    at = page("offre", {"f_g_reg": ["Savanes"], "f_g_cat": ["Licence"], "f_g_stat": ["Fermé"]})
    assert not at.exception
    assert any("Aucun résultat" in i.value for i in at.info)


def test_national_pages_flag_geographic_filters_as_not_applicable():
    for key in ("financement", "insertion"):
        t = md(page(key, {"f_g_reg": ["Kara"]}))
        assert "Région : sans effet ici" in t, key
        assert "Région : Kara" not in t, key


def test_year_filter_limits_series_and_handles_empty():
    at = page("insertion", {"f_g_years": (2012, 2014)})
    assert not at.exception and any("Aucune observation entre 2012 et 2014" in i.value for i in at.info)
    at = page("financement", {"f_g_years": (2006, 2010)})
    assert not at.exception and any("2013–2018 seulement" in i.value for i in at.info)


def test_superieur_indicator_selector_and_es_filters():
    at = page("superieur"); at.selectbox(key="_w_s_ind").select("ratio_etud_ens").run()
    assert not at.exception and at.selectbox(key="_w_s_ind").value == "ratio_etud_ens"
    t = md(page("superieur", {"f_g_es_stat": ["Public"]})).replace(" ", " ")
    assert "Statut public/privé (ES) : Public" in t


def test_insertion_has_no_territorial_widget():
    at = page("insertion")
    assert not at.multiselect and not at.selectbox
    assert "Observations disponibles" in md(at)                         # série nationale : indicateurs sans ventilation territoriale


def test_adequation_simulator_zero_weights():
    at = page("adequation")
    for k in ("sim_w1", "sim_w2", "sim_w3"):
        at.slider(key=k).set_value(0)
    at.run()
    assert not at.exception and any("pondération" in i.value for i in at.info)


def test_methodologie_sources_listed():
    at = page("methodologie"); assert not at.exception
    assert len(at.tabs) == 7


def test_full_app_shell_and_filter_panel():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=180).run()
    assert not at.exception, [e.value for e in at.exception]
    labels = [b.label for b in at.button]
    assert "Filtres" in labels and "Détails" in labels
    assert at.session_state["f_dark"] is False                          # thème clair initial
    assert at.button(key="btn_theme") is not None
    at.button(key="btn_filters").click().run()                           # ouverture du panneau global
    assert not at.exception
    assert at.multiselect(key="_w_g_reg") is not None and at.slider(key="_w_g_years") is not None
    at.multiselect(key="_w_g_reg").select("Maritime").run()
    assert at.session_state["f_g_reg"] == ["Maritime"]
    import pandas as pd
    et = pd.read_csv(ROOT / "data" / "marts" / "dm_formation_etablissements.csv")
    assert "153 / 254 établissements techniques" in md(at)
    assert set(at.multiselect(key="_w_g_pref").options) == set(et[et.region_nom_bdd == "Maritime"].prefecture_nom_bdd)
    at.multiselect(key="_w_g_pref").select("Golfe").run()
    commune = et.loc[(et.region_nom_bdd == "Maritime") & (et.prefecture_nom_bdd == "Golfe"), "commune_nom_bdd"].iloc[0]
    at.multiselect(key="_w_g_com").select(commune).run()
    at.multiselect(key="_w_g_reg").set_value(["Kara"]).run()
    assert not at.exception
    assert at.session_state["f_g_pref"] == at.session_state["_w_g_pref"] == []
    assert at.session_state["f_g_com"] == at.session_state["_w_g_com"] == []
    assert set(at.multiselect(key="_w_g_pref").options) == set(et[et.region_nom_bdd == "Kara"].prefecture_nom_bdd)
    assert "36 / 254 établissements techniques" in md(at)
    at.button(key="fp_close").click().run()                              # fermeture : le filtre est conservé
    assert at.session_state["f_g_reg"] == ["Kara"] and at.session_state["f_g_pref"] == []
    at.button(key="btn_theme").click().run()
    assert at.session_state["f_dark"] is True and not at.exception
    at.button(key="btn_filters").click().run()
    at.button(key="reset_all").click().run()
    assert not at.exception
    assert at.session_state["f_g_reg"] == at.session_state["_w_g_reg"] == []
    assert at.session_state["f_g_pref"] == at.session_state["_w_g_pref"] == []
    assert at.session_state["f_g_com"] == at.session_state["_w_g_com"] == []
    assert at.session_state["f_g_years"] == at.session_state["_w_g_years"] == (2006, 2022)
    assert 'class="scope"' not in md(at) and 'class="kpi-val">254</div>' in md(at)


def test_navigation_has_at_most_four_sections_and_subpages_switch():
    from core import config as C
    assert len(C.SECTIONS) <= 4
    assert {sub for *_, subs in C.SECTIONS for sub, _ in subs} == set(PAGES) - {"adequation"}
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=180).run()
    assert not at.exception
    code = f"""
import sys; sys.path.insert(0, {str(ROOT)!r})
import streamlit as st
from ui import theme, shell; theme.inject_css()
from views import offre, superieur
st.session_state.setdefault('_pages', {{}})
dict(offre=offre, superieur=superieur)[shell.section('formation')].render()
"""
    at = AppTest.from_string(code, default_timeout=120).run()
    assert not at.exception and "Offre territoriale" in md(at)
    at.button_group(key="sub_formation").set_value("superieur").run() if hasattr(at, "button_group") else at.get("button_group")[0].set_value("superieur").run()
    assert not at.exception and "Enseignement supérieur et inscriptions" in md(at)
