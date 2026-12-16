"""Enseignement supérieur et inscriptions : indicateurs clés, taux brut vs effectifs, genre et STEM, encadrement, établissements."""
from __future__ import annotations
import pandas as pd
import streamlit as st
from core import config as C
from core import filters_logic as FL
from core.content import es_reconciliation, es_shares_lome
from core.formatting import fmt_num, fmt_pct, fmt_signed, years_compact
from core.metrics import calculate_growth, cagr
from ui import components as U, charts as G, filters as Fl, shell
from views._common import get_data, get_facts, get_details


def _window(s: pd.Series):
    """Fenêtre d'affichage = période choisie ∩ années disponibles de la série."""
    lo, hi = FL.years(st.session_state, int(s.index.min()), int(s.index.max()))
    return (lo, hi) if lo <= hi else None


def _growth_table(s: pd.Series, label: str) -> pd.DataFrame:
    g = calculate_growth(s).reset_index()
    g.columns = ["Année", label, "Variation (absolue)", "Croissance annuelle (%)", "Indice (base 100 = première année)"]
    return g


def _series_chart(D, code, key):
    meta = C.IND[code]; s = D.series(code); w = _window(s)
    if not w:
        U.empty_state(f"« {meta['label']} » n'est disponible que pour {years_compact(s.index)} : élargissez la période dans le panneau Filtres."); return
    fig = G.timeseries({meta["label"]: s}, {meta["label"]: C.BLEU}, meta["unite"], year_range=(w[0], w[1]), ruptures=C.RUPTURES.get(code),
                       kind="bar" if code.startswith("effectifs") else "line", hatch={meta["label"]} if meta["preuve"] == "ESTIMATION" else None,
                       y0=code in ("effectifs", "effectifs_stem_est", "effectifs_filles_stem_est", "ratio_etud_ens"), height=340)
    U.plot(fig, key)
    U.viz_footer(meta["preuve"], f"{years_compact(s[(s.index >= w[0]) & (s.index <= w[1])].index)} (années absentes laissées vides)", meta["unite"], [meta["ds"]],
                 limite=f"{meta['definition']} {meta['limite']}")


def render():
    D = get_data(); F = get_facts(); m = D.marts
    shell.banner("superieur", None, get_details("superieur"), theme="es")
    shell.scope_bar("superieur")
    col_kpi, a, b = U.grid3("superieur")
    with col_kpi:
        U.kpi_column([
            U.kpi_card("Étudiants inscrits", fmt_num(F["eff19"]), "", "2019 (2018 absent)", "OBSERVATION", "es", "Effectifs d'étudiants inscrits dans l'enseignement supérieur (DICES-TG).", icon="groups"),
            U.kpi_card("Taux brut d'inscription", fmt_num(F["ger20"], 1), "%", f"2020 (2010 : {fmt_num(F['ger10'], 1)} %)", "OBSERVATION", "es", "Banque mondiale SE.TER.ENRR (XML fourni) ; taux brut, pas un effectif.", icon="school"),
            U.kpi_card("Part des femmes", fmt_num(F["fem19"], 1), "%", "2019", "OBSERVATION", "es", "Part des femmes parmi les étudiants (deux séries fusionnées, décision documentée).", icon="diversity_3"),
            U.kpi_card("Étudiants en STEM", fmt_num(F["stem19"], 2), "%", f"2019 ; filles en STEM : {fmt_num(F['fstem19'], 1)} %", "OBSERVATION", "es", "Part des étudiants en filières scientifiques et technologiques ; « filles STEM » : définition ambiguë (hypothèse de lecture).", icon="science"),
            U.kpi_card("Étudiants par enseignant", fmt_num(F["ratio19"]), "", "2019, universités publiques", "OBSERVATION", "es", "Ratio étudiants/enseignants : 2016, 2017, 2019 seulement ; ne mesure pas la qualité pédagogique.", icon="co_present"),
        ])
    with a:
        with U.panel("ind", "Indicateur national au choix", "Années manquantes grisées ; aucun trait ne traverse un trou"):
            code = Fl.p_selectbox("Indicateur", C.ES_SELECTOR, "s_ind", default="effectifs", format_func=lambda k: C.IND[k]["label"])
            _series_chart(D, code, f"es_ts_{code}")
            s = D.series(code)
            U.data_expander(s.rename("Valeur").reset_index().rename(columns={"annee": "Année"}), f"es_{code}", key=f"dl_es_{code}")
    with b:
        with U.panel("ins", "Dynamique des inscriptions : deux mesures distinctes", "Le taux brut (Banque mondiale) n'est pas un effectif d'inscrits"):
            vue = Fl.p_segmented("Mesure", ["Taux brut d'inscription", "Effectifs", "Base 100 (2014)"], "s_ins", default="Taux brut d'inscription")
            ger, eff = D.series("ger"), D.series("effectifs")
            if vue == "Taux brut d'inscription":
                w = _window(ger)
                if not w:
                    U.empty_state(f"Taux brut disponible pour {years_compact(ger.index)} : élargissez la période.")
                else:
                    U.plot(G.timeseries({"Taux brut d'inscription (%)": ger}, {"Taux brut d'inscription (%)": C.BLEU}, "%", year_range=w, y0=True, height=300), "ins_ger")
                    U.viz_footer("OBSERVATION", years_compact(ger.index), "% brut", ["DISES-TG"], denominateur="population du groupe d'âge officiel du supérieur (non fournie)",
                                 limite="Le CSV documenté est absent de l'archive : le XML Banque mondiale est la source retenue.")
                U.data_expander(_growth_table(ger, "Taux brut (%)").round(2), "taux_brut_inscription", key="dl_ger")
            elif vue == "Effectifs":
                w = _window(eff)
                if not w:
                    U.empty_state(f"Effectifs disponibles pour {years_compact(eff.index)} : élargissez la période.")
                else:
                    U.plot(G.timeseries({"Effectifs d'étudiants": eff}, {"Effectifs d'étudiants": C.BLEU}, "étudiants", year_range=w, kind="bar", y0=True, height=300), "ins_eff")
                    U.viz_footer("OBSERVATION", "2014–2017, 2019", "étudiants", ["DICES-TG"],
                                 limite=f"2018 absent : aucune croissance 2018 ni 2019 ; 2017→2019 : {fmt_signed(cagr(eff[2017], eff[2019], 2), 1)} %/an en moyenne sur deux ans (indicatif).")
                U.data_expander(_growth_table(eff, "Effectifs").round(2), "effectifs", key="dl_eff")
            else:
                sers = {"Effectifs": eff, "Étudiants pour 100 000 hab.": D.series("etud_100k"), "Taux brut d'inscription": ger}
                idx = {k: s / s[2014] * 100 for k, s in sers.items() if 2014 in s.index}
                U.plot(G.timeseries(idx, {"Effectifs": C.BLEU, "Étudiants pour 100 000 hab.": C.ORANGE, "Taux brut d'inscription": C.VERT}, "indice (2014 = 100)", year_range=(2014, 2019), height=300), "ins_b100")
                U.viz_footer("CALCUL", "2014–2019", "indice, 2014 = 100", ["DICES-TG", "DISES-TG"], limite="Compare des rythmes, pas des niveaux. Effectifs : 2018 absent (point 2019 isolé).")

    fem, fst, stem, est = D.series("femmes_pct"), D.series("filles_stem_pct"), D.series("stem_pct"), D.series("effectifs_stem_est")
    c1, c2, c3 = U.grid("es_eq", 3)
    with c1, U.panel("genre", f"Parité atteinte en {F['fem_first_parity']}, {fmt_pct(F['fstem19'])} de filles en STEM"):
        U.plot(G.timeseries({"Femmes — ensemble": fem, "Filles — filières STEM": fst}, {"Femmes — ensemble": C.BLEU, "Filles — filières STEM": C.ORANGE}, "%", year_range=(2014, 2019), height=300), "es_genre")
        U.viz_footer("OBSERVATION", "2014–2019 (femmes) ; 2018–2019 (filles STEM)", "%", ["DICES-TG"], limite="Deux séries « femmes » fusionnées ; « filles STEM » : 2 observations, définition retenue = HYPOTHÈSE.")
    with c2, U.panel("stem", "Part des étudiants en filières STEM"):
        U.plot(G.timeseries({"Part STEM (%)": stem}, {"Part STEM (%)": C.BLEU}, "%", year_range=(2015, 2019), ruptures=C.RUPTURES["stem_pct"], height=300), "es_stem")
        U.viz_footer("OBSERVATION", "2015–2019", "% des étudiants", ["DICES-TG"], limite="+3,8 points entre 2017 et 2018 : rupture de périmètre possible (hypothèse à valider).")
    with c3, U.panel("ratio", f"Encadrement : {fmt_num(F['ratio16'])} → {fmt_num(F['ratio19'])} étudiants par enseignant"):
        rt = D.series("ratio_etud_ens")
        U.plot(G.timeseries({"Ratio étudiants/enseignants": rt}, {"Ratio étudiants/enseignants": C.BLEU}, "étudiants par enseignant", year_range=(2015, 2020), y0=True, height=300), "es_ratio")
    with U.panel("stem_est", "Effectifs STEM estimés (effectifs × part STEM)"):
        U.plot(G.timeseries({"Effectifs STEM estimés": est}, {"Effectifs STEM estimés": C.BLEU}, "étudiants", year_range=(2015, 2019), kind="bar", hatch={"Effectifs STEM estimés"}, height=260), "es_stem_est")
    U.viz_footer("ESTIMATION", years_compact(est.index), "étudiants", ["DICES-TG"], limite="Estimation, pas un décompte officiel ; 2018 impossible (effectifs absents).")
    with U.panel("etab", "Établissements d'enseignement supérieur (2018)"):
        es = FL.apply_es(m["dm_etablissements_es"].copy(), st.session_state)
        tot = int(es.nombre.sum())
        if tot == 0:
            U.empty_state(); return
        sh = es_shares_lome(D)
        U.kpi_grid([
            U.kpi_card("Établissements (décompte proxy)", fmt_num(tot), "", "2018, 8 villes", "PROXY", "es", "Somme des établissements par type (université, autre) et statut (public, privé).", icon="apartment"),
            U.kpi_card("Dont privés (en nombre)", fmt_num(es[es.statut == "Privé"].nombre.sum() / tot * 100, 0), "%", "2018", "PROXY", "es", "Part des établissements privés en nombre (et non en effectifs).", icon="domain"),
            U.kpi_card("Part de Lomé (national)", fmt_num(sh["decomposition"], 1), "%", f"{sh['n_lome']} sur {sh['n_decomp']} ; {fmt_num(F['lome_min'], 0)}–{fmt_num(F['lome_max'], 0)} % selon la mesure", "CALCUL", "es",
                           "Part de Lomé selon la décomposition type × statut ; stable avec les deux autres mesures publiées.", icon="location_city"),
        ], cols=3)
        U.plot(G.es_stacked(es), "es_etab")
        U.viz_footer("PROXY", "2018", "établissements ayant fonctionné", ["DREESTSL-TG"], denominateur="somme des 4 cases type × statut par ville (les lignes « Total » publiées ne réconcilient pas)",
                     limite="Région = correspondance ville → région ajoutée par le notebook. Statut en nombre d'établissements ; Kpalimé = 0 dans la décomposition.")
        with st.expander("Méthode de décompte et réserve sur les totaux publiés (anomalie critique)", icon=":material/warning:"):
            st.markdown("Le fichier publie pour chaque ville quatre cases (université/établissement × public/privé) **et** des lignes « Total » qui ne correspondent pas à leur somme. La **décomposition** est retenue ; la conclusion sur Lomé est stable avec les trois mesures.")
            st.dataframe(pd.DataFrame({"Mesure": ["Somme type × statut (décomposition)", "« Total / Public » publié", "« Total / Privé » publié"], "Part de Lomé (%)": [round(sh["decomposition"], 1), round(sh["total_public"], 1), round(sh["total_prive"], 1)]}), hide_index=True)
            st.dataframe(es_reconciliation(D), hide_index=True, width="stretch")
        U.data_expander(es.rename(columns={"ville": "Ville", "region": "Région", "prefecture": "Préfecture", "nombre": "Nombre"}), "etablissements_es", key="dl_es_etab")
