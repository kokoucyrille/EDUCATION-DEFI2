"""Offre territoriale de formation technique — carte, concentration, attributs."""
from __future__ import annotations
import streamlit as st
from core import config as C
from core import filters_logic as FL
from core.formatting import fmt_num, fmt_pct
from core.metrics import concentration, pareto_table
from ui import components as U, charts as G, filters as Fl, shell
from views._common import get_data, get_facts, get_details, link


def render():
    D = get_data(); F = get_facts()
    et = D.marts["dm_formation_etablissements"].copy()
    et["statut_ren"] = ~et.statut_activite.str.startswith("Non renseigné")
    et["cat_ren"] = ~et.categorie.str.startswith("Non renseigné")
    N = len(et)
    f = FL.apply_offre(et, st.session_state); n = len(f)
    geo_ok = f[["lat", "lon"]].notna().all(axis=1)
    shell.banner("offre", None, get_details("offre"), theme="formation")
    shell.scope_bar("offre", extra=f"{fmt_num(n)} / {N} établissements ({fmt_pct(n / N * 100, 1)})")
    if n == 0:
        U.empty_state(); return

    den_s, den_c = int(f.statut_ren.sum()), int(f.cat_ren.sum())
    op = int(f.loc[f.statut_ren, "operationnel"].sum()); ce = int(f.loc[f.cat_ren, "certifiant"].sum()); gl = int(f.grand_lome.sum())
    col_kpi, c_mid, c_map = U.grid3("offre")
    with col_kpi:
        U.kpi_column([
            U.kpi_card("Établissements dans le périmètre", fmt_num(n), "", f"{fmt_pct(n / N * 100, 1)} de l'offre nationale observée", "OBSERVATION", "formation",
                       f"Établissements de formation technique géolocalisés correspondant aux filtres ; {N} au total après exclusion de 2 quasi-doublons.", icon="construction"),
            U.kpi_card("Dont Grand Lomé", fmt_num(gl), f"({fmt_num(gl / n * 100, 1)} %)", "Golfe + Agoè-Nyivé", "CALCUL", "formation", "Regroupement analytique du notebook : préfectures Golfe et Agoè-Nyivé.", icon="location_city"),
            U.kpi_card("Établissements opérationnels", fmt_num(op / den_s * 100, 1) if den_s else "n.d.", "%", f"{op} sur {den_s} au statut renseigné", "CALCUL", "formation",
                       f"« Construit et utilisé » (avec ou sans extension) ; {n - den_s} non renseigné(s) exclus du dénominateur.", icon="task_alt"),
            U.kpi_card("Formations certifiantes", fmt_num(ce / den_c * 100, 1) if den_c else "n.d.", "%", f"CAP, BTS, Licence : {ce} sur {den_c}", "CALCUL", "formation",
                       f"Catégories CAP/BTS/Licence parmi les établissements à la catégorie renseignée ; {n - den_c} non renseigné(s) exclus.", icon="workspace_premium"),
        ])
    with c_mid:
        with U.panel("conc", "Concentration de l'offre observée"):
            vue = Fl.p_segmented("Vue", ["Régions", "Préfectures (Pareto)", "Communes (Pareto)"], "o_vue", default="Régions")
            if vue == "Régions":
                U.plot(G.region_bar(f.region_nom_bdd.value_counts()), "offre_region", height=330)
                U.viz_footer("CALCUL", "instantané non daté", "nombre et part du périmètre", ["DEFT-TG"], limite="Concentration de l'offre observée ; ne mesure ni couverture ni besoin.")
            else:
                col = "prefecture_nom_bdd" if vue.startswith("Préf") else "commune_nom_bdd"
                lvl = "préfecture" if vue.startswith("Préf") else "commune"
                pt = pareto_table(f[col].value_counts()); cm = concentration(f[col].value_counts())
                U.plot(G.pareto(pt, f"{cm['k80']} {lvl}(s) sur {cm['n_territoires']} = 80 % du périmètre"), "offre_pareto", height=380)
                U.viz_footer("CALCUL", "instantané non daté", "établissements et % cumulé", ["DEFT-TG"], denominateur=f"{n} établissements ; seuls les territoires comptant au moins un établissement figurent",
                             limite=f"Indice de Herfindahl {fmt_num(cm['hhi'], 0)} (équirépartition = {fmt_num(10000 / max(cm['n_territoires'], 1), 0)}). Concentration ≠ déficit : aucune population de référence.")
                U.data_expander(pt.reset_index().rename(columns={col: lvl.capitalize(), "index": lvl.capitalize(), "n": "Établissements", "part_pct": "Part (%)", "cumul_pct": "Cumul (%)"}).round(2), f"pareto_{lvl}", key=f"dl_par_{lvl}")
    with c_map:
        with U.panel("omap", "Localisation des établissements"):
            r1, r2 = st.columns([3, 1.2], vertical_alignment="center")
            with r1:
                bg = Fl.p_radio("Fond de carte", list(G.MAP_STYLES), "o_bg", default="Clair", horizontal=True, label_visibility="collapsed")
            with r2.popover("Couches", icon=":material/layers:", width="stretch"):
                layer = Fl.p_radio("Couche", ["Établissements", "Agrégat par préfecture"], "o_layer", default="Établissements", horizontal=True)
                colorby = Fl.p_radio("Couleur des points", ["Région", "Catégorie de formation", "Statut d'activité"], "o_color", default="Région", horizontal=True,
                                     help="Variables réellement renseignées dans les données.")
                clus = Fl.p_radio("Regroupement des points proches", ["Activé", "Désactivé"], "o_cluster", default="Activé", horizontal=True) == "Activé"
            style = G.MAP_STYLES[bg]
            if layer == "Établissements":
                col = {"Région": "region_nom_bdd", "Catégorie de formation": "categorie", "Statut d'activité": "statut_activite"}[colorby]
                fig = G.map_points(f[geo_ok], col, style=style, cluster=clus, height=520)
            else:
                fig = G.map_aggregate(f[geo_ok], style=style, height=520)
            U.plot(fig, "offre_map", is_map=True)
            U.viz_footer("OBSERVATION" if layer == "Établissements" else "CALCUL", "instantané non daté", "points WGS84 publiés ; agrégat = nombre par préfecture", ["DEFT-TG"],
                         limite="Aucune frontière administrative fournie : pas de carte en aplats. L'agrégat est placé au centre moyen des établissements, pas au centroïde administratif. "
                                + G.MAP_ATTRIBUTION[style] + ".")

    t1, t2 = U.grid("offre_2", 2)
    with t1, U.panel("attr", "Attributs renseignés par région"):
        var = st.segmented_control("Variable", ["Catégorie de formation", "Statut d'activité", "Assainissement", "Foncier (terrain)"], default="Catégorie de formation", key="attr_var") or "Catégorie de formation"
        col = {"Catégorie de formation": "categorie", "Statut d'activité": "statut_activite", "Assainissement": "assainissement", "Foncier (terrain)": "foncier"}[var]
        fig = G.stacked_share(f, col, "region_nom_bdd", order=[r for r in C.REGION_ORDER if r in set(f.region_nom_bdd)][::-1], title=None)
        U.plot(fig, "offre_attr")
        miss = int(f[col].astype(str).str.startswith("Non renseigné").sum())
        U.viz_footer("OBSERVATION", "instantané non daté", "% des établissements de chaque région", ["DEFT-TG"], denominateur=f"{n} établissements, dont {miss} sans information (hachuré)",
                     limite="Les valeurs « Non renseigné (NSP / N/A / vide) » restent visibles ; elles ne sont jamais converties en zéro.")
    with t2, U.panel("com", "Répartition communale"):
        com = f.groupby(["region_nom_bdd", "prefecture_nom_bdd", "commune_nom_bdd"]).size().rename("Établissements").reset_index().sort_values("Établissements", ascending=False)
        com.columns = ["Région", "Préfecture", "Commune", "Établissements"]; com["Part du périmètre (%)"] = (com["Établissements"] / n * 100).round(1)
        com["Effectif support"] = com["Établissements"].map(lambda v: "fragile (< 5)" if v < 5 else "≥ 5")
        st.dataframe(com, hide_index=True, width="stretch", height=360)
        st.download_button("Télécharger (CSV)", com.to_csv(index=False).encode("utf-8-sig"), file_name="offre_technique_par_commune.csv", mime="text/csv", key="dl_com", icon=":material/download:")
        U.viz_footer("CALCUL", "instantané non daté", "nombre d'établissements", ["DEFT-TG"], limite="Les communes sans établissement n'apparaissent pas (aucune liste de référence). Moins de 5 établissements : à ne pas surinterpréter.")
    with U.panel("liste", "Liste des établissements"):
        q = st.text_input("Rechercher un établissement, une commune ou une localité", key="offre_q", placeholder="ex. Lomé, CAP, Kara…")
        cols = ["etab_nom", "region_nom_bdd", "prefecture_nom_bdd", "commune_nom_bdd", "canton_nom_bdd", "nom_localite", "categorie", "statut_activite", "assainissement", "annee_creation"]
        tab = f[cols].copy()
        if q:
            mask = tab.apply(lambda c: c.astype(str).str.contains(q, case=False, na=False, regex=False)).any(axis=1); tab = tab[mask]
        tab = tab.rename(columns={"etab_nom": "Établissement", "region_nom_bdd": "Région", "prefecture_nom_bdd": "Préfecture", "commune_nom_bdd": "Commune", "canton_nom_bdd": "Canton", "nom_localite": "Localité",
                                  "categorie": "Catégorie", "statut_activite": "Statut d'activité", "assainissement": "Assainissement", "annee_creation": "Année de création"})
        if tab.empty:
            U.empty_state("Aucun établissement ne correspond à cette recherche dans le périmètre filtré.")
        else:
            st.dataframe(tab, hide_index=True, width="stretch", height=380, column_config={"Année de création": st.column_config.NumberColumn(format="%d")})
            st.download_button("Télécharger la liste filtrée (CSV)", tab.to_csv(index=False).encode("utf-8-sig"), file_name="etablissements_techniques_filtres.csv", mime="text/csv", key="dl_etab", icon=":material/download:")
    link("adequation", "Score territorial de capacité", ":material/arrow_forward:")
