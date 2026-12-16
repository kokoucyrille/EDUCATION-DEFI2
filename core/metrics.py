"""Calculs métier reproduisant ceux du notebook (croissance, CAGR, Pareto, corrélations, IAFE)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy import stats


def calculate_growth(s: pd.Series) -> pd.DataFrame:
    """Variation, croissance (%) et indice base 100. Calculés UNIQUEMENT entre années consécutives (aucune interpolation)."""
    s = s.dropna().sort_index()
    if s.empty:
        return pd.DataFrame(columns=["valeur", "variation", "croissance_pct", "indice_base100"])
    full = s.reindex(range(int(s.index.min()), int(s.index.max()) + 1))
    prev = full.shift(1)
    out = pd.DataFrame({"valeur": full})
    out["variation"] = full - prev
    out["croissance_pct"] = (full - prev) / prev * 100
    out["indice_base100"] = full / full.dropna().iloc[0] * 100
    return out


def cagr(v0: float, v1: float, years: float) -> float:
    return ((v1 / v0) ** (1 / years) - 1) * 100


def evidence_status(n: int) -> str:
    if n < 3:
        return "Non analysable (N<3)"
    if n < 5:
        return "Indicatif (N=3–4)"
    if n < 8:
        return "Limité (N=5–7)"
    return "Acceptable (N≥8)"


def pair_stats(x: pd.Series, y: pd.Series) -> dict:
    """Corrélations descriptives sur les années communes ; p-values seulement si N ≥ 4 ; jamais de causalité."""
    d = pd.concat([x, y], axis=1).dropna()
    n = len(d)
    res = dict(N=n, annees=list(map(int, d.index)), rho=np.nan, r=np.nan, p_rho=np.nan, statut=evidence_status(n))
    if n >= 3 and d.iloc[:, 0].nunique() > 1 and d.iloc[:, 1].nunique() > 1:
        res["r"] = float(stats.pearsonr(d.iloc[:, 0], d.iloc[:, 1])[0])
        rho, p = stats.spearmanr(d.iloc[:, 0], d.iloc[:, 1])
        res["rho"] = float(rho)
        if n >= 4:
            res["p_rho"] = float(p)
    return res


def concentration(counts: pd.Series) -> dict:
    """HHI, parts Top-1/3/5 et nombre de territoires nécessaires pour atteindre 80 % (Pareto)."""
    c = counts[counts > 0].sort_values(ascending=False)
    if c.empty:
        return dict(n_territoires=0, total=0, hhi=np.nan, top1=np.nan, top3=np.nan, top5=np.nan, k80=0)
    p = c / c.sum()
    k80 = int((p.cumsum() < 0.8).sum() + 1)
    return dict(n_territoires=len(c), total=int(c.sum()), hhi=float((p ** 2).sum() * 10000), top1=float(p.iloc[0] * 100),
                top3=float(p.iloc[:3].sum() * 100), top5=float(p.iloc[:5].sum() * 100), k80=k80)


def pareto_table(counts: pd.Series) -> pd.DataFrame:
    c = counts[counts > 0].sort_values(ascending=False).rename("n").to_frame()
    c["part_pct"] = c.n / c.n.sum() * 100
    c["cumul_pct"] = c.part_pct.cumsum()
    return c


# ---------------- IAFE : recalcul identique à celui du notebook ----------------
IAFE_SOCLE_DIMS = {"Dynamique de formation": ["ger", "stem_pct"], "Financement": ["bud_sup_pib_pct"], "Insertion": ["chom"]}
IAFE_HIB = {"ger": True, "stem_pct": True, "bud_sup_pib_pct": True, "chom": False}
IAFE_REF_WINDOW = (2006, 2022)
IAFE_SOCLE_YEARS = [2015, 2017, 2019]
WEIGHTS_A = {"Dynamique de formation": 1 / 3, "Financement": 1 / 3, "Insertion": 1 / 3}
WEIGHTS_B = {"Dynamique de formation": 0.30, "Financement": 0.30, "Insertion": 0.40}


def minmax_norm(s: pd.Series, higher_is_better: bool, ref: pd.Series) -> pd.Series:
    r = ref.dropna()
    lo, hi = r.min(), r.max()
    sc = (s - lo) / (hi - lo) if hi > lo else pd.Series(np.nan, index=s.index)
    return sc if higher_is_better else 1 - sc


def normalization_params(panel: pd.DataFrame) -> pd.DataFrame:
    ref = panel.set_index("annee").loc[IAFE_REF_WINDOW[0]:IAFE_REF_WINDOW[1]]
    rows = []
    for c, hib in IAFE_HIB.items():
        s = ref[c].dropna()
        rows.append(dict(indicateur=c, minimum=s.min(), maximum=s.max(), N=len(s), annees=f"{int(s.index.min())}–{int(s.index.max())}", sens="↑ favorable" if hib else "↓ favorable (score inversé)"))
    return pd.DataFrame(rows)


def iafe_socle(panel: pd.DataFrame, weights: dict, years=IAFE_SOCLE_YEARS) -> dict:
    """Retourne scores par indicateur, par dimension, contributions et IAFE (0–100) pour les années demandées."""
    p = panel.set_index("annee")
    ref = p.loc[IAFE_REF_WINDOW[0]:IAFE_REF_WINDOW[1]]
    norm = pd.DataFrame({c: minmax_norm(ref[c], IAFE_HIB[c], ref[c]) for c in IAFE_HIB}).loc[years]
    dims = pd.DataFrame({d: norm[cols].mean(axis=1, skipna=True) for d, cols in IAFE_SOCLE_DIMS.items()})
    w = pd.Series(weights, dtype=float).reindex(dims.columns)
    avail = dims.notna()
    wm = avail.mul(w, axis=1)
    wm = wm.div(wm.sum(axis=1), axis=0)
    contrib = dims.fillna(0) * wm
    return dict(indicateurs=norm * 100, dimensions=dims * 100, contributions=contrib * 100, iafe=contrib.sum(axis=1) * 100, poids_effectifs=wm)
