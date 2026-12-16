"""Filtres globaux : définition, application et portée (sans Streamlit, testable).

Règle : un filtre n'agit que sur les données qui possèdent la dimension correspondante. Les séries nationales
(effectifs, taux brut, budgets, dépense par étudiant, chômage, IAFE) ne sont jamais ventilées par territoire :
les filtres géographiques ne les modifient pas, et chaque page l'indique.
"""
from __future__ import annotations
import pandas as pd

GEO = ["g_reg", "g_pref", "g_com"]
OFFRE = ["g_cat", "g_stat", "g_assain", "g_per"]
ES = ["g_es_type", "g_es_stat"]
YEARS = "g_years"
ALL_KEYS = GEO + OFFRE + ES + [YEARS]
YEAR_BOUNDS = (2006, 2022)
PERIODES_CREATION = ["Avant 2000", "2000–2009", "2010–2015", "2016–2021", "Non datée"]

LABELS = {"g_reg": "Région", "g_pref": "Préfecture", "g_com": "Commune", "g_cat": "Catégorie de formation", "g_stat": "Statut d'activité",
          "g_assain": "Assainissement", "g_per": "Période de création", "g_es_type": "Type d'établissement (ES)", "g_es_stat": "Statut public/privé (ES)",
          YEARS: "Période (années)"}

# Groupes de filtres et données concernées
GROUPS = {
    "geo": ("Territoire", GEO),
    "offre": ("Attributs de l'offre technique", OFFRE),
    "es": ("Établissements d'ES", ES),
    "years": ("Période", [YEARS]),
}

# Portée par page : groupes appliqués et indicateurs explicitement non concernés
SCOPE = {
    "home": dict(applies=["geo", "offre"], note="Filtres appliqués à l'aperçu de l'offre technique (carte, comptage) ; les indicateurs nationaux ne sont pas ventilés."),
    "offre": dict(applies=["geo", "offre"], note="Tous les visuels de cette page sont filtrés."),
    "superieur": dict(applies=["years", "es", "geo"], note="Période : séries nationales. Région, type, statut : établissements d'ES (2018) uniquement ; préfecture/commune et séries nationales non concernées."),
    "financement": dict(applies=["years"], note="Séries nationales : aucun filtre territorial ne s'applique."),
    "insertion": dict(applies=["years"], note="Série nationale : aucun filtre territorial, aucune filière."),
    "adequation": dict(applies=["geo"], note="Territoire : liste du score de capacité (scores non recalculés). IAFE : national, non filtré."),
    "methodologie": dict(applies=[], note="Page de référence : aucun filtre ne s'applique."),
    "priorites": dict(applies=[], note="Recommandations nationales : aucun filtre ne s'applique."),
}


def _get(state, key, default=None):
    v = state.get(f"f_{key}", default)
    return v if v not in (None, [], ()) else default


def years(state, lo: int | None = None, hi: int | None = None) -> tuple[int, int]:
    """Période choisie, bornée à la disponibilité de la source (lo, hi)."""
    a, b = _get(state, YEARS, YEAR_BOUNDS)
    lo = YEAR_BOUNDS[0] if lo is None else lo
    hi = YEAR_BOUNDS[1] if hi is None else hi
    return max(int(a), lo), min(int(b), hi)


def years_active(state) -> bool:
    return tuple(_get(state, YEARS, YEAR_BOUNDS)) != YEAR_BOUNDS


def apply_offre(et: pd.DataFrame, state) -> pd.DataFrame:
    f = et
    for key, col in [("g_reg", "region_nom_bdd"), ("g_pref", "prefecture_nom_bdd"), ("g_com", "commune_nom_bdd"), ("g_cat", "categorie"), ("g_stat", "statut_activite"), ("g_assain", "assainissement")]:
        v = _get(state, key)
        if v:
            f = f[f[col].isin(v)]
    per = _get(state, "g_per")
    if per:
        f = f[f.periode_creation.fillna("Non datée").astype(str).isin(per)]
    return f


def apply_es(es: pd.DataFrame, state) -> pd.DataFrame:
    """Établissements d'ES (2018) : région (correspondance ville → région du notebook), type, statut."""
    f = es
    for key, col in [("g_reg", "region"), ("g_es_type", "type"), ("g_es_stat", "statut")]:
        v = _get(state, key)
        if v:
            f = f[f[col].isin(v)]
    return f


def apply_territories(terr: pd.DataFrame, state) -> pd.DataFrame:
    """Lignes du data mart territorial (régions, préfectures) correspondant à la sélection géographique."""
    f = terr
    reg, pref = _get(state, "g_reg"), _get(state, "g_pref")
    if reg:
        f = f[f.region.isin(reg)]
    if pref:
        f = f[(f.niveau != "Préfecture") | f.territoire.isin(pref)]
    return f


def active_items(state, groups: list[str] | None = None) -> list[tuple[str, str, str]]:
    """Filtres actifs : (clé, libellé, valeur lisible), éventuellement restreints à certains groupes."""
    keys = ALL_KEYS if groups is None else [k for g in groups for k in GROUPS[g][1]]
    out = []
    for k in keys:
        if k == YEARS:
            if years_active(state):
                a, b = _get(state, YEARS)
                out.append((k, LABELS[k], f"{a}–{b}"))
            continue
        v = _get(state, k)
        if v:
            out.append((k, LABELS[k], ", ".join(map(str, v)) if len(v) <= 3 else f"{len(v)} valeurs"))
    return out


def inactive_for_page(state, page: str) -> list[tuple[str, str, str]]:
    """Filtres actifs qui ne s'appliquent PAS à la page (affichés comme « sans effet ici »)."""
    applies = SCOPE[page]["applies"]
    on = {k for k, *_ in active_items(state, applies)}
    if page == "superieur":  # préfecture et commune n'ont pas d'équivalent pour les établissements d'ES
        on -= {"g_pref", "g_com"}
    return [it for it in active_items(state) if it[0] not in on]
