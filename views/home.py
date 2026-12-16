"""Accueil — vue d'ensemble : indicateurs clés, graphiques parlants, carte, recommandation."""
from __future__ import annotations
from html import escape
import streamlit as st
from core import config as C
from core import filters_logic as FL
from core.content import kpi_cards_data, reco_display
from core.formatting import fmt_num
from ui import components as U, charts as G, filters as Fl, shell
from views._common import get_data, get_facts, get_details, link

# (nom du KPI dans le data mart, libellé court, icône, teinte)
# (nom du KPI dans le data mart, libellé court, icône, teinte du gabarit)
HOME_KPIS = [("Effectifs de l'ES", "Étudiants inscrits dans le supérieur", "groups", "teal"),
             ("Ratio étudiants/enseignants", "Étudiants par enseignant (public)", "co_present", "sky"),
             ("Taux d'exécution ES", "Exécution du budget de l'ES", "price_check", "orange"),
             ("Chômage des diplômés (dernière obs.)", "Chômage des diplômés du supérieur", "work_off", "red")]


def render():
    D = get_data(); F = get_facts(); m = D.marts
    et = m["dm_formation_etablissements"]
    f = FL.apply_offre(et, st.session_state); n, N = len(f), len(et)
    shell.banner("home", None, get_details("home"))
    shell.scope_bar("home", extra=f"{fmt_num(n)} / {N} établissements techniques")

    k = {c["name"]: c for c in kpi_cards_data(D)}
    cards = [U.kpi_card("Établissements de formation technique", fmt_num(n), "", "Instantané non daté" if n == N else f"sur {N} (filtres actifs)", "OBSERVATION", "formation",
                        k["Établissements techniques"]["tooltip"], icon="construction", tone="blue")]
    for name, label, icon, tone in HOME_KPIS:
        c = k[name]
        unit = "" if c["unit"] in ("étudiants", "étudiants/enseignant") else c["unit"]
        cards.append(U.kpi_card(label, c["value"], unit, c["periode"], c["preuve"], c["theme"], c["tooltip"], icon=icon, tone=tone))

    col_kpi, col_mid, col_map = U.grid3("home")
    with col_kpi:
        U.kpi_column(cards)
    with col_mid:
        with U.panel("reg", "Établissements techniques par région"):
            if n:
                U.plot(G.region_bar(f.region_nom_bdd.value_counts()), "home_regions", height=260)
            else:
                U.empty_state()
        with U.panel("sexe", "Étudiants du supérieur par sexe"):
            fem = F["fem19"]
            U.plot(G.donut(["Femmes", "Hommes"], [fem, 100 - fem], [C.BLEU, C.ORANGE], center=f"{fmt_num(F['eff19'])}", center_sub="étudiants (2019)"), "home_sexe", height=260)
    with col_map:
        with U.panel("map", "Implantation de l'offre technique"):
            bg = Fl.p_radio("Fond de carte", list(G.MAP_STYLES), "h_bg", default="Clair", horizontal=True, label_visibility="collapsed")
            if n == 0:
                U.empty_state()
            else:
                style = G.MAP_STYLES[bg]
                U.plot(G.map_points(f, "region_nom_bdd", height=560, style=style, national_view=not FL.active_items(st.session_state, ["geo", "offre"])), "home_map", is_map=True)

    a, b, c = U.grid("home_eq", 3)
    with a:
        with U.panel("eff", "Effectifs de l'enseignement supérieur"):
            U.plot(G.timeseries({"Étudiants": D.series("effectifs")}, {"Étudiants": C.BLEU}, "étudiants", kind="bar", y0=True, year_range=(2014, 2019), height=280), "home_eff")
    with b:
        with U.panel("bud", "Budget de l'ES : voté vs exécuté"):
            U.plot(G.bars_vote_exec(D.series("bud_sup_vote"), D.series("bud_sup_exec"), (2013, 2018)), "home_bud", height=280)
    with c:
        with U.panel("chom", "Chômage des diplômés du supérieur"):
            U.plot(G.chomage_obs(D.series("chom"), height=280), "home_chom")

    rec = reco_display(D)
    top = rec[rec["Priorité"] == "PRIORITÉ 1"].iloc[0]
    shell.reco_banner(f"<b>Priorité 1</b> : {escape(top['Levier'])} — {escape(top['Action'])}")

    p, q = U.grid("home_2", ratios=(1.4, 1))
    with p:
        with U.panel("prio", "Priorités d'action"):
            cls = {"PRIORITÉ 1": " p1", "PRIORITÉ 2": " p2"}
            st.markdown("".join(f'<div class="prio"><span class="tag{cls.get(r["Priorité"], "")}">{escape(r["Priorité"])}</span><b>{escape(r["Levier"])}</b></div>' for _, r in rec.iterrows()),
                        unsafe_allow_html=True)
            link("priorites", "Détail des priorités", ":material/arrow_forward:")
    with q:
        with U.panel("exp", "Exporter"):
            if C.REPORT_PDF.exists():
                st.download_button("Rapport complet (PDF)", C.REPORT_PDF.read_bytes(), file_name=C.REPORT_PDF.name, mime="application/pdf", icon=":material/picture_as_pdf:", key="dl_pdf", width="stretch")
            st.download_button("Synthèse exécutive (Markdown)", D.synthese_md.encode("utf-8"), file_name="synthese_executive.md", mime="text/markdown", icon=":material/description:", key="dl_syn", width="stretch")
            st.download_button("Indicateurs clés (CSV)", m["dm_kpi_dashboard"].to_csv(index=False).encode("utf-8-sig"), file_name="indicateurs_cles.csv", mime="text/csv", icon=":material/table:", key="dl_kpi", width="stretch")
