"""Méthodologie, qualité des données, limites, recommandations et matrice objectifs → indicateurs → visualisations."""
from __future__ import annotations
import hashlib
import pandas as pd
import streamlit as st
from core import config as C
from core.formatting import fmt_num
from core.content import objectives_matrix, reco_display
from core.data_loader import validate_marts, MART_NAMES
from ui import components as U, shell
from views._common import get_data, get_facts, get_details, link


def _sources_table() -> pd.DataFrame:
    return pd.DataFrame([dict(Identifiant=d["id"], Titre=d["titre"], Producteur=d["producteur"], Licence=d["licence"], **{"Dernière mise à jour (fiche)": d["maj_fiche"]}, Période=d["periode"], Niveau=d["niveau"],
                              **{"Fichiers utilisés": d["fichiers"], "Fiche officielle": d["fiche"], "Lien vers la source d'origine": d["source_origine"], "Remarque": d["remarque"]}) for d in C.DATASETS])


def render():
    D = get_data(); F = get_facts()
    shell.banner("methodologie", None, get_details("methodologie"), theme="neutre")
    shell.scope_bar("methodologie")
    sc = D.quality["scores_qualite"]; an = D.quality["anomaly_log"]
    col_kpi, main = U.grid3("methodologie", ratios=(2.05,))
    with col_kpi:
        U.kpi_column([
            U.kpi_card("Jeux de données ouverts", str(len(C.DATASETS)), "", "opendata.gouv.tg", "OBSERVATION", "neutre", "Jeux de données utilisés, avec fiche officielle et licence (onglet Sources).", icon="dataset", tone="blue"),
            U.kpi_card("Fichiers sources inventoriés", str(len(D.quality["inventaire_fichiers"])), "", "archive du projet", "OBSERVATION", "neutre", "Fichiers de l'archive fournie, avec empreinte et équivalences.", icon="folder_open", tone="mint"),
            U.kpi_card("Score qualité moyen", fmt_num(sc["score_qualite"].mean(), 1), "/ 100", f"{len(sc)} jeux audités", "CALCUL", "neutre", "Part de tests réussis (réussi = 1, réserve = 0,5, non applicable exclu), moyenne des jeux.", icon="verified", tone="sky"),
            U.kpi_card("Anomalies documentées", str(len(an)), "", "registre des anomalies", "OBSERVATION", "neutre", "Anomalies détectées, traitement appliqué et impact (onglet Traitements et qualité).", icon="report", tone="peach"),
        ])
    with main, U.panel("meth"):
        tabs = st.tabs(["Sources et fiches", "Traitements et qualité", "Limites", "Constat → action", "Objectifs → indicateurs → visuels", "Dictionnaire des indicateurs", "Reproductibilité"])

        with tabs[0]:
            st.markdown(f"Les sept jeux de données proviennent du portail Open Data du Togo. Les fiches officielles ont été consultées le {C.FICHES_CONSULTEES_LE} pour vérifier titre, producteur, licence et date de mise à jour.")
            U.callout("info", "Versions archivées conservées", "Les résultats reposent sur les archives fournies avec le projet (DataEducation2.zip, 23 fichiers). Aucune version plus récente n'a été téléchargée ni substituée ; "
                      "seules les métadonnées des fiches ont été consultées. Toute mise à jour devra être comparée aux archives avant de recalculer les résultats de référence.")
            st.dataframe(_sources_table(), hide_index=True, width="stretch", column_config={"Fiche officielle": st.column_config.LinkColumn("Fiche officielle", display_text="ouvrir"), "Lien vers la source d'origine": st.column_config.LinkColumn("Source d'origine", display_text="ouvrir")})
            st.caption("Pour les indicateurs de la Banque Mondiale (DISES-TG, DCDES-TG, DDPEES-TG), le producteur est celui indiqué sur la fiche du portail ; les codes d'indicateur (SE.TER.ENRR, SL.UEM.ADVN.ZS, SE.XPD.TERT.PC.ZS) proviennent des fichiers fournis et du notebook.")
            st.markdown("**Fichiers documentés vs fichiers présents** (extrait du notebook)")
            st.dataframe(D.tables["comparaison_documentation_donnees"], hide_index=True, width="stretch")

        with tabs[1]:
            st.markdown("### Chaîne de traitement")
            st.markdown("1. **Inventaire** des 23 fichiers du ZIP (empreintes MD5, formats alternatifs, copies identiques). 2. **Audit qualité** : 12 tests automatiques par jeu de données. 3. **Nettoyage sans suppression silencieuse** : 2 quasi-doublons exclus, valeurs manquantes typées (vide / NSP / N/A), zéro jamais traité comme manquant. "
                        "4. **Harmonisation** (dictionnaire des libellés). 5. **Indicateurs et croisements** sur les années réellement communes, sans interpolation. 6. **IAFE** et analyses de robustesse. 7. **Data marts** exportés pour ce tableau de bord.")
            a, b = st.columns([1, 2])
            with a:
                sc = D.quality["scores_qualite"].rename(columns={"Unnamed: 0": "Jeu de données", "score_qualite": "Score qualité (/100)"})
                st.markdown("**Score de qualité par jeu de données**"); st.dataframe(sc, hide_index=True, width="stretch")
                st.caption("Score = part de tests réussis (réussi = 1, réserve = 0,5, non applicable exclu).")
            with b:
                td = D.quality["tests_qualite_detail"]; pv = td.pivot(index="test", columns="dataset", values="statut")
                st.markdown("**Résultats des 12 tests (PASS / WARN / FAIL / NA)**"); st.dataframe(pv, width="stretch")
            st.markdown("### Registre des anomalies")
            an = D.quality["anomaly_log"]
            g = st.multiselect("Gravité", ["Critique", "Élevée", "Moyenne", "Faible"], placeholder="Toutes", key="an_grav")
            d = an[an["Gravité"].isin(g)] if g else an
            st.dataframe(d, hide_index=True, width="stretch"); st.download_button("Télécharger le registre (CSV)", d.to_csv(index=False).encode("utf-8-sig"), file_name="registre_anomalies.csv", mime="text/csv", key="dl_anom")
            st.markdown("### Contrôles du notebook et des data marts chargés")
            st.dataframe(D.quality["controle_final"], hide_index=True, width="stretch")
            st.caption("Ces contrôles attestent de vérifications réalisées dans le livrable, pas d'une validation indépendante de toutes les hypothèses.")
            st.dataframe(validate_marts(D.marts), hide_index=True, width="stretch")
            with st.expander("Inventaire des fichiers sources et équivalences"):
                st.dataframe(D.quality["inventaire_fichiers"], hide_index=True, width="stretch"); st.dataframe(D.quality["equivalences_fichiers"], hide_index=True, width="stretch")

        with tabs[2]:
            st.markdown("""
    | Domaine | Limite documentée |
    |---|---|
    | Couverture | Offre technique : 254 établissements, instantané non daté ; enseignement supérieur : 8 villes, 2018 seulement. |
    | Disponibilité | 15 champs publiés sur 216 documentés pour l'offre technique : aucun effectif, diplôme ni équipement numérique. Le CSV des inscriptions est absent ; le XML Banque Mondiale le remplace. |
    | Temporalité | Aucune année ne réunit toutes les séries ; chômage : 7 points non consécutifs ; indicateurs ES jusqu'en 2019, budgets jusqu'en 2018, dépense par étudiant jusqu'en 2017. |
    | Granularité | Financement, effectifs et chômage sont nationaux ; aucune population territoriale ni frontière administrative. |
    | Unités | Budgets en « Nombre » : millions de FCFA par hypothèse validée par recoupement ; montants nominaux. |
    | Marché du travail | Aucune donnée de demande : métiers, offres d'emploi, compétences, salaires, délai d'insertion, taux d'emploi. |
    | Insertion | Pas d'insertion par filière, par cohorte ou par territoire ; pas de sous-emploi. |
    | IAFE | Relatif à l'historique ; trois années comparables ; poids « experts » normatifs ; pas une mesure directe de l'insertion ; classement 2015/2019 non robuste. |
    | Statistiques | Corrélations sur 3 à 6 années, tendances communes, aucune causalité. |
    | Qualité | Totaux des établissements d'ES non réconciliables ; statut public/privé = proxy ; deux quasi-doublons exclus. |
    """)

        with tabs[3]:
            t = reco_display(D)[["Priorité", "Constat", "Indicateur", "PREUVE", "PROBLÈME", "Levier", "Action", "Limite", "CAUSE POSSIBLE"]]
            t.columns = ["Priorité", "Constat (observable)", "Preuve / KPI", "Preuve chiffrée", "Problème", "Levier", "Action proposée", "Limite", "Cause possible (hypothèse à valider)"]
            st.markdown("Séparation explicite : le **constat** est observable ou calculé ; la **cause possible** est une **hypothèse à valider** ; l'**action** est une proposition qui n'a pas été validée par les institutions. Trois formulations du notebook ont été adoucies pour ne pas assimiler une faible offre observée à une sous-dotation (voir `docs/METHODE.md`).")
            st.dataframe(t, hide_index=True, width="stretch", height=420); st.download_button("Télécharger (CSV)", t.to_csv(index=False).encode("utf-8-sig"), file_name="constat_action.csv", mime="text/csv", key="dl_reco")
            link("priorites", "Voir les priorités d'action", ":material/balance:")

        with tabs[4]:
            st.markdown("Couverture du cahier des charges : chaque objectif est relié à des indicateurs réellement disponibles, à une page du tableau de bord, à un constat chiffré et à une limite.")
            om = objectives_matrix(D, F); st.dataframe(om, hide_index=True, width="stretch", height=520)
            st.download_button("Télécharger (CSV)", om.to_csv(index=False).encode("utf-8-sig"), file_name="matrice_objectifs.csv", mime="text/csv", key="dl_om")

        with tabs[5]:
            ind = pd.DataFrame([dict(Code=k, Indicateur=v["label"], Unité=v["unite"], Jeu=v["ds"], Producteur=C.DS[v["ds"]]["producteur"], Preuve=v["preuve"], Définition=v["definition"], Limite=v["limite"]) for k, v in C.IND.items()])
            st.dataframe(ind, hide_index=True, width="stretch", height=520); st.download_button("Télécharger (CSV)", ind.to_csv(index=False).encode("utf-8-sig"), file_name="dictionnaire_indicateurs.csv", mime="text/csv", key="dl_dict")
            st.markdown("**Niveaux de preuve**")
            for k, v in C.EVIDENCE.items():
                st.markdown(f"{U.chip(k)} {v}", unsafe_allow_html=True)

        with tabs[6]:
            st.markdown("Les chiffres de cette application proviennent exclusivement des fichiers du dossier `data/` (data marts et tables produits par le notebook `Notebook_Adequation_Formation_Emploi_Togo.ipynb`, exécuté de bout en bout, graine aléatoire 42). Empreintes SHA-256 (12 premiers caractères) des data marts chargés :")
            rows = [dict(Fichier=f"{n}.csv", Empreinte=hashlib.sha256((C.MARTS / f"{n}.csv").read_bytes()).hexdigest()[:12], Lignes=len(D.marts[n])) for n in MART_NAMES]
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
            st.caption("Logos : ressources graphiques fournies par l'utilisateur, intégrées sans retouche du dessin (seules les marges blanches ont été rognées pour l'en-tête ; originaux conservés dans assets/logos/originals).")
