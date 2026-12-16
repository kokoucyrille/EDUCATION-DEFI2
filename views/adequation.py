"""Adéquation, scores et priorisation : IAFE-socle, IAFE étendu, score territorial de capacité, simulateur, priorités."""
from __future__ import annotations
import pandas as pd
import streamlit as st
from core import config as C
from core import filters_logic as FL
from core.content import iafe_contrib_table
from core.formatting import fmt_num
from core.metrics import iafe_socle, normalization_params, WEIGHTS_A, WEIGHTS_B, IAFE_SOCLE_YEARS
from ui import components as U, charts as G, filters as Fl, shell
from views._common import get_data, get_facts, get_details

DIM_VARS = pd.DataFrame([
    ["Dynamique de formation", "Taux brut d'inscription dans le supérieur", "ger", "↑ favorable", "Plus l'accès est large, plus le potentiel de qualification est élevé (orientation normative)", "Socle et étendu"],
    ["Dynamique de formation", "Part des étudiants en filières scientifiques et technologiques", "stem_pct", "↑ favorable", "Proxy d'orientation vers des qualifications scientifiques/techniques ; hypothèse normative, aucune donnée de demande du marché", "Socle et étendu"],
    ["Capacité", "Ratio étudiants/enseignants (universités publiques)", "ratio_etud_ens", "↓ favorable", "Un ratio plus faible traduit un meilleur encadrement potentiel ; ne mesure pas la qualité pédagogique", "Étendu seulement"],
    ["Financement", "Budget de l'enseignement supérieur (% du PIB)", "bud_sup_pib_pct", "↑ favorable", "Effort budgétaire relatif", "Socle et étendu"],
    ["Financement", "Dépense publique par étudiant (% du PIB par habitant)", "dep_pibhab", "↑ favorable", "Moyens par tête ; aucune valeur après 2017", "Étendu seulement"],
    ["Financement", "Taux d'exécution du budget de l'ES", "taux_exec_sup", "↑ favorable", "Un budget voté mais non exécuté ne produit pas de moyens effectifs ; aucune valeur après 2018", "Étendu seulement"],
    ["Insertion", "Chômage des diplômés du supérieur", "chom", "↓ favorable (score inversé : 1 − score)", "Chômage élevé → score faible ; mesure nationale, 7 observations", "Socle et étendu"],
], columns=["Dimension", "Indicateur", "Code", "Sens", "Justification de l'orientation", "Présent dans"])


def _rows(D, model):
    d = D.marts["dm_iafe"]; return d[d.modele == model].sort_values("annee")


def _robustness_text(rows: pd.DataFrame) -> tuple[str, str]:
    worst = {k: int(rows.loc[rows[k].idxmin(), "annee"]) for k in ["iafe_A", "iafe_B", "iafe_C1"]}
    best = {k: int(rows.loc[rows[k].idxmax(), "annee"]) for k in ["iafe_A", "iafe_B", "iafe_C1"]}
    w = list(worst.values())[0] if len(set(worst.values())) == 1 else None
    msg = (f"<b>Robuste :</b> {w} est l'année la moins favorable dans les trois scénarios (A, B, C1)." if w else "<b>Non robuste :</b> l'année la moins favorable change selon le scénario.")
    msg += (" <b>Non robuste :</b> l'ordre entre les deux autres années change selon les poids (meilleure année : " + ", ".join(f"{k.replace('iafe_', '')} → {v}" for k, v in best.items()) + ")." if len(set(best.values())) > 1 else "")
    return msg, ("ok" if w and len(set(best.values())) == 1 else "warn")


def _model_tab(D, model, weights_txt, dims_txt, key, mid, right):
    r = _rows(D, model)
    with mid:
        U.plot(G.iafe_scenarios(r, None), f"iafe_scen_{key}", height=330)
        msg, kind = _robustness_text(r); U.callout(kind, "Robustesse du classement des années", msg + " Avec trois années comparables, aucune tendance de l'IAFE ne peut être affirmée.")
    contrib = iafe_contrib_table(D, model)
    with right:
        with U.panel(f"contrib_{key}", "Contribution des dimensions (scénario A)"):
            U.plot(G.iafe_contrib(contrib, None), f"iafe_contrib_{key}", height=330)
            with st.expander("Données, pondérations et robustesse", icon=":material/table:"):
                st.markdown(f"**Dimensions.** {dims_txt}  \n**Pondérations.** {weights_txt}")
                sc = D.indicators["iafe_robustesse_scenarios"]; sc = sc[sc["Modèle"] == model].drop(columns=["Modèle", "Poids"])
                st.dataframe(sc.round(2), hide_index=True, width="stretch")
                st.dataframe(contrib.round(2).reset_index().rename(columns={"annee": "Année"}).fillna("n.d."), hide_index=True, width="stretch")
                if model == "IAFE-socle":
                    st.dataframe(D.indicators["iafe_leave_one_out"].round(2), hide_index=True, width="stretch")
                st.download_button("Contributions (CSV)", contrib.round(2).reset_index().to_csv(index=False).encode("utf-8-sig"), file_name=f"iafe_contributions_{key}.csv", mime="text/csv", key=f"dl_contrib_{key}", icon=":material/download:")


def _territorial(D, F):
    m = D.marts["dm_formation_territoriale"]
    reg = D.indicators["score_territorial_regions"].rename(columns={"region_nom_bdd": "Région"})
    pre = D.indicators["score_territorial_prefectures"].rename(columns={"prefecture_nom_bdd": "Préfecture"})
    lvl = st.radio("Niveau", ["Régions", "Préfectures classées (au moins 5 établissements)"], horizontal=True, key="terr_lvl", label_visibility="collapsed")
    if lvl == "Régions":
        U.plot(G.terr_scores(reg.rename(columns={"Région": "label"}), "label", None), "terr_reg")
        t = m[m.niveau == "Région"][["territoire", "n_etab", "pct_operationnel", "n_statut_renseigne", "pct_certifiant", "n_categorie_renseignee", "pct_assain_moderne", "n_assain_renseigne", "n_es_2018", "score_A", "score_B", "rang_A"]].copy()
        t.columns = ["Région", "Établissements", "% opérationnels", "dont statut renseigné", "% certifiants", "dont catégorie renseignée", "% assainissement moderne", "dont assainissement renseigné", "Établissements d'ES (2018)", "Score A", "Score B", "Rang A"]
        t = t.merge(reg[["Région", "P5", "P95", "P(top 2)", "P(dernier 2)"]], on="Région").sort_values("Rang A")
        sel = set(FL.apply_territories(m[m.niveau == "Région"], st.session_state).territoire)
        if len(sel) < len(t):
            t = t[t["Région"].isin(sel)]
        with st.expander("Tableau des régions", icon=":material/table:"):
            st.dataframe(t.round(1), hide_index=True, width="stretch")
            st.download_button("Télécharger (CSV)", t.to_csv(index=False).encode("utf-8-sig"), file_name="score_territorial_regions.csv", mime="text/csv", key="dl_terr_reg")
    else:
        p = pre.rename(columns={"Préfecture": "label"})
        U.plot(G.terr_scores(p, "label", None, height=320), "terr_pre")
        nfrag = len(D.marts["dm_formation_territoriale"].query("niveau == 'Préfecture'")) - len(pre)
        selp = set(FL.apply_territories(m[m.niveau == "Préfecture"], st.session_state).territoire)
        pv = pre[pre["Préfecture"].isin(selp)]
        if pv.empty:
            U.empty_state("Aucune préfecture classée (au moins 5 établissements) dans la sélection territoriale.")
        else:
            with st.expander("Tableau des préfectures classées", icon=":material/table:"):
                st.dataframe(pv.round(2), hide_index=True, width="stretch")
        with st.expander(f"Préfectures non classées ({nfrag}) — petits effectifs"):
            small = m[(m.niveau == "Préfecture") & (m.n_etab < 5)][["territoire", "region", "n_etab"]].rename(columns={"territoire": "Préfecture", "region": "Région", "n_etab": "Établissements"}).sort_values(["Établissements", "Préfecture"], ascending=[False, True])
            st.dataframe(small, hide_index=True, width="stretch")


def _simulator(D):
    c1, c2, c3 = st.columns(3)
    w1 = c1.slider("Dynamique de formation", 0, 100, 33, key="sim_w1"); w2 = c2.slider("Financement", 0, 100, 33, key="sim_w2"); w3 = c3.slider("Insertion", 0, 100, 34, key="sim_w3")
    tot = w1 + w2 + w3
    if tot == 0:
        U.empty_state("Au moins une pondération doit être supérieure à zéro."); return
    w = {"Dynamique de formation": w1 / tot, "Financement": w2 / tot, "Insertion": w3 / tot}
    res = iafe_socle(D.panel, w)
    r = _rows(D, "IAFE-socle").set_index("annee")
    out = pd.DataFrame({"Votre scénario": res["iafe"], "Scénario A (poids égaux)": r.iafe_A, "Scénario B (poids experts)": r.iafe_B}).round(1)
    fig = G.timeseries({"Votre scénario": res["iafe"], "Scénario A": r.iafe_A, "Scénario B": r.iafe_B}, {"Votre scénario": C.VERT, "Scénario A": C.GRIS, "Scénario B": C.BLEU}, "score 0–100", year_range=(2014, 2020), height=300)
    U.plot(fig, "sim_iafe")
    with st.expander("Scores par scénario et par dimension", icon=":material/table:"):
        st.dataframe(out.reset_index().rename(columns={"annee": "Année"}), hide_index=True, width="stretch")
        st.dataframe(res["dimensions"].round(1).reset_index().rename(columns={"annee": "Année"}), hide_index=True, width="stretch")


def _iafe(D, mid, right):
    with mid:
        ver = st.segmented_control("Version de l'indice", ["IAFE-socle", "IAFE étendu"], default="IAFE-socle", key="iafe_ver", label_visibility="collapsed") or "IAFE-socle"
    if ver == "IAFE-socle":
        _model_tab(D, "IAFE-socle", "A : 1/3 chacune · B (experts, hypothèse normative) : dynamique 30 %, financement 30 %, insertion 40 % · C1 : poids égaux avec normalisation z-score · C2 : 5 000 jeux de poids aléatoires.",
                   "Dynamique de formation (taux brut d'inscription, part STEM) · Financement (budget de l'ES en % du PIB) · Insertion (chômage des diplômés, score inversé).", "socle", mid, right)
        with mid, st.expander("Méthode", icon=":material/functions:"):
            st.markdown("**Normalisation Min-Max** : score = (x − min) / (max − min) sur toutes les observations 2006–2022 disponibles pour l'indicateur ; pour un indicateur défavorable : score = 1 − score. "
                        "**Dimension** = moyenne des scores de ses indicateurs ; **IAFE** = moyenne pondérée des dimensions disponibles × 100.")
            st.dataframe(DIM_VARS[DIM_VARS["Présent dans"].str.contains("Socle")], hide_index=True, width="stretch")
            st.dataframe(normalization_params(D.panel).round(2), hide_index=True, width="stretch")
    else:
        with mid:
            U.callout("info", "Couverture inégale selon l'année", "2015 n'a pas de ratio étudiants/enseignants (3 dimensions sur 4) ; 2019 n'a ni dépense par étudiant ni taux d'exécution. Les années ne sont donc pas strictement comparables.")
        _model_tab(D, "IAFE-étendu", "A : 25 % chacune · B (experts) : dynamique 25 %, capacité 15 %, financement 25 %, insertion 35 %.",
                   "Dynamique · Capacité (ratio étudiants/enseignants) · Financement (budget % PIB, dépense par étudiant, taux d'exécution) · Insertion.", "etendu", mid, right)
        with mid, st.expander("Méthode", icon=":material/functions:"):
            st.dataframe(DIM_VARS, hide_index=True, width="stretch")


def render():
    D = get_data(); F = get_facts()
    shell.banner("adequation", None, get_details("adequation"))
    shell.scope_bar("adequation")
    cards = [U.kpi_card(f"IAFE-socle {y}", fmt_num(v, 1), "/ 100", "Scénario A, poids égaux", "CALCUL", "neutre", "Indice composite relatif à l'historique observé (0–100), pas un objectif.", icon="balance")
             for y, v in F["iafe"].items()]
    cards.append(U.kpi_card("Années comparables", str(len(F["iafe"])), "", " · ".join(str(y) for y in F["iafe"]), "CALCUL", "neutre",
                            "Seules ces années disposent des quatre indicateurs de l'IAFE-socle : aucune tendance ne peut être affirmée.", icon="event_available"))
    col_kpi, mid, right = U.grid3("adequation")
    with col_kpi:
        U.kpi_column(cards)
    with mid:
        mid_panel = st.container(key="pn_iafe")
        mid_panel.markdown('<div class="pn-title" role="heading" aria-level="3">Indice IAFE : scénarios A, B, C1 et intervalle P5–P95</div>', unsafe_allow_html=True)
    _iafe(D, mid_panel, right)
    a, b = U.grid("adeq_2", 2)
    with a, U.panel("terr", "Score territorial de capacité de formation"):
        _territorial(D, F)
    with b, U.panel("sim", "Simulateur de pondération (exploratoire)"):
        _simulator(D)
