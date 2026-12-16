"""Priorités d'action : recommandation principale, leviers classés par niveau de priorité, constat et preuve à la demande."""
from __future__ import annotations
from html import escape
import streamlit as st
from core.content import reco_display
from ui import components as U, shell
from views._common import get_data, get_details

LEVELS = ["PRIORITÉ 1", "PRIORITÉ 2", "PRIORITÉ 3", "LONG TERME"]
TAG = {"PRIORITÉ 1": " p1", "PRIORITÉ 2": " p2"}
KPI = [("PRIORITÉ 1", "Leviers de priorité 1", "priority_high", "red"), ("PRIORITÉ 2", "Leviers de priorité 2", "flag", "orange"),
       ("PRIORITÉ 3", "Leviers de priorité 3", "low_priority", "sky"), ("LONG TERME", "Leviers de long terme", "schedule", "blue")]


def render():
    D = get_data()
    df = reco_display(D)
    shell.banner("priorites", None, get_details("adequation"))
    shell.scope_bar("priorites")
    top = df[df["Priorité"] == "PRIORITÉ 1"].iloc[0]
    shell.reco_banner(f"<b>Priorité 1</b> : {escape(top['Levier'])} — {escape(top['Action'])}", key="reco_prio")
    col_kpi, mid, right = U.grid3("priorites", ratios=(1.0, 1.0))
    with col_kpi:
        U.kpi_column([U.kpi_card(lab, str(int((df["Priorité"] == lvl).sum())), "", "recommandations", "CALCUL", "neutre", f"Nombre de leviers classés « {lvl.lower()} ».", icon=ic, tone=t)
                      for lvl, lab, ic, t in KPI], keep_tones=True)
    with mid:
        sel = st.segmented_control("Niveau de priorité", LEVELS, selection_mode="multi", default=[], key="prio_sel", label_visibility="collapsed")
    d = df[df["Priorité"].isin(sel)] if sel else df
    if d.empty:
        with mid:
            U.empty_state()
        return
    for n, (i, r) in enumerate(d.iterrows()):
        with (mid if n % 2 == 0 else right):
            with U.panel(f"prio_{i}"):
                st.markdown(f'<div class="prio"><span class="tag{TAG.get(r["Priorité"], "")}">{escape(r["Priorité"])}</span><b>{escape(r["Levier"])}</b></div>'
                            f'<div class="prio-act">{escape(r["Action"])}</div>', unsafe_allow_html=True)
                with st.expander("Constat et preuve"):
                    st.markdown(f"{U.chip('CALCUL')} **Constat.** {r['Constat']}<br>**Indicateur.** {r['Indicateur']} ({r['Territoire/Période']})<br>**Preuve.** {r['PREUVE']}<br>"
                                f"**Problème.** {r['PROBLÈME']}<br>{U.chip('HYPOTHÈSE')} **Cause possible (à valider).** {r['CAUSE POSSIBLE']}<br>"
                                f"**Justification.** {r['Justification']}<br>**Limite.** {r['Limite']}", unsafe_allow_html=True)
    with right:
        st.download_button("Télécharger les priorités (CSV)", d.to_csv(index=False).encode("utf-8-sig"), file_name="priorites_recommandations.csv", mime="text/csv", key="dl_prio", icon=":material/download:")
