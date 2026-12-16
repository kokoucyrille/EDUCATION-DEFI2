"""Configuration : chemins, palette, métadonnées des jeux de données et des indicateurs.

Toutes les valeurs numériques affichées proviennent des data marts ; ce module ne contient que des
métadonnées (libellés, unités, définitions, sources) reprises de la documentation et du notebook.
"""
from __future__ import annotations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
MARTS = DATA / "marts"
INDICATORS = DATA / "indicators"
TABLES = DATA / "tables"
QUALITY = DATA / "quality"
REFERENCE = DATA / "reference"
ASSETS = ROOT / "assets"
REPORT_PDF = ROOT / "report" / "Rapport_Dashboard_Education_Togo.pdf"

APP_TITLE = "EduDecision Togo — Éducation, formation et insertion"
APP_NAME = "EduDecision Togo"
APP_TAGLINE = "Aide à la décision pour la formation et l'insertion"
MIN_NAME_MEN = "Ministère de l’Éducation nationale"
MIN_NAME_MESR = "Ministère délégué chargé de l’Enseignement supérieur et de la Recherche scientifique"
LOGO_MEN = ASSETS / "logos" / "logo_men_entete.png"
LOGO_MESR = ASSETS / "logos" / "logo_mesr_entete.png"   # utilisé uniquement par le rapport PDF
LOGO_EMBLEME = ASSETS / "logos" / "logo_men_embleme.png"  # emblème seul (pastille ronde de l'en-tête)
HEADER_SUB = "Formation technique · Enseignement supérieur · Insertion des diplômés"

# ---- Palette sémantique (charte du notebook) ----
VERT, OR, ROUGE, BLEU, GRIS, GRIS_CLAIR = "#12A585", "#F5A524", "#E03E3E", "#2B7BE4", "#6B7280", "#F3F4F6"
ORANGE, BLEU_CLAIR, MARINE = "#F07B3F", "#9CC3F5", "#17324D"
OR_DOUX = "#FCE3B0"          # fond secondaire pour le financement
VERT_DOUX = "#DDEEE5"
BLEU_DOUX = "#E3E9F0"
THEME_COLOR = {"formation": VERT, "es": BLEU, "financement": OR, "insertion": ROUGE, "neutre": GRIS}
# Palette régionale dédiée (Okabe-Ito, accessible daltoniens) : identité de région uniquement, jamais un niveau de risque
REGION_COLORS = {"Maritime": "#0072B2", "Plateaux": "#009E73", "Centrale": "#E69F00", "Kara": "#CC79A7", "Savanes": "#56B4E9"}
REGION_ORDER = ["Maritime", "Plateaux", "Centrale", "Kara", "Savanes"]
REGION_SYMBOLS = {"Maritime": "circle", "Plateaux": "square", "Centrale": "diamond", "Kara": "triangle-up", "Savanes": "cross"}
THEME_ICON = {"formation": "construction", "es": "school", "financement": "account_balance", "insertion": "work", "neutre": "monitoring"}

EVIDENCE = {
    "OBSERVATION": "Mesuré directement dans les données publiées.",
    "CALCUL": "Résultat d'une formule appliquée aux données publiées.",
    "PROXY": "Mesure indirecte d'un concept non observé directement.",
    "ESTIMATION": "Valeur estimée à partir de plusieurs séries ; à lire avec prudence.",
    "HYPOTHÈSE": "Interprétation à valider ; ne constitue pas un fait établi.",
}

# ---- Fiches officielles du portail opendata.gouv.tg (métadonnées consultées le 11/12/2026) ----
FICHES_CONSULTEES_LE = "11 décembre 2026"
DATASETS = [
    dict(id="DEFT-TG", titre="Données Ouvertes sur les Établissements de Formations Techniques au Togo",
         producteur="Ministère de l’Enseignement Technique, de la Formation Professionnelle et de l’Apprentissage", licence="Other (Open)", maj_fiche="7 janvier 2025",
         fiche="https://opendata.gouv.tg/datasets/donnees-ouvertes-sur-les-etablissements-de-formations-techniques-au-togo",
         source_origine="https://geodata.gouv.tg/donnees/0c0b3ef7-f343-446c-af4d-9391c5360684",
         fichiers="file-formations-techniques-etablissements-06-01-2025-17-53-15.csv (+ exports 2026, XLSX, KML, GeoJSON, Shapefile de contenu équivalent) ; dictionnaire de 216 champs",
         periode="Instantané non daté", niveau="Établissement géolocalisé",
         remarque="Seuls 15 champs sur 216 documentés sont publiés : aucun effectif d'apprenants, aucun diplôme, aucune équipement numérique."),
    dict(id="DICES-TG", titre="Données Ouvertes sur les Indicateurs Clés de l’Enseignement Supérieur au Togo",
         producteur="Ministère de l’Enseignement Supérieur et de la Recherche", licence="Other (Open)", maj_fiche="8 janvier 2025",
         fiche="https://opendata.gouv.tg/datasets/donnees-ouvertes-sur-les-indicateurs-cles-de-lenseignement-superieur-au-togo",
         source_origine="https://togo.opendataforafrica.org/yseqxlf/indicateurs-cl%C3%A9s-de-l-enseignement-sup%C3%A9rieur",
         fichiers="ObservationData_uelgjof.csv (identifié par son contenu ; XLSX équivalent ObservationData_abutrm.xlsx)",
         periode="2014–2019 (séries lacunaires)", niveau="National",
         remarque="Le nom de fichier documenté (observationdata-fspjmfg.csv) n'est pas celui de l'archive : l'identification repose sur le contenu."),
    dict(id="DREESTSL-TG", titre="Répartition des Établissements d’Enseignement Supérieur ayant fonctionné par Type, Statut et Localisation géographique au Togo",
         producteur="Institut National de la Statistique et des Études Économiques et Démographiques (INSEED)", licence="Other (Open)", maj_fiche="31 décembre 2024",
         fiche="https://opendata.gouv.tg/datasets/donnee-ouverte-sur-la-repartition-des-etablissements-denseignement-superieur-ayant-fonctionne-par-type-statut-et-localisation-geographique-au-togo",
         source_origine="—", fichiers="repartition-des-etablissements-denseignement-superieur-ayant-fonctionne-par-type-statut-et-localisation-geographique.csv",
         periode="2018 (observation ponctuelle)", niveau="Ville (8 villes)",
         remarque="Lignes « Total » non réconciliables avec la somme type × statut (anomalie critique) ; la fiche signale « fréquence de mise à jour non respectée »."),
    dict(id="DISES-TG", titre="Inscriptions scolaires, enseignement supérieur (% brut) au Togo",
         producteur="Banque Mondiale (producteur indiqué sur la fiche du portail)", licence="Creative Commons Attribution 4.0", maj_fiche="18 mars 2025",
         fiche="https://opendata.gouv.tg/datasets/donnees-ouvertes-sur-les-inscriptions-scolaires-enseignement-superieur-brut-au-togo",
         source_origine="https://api.worldbank.org/v2/country/TGO/indicators/SE.TER.ENRR",
         fichiers="SE.TER.ENRR.xml (le CSV documenté est absent de l'archive ; le XML est la source retenue)",
         periode="2010–2020 (data mart ; 2006–2007 aussi dans le fichier source)", niveau="National",
         remarque="Taux brut de scolarisation (%), à ne pas confondre avec les effectifs inscrits."),
    dict(id="DCDES-TG", titre="Chômage des diplômés de l’Enseignement Supérieur au Togo (% de la population active diplômée)",
         producteur="Banque Mondiale (producteur indiqué sur la fiche du portail)", licence="Creative Commons Attribution 4.0", maj_fiche="13 janvier 2025",
         fiche="https://opendata.gouv.tg/datasets/donnees-ouvertes-sur-le-chomage-des-diplomes-de-lenseignement-superieur-au-togo-de-la-population-active-totale-diplomee-de-lenseignement-superieur",
         source_origine="https://api.worldbank.org/v2/country/TGO/indicators/SL.UEM.ADVN.ZS",
         fichiers="chomage-des-diplomes-…csv + CHOMAGE-ETUDIANTSL.UEM.ADVN.ZS.xml (l'XML ajoute 2010)",
         periode="7 observations entre 2006 et 2022", niveau="National",
         remarque="Série nationale lacunaire et volatile : ni ventilation, ni interpolation."),
    dict(id="DBESBNVE-TG", titre="Budget de l’Enseignement Supérieur et Budget National Votés et Exécutés au Togo",
         producteur="Institut National de la Statistique et des Études Économiques et Démographiques (INSEED)", licence="Other (Open)", maj_fiche="8 janvier 2025",
         fiche="https://opendata.gouv.tg/datasets/donnees-ouvertes-sur-le-budget-de-lenseignement-superieur-et-budget-national-votes-et-executes-au-togo",
         source_origine="https://togo.opendataforafrica.org/anenjxe/budget-de-l-enseignement-sup%C3%A9rieur-et-budget-national-vot%C3%A9s-et-ex%C3%A9cut%C3%A9s",
         fichiers="observationdata-acikief.csv (trois copies identiques dans l'archive ; XLSX équivalent)",
         periode="2013–2018", niveau="National",
         remarque="Unité « Nombre » non précisée : « millions de FCFA » est une hypothèse validée par recoupement dans le notebook ; montants nominaux."),
    dict(id="DDPEES-TG", titre="Dépenses Publiques par Étudiant dans l’Enseignement Supérieur au Togo (% du PIB par habitant)",
         producteur="Banque Mondiale (producteur indiqué sur la fiche du portail)", licence="Creative Commons Attribution 4.0", maj_fiche="21 janvier 2025",
         fiche="https://opendata.gouv.tg/datasets/donnees-ouvertes-sur-les-depenses-publiques-par-etudiant-dans-lenseignement-superieur-au-togo",
         source_origine="https://api.worldbank.org/v2/country/TGO/indicators/SE.XPD.TERT.PC.ZS",
         fichiers="depenses-publiques-par-etudiant-…csv + XML",
         periode="2007–2017 (10 observations)", niveau="National",
         remarque="Aucune valeur après 2017 dans les fichiers fournis."),
]
DS = {d["id"]: d for d in DATASETS}

# ---- Métadonnées des indicateurs (libellé, unité, définition, jeu source, preuve, limite) ----
IND = {
    "effectifs": dict(label="Effectifs d'étudiants inscrits", unite="étudiants", ds="DICES-TG", theme="es", preuve="OBSERVATION",
                      definition="Nombre d'étudiants inscrits dans l'enseignement supérieur.", limite="2018 absent ; ne pas confondre avec le taux brut d'inscription."),
    "etud_100k": dict(label="Étudiants pour 100 000 habitants", unite="pour 100 000 hab.", ds="DICES-TG", theme="es", preuve="OBSERVATION",
                      definition="Effectifs d'étudiants rapportés à la population (pour 100 000 habitants).", limite="Dénominateur démographique non fourni dans l'archive."),
    "etud_pub_100k": dict(label="Étudiants des universités publiques pour 100 000 hab.", unite="pour 100 000 hab.", ds="DICES-TG", theme="es", preuve="OBSERVATION",
                          definition="Étudiants des universités publiques rapportés à la population.", limite="Même réserve que ci-dessus."),
    "part_public_etud": dict(label="Part du public dans les effectifs", unite="%", ds="DICES-TG", theme="es", preuve="PROXY",
                             definition="Rapport des taux « public » et « total » pour 100 000 habitants.", limite="Proxy : n'est pas un décompte direct des étudiants du public."),
    "femmes_pct": dict(label="Part des femmes parmi les étudiants", unite="%", ds="DICES-TG", theme="es", preuve="OBSERVATION",
                       definition="Deux séries (« Proportion de femmes » 2014–2017 et « Rapport de féminité » 2015–2019, identiques en 2015–2017) fusionnées.", limite="Fusion de deux séries : décision méthodologique du notebook (hypothèse même concept en 2018–2019)."),
    "stem_pct": dict(label="Part des étudiants en filières scientifiques et technologiques (STEM)", unite="%", ds="DICES-TG", theme="es", preuve="OBSERVATION",
                     definition="Part des étudiants inscrits en filières scientifiques et technologiques.", limite="Hausse de 3,8 points entre 2017 et 2018 : rupture de périmètre possible (hypothèse à valider)."),
    "filles_stem_pct": dict(label="Filles dans les filières scientifiques et technologiques", unite="%", ds="DICES-TG", theme="es", preuve="OBSERVATION",
                            definition="Définition ambiguë ; lecture retenue (hypothèse) : part des filles parmi les étudiants STEM.", limite="Deux observations seulement (2018, 2019)."),
    "ratio_etud_ens": dict(label="Ratio étudiants/enseignants (universités publiques)", unite="étudiants par enseignant", ds="DICES-TG", theme="es", preuve="OBSERVATION",
                           definition="Nombre d'étudiants par enseignant dans les universités publiques.", limite="Trois points (2016, 2017, 2019) ; ne mesure pas la qualité pédagogique ; unité déduite du libellé."),
    "tx_insc_bac": dict(label="Taux d'inscription immédiat des nouveaux bacheliers", unite="% (supposé)", ds="DICES-TG", theme="es", preuve="OBSERVATION",
                        definition="Taux d'inscription immédiat des nouveaux bacheliers dans les universités publiques.", limite="Unité absente du fichier ; trois observations."),
    "effectifs_stem_est": dict(label="Effectifs STEM estimés", unite="étudiants", ds="DICES-TG", theme="es", preuve="ESTIMATION",
                               definition="Effectifs × part STEM, uniquement les années où les deux séries existent.", limite="Estimation ; 2018 impossible (effectifs absents)."),
    "effectifs_filles_stem_est": dict(label="Filles STEM estimées", unite="étudiantes", ds="DICES-TG", theme="es", preuve="ESTIMATION",
                                      definition="Effectifs STEM estimés × part de filles en STEM.", limite="Estimation conditionnelle à l'hypothèse de définition."),
    "ger": dict(label="Taux brut d'inscription dans l'enseignement supérieur", unite="% brut", ds="DISES-TG", theme="es", preuve="OBSERVATION",
                definition="Inscrits dans le supérieur / population du groupe d'âge officiel, sans distinction d'âge.", limite="Source Banque Mondiale (XML) ; ne mesure pas les effectifs."),
    "bud_sup_vote": dict(label="Budget de l'enseignement supérieur voté", unite="M FCFA (hyp.)", ds="DBESBNVE-TG", theme="financement", preuve="OBSERVATION",
                         definition="Crédits votés pour l'enseignement supérieur.", limite="Unité hypothétique ; montants nominaux."),
    "bud_sup_exec": dict(label="Budget de l'enseignement supérieur exécuté", unite="M FCFA (hyp.)", ds="DBESBNVE-TG", theme="financement", preuve="OBSERVATION",
                         definition="Crédits exécutés pour l'enseignement supérieur.", limite="Unité hypothétique ; montants nominaux."),
    "ecart_sup": dict(label="Écart voté − exécuté (enseignement supérieur)", unite="M FCFA (hyp.)", ds="DBESBNVE-TG", theme="financement", preuve="CALCUL",
                      definition="Budget voté moins budget exécuté.", limite="Mesure l'absorption, pas la qualité de la dépense."),
    "bud_edu_vote": dict(label="Budget du secteur de l'éducation voté", unite="M FCFA (hyp.)", ds="DBESBNVE-TG", theme="financement", preuve="OBSERVATION", definition="Crédits votés du secteur de l'éducation.", limite="Unité hypothétique."),
    "bud_edu_exec": dict(label="Budget du secteur de l'éducation exécuté", unite="M FCFA (hyp.)", ds="DBESBNVE-TG", theme="financement", preuve="OBSERVATION", definition="Crédits exécutés du secteur de l'éducation.", limite="Unité hypothétique."),
    "bud_nat_vote": dict(label="Budget national voté", unite="M FCFA (hyp.)", ds="DBESBNVE-TG", theme="financement", preuve="OBSERVATION", definition="Budget national voté.", limite="Unité hypothétique."),
    "bud_nat_exec": dict(label="Budget national exécuté", unite="M FCFA (hyp.)", ds="DBESBNVE-TG", theme="financement", preuve="OBSERVATION", definition="Budget national exécuté.", limite="Unité hypothétique."),
    "taux_exec_sup": dict(label="Taux d'exécution — enseignement supérieur", unite="%", ds="DBESBNVE-TG", theme="financement", preuve="CALCUL", definition="Budget exécuté / budget voté × 100.", limite="Mesure l'absorption, pas l'efficacité."),
    "taux_exec_edu": dict(label="Taux d'exécution — secteur de l'éducation", unite="%", ds="DBESBNVE-TG", theme="financement", preuve="CALCUL", definition="Budget exécuté / budget voté × 100.", limite="Peut dépasser 100 % (2015)."),
    "taux_exec_nat": dict(label="Taux d'exécution — budget national", unite="%", ds="DBESBNVE-TG", theme="financement", preuve="CALCUL", definition="Budget exécuté / budget voté × 100.", limite="Contexte de comparaison."),
    "part_sup_nat_vote": dict(label="Part de l'ES dans le budget national (voté)", unite="%", ds="DBESBNVE-TG", theme="financement", preuve="CALCUL", definition="Budget ES voté / budget national voté × 100.", limite="Montants nominaux."),
    "part_sup_nat_exec": dict(label="Part de l'ES dans le budget national (exécuté)", unite="%", ds="DBESBNVE-TG", theme="financement", preuve="CALCUL", definition="Budget ES exécuté / budget national exécuté × 100.", limite="Montants nominaux."),
    "part_sup_edu_exec": dict(label="Part de l'ES dans le budget de l'éducation (exécuté)", unite="%", ds="DBESBNVE-TG", theme="financement", preuve="CALCUL", definition="Budget ES exécuté / budget éducation exécuté × 100.", limite="Montants nominaux."),
    "bud_sup_pib_pct": dict(label="Budget de l'ES rapporté au PIB", unite="% du PIB", ds="DICES-TG", theme="financement", preuve="OBSERVATION",
                            definition="Indicateur publié « budget de l'ES dans le budget national et par rapport au PIB » ; la lecture « % du PIB » est validée sur 2016 par le notebook.", limite="Libellé ambigu ; valeurs 2015–2019."),
    "dep_pibhab": dict(label="Dépense publique par étudiant du supérieur", unite="% du PIB par habitant", ds="DDPEES-TG", theme="financement", preuve="OBSERVATION",
                       definition="Dépenses publiques moyennes (courantes, en capital, transferts) par étudiant, en % du PIB par habitant.", limite="Aucune valeur après 2017 ; ne pas mélanger avec la série en FCFA."),
    "dep_etud_fcfa": dict(label="Dépense annuelle par étudiant", unite="FCFA", ds="DICES-TG", theme="financement", preuve="OBSERVATION",
                          definition="Dépense annuelle par étudiant publiée dans les indicateurs clés.", limite="Trois observations (2015, 2016, 2019) ; FCFA courants."),
    "bud_exec_par_etud_public": dict(label="Budget exécuté ÷ étudiants du public (recalcul)", unite="FCFA", ds="DICES-TG", theme="financement", preuve="PROXY",
                                     definition="Budget ES exécuté ÷ effectifs estimés du public ; recoupement de l'unité.", limite="Recalcul de contrôle, non publié par la source."),
    "pib": dict(label="Produit intérieur brut", unite="M FCFA (hyp.)", ds="DBESBNVE-TG", theme="financement", preuve="OBSERVATION", definition="PIB.", limite="Renseigné en 2013 et 2016 seulement."),
    "subv_prive": dict(label="Subvention de l'État aux établissements privés d'ES", unite="M FCFA (hyp.)", ds="DBESBNVE-TG", theme="financement", preuve="OBSERVATION",
                       definition="Subvention déclarée.", limite="Zéro déclaré sur 2013–2018 : zéro réel ou non renseigné, à valider."),
    "chom": dict(label="Chômage des diplômés de l'enseignement supérieur", unite="% de la population active diplômée", ds="DCDES-TG", theme="insertion", preuve="OBSERVATION",
                 definition="Part de la population active diplômée du supérieur qui est au chômage (CITE 2011).", limite="Série nationale de 7 observations ; ne mesure pas l'adéquation ni le sous-emploi."),
}
ES_SELECTOR = ["effectifs", "etud_100k", "etud_pub_100k", "part_public_etud", "femmes_pct", "stem_pct", "filles_stem_pct", "ratio_etud_ens", "tx_insc_bac", "effectifs_stem_est", "effectifs_filles_stem_est"]

# Ruptures / réserves temporelles documentées dans le notebook (annotations de graphiques)
RUPTURES = {
    "stem_pct": [(2018, "Rupture possible de périmètre (+3,8 points), hypothèse à valider")],
    "chom": [(2011, "Chute de 9,8 points en 1 an : rupture de source ou de méthode probable (hypothèse)")],
}

# ---- Pages du tableau de bord (navigation) : (clé, titre, icône, chemin, groupe) ----
PAGES = [
    ("home", "Accueil", ":material/home:", "accueil", "Synthèse"),
    ("offre", "Offre de formation technique", ":material/construction:", "offre-technique", "Analyses thématiques"),
    ("superieur", "Enseignement supérieur", ":material/school:", "enseignement-superieur", "Analyses thématiques"),
    ("financement", "Financement public", ":material/account_balance:", "financement", "Analyses thématiques"),
    ("insertion", "Insertion des diplômés", ":material/work:", "insertion", "Analyses thématiques"),
    ("adequation", "Adéquation & priorités", ":material/track_changes:", "adequation", "Diagnostic et décision"),
    ("methodologie", "Méthodologie & sources", ":material/fact_check:", "methodologie", "Diagnostic et décision"),
]
# ---- Navigation : 4 rubriques au plus ; chaque rubrique regroupe des sous-pages (sélecteur dans le bandeau de page) ----
SECTIONS = [  # (clé, libellé du menu, icône, chemin, [(sous-page, libellé court)])
    ("accueil", "Accueil", ":material/home:", "accueil", [("home", "Vue d'ensemble")]),
    ("formation", "Formation", ":material/school:", "formation", [("offre", "Offre technique"), ("superieur", "Enseignement supérieur")]),
    ("finances", "Financement & insertion", ":material/account_balance:", "financement-insertion", [("financement", "Financement public"), ("insertion", "Insertion des diplômés")]),
    ("decision", "Priorités & méthode", ":material/track_changes:", "priorites-methode",
     [("priorites", "Priorités d'action"), ("methodologie", "Méthode & sources")]),
]
SECTION_OF = {sub: sec for sec, _, _, _, subs in SECTIONS for sub, _ in subs}
PAGE_TITLE = {  # titre du bandeau de page
    "home": "Éducation et formation au Togo : vue d'ensemble",
    "offre": "Offre territoriale de formation technique",
    "superieur": "Enseignement supérieur et inscriptions",
    "financement": "Financement public de l'enseignement supérieur",
    "insertion": "Insertion des diplômés du supérieur",
    "adequation": "Adéquation formation–emploi et priorités",
    "methodologie": "Méthodologie, qualité et sources",
    "priorites": "Priorités d'action",
}
SOURCES_FOOTER = "Sources : opendata.gouv.tg · INSEED · Banque mondiale"

# ---- Thèmes clair / sombre : jetons de couleur (le sens métier des couleurs est conservé) ----
TOKENS = {
    "light": dict(bg="#F2F6F9", panel="#FFFFFF", panel2="#F7FAFC", border="#E3EAF0", text="#16232E", muted="#5E6E7C", title="#16232E", petrole="#08506F",
                  header="#0B6E99", header2="#0B6E99", nav_active_bg="#E1F1F8", nav_active_fg="#08506F", grid="#EDF0F4", axis="#B6C0CC", band="#F1F4F8", focus="#0B6E99",
                  shadow="0 2px 10px rgba(16, 52, 80, .06)", brand="#0B6E99", kpi_ico="#0B6E99",
                  vert=VERT, bleu=BLEU, or_=OR, rouge=ROUGE, gris=GRIS,
                  k_blue="#DCEEFB", k_mint="#D7F1EC", k_sky="#E3F4FA", k_peach="#FDEBD8", k_pink="#FBE1E1", k_lav="#DFF3E3",
                  t_formation="#E3F5EF", t_es="#E4EFFC", t_financement="#FEF3DF", t_insertion="#FCE8EA", t_neutre="#EEF2F6",
                  v_formation="#0B6B55", v_es="#1A4F94", v_financement="#7A4A00", v_insertion="#9A1F1F", v_neutre="#1E2A36"),
    "dark": dict(bg="#0E161E", panel="#16212B", panel2="#1B2833", border="#26343F", text="#E6EDF3", muted="#9AAAB7", title="#E6EDF3", petrole="#08506F",
                 header="#0A3A52", header2="#0A3A52", nav_active_bg="#123447", nav_active_fg="#8FD3F0", grid="#24313E", axis="#5B6877", band="#1E2934", focus="#8FD3F0",
                 shadow="0 2px 12px rgba(0, 0, 0, .35)", brand="#7CCBEA", kpi_ico="#7CCBEA",
                 vert="#2FC19D", bleu="#5B9BF0", or_="#F5B547", rouge="#F06262", gris="#9AA5B1",
                 k_blue="#143247", k_mint="#12352F", k_sky="#15323D", k_peach="#3A2A18", k_pink="#3A1E1E", k_lav="#173521",
                 t_formation="#123A31", t_es="#17304D", t_financement="#3D2C17", t_insertion="#3C1E24", t_neutre="#1E2630",
                 v_formation="#7FDCC2", v_es="#A9C9F5", v_financement="#F6CD7E", v_insertion="#F4A3A3", v_neutre="#E4EAF1"),
}
# Correspondance des couleurs des graphiques en thème sombre (mêmes significations, contraste suffisant sur fond sombre)
DARK_COLOR_MAP = {
    "#17324D": "#8DB3E2", "#2B7BE4": "#5B9BF0", "#12A585": "#2FC19D", "#E03E3E": "#F06262", "#9CC3F5": "#2F5683", "#FCE3B0": "#5A4419", "#F07B3F": "#F4925E", "#0F1B2A": "#F1F5F9", "#1E2A36": "#E4EAF1", "#EDF0F4": "#24313E", "#5B7DA3": "#7FA3CC", "#4F6D8F": "#6F93BD", "#8FA6BF": "#4A6585", "#C6D2DF": "#34485F",
    "#F3F4F6": "#1E2934", "#E5E7EB": "#2C3A48", "#D1D5DB": "#3A4856", "#9CA3AF": "#7D8996", "#6B7280": "#9AA5B1", "#4B5563": "#AEB8C3", "#374151": "#C9D1DA",
    "#1F2937": "#E5E9EF", "#DDEEE5": "#1D3A2C", "#F6E7A6": "#4A3F12", "#B8860B": "#E5B700", "#7FBF9F": "#3F8F68", "#E57373": "#E57373", "#FBECEC": "#311A1A",
}
