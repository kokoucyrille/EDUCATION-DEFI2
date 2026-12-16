"""Tests des data marts, des calculs et de la fidélité aux données."""
import os
import zipfile
import io
import numpy as np
import pandas as pd
import pytest
from core import config as C
from core.data_loader import load_data, validate_marts, MART_NAMES
from core.metrics import calculate_growth, cagr, iafe_socle, WEIGHTS_A, WEIGHTS_B, pair_stats, concentration
from core.content import facts, apply_filters, es_shares_lome, kpi_cards_data, reco_display
from core.formatting import fmt_num, fmt_pct, years_compact


@pytest.fixture(scope="module")
def D():
    return load_data()


def test_all_marts_load_and_valid(D):
    assert set(D.marts) == set(MART_NAMES)
    v = validate_marts(D.marts)
    assert (v.lignes > 0).all()
    assert (v.statut == "OK").all(), v[v.statut != "OK"]


def test_headline_figures(D):
    F = facts(D)
    assert F["n_etab"] == 254
    assert D.series("effectifs")[2019] == 99820
    assert D.series("effectifs")[2014] == 72129
    assert D.series("chom")[2022] == pytest.approx(7.068, abs=1e-3)
    assert round(F["iafe"][2019], 1) == 44.4 and round(F["iafe"][2015], 1) == 40.3 and round(F["iafe"][2017], 1) == 33.1
    assert F["iafe_worst"] == 2017
    assert round(D.series("ger")[2010], 1) == 8.9 and round(D.series("ger")[2020], 1) == 14.9
    assert round(F["ex18"], 1) == 84.4 and round(F["ex16"], 1) == 99.0
    assert round(F["dep17"], 1) == 77.2 and round(F["dep_chg"]) == -31
    assert round(F["fem19"], 1) == 51.5 and round(F["stem19"], 2) == 23.62 and round(F["fstem19"], 1) == 15.6
    assert (F["ratio16"], F["ratio17"], F["ratio19"]) == (128, 101, 91)
    assert F["es_total"] == 73 and round(F["part_maritime"]) == 60 and round(F["part_grand_lome"]) == 59 and F["k80"] == 6 and F["n_pref"] == 32
    assert round(F["cagr_eff"], 1) == 6.7
    assert 77 <= round(F["lome_min"]) and round(F["lome_max"]) <= 78


def test_chomage_not_interpolated_not_regional(D):
    s = D.series("chom")
    assert list(s.index) == [2006, 2010, 2011, 2015, 2017, 2019, 2022]
    ins = D.marts["dm_insertion"]
    assert not {"region", "prefecture", "commune", "filiere", "territoire"} & set(ins.columns)
    assert len(ins) == 7


def test_missing_years_stay_missing(D):
    assert 2018 not in D.series("effectifs").index
    g = calculate_growth(D.series("effectifs"))
    assert np.isnan(g.loc[2018, "croissance_pct"]) and np.isnan(g.loc[2019, "croissance_pct"])   # pas de croissance sur années non consécutives
    assert g.loc[2015, "croissance_pct"] == pytest.approx((75045 / 72129 - 1) * 100)
    assert list(D.series("filles_stem_pct").index) == [2018, 2019]
    assert list(D.series("ratio_etud_ens").index) == [2016, 2017, 2019]


def test_series_match_panel(D):
    p = D.panel.set_index("annee")
    for code in ["effectifs", "ger", "chom", "stem_pct", "femmes_pct", "bud_sup_vote", "bud_sup_exec", "taux_exec_sup", "dep_pibhab", "ratio_etud_ens", "dep_etud_fcfa", "etud_100k"]:
        s = D.series(code); ref = p[code].dropna()
        common = s.index.intersection(ref.index)
        assert len(common) == len(s), f"{code} : années du data mart absentes du panel"
        pd.testing.assert_series_equal(s.loc[common].astype(float), ref.loc[common].astype(float), check_names=False, check_index_type=False, obj=code)


def test_iafe_recomputation_matches_mart(D):
    mart = D.marts["dm_iafe"]; s = mart[mart.modele == "IAFE-socle"].set_index("annee")
    a = iafe_socle(D.panel, WEIGHTS_A)["iafe"]; b = iafe_socle(D.panel, WEIGHTS_B)["iafe"]
    for y in (2015, 2017, 2019):
        assert a[y] == pytest.approx(s.loc[y, "iafe_A"], abs=1e-6); assert b[y] == pytest.approx(s.loc[y, "iafe_B"], abs=1e-6)


def test_budget_consistency(D):
    bv, be, te = D.series("bud_sup_vote"), D.series("bud_sup_exec"), D.series("taux_exec_sup")
    assert (te == be / bv * 100).all() or np.allclose(te, be / bv * 100)
    assert bv[2013] == pytest.approx(22112, abs=1) and bv[2018] == pytest.approx(38134.6, abs=0.5)
    nat = D.series("bud_nat_vote"); edu = D.series("bud_edu_vote")
    assert (bv <= edu).all() and (edu <= nat).all()


def test_geography(D):
    et = D.marts["dm_formation_etablissements"]
    assert et.etab_id.is_unique and len(et) == 254
    assert et.lon.between(-0.15, 1.81).all() and et.lat.between(6.10, 11.14).all()
    assert set(et.region_nom_bdd) == set(C.REGION_ORDER)
    assert et.groupby("prefecture_nom_bdd").region_nom_bdd.nunique().max() == 1
    assert not et.duplicated(["lon", "lat", "etab_nom"]).any()


def test_filters(D):
    et = D.marts["dm_formation_etablissements"]
    assert len(apply_filters(et)) == 254
    mar = apply_filters(et, reg=["Maritime"]); assert len(mar) == 153
    assert len(apply_filters(et, reg=["Maritime"], pref=["Golfe"])) == 96
    assert len(apply_filters(et, pref=["Golfe", "Agoè-Nyivé"])) == int(et.grand_lome.sum()) == 149
    assert len(apply_filters(et, reg=["Savanes"], cat=["Licence"])) <= len(apply_filters(et, reg=["Savanes"]))
    assert len(apply_filters(et, reg=["Maritime"], stat=["Fermé"])) == (mar.statut_activite == "Fermé").sum()


def test_concentration(D):
    et = D.marts["dm_formation_etablissements"]; c = concentration(et.prefecture_nom_bdd.value_counts())
    assert c["total"] == 254 and c["k80"] == 6 and 1900 < c["hhi"] < 2200


def test_pair_stats_small_n_guard(D):
    r = pair_stats(D.series("bud_sup_exec"), D.series("chom"))
    assert r["N"] == 2 and np.isnan(r["rho"]) and r["statut"].startswith("Non analysable")
    r = pair_stats(D.series("dep_pibhab"), D.series("chom")); assert r["N"] == 4 and not np.isnan(r["p_rho"])


def test_es_lome_robust(D):
    sh = es_shares_lome(D)
    for k in ("decomposition", "total_public", "total_prive"):
        assert 76 < sh[k] < 79


def test_kpis_have_required_metadata(D):
    cards = kpi_cards_data(D)
    assert len(cards) == 12
    for c in cards:
        assert c["periode"] and c["preuve"] in C.EVIDENCE and c["tooltip"] and c["unit"] is not None


def test_recommendations_respect_caution(D):
    r = reco_display(D)
    assert len(r) == 7
    txt = " ".join(r.astype(str).agg(" ".join, axis=1))
    assert "sous-dotés" not in txt and "peu dotées" not in txt


def test_formatting():
    assert fmt_num(99820) == "99\u00a0820" and fmt_num(7.068, 2) == "7,07" and fmt_pct(84.44) == "84,4\u00a0%" and fmt_num(float("nan")) == "n.d."
    assert years_compact([2014, 2015, 2016, 2017, 2019]) == "2014–2017, 2019"


def test_sources_metadata_complete():
    assert len(C.DATASETS) == 7
    for d in C.DATASETS:
        assert d["fiche"].startswith("https://opendata.gouv.tg/datasets/") and d["producteur"] and d["licence"] and d["maj_fiche"]


@pytest.mark.skipif(not os.environ.get("RAW_ZIP"), reason="DataEducation2.zip non fourni (variable RAW_ZIP)")
def test_points_match_raw_geojson(D):
    import geopandas as gpd, glob, tempfile
    with tempfile.TemporaryDirectory() as t:
        zipfile.ZipFile(os.environ["RAW_ZIP"]).extractall(t)
        g = gpd.read_file(glob.glob(t + "/**/*20_23_39.json", recursive=True)[0])
        raw = sorted(zip(np.round(g.geometry.x, 5), np.round(g.geometry.y, 5)))
    et = D.marts["dm_formation_etablissements"]
    mine = sorted(zip(np.round(et.lon, 5), np.round(et.lat, 5)))
    from scipy.spatial import cKDTree
    d, _ = cKDTree(np.array(raw)).query(np.array(mine))
    assert d.max() < 2e-5          # tout point affiché existe dans la source (tolérance ≈ 2 m)
    assert len(raw) - len(mine) == 2   # seuls 2 quasi-doublons sont exclus
