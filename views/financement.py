"""Financement public : budgets votés/exécutés, taux d'exécution, dépense par étudiant (deux unités séparées), croisements descriptifs."""
from __future__ import annotations
import pandas as pd
import streamlit as st
from core import config as C
from core import filters_logic as FL
from core.formatting import fmt_num, fmt_pct, fmt_signed, years_compact
from core.metrics import pair_stats
from ui import components as U, charts as G, shell
from views._common import get_data, get_facts, get_details


def render():
    D = get_data(); F = get_facts()
    shell.banner("financement", None, get_details("financement"), theme="financement")
    shell.scope_bar("financement")
    bv, be, ec = D.series("bud_sup_vote"), D.series("bud_sup_exec"), D.series("ecart_sup")
    te, tedu, tn = D.series("taux_exec_sup"), D.series("taux_exec_edu"), D.series("taux_exec_nat")
    dp, fc, pr = D.series("dep_pibhab"), D.series("dep_etud_fcfa"), D.series("bud_exec_par_etud_public")
    col_kpi, a, b = U.grid3("financement")
    with col_kpi:
        U.kpi_column([
            U.kpi_card("Budget de l'ES voté", fmt_num(F["bud18"] / 1000, 1), "Md FCFA", f"2018 (2013 : {fmt_num(F['bud13'] / 1000, 1)})", "OBSERVATION", "financement", "Crédits votés ; unité supposée (hypothèse) millions de FCFA, affichée en milliards ; montants nominaux.", icon="account_balance"),
            U.kpi_card("Taux d'exécution de l'ES", fmt_num(F["ex18"], 1), "%", "2018", "CALCUL", "financement", "Budget exécuté / budget voté × 100 ; mesure l'absorption des crédits.", icon="price_check", tone="peach"),
            U.kpi_card("Écart voté − exécuté", fmt_num(ec[2018] / 1000, 1), "Md FCFA", "2018", "CALCUL", "financement", "Budget voté moins budget exécuté (unité supposée).", icon="difference"),
            U.kpi_card("Dépense par étudiant (% PIB/hab.)", fmt_num(F["dep17"], 1), "%", "2017, dernière valeur", "OBSERVATION", "financement", "Banque mondiale SE.XPD.TERT.PC.ZS ; aucune valeur après 2017.", icon="savings"),
            U.kpi_card("Évolution de la dépense par étudiant", fmt_signed(F["dep_chg"], 0), "%", "2014 → 2017", "CALCUL", "financement", f"{fmt_num(F['dep14'], 1)} % → {fmt_num(F['dep17'], 1)} % du PIB par habitant.", icon="trending_down"),
        ])
    lo, hi = FL.years(st.session_state, 2013, 2018)
    with a:
        with U.panel("vote", "Budget de l'enseignement supérieur : voté et exécuté", "Milliards de FCFA (hypothèse d'unité), montants nominaux"):
            if lo > hi:
                U.empty_state("Budgets disponibles pour 2013–2018 seulement : élargissez la période dans le panneau Filtres.")
            else:
                U.plot(G.bars_vote_exec(bv, be, (lo, hi)), "fin_vote_exec", height=320)
                U.viz_footer("OBSERVATION", f"{lo}–{hi}", "Md FCFA (hyp.)", ["DBESBNVE-TG"], limite="Le montant exécuté ne dit rien de la qualité ni de l'efficacité de la dépense. Subvention aux établissements privés : 0 déclaré sur 2013–2018 (zéro réel ou non renseigné, à valider).")
                tab = pd.DataFrame({"Voté (M FCFA, hyp.)": bv, "Exécuté (M FCFA, hyp.)": be, "Écart voté − exécuté": ec, "Part de l'ES dans le budget national exécuté (%)": D.series("part_sup_nat_exec")}).loc[lo:hi].reset_index().rename(columns={"annee": "Année"})
                U.data_expander(tab.round(2), "budget_es", key="dl_bud")
    with b:
        with U.panel("exec", "Taux d'exécution comparés", "Exécuté / voté × 100, même année"):
            if lo > hi:
                U.empty_state("Taux d'exécution disponibles pour 2013–2018 seulement.")
            else:
                U.plot(G.timeseries({"Enseignement supérieur": te, "Secteur de l'éducation": tedu, "Budget national": tn}, {"Enseignement supérieur": C.OR, "Secteur de l'éducation": C.GRIS, "Budget national": "#9CA3AF"}, "%",
                                    year_range=(lo, hi), height=320), "fin_exec")
                U.viz_footer("CALCUL", f"{lo}–{hi}", "%", ["DBESBNVE-TG"], denominateur="budget voté de la même année", limite="Un taux supérieur à 100 % est possible (éducation 2015).")
                U.data_expander(pd.DataFrame({"ES (%)": te, "Éducation (%)": tedu, "National (%)": tn}).reset_index().rename(columns={"annee": "Année"}).round(2), "taux_execution", key="dl_exec")

    c, d = U.grid("fin_2", 2)
    with c:
        with U.panel("dpct", "Dépense publique par étudiant — en % du PIB par habitant"):
            w = FL.years(st.session_state, 2007, 2017)
            if w[0] > w[1]:
                U.empty_state("Série disponible pour 2007 et 2010–2017 seulement.")
            else:
                U.plot(G.timeseries({"Dépense par étudiant (% PIB/hab.)": dp}, {"Dépense par étudiant (% PIB/hab.)": C.OR}, "% du PIB/hab.", year_range=w, height=330), "fin_dep_pct")
                U.viz_footer("OBSERVATION", "2007, 2010–2017 (2008–2009 absents)", "% du PIB par habitant", ["DDPEES-TG"], limite="Aucune valeur après 2017 : on ne sait pas si le recul s'est poursuivi.")
    with d:
        with U.panel("dfcfa", "Dépense par étudiant — en FCFA (autre unité, autre source)"):
            fig = G.timeseries({"Publiée (DICES-TG)": fc}, {"Publiée (DICES-TG)": C.OR}, "FCFA", year_range=(2014, 2020), kind="bar", y0=True, height=330)
            fig.add_scatter(x=pr.index, y=pr.values, mode="markers", name="Recalcul : budget exécuté ÷ étudiants du public", marker=dict(symbol="diamond", size=12, color=C.BLEU, line=dict(color="white", width=1)))
            fig.update_layout(showlegend=True, legend=dict(orientation="h", yanchor="top", y=-0.14, x=0), margin=dict(b=70)); fig.update_xaxes(tickangle=0)
            U.plot(fig, "fin_dep_fcfa")
            U.viz_footer(["OBSERVATION", "PROXY"], "2015, 2016, 2019 (recalcul : 2015, 2016)", "FCFA courants par étudiant", ["DICES-TG", "DBESBNVE-TG"], limite="Le recalcul sert à contrôler l'unité des budgets ; ce n'est pas une donnée publiée. Aucune conversion avec le panneau de gauche.")
    U.data_expander(pd.DataFrame({"% du PIB/hab.": dp, "FCFA (publié)": fc, "FCFA (recalcul)": pr}).reset_index().rename(columns={"annee": "Année"}).round(2), "depense_par_etudiant", key="dl_dep",
                    label="Données de la dépense par étudiant (deux unités, tableau et CSV)")

    with st.expander("Croisements descriptifs financement ↔ accès ↔ chômage (N très faible, aucune causalité)", icon=":material/scatter_plot:"):
        pairs = [("Budget ES exécuté ↔ effectifs", "bud_sup_exec", "effectifs", "Budget exécuté (M FCFA, hyp.)", "Effectifs (étudiants)"),
                 ("Budget ES exécuté ↔ taux brut d'inscription", "bud_sup_exec", "ger", "Budget exécuté (M FCFA, hyp.)", "Taux brut d'inscription (%)"),
                 ("Dépense par étudiant ↔ chômage des diplômés", "dep_pibhab", "chom", "Dépense par étudiant (% PIB/hab.)", "Chômage des diplômés (%)")]
        choice = st.radio("Croisement", [p[0] for p in pairs], horizontal=True, key="fin_cross")
        _, xc, yc, xl, yl = next(p for p in pairs if p[0] == choice)
        sx, sy = D.series(xc), D.series(yc); r = pair_stats(sx, sy)
        txt = f"N = {r['N']} années communes ({years_compact(r['annees'])}) · {r['statut']}" + (f"<br>ρ de Spearman = {r['rho']:+.2f} ; r de Pearson = {r['r']:+.2f}".replace(".", ",") if r["N"] >= 3 and r["rho"] == r["rho"] else "<br>non estimable")
        if r["N"] < 3:
            U.empty_state(f"Seulement {r['N']} année(s) commune(s) : relation non analysable. Non disponible dans les données fournies.")
        else:
            U.plot(G.scatter_years(sx, sy, xl, yl, C.BLEU, txt), "fin_scatter")
            U.viz_footer("CALCUL", years_compact(r["annees"]), f"{xl} ; {yl}", ["DBESBNVE-TG", "DICES-TG", "DDPEES-TG", "DCDES-TG"], limite="Chaque point est une année. Tendances communes, N très faible : association descriptive uniquement.")
        st.dataframe(D.indicators["resultats_correlations"], hide_index=True, width="stretch")
