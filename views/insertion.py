"""Insertion des diplômés : série nationale lacunaire du chômage des diplômés du supérieur."""
from __future__ import annotations
import plotly.graph_objects as go
import streamlit as st
from core import config as C
from core import filters_logic as FL
from core.formatting import fmt_num, fmt_pct, fmt_signed, years_compact
from ui import components as U, charts as G, shell
from views._common import get_data, get_facts, get_details


def render():
    D = get_data(); F = get_facts()
    ins = D.marts["dm_insertion"].copy()
    shell.banner("insertion", None, get_details("insertion"), theme="insertion")
    shell.scope_bar("insertion", extra="national uniquement")
    s = D.series("chom")
    col_kpi, c2, c1 = U.grid3("insertion", ratios=(1.0, 1.25))
    with col_kpi:
        U.kpi_column([
            U.kpi_card("Chômage des diplômés", fmt_num(F["ch_last"], 2), "%", f"Dernière observation : {F['ch_last_year']}", "OBSERVATION", "insertion",
                       f"Valeur exacte : {fmt_num(F['ch_last'], 3)} % ; part de la population active diplômée du supérieur au chômage.", icon="work_off", tone="pink"),
            U.kpi_card("Plage observée", f"{fmt_num(F['ch_min'], 1)}–{fmt_num(F['ch_max'], 1)}", "%", "2006–2022", "OBSERVATION", "insertion", "Minimum et maximum des sept observations.", icon="unfold_more", tone="peach"),
            U.kpi_card("Observations disponibles", str(F["ch_n"]), "", years_compact(s.index), "OBSERVATION", "insertion", "Années observées ; les autres ne sont ni estimées ni interpolées.", icon="event_busy", tone="blue"),
            U.kpi_card("Écart depuis la première observation", fmt_signed(s.iloc[-1] - s.iloc[0], 1), "pts", f"{int(s.index[0])} → {int(s.index[-1])}", "CALCUL", "insertion",
                       "Différence entre la dernière et la première observation (points de pourcentage) ; série discontinue, rupture possible en 2011.", icon="trending_down", tone="lav"),
        ])
    with c1:
        with U.panel("chom", "Chômage des diplômés du supérieur (%)"):
            lo, hi = FL.years(st.session_state)
            sv = s[(s.index >= lo) & (s.index <= hi)]
            if sv.empty:
                U.empty_state(f"Aucune observation entre {lo} et {hi} : la série n'existe que pour {years_compact(s.index)}.")
            else:
                U.plot(G.chomage_obs(sv, height=420), "ins_chom")
                U.viz_footer("OBSERVATION", f"{years_compact(sv.index)} (aucune interpolation)", "% de la population active diplômée du supérieur", ["DCDES-TG"],
                             denominateur="population active titulaire d'un diplôme du supérieur", limite="16,7 % en 2010 puis 7,0 % en 2011 : rupture de source ou de méthode possible (hypothèse). Points non reliés.")
    with c2:
        with U.panel("var", "Variation entre deux observations (points)"):
            tab = ins[["annee", "chomage_diplomes_pct", "ecart_obs_precedente_pts", "annees_ecoulees"]].copy()
            tab.columns = ["Année", "Chômage des diplômés (%)", "Écart avec l'observation précédente (points)", "Années écoulées"]
            tab["Année"] = tab["Année"].astype(int)
            d = tab.dropna(subset=["Écart avec l'observation précédente (points)"])
            lab = [f"{int(y)} ({int(n)} an{'s' if n > 1 else ''})" for y, n in zip(d["Année"], d["Années écoulées"])]
            v = d["Écart avec l'observation précédente (points)"].values
            fig = go.Figure(go.Bar(x=lab, y=v, marker=dict(color=[C.ROUGE if x > 0 else C.VERT for x in v]), text=[f"{x:+.1f}".replace(".", ",") for x in v], textposition="outside", cliponaxis=False,
                                   hovertemplate="<b>%{x}</b><br>%{y:+.2f} points<extra></extra>"))
            G.base(fig, None, 420, legend_bottom=False)
            fig.update_yaxes(title_text="points", zeroline=True, zerolinecolor="#9CA3AF"); fig.update_xaxes(type="category")
            U.plot(fig, "ins_var")
            U.viz_footer("CALCUL", "2006–2022", "points de pourcentage", ["DCDES-TG"], limite="Une variation sur plusieurs années ne se compare pas à une variation annuelle.")
            U.data_expander(tab, "chomage_diplomes_observations", key="dl_chom")
