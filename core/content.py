"""Contenus dérivés des données : faits clés, messages décisionnels, matrice objectifs → indicateurs → visualisations.

Tous les chiffres sont recalculés à partir des data marts (jamais saisis à la main) afin que le tableau de bord,
le rapport PDF et les tests restent cohérents.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from .data_loader import Data
from .formatting import fmt_num, fmt_pct, fmt_signed, years_compact
from .metrics import cagr, concentration, pair_stats


def _norm(s: str) -> str:
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", str(s).lower()) if not unicodedata.combining(c)).strip()


def es_shares_lome(D: Data) -> dict:
    """Part de Lomé dans l'offre d'ES selon les trois mesures disponibles (décomposition, Total/Public, Total/Privé)."""
    r = D.rep_totaux.copy()
    r["v"] = r.ville.map(_norm)
    r = r[r.v != "total"]
    parts = r[r.type != "Total"].groupby("v").valeur.sum()
    tp = r[(r.type == "Total") & (r.statut == "Public")].set_index("v").valeur
    tv = r[(r.type == "Total") & (r.statut == "Prive")].set_index("v").valeur
    return {"decomposition": parts["lome"] / parts.sum() * 100, "total_public": tp["lome"] / tp.sum() * 100, "total_prive": tv["lome"] / tv.sum() * 100,
            "n_decomp": int(parts.sum()), "n_lome": int(parts["lome"])}


def es_reconciliation(D: Data) -> pd.DataFrame:
    r = D.rep_totaux.copy(); r["v"] = r.ville.map(_norm)
    cities = r[r.v != "total"]
    parts = cities[cities.type != "Total"].groupby("ville").valeur.sum().rename("Somme type × statut (décomposition)")
    tp = cities[(cities.type == "Total") & (cities.statut == "Public")].set_index("ville").valeur.rename("« Total / Public » publié")
    tv = cities[(cities.type == "Total") & (cities.statut == "Prive")].set_index("ville").valeur.rename("« Total / Privé » publié")
    out = pd.concat([parts, tp, tv], axis=1).reset_index().rename(columns={"ville": "Ville"})
    out["Écart décomposition − Total/Public"] = out.iloc[:, 1] - out.iloc[:, 2]
    return out.sort_values("Somme type × statut (décomposition)", ascending=False)


def facts(D: Data) -> dict:
    m = D.marts
    et = m["dm_formation_etablissements"]
    f: dict = {}
    f["n_etab"] = len(et)
    reg = et.region_nom_bdd.value_counts()
    f["part_maritime"] = reg.get("Maritime", 0) / len(et) * 100
    f["part_grand_lome"] = et.grand_lome.mean() * 100
    c = concentration(et.prefecture_nom_bdd.value_counts())
    f.update(k80=c["k80"], n_pref=c["n_territoires"], hhi_pref=c["hhi"])
    eff, ger, chom = D.series("effectifs"), D.series("ger"), D.series("chom")
    f.update(eff14=eff[2014], eff19=eff[2019], cagr_eff=cagr(eff[2014], eff[2019], 5), ger10=ger[2010], ger14=ger[2014], ger17=ger[2017], ger19=ger[2019], ger20=ger[2020], cagr_ger=cagr(ger[2014], ger[2019], 5))
    f.update(fem19=D.series("femmes_pct")[2019], fem_first_parity=int(D.series("femmes_pct")[D.series("femmes_pct") >= 50].index.min()), stem15=D.series("stem_pct")[2015], stem19=D.series("stem_pct")[2019], fstem19=D.series("filles_stem_pct")[2019])
    rt = D.series("ratio_etud_ens"); f.update(ratio16=rt[2016], ratio17=rt[2017], ratio19=rt[2019])
    bv, be = D.series("bud_sup_vote"), D.series("bud_sup_exec"); te = D.series("taux_exec_sup")
    f.update(bud13=bv[2013], bud18=bv[2018], bud_growth18=(bv[2018] / bv[2017] - 1) * 100, ex16=te[2016], ex18=te[2018], ex_min=te.min(), ex_max=te.max())
    dp = D.series("dep_pibhab"); f.update(dep14=dp[2014], dep17=dp[2017], dep_chg=(dp[2017] / dp[2014] - 1) * 100)
    f.update(ch_min=chom.min(), ch_max=chom.max(), ch_last=chom.iloc[-1], ch_last_year=int(chom.index[-1]), ch_n=len(chom), ch19=chom[2019])
    iaf = m["dm_iafe"]; s = iaf[iaf.modele == "IAFE-socle"].set_index("annee")
    f["iafe"] = {int(k): float(v) for k, v in s.iafe_A.items()}
    f["iafe_worst"] = int(s.iafe_A.idxmin())
    f["iafe_B"] = {int(k): float(v) for k, v in s.iafe_B.items()}
    f["iafe_C1"] = {int(k): float(v) for k, v in s.iafe_C1.items()}
    es = m["dm_etablissements_es"]
    f["es_total"] = int(es.nombre.sum()); f["es_prive_pct"] = es[es.statut == "Privé"].nombre.sum() / es.nombre.sum() * 100
    f["es_univ"] = int(es[es.type == "Université"].nombre.sum())
    sh = es_shares_lome(D); f["lome_min"] = min(sh["decomposition"], sh["total_public"], sh["total_prive"]); f["lome_max"] = max(sh["decomposition"], sh["total_public"], sh["total_prive"])
    ren = lambda col, flag: float(et.loc[flag, col].mean() * 100)
    ok_s = ~et.statut_activite.str.startswith("Non renseigné"); ok_c = ~et.categorie.str.startswith("Non renseigné")
    f["pct_oper"] = ren("operationnel", ok_s); f["n_den_oper"] = int(ok_s.sum()); f["pct_cert"] = ren("certifiant", ok_c); f["n_den_cert"] = int(ok_c.sum())
    f["pub_stud_2019"] = D.series("part_public_etud")[2019]
    return f


def home_messages(D: Data, F: dict) -> list[dict]:
    return [
        dict(titre="Une offre technique très concentrée", page="offre", cible="Voir la carte",
             texte=f"<b>{fmt_pct(F['part_maritime'], 0)}</b> des {F['n_etab']} établissements inventoriés sont en région Maritime et <b>{fmt_pct(F['part_grand_lome'], 0)}</b> dans le Grand Lomé ; "
                   f"{F['k80']} préfectures sur {F['n_pref']} regroupent 80 % de l'offre observée. Sans population de référence, ce n'est pas une preuve de sous-dotation ailleurs."),
        dict(titre="L'accès progresse, la dépense par étudiant recule", page="financement", cible="Voir le financement",
             texte=f"Le taux brut d'inscription passe de <b>{fmt_pct(F['ger10'])}</b> (2010) à <b>{fmt_pct(F['ger20'])}</b> (2020) ; la dépense publique par étudiant recule de "
                   f"<b>{fmt_pct(abs(F['dep_chg']), 0)}</b> entre 2014 et 2017 (en % du PIB par habitant, dernière année disponible). Association observée, non causale."),
        dict(titre="Un vote budgétaire inégalement exécuté", page="financement", cible="Voir l'exécution",
             texte=f"Le budget supérieur voté augmente de {fmt_pct(F['bud_growth18'], 0)} en 2018 mais n'est exécuté qu'à <b>{fmt_pct(F['ex18'])}</b>, contre {fmt_pct(F['ex16'])} en 2016 "
                   f"(montants nominaux, unité supposée : millions de FCFA)."),
        dict(titre="L'insertion n'est pas mesurable finement", page="insertion", cible="Voir l'insertion",
             texte=f"Seules <b>{F['ch_n']} observations nationales</b> du chômage des diplômés existent (2006–2022) : pas de tendance robuste, aucune ventilation par filière ou territoire. "
                   f"La priorité est de produire ces données."),
    ]


def objectives_matrix(D: Data, F: dict) -> pd.DataFrame:
    rows = [
        ("1. Cartographier l'offre de formations techniques par territoire", "Établissements techniques géolocalisés (254), part régionale, Grand Lomé, opérationnalité, catégories",
         "Offre territoriale de formation technique : carte, agrégat par préfecture, Pareto",
         f"{fmt_pct(F['part_maritime'], 0)} en Maritime ; {fmt_pct(F['part_grand_lome'], 0)} dans le Grand Lomé ; {F['k80']} préfectures sur {F['n_pref']} = 80 %.",
         "Instantané non daté ; aucun effectif ni population de référence ; 15 champs publiés sur 216 documentés."),
        ("2. Analyser les indicateurs clés de l'ES (effectifs, féminisation, STEM, ratio étudiants/enseignants)", "Effectifs, part des femmes, part STEM, filles STEM, ratio étudiants/enseignants",
         "Enseignement supérieur et inscriptions : tuiles, sélecteur d'indicateur, genre et STEM, encadrement",
         f"Effectifs {fmt_num(F['eff14'])} → {fmt_num(F['eff19'])} (2014–2019) ; femmes {fmt_pct(F['fem19'])} ; STEM {fmt_pct(F['stem19'], 2)} ; ratio {fmt_num(F['ratio16'])} → {fmt_num(F['ratio19'])}.",
         "Séries lacunaires (2018 absent, ratio sur 3 points, filles STEM sur 2 points) ; définitions ambiguës signalées."),
        ("3. Analyser la répartition des établissements d'ES par type, statut et localisation", "Établissements d'ES par ville, type et statut (2018)", "Enseignement supérieur et inscriptions : onglet Établissements",
         f"{F['es_total']} établissements (décomposition) ; Lomé {fmt_pct(F['lome_min'], 0)}–{fmt_pct(F['lome_max'], 0)} ; {fmt_pct(F['es_prive_pct'], 0)} privés en nombre.",
         "Totaux publiés non réconciliables ; année unique ; 8 villes ; statut public/privé = PROXY."),
        ("4. Suivre la dynamique d'inscription dans l'ES", "Taux brut d'inscription (Banque mondiale), effectifs, étudiants pour 100 000 habitants", "Enseignement supérieur et inscriptions : panneau « Dynamique des inscriptions »",
         f"TBS {fmt_pct(F['ger10'])} (2010) → {fmt_pct(F['ger20'])} (2020) ; effectifs {fmt_signed(F['cagr_eff'])} %/an (2014–2019).",
         "Deux mesures distinctes (taux vs effectifs) ; 2018 absent pour les effectifs."),
        ("5. Mettre en regard investissement public, dépenses par étudiant et chômage des diplômés", "Budgets votés/exécutés, taux d'exécution, dépense par étudiant (deux unités), chômage des diplômés",
         "Financement public ; Insertion des diplômés",
         f"Exécution {fmt_pct(F['ex18'])} en 2018 ; dépense/étudiant {fmt_signed(F['dep_chg'], 0)} % (2014–2017) ; chômage {fmt_pct(F['ch_min'])}–{fmt_pct(F['ch_max'])} ({F['ch_n']} observations).",
         "Au plus 6 années communes avec le chômage ; budgets nominaux ; unité hypothétique ; aucune causalité."),
        ("6. Construire un indice d'adéquation formation–emploi", "IAFE-socle (3 années), IAFE étendu, score territorial de capacité", "Adéquation formation–emploi et priorités",
         "IAFE-socle : " + ", ".join(f"{y} = {fmt_num(v, 1)}" for y, v in F["iafe"].items()) + f" ; {F['iafe_worst']} est l'année la moins favorable dans les scénarios.",
         "Indice relatif à l'historique, 3 années comparables, classement 2015/2019 non robuste, pas une mesure directe de l'insertion."),
        ("7. Proposer des recommandations pour aligner formation, financement et insertion", "Recommandations priorisées rattachées à un indicateur calculé", "Adéquation (onglet Priorités et leviers) ; Vue d'ensemble (priorités) ; Méthodologie (constat → action)",
         "7 recommandations classées PRIORITÉ 1 à LONG TERME, chacune reliée à une preuve et à une limite.", "Causes supposées = hypothèses à valider ; actions = propositions non validées."),
    ]
    return pd.DataFrame(rows, columns=["Objectif du cahier des charges", "Indicateurs disponibles", "Visualisation (page du tableau de bord)", "Constat", "Limite"])


KPI_MAP = {  # nom du KPI du data mart -> ligne de la table de référence des KPI
    "Établissements techniques": "Établissements techniques", "Établissements d'ES": "Établissements d'ES", "Effectifs de l'ES": "Effectifs de l'ES", "Part des femmes": "Part des femmes",
    "Part STEM": "Part STEM", "Ratio étudiants/enseignants": "Ratio étudiants/enseignants", "Budget ES voté": "Budget ES voté / exécuté", "Taux d'exécution ES": "Taux d'exécution",
    "Dépense par étudiant (% PIB/hab.)": "Dépense par étudiant", "Dépense par étudiant (FCFA)": "Dépense par étudiant", "Chômage des diplômés (dernière obs.)": "Chômage des diplômés",
    "IAFE-socle (dernière année comparable)": "IAFE-socle",
}
KPI_DECIMALS = {"%": 1, "% PIB/hab.": 1, "0–100": 1, "ratio": 0, "nombre": 0, "étudiants": 0, "M FCFA (hyp.)": 0, "FCFA": 0}
KPI_ORDER = ["Établissements techniques", "Établissements d'ES", "Effectifs de l'ES", "Part des femmes", "Part STEM", "Ratio étudiants/enseignants", "Budget ES voté", "Taux d'exécution ES",
             "Dépense par étudiant (% PIB/hab.)", "Dépense par étudiant (FCFA)", "Chômage des diplômés (dernière obs.)", "IAFE-socle (dernière année comparable)"]
KPI_LABEL = {"Établissements techniques": "Établissements de formation technique", "Établissements d'ES": "Établissements d'enseignement supérieur (décompte proxy)", "Budget ES voté": "Budget de l'ES voté",
             "Dépense par étudiant (% PIB/hab.)": "Dépense publique par étudiant (en % du PIB par habitant)", "Dépense par étudiant (FCFA)": "Dépense annuelle par étudiant (en FCFA)",
             "Chômage des diplômés (dernière obs.)": "Chômage des diplômés du supérieur (dernière observation)", "IAFE-socle (dernière année comparable)": "IAFE-socle (dernière année comparable)",
             "Taux d'exécution ES": "Taux d'exécution du budget de l'ES", "Part STEM": "Part des étudiants en filières STEM"}


def kpi_cards_data(D: Data) -> list[dict]:
    k = D.marts["dm_kpi_dashboard"].set_index("kpi"); ref = D.tables["kpi_reference"].set_index("KPI")
    out = []
    for name in KPI_ORDER:
        r = k.loc[name]; rf = ref.loc[KPI_MAP[name]]
        yr = r.annee_reference
        periode = "Instantané non daté" if str(yr) == "instantané" else str(int(float(yr)))
        dec = {"Part STEM": 2, "Chômage des diplômés (dernière obs.)": 2}.get(name, KPI_DECIMALS.get(r.unite, 1))
        val = fmt_num(r.valeur, dec)
        unit = {"nombre": "", "étudiants": "étudiants", "ratio": "étudiants/enseignant", "0–100": "/ 100"}.get(r.unite, r.unite)
        note = f"{rf['Définition']}. Formule : {rf['Formule']}. Source : {rf['Source']}. Limite : {rf['Limite']}."
        if isinstance(r.note, str):
            note += f" Note : {r.note}."
        note += f" Valeur exacte : {fmt_num(r.valeur, 3)} {r.unite}."
        out.append(dict(name=name, label=KPI_LABEL.get(name, name), value=val, unit=unit, periode=periode, preuve=r.niveau_preuve, theme=r.theme, tooltip=note))
    return out


REFORMULATIONS = [  # (champ, ancien texte, nouveau texte) : alignement sur la règle « offre observée ≠ besoin »
    ("PROBLÈME", "Jeunes des régions peu dotées (Savanes, Centrale) éloignés de l'offre de formation.",
     "Offre observée très concentrée à Lomé ; l'éloignement éventuel des jeunes des autres régions ne peut pas être établi sans population de référence (à documenter)."),
    ("Action", "centres polyvalents/CFP dans les territoires sous-dotés", "étudier, une fois la demande cartographiée, l'opportunité de centres polyvalents/CFP là où l'offre observée est faible"),
    ("Justification", "Réduit les inégalités d'accès ; ciblage possible grâce à la carte.", "La carte de l'offre observée permet de cibler l'étude de la demande ; elle ne prouve pas à elle seule une inégalité d'accès."),
]


def reco_display(D: Data) -> pd.DataFrame:
    """Recommandations (table finale + chaîne de raisonnement) avec reformulations de prudence documentées."""
    reco = D.tables["recommandations"]; ch = D.tables["recommandations_chaine_raisonnement"]
    df = reco.merge(ch[["CONSTATATION", "PREUVE", "PROBLÈME", "CAUSE POSSIBLE"]], left_on="Constat", right_on="CONSTATATION", how="left").drop(columns=["CONSTATATION"])
    for col, old, new in REFORMULATIONS:
        df[col] = df[col].astype(str).str.replace(old, new, regex=False)
    return df


IAFE_DIMS = ["Dynamique de formation", "Capacité", "Financement", "Insertion"]


def iafe_contrib_table(D: Data, model: str) -> pd.DataFrame:
    """Contributions (points d'IAFE, scénario A) par année comparable.

    Une dimension sans donnée une année donnée (score de dimension manquant) est mise à NaN : le data mart
    porte alors une contribution 0, qui n'est pas une observation (ex. capacité 2015 de l'IAFE étendu).
    Les dimensions absentes du modèle (capacité pour l'IAFE-socle) sont retirées.
    """
    r = D.marts["dm_iafe"]; r = r[r.modele == model].sort_values("annee").set_index("annee")
    out = {}
    for d in IAFE_DIMS:
        c, s = f"contrib_{d}", f"dim_{d}"
        if c in r and r[s].notna().any():
            out[d] = r[c].where(r[s].notna())
    t = pd.DataFrame(out)
    t.index = t.index.astype(int)
    return t


def apply_filters(et: pd.DataFrame, reg=None, pref=None, com=None, cat=None, stat=None, asn=None, per=None) -> pd.DataFrame:
    """Filtres combinables de la page « Offre territoriale de formation technique » (liste vide ou None = pas de filtre)."""
    f = et
    if reg: f = f[f.region_nom_bdd.isin(reg)]
    if pref: f = f[f.prefecture_nom_bdd.isin(pref)]
    if com: f = f[f.commune_nom_bdd.isin(com)]
    if cat: f = f[f.categorie.isin(cat)]
    if stat: f = f[f.statut_activite.isin(stat)]
    if asn: f = f[f.assainissement.isin(asn)]
    if per: f = f[f.periode_creation.fillna("Non datée").astype(str).isin(per)]
    return f
