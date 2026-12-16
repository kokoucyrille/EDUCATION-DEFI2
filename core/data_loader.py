"""Chargement et validation des data marts (sans Streamlit : réutilisable par les tests et le rapport PDF)."""
from __future__ import annotations
from dataclasses import dataclass
import pandas as pd
import numpy as np
from . import config as C

MART_NAMES = ["dm_formation_territoriale", "dm_formation_etablissements", "dm_enseignement_superieur", "dm_etablissements_es",
              "dm_inscriptions", "dm_financement", "dm_insertion", "dm_iafe", "dm_kpi_dashboard"]


@dataclass
class Data:
    marts: dict
    panel: pd.DataFrame
    tables: dict
    indicators: dict
    quality: dict
    rep_totaux: pd.DataFrame
    synthese_md: str

    # ---- accès aux séries (index = année, NaN = non disponible) ----
    def series(self, code: str) -> pd.Series:
        m = self.marts
        if code == "ger":
            s = m["dm_inscriptions"].set_index("annee")["ger"]
        elif code in ("effectifs", "etud_100k", "etud_pub_100k", "tx_insc_bac"):
            s = m["dm_inscriptions"].set_index("annee")[code]
        elif code == "chom":
            s = m["dm_insertion"].set_index("annee")["chomage_diplomes_pct"]
        else:
            for name in ("dm_enseignement_superieur", "dm_financement"):
                d = m[name]
                if code in set(d["indicateur"]):
                    s = d[d["indicateur"] == code].set_index("annee")["valeur"]
                    break
            else:
                raise KeyError(f"Indicateur absent des data marts : {code}")
        return s.dropna().sort_index()

    def kpi(self, name: str) -> pd.Series:
        d = self.marts["dm_kpi_dashboard"]
        return d[d["kpi"] == name].iloc[0]


def _read(path, **kw) -> pd.DataFrame:
    return pd.read_csv(path, **kw)


def load_data() -> Data:
    marts = {n: _read(C.MARTS / f"{n}.csv") for n in MART_NAMES}
    panel = _read(C.REFERENCE / "panel_annuel.csv")
    tables = {p.stem: _read(p) for p in C.TABLES.glob("*.csv")}
    indicators = {p.stem: _read(p) for p in C.INDICATORS.glob("*.csv")}
    quality = {p.stem: _read(p) for p in C.QUALITY.glob("*.csv")}
    rep = _read(C.REFERENCE / "rep_totaux_publies.csv")
    md = (C.REFERENCE / "synthese_executive.md").read_text(encoding="utf-8")
    return Data(marts, panel, tables, indicators, quality, rep, md)


def validate_marts(marts: dict) -> pd.DataFrame:
    """Contrôle de chaque data mart : dimensions, doublons, valeurs manquantes, valeurs inattendues."""
    rows = []
    key = {"dm_formation_etablissements": ["etab_id"], "dm_enseignement_superieur": ["annee", "indicateur"], "dm_financement": ["annee", "indicateur"],
           "dm_inscriptions": ["annee"], "dm_insertion": ["annee"], "dm_iafe": ["modele", "annee"], "dm_kpi_dashboard": ["kpi"],
           "dm_etablissements_es": ["ville", "type", "statut"], "dm_formation_territoriale": ["niveau", "territoire", "region", "prefecture"]}
    for n, d in marts.items():
        k = key.get(n)
        dup = int(d.duplicated(k).sum()) if k else int(d.duplicated().sum())
        num = d.select_dtypes("number")
        inf = int(np.isinf(num.to_numpy(dtype=float)).sum()) if not num.empty else 0
        neg = 0
        if "valeur" in d.columns and n in ("dm_financement", "dm_enseignement_superieur"):
            neg = int((d["valeur"] < 0).sum())
        rows.append(dict(data_mart=n, lignes=len(d), colonnes=d.shape[1], doublons_cle=dup, cellules_manquantes=int(d.isna().sum().sum()),
                         valeurs_infinies=inf, valeurs_negatives_inattendues=neg,
                         statut="OK" if (dup == 0 and inf == 0 and neg == 0) else "À examiner"))
    return pd.DataFrame(rows)
