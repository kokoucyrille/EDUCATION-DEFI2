"""Tests des nouvelles briques : filtres globaux, contributions de l'IAFE, contenus « Détails », thème sombre des graphiques."""
import numpy as np
import pandas as pd
import pytest
from core import config as C
from core import filters_logic as FL
from core.data_loader import load_data
from core.content import facts, iafe_contrib_table
from core.details import details
from ui import charts as G


@pytest.fixture(scope="module")
def D():
    return load_data()


def S(**kw):
    return {f"f_{k}": v for k, v in kw.items()}


def test_apply_offre_combines_and_ignores_empty(D):
    et = D.marts["dm_formation_etablissements"]
    assert len(FL.apply_offre(et, {})) == 254
    assert len(FL.apply_offre(et, S(g_reg=[]))) == 254
    assert len(FL.apply_offre(et, S(g_reg=["Maritime"]))) == 153
    assert len(FL.apply_offre(et, S(g_reg=["Maritime"], g_pref=["Golfe"]))) == 96
    nd = FL.apply_offre(et, S(g_per=["Non datée"]))
    assert len(nd) == et.periode_creation.isna().sum() == 31


def test_apply_es_and_territories(D):
    es = D.marts["dm_etablissements_es"]
    assert FL.apply_es(es, {}).nombre.sum() == 73
    assert FL.apply_es(es, S(g_es_stat=["Privé"])).nombre.sum() / 73 * 100 == pytest.approx(D.marts["dm_etablissements_es"].query("statut == 'Privé'").nombre.sum() / 73 * 100)
    terr = D.marts["dm_formation_territoriale"]
    sel = FL.apply_territories(terr, S(g_reg=["Kara"]))
    assert set(sel.region) == {"Kara"} and "Kara" in set(sel.territoire)


def test_years_clamped_to_source():
    assert FL.years({}, 2013, 2018) == (2013, 2018)
    assert FL.years(S(g_years=(2015, 2022)), 2013, 2018) == (2015, 2018)
    lo, hi = FL.years(S(g_years=(2006, 2010)), 2013, 2018)
    assert lo > hi  # fenêtre vide → la page affiche un état « aucune donnée »
    assert not FL.years_active({}) and FL.years_active(S(g_years=(2010, 2020)))


def test_scope_national_pages_never_take_geography():
    for page in ("financement", "insertion"):
        assert "geo" not in FL.SCOPE[page]["applies"]
    st = S(g_reg=["Kara"], g_years=(2010, 2020))
    off = {k for k, *_ in FL.inactive_for_page(st, "financement")}
    assert off == {"g_reg"}
    off_es = {k for k, *_ in FL.inactive_for_page(S(g_pref=["Kozah"]), "superieur")}
    assert off_es == {"g_pref"}  # la préfecture n'a pas d'équivalent pour les établissements d'ES


def test_iafe_contrib_table_matches_mart_and_marks_missing(D):
    soc = iafe_contrib_table(D, "IAFE-socle")
    assert list(soc.index) == [2015, 2017, 2019] and "Capacité" not in soc.columns
    rows = D.marts["dm_iafe"].query("modele == 'IAFE-socle'").set_index("annee")
    assert np.allclose(soc.sum(axis=1).values, rows.iafe_A.values)          # somme des contributions = IAFE
    assert soc.loc[2019].round(1).sum() == pytest.approx(44.4, abs=0.1)
    ext = iafe_contrib_table(D, "IAFE-étendu")
    assert np.isnan(ext.loc[2015, "Capacité"])                                # ratio absent en 2015 : n.d., pas 0
    assert ext.loc[2019, "Capacité"] == pytest.approx(25.0)


def test_iafe_contrib_chart_is_not_empty_and_categorical(D):
    for model in ("IAFE-socle", "IAFE-étendu"):
        t = iafe_contrib_table(D, model)
        fig = G.iafe_contrib(t)
        bars = [tr for tr in fig.data if tr.type == "bar"]
        assert len(bars) == t.shape[1] and all(len(b.x) == 3 for b in bars)
        assert fig.layout.xaxis.type == "category" and list(fig.layout.xaxis.categoryarray) == ["2015", "2017", "2019"]
        assert fig.layout.xaxis.range is None and all(b.width is None for b in bars)   # aucune plage/largeur imposée
        assert fig.layout.yaxis.range[1] >= np.nanmax(t.sum(axis=1)) and fig.layout.yaxis.range[0] == 0


def test_no_chart_title_is_none():
    fig = G.timeseries({"x": pd.Series([1.0, 2.0], index=[2014, 2015])}, {}, "u")
    assert fig.layout.title.text == ""


def test_dark_theme_recolors_but_keeps_meaning():
    fig = G.region_bar(pd.Series({"Maritime": 3, "Kara": 1}))
    dark = G.apply_theme(fig, True)
    assert dark.layout.paper_bgcolor == C.TOKENS["dark"]["panel"]
    assert dark.data[0].marker.color == C.DARK_COLOR_MAP[fig.data[0].marker.color]   # même sens, contraste adapté au fond sombre
    assert G.apply_theme(fig, False) is fig
    m = G.map_points(load_data().marts["dm_formation_etablissements"].head(20))
    assert G.apply_theme(m, True).layout.map.style == "carto-darkmatter"


def test_details_every_page_has_six_sections(D):
    F = facts(D)
    for key, *_ in C.PAGES:
        title, secs = details(key, F)
        heads = [h for h, _ in secs]
        for h in ("Contexte et objectif", "Résultats clés", "Méthode et définitions", "Sources, périodes et niveaux géographiques", "Limites d'interprétation", "Décisions ou actions suggérées"):
            assert h in heads, (key, h)
    body = " ".join(b for _, b in details("home", F)[1]).replace("\u00a0", " ")
    for v in ("254", "99 820", "7,068", "44,4"):
        assert v in body
    gl = dict(details("superieur", F)[1])["Mini-glossaire"]
    assert "aucun cycle scolaire" in gl and "Non disponible" in gl
