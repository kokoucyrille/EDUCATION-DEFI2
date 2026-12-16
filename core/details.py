"""Contenu des fenêtres « Détails » de chaque page et mini-glossaire (sans Streamlit).

Chaque fenêtre suit la même trame : contexte et objectif ; résultats clés réellement calculés ; méthode et
définitions ; sources, périodes et niveaux géographiques ; limites d'interprétation ; décisions ou actions
suggérées. Tous les chiffres proviennent des faits calculés à partir des data marts (core.content.facts).
"""
from __future__ import annotations
from .formatting import fmt_num, fmt_pct, fmt_signed

H_CTX, H_RES, H_MET, H_SRC, H_LIM, H_ACT = ("Contexte et objectif", "Résultats clés", "Méthode et définitions", "Sources, périodes et niveaux géographiques",
                                             "Limites d'interprétation", "Décisions ou actions suggérées")


def _ul(items: list[str]) -> str:
    return "\n".join(f"- {i}" for i in items)


GLOSSAIRE_HTML = """<dl class="gl">
<dt>Cycle / niveau</dt><dd>Les données fournies ne décrivent <b>aucun cycle scolaire</b> (préscolaire, primaire, collège, lycée) : elles portent sur la formation technique et professionnelle et sur l'enseignement supérieur pris comme un tout. Les séries Banque mondiale utilisent les niveaux de la classification internationale CITE ; le niveau retenu est celui indiqué dans le libellé de chaque fichier.</dd>
<dt>Diplôme (catégorie)</dt><dd>Le champ « catégorie » de l'offre technique contient <b>CAP</b>, <b>BTS</b>, <b>Licence</b> ou « formation professionnelle (autre) ». Ce sont des niveaux de certification <b>déclarés</b> par établissement ; aucun effectif ni diplômé n'est publié. Les intitulés développés (certificat d'aptitude professionnelle, brevet de technicien supérieur) sont les intitulés usuels, non une définition fournie par la source.</dd>
<dt>Formation certifiante</dt><dd>Regroupement analytique du notebook : catégorie CAP, BTS ou Licence.</dd>
<dt>Filière / domaine</dt><dd><b>Non disponible</b> : documenté dans le dictionnaire de l'offre technique, mais non publié. Seule la part des étudiants en filières scientifiques et technologiques (STEM) existe, au niveau national.</dd>
<dt>Type d'établissement (ES)</dt><dd>« Université » ou « Établissement (hors université) », croisé avec le statut public/privé, pour 8 villes en 2018 (DREESTSL-TG).</dd>
<dt>Taux brut d'inscription</dt><dd>Inscrits dans le supérieur, quel que soit leur âge, rapportés à la population du groupe d'âge correspondant (définition de l'indicateur Banque mondiale SE.TER.ENRR, fichier fourni). Ce n'est pas un effectif.</dd>
</dl>"""


def details(page: str, F: dict) -> tuple[str, list[tuple[str, str]]]:
    iafe = F["iafe"]
    if page == "home":
        return ("Détails — vue d'ensemble", [
            (H_CTX, "Mesurer ce que les données ouvertes permettent réellement de dire sur l'adéquation formation–emploi au Togo et aider à prioriser l'action publique. "
                    "Public visé : décideurs ministériels, responsables de planification et analystes."),
            (H_RES, _ul([f"Offre technique : <b>{F['n_etab']}</b> établissements, <b>{fmt_pct(F['part_maritime'], 0)}</b> en Maritime, <b>{fmt_pct(F['part_grand_lome'], 0)}</b> dans le Grand Lomé ; {F['k80']} préfectures sur {F['n_pref']} regroupent 80 % de l'offre observée.",
                         f"Enseignement supérieur : effectifs de {fmt_num(F['eff14'])} (2014) à {fmt_num(F['eff19'])} (2019), soit {fmt_signed(F['cagr_eff'], 1)} % par an (2018 absent) ; taux brut d'inscription {fmt_pct(F['ger10'])} (2010) → {fmt_pct(F['ger20'])} (2020).",
                         f"Financement : budget de l'ES exécuté à {fmt_pct(F['ex18'])} en 2018 contre {fmt_pct(F['ex16'])} en 2016 ; dépense publique par étudiant {fmt_signed(F['dep_chg'], 0)} % entre 2014 et 2017 (% du PIB par habitant).",
                         f"Insertion : chômage des diplômés {fmt_pct(F['ch_last'], 3)} en {F['ch_last_year']} ; {F['ch_n']} observations nationales seulement.",
                         "IAFE-socle : " + " ; ".join(f"{y} = {fmt_num(v, 1)}" for y, v in iafe.items()) + " (échelle 0–100, relative à l'historique)."])),
            (H_MET, "Les indicateurs proviennent des data marts produits par le notebook du projet (28 sections, exécuté de bout en bout, 21 contrôles finaux réussis). "
                    "Chaque tuile précise sa période, son unité et son statut de preuve : OBSERVATION, CALCUL, PROXY, ESTIMATION ou HYPOTHÈSE. Survolez une tuile pour sa définition et sa limite."),
            (H_SRC, "Sept jeux de données du portail opendata.gouv.tg (liens dans chaque pied de graphique et dans la page Méthodologie). Offre technique : instantané non daté, établissement géolocalisé. "
                    "Enseignement supérieur : 2014–2019, national. Budgets : 2013–2018, national. Dépense par étudiant : jusqu'en 2017. Chômage des diplômés : 2006–2022, 7 observations, national."),
            (H_LIM, _ul(["L'adéquation formation–emploi <b>n'est pas mesurée directement</b> : pas d'effectifs formés, de diplômés ni d'insertion par filière ou territoire.",
                         "La concentration de l'offre observée n'est pas un besoin : aucune population de référence par territoire.",
                         "Aucune année ne réunit toutes les séries ; les années manquantes restent manquantes."])),
            (H_ACT, _ul(["Priorité 1 : système d'information formation–emploi et enquête de cheminement des diplômés.", "Priorité 1 : sécuriser l'exécution du budget de l'ES.",
                         "Priorité 2 : financement attentif aux effectifs ; étude de la demande démographique avant tout maillage territorial.",
                         "Priorité 3 : accompagnement des filles en STEM ; certification et gouvernance de l'offre technique.",
                         "Ces actions sont des <b>propositions</b> à valider par les institutions ; leurs causes supposées sont des hypothèses."])),
            ("Mini-glossaire", GLOSSAIRE_HTML),
        ])
    if page == "offre":
        return ("Détails — offre territoriale de formation technique", [
            (H_CTX, "Cartographier l'offre de formation technique et mesurer sa concentration territoriale (objectif 1 du cahier des charges), afin d'orienter l'étude de la demande."),
            (H_RES, _ul([f"{F['n_etab']} établissements retenus (256 lignes brutes, 2 quasi-doublons exclus), tous géolocalisés.",
                         f"{fmt_pct(F['part_maritime'], 0)} en région Maritime, {fmt_pct(F['part_grand_lome'], 0)} dans le Grand Lomé (Golfe + Agoè-Nyivé).",
                         f"{F['k80']} préfectures sur {F['n_pref']} regroupent 80 % des établissements ; indice de Herfindahl {fmt_num(F['hhi_pref'], 0)}.",
                         f"Opérationnels : {fmt_pct(F['pct_oper'], 1)} des {F['n_den_oper']} établissements au statut renseigné ; certifiants (CAP, BTS, Licence) : {fmt_pct(F['pct_cert'], 1)} des {F['n_den_cert']} à la catégorie renseignée."])),
            (H_MET, _ul(["Points : coordonnées WGS84 publiées, contrôlées dans l'emprise du Togo ; aucun géocodage ni déplacement.",
                         "Opérationnel = « Construit et utilisé » (avec ou sans extension) ; certifiant = CAP, BTS ou Licence ; pourcentages calculés sur les seuls établissements renseignés.",
                         "Concentration : parts, courbe de Pareto (part cumulée) et indice de Herfindahl (somme des parts au carré × 10 000)."])),
            (H_SRC, "DEFT-TG (Ministère de l'Enseignement Technique, de la Formation Professionnelle et de l'Apprentissage, fiche du portail). Instantané non daté ; niveaux : établissement, commune (52), préfecture (32), région (5)."),
            (H_LIM, _ul(["15 champs publiés sur 216 documentés : ni effectifs d'apprenants, ni diplômés, ni domaines de formation.",
                         "Aucune population de référence ni frontière administrative : pas de carte en aplats, pas de taux de couverture, pas de « sous-dotation » démontrable.",
                         "Un faible nombre d'établissements observés ne prouve pas un besoin non couvert."])),
            (H_ACT, _ul(["Publier les champs déjà collectés (effectifs, diplômes, filières) — priorité 1.", "Croiser la carte avec la population en âge de se former (recensement) avant toute décision d'implantation — priorité 2.",
                         "Accompagner l'homologation des formations « professionnelles (autre) » vers une certification — priorité 3."])),
            ("Mini-glossaire", GLOSSAIRE_HTML),
        ])
    if page == "superieur":
        return ("Détails — enseignement supérieur et inscriptions", [
            (H_CTX, "Analyser les indicateurs clés de l'enseignement supérieur, la dynamique d'inscription et la répartition des établissements (objectifs 2, 3 et 4)."),
            (H_RES, _ul([f"Effectifs : {fmt_num(F['eff14'])} (2014) → {fmt_num(F['eff19'])} (2019), {fmt_signed(F['cagr_eff'], 1)} % par an ; 2018 absent.",
                         f"Taux brut d'inscription : {fmt_pct(F['ger10'])} (2010) → {fmt_pct(F['ger20'])} (2020).",
                         f"Femmes : {fmt_pct(F['fem19'])} des étudiants en 2019 (parité atteinte en {F['fem_first_parity']}) ; STEM : {fmt_pct(F['stem19'], 2)} ; filles en STEM : {fmt_pct(F['fstem19'])} (2019).",
                         f"Ratio étudiants/enseignant (universités publiques) : {fmt_num(F['ratio16'])} (2016), {fmt_num(F['ratio17'])} (2017), {fmt_num(F['ratio19'])} (2019).",
                         f"Établissements d'ES : {F['es_total']} (décompte proxy 2018) ; {fmt_pct(F['es_prive_pct'], 0)} privés en nombre ; Lomé {fmt_pct(F['lome_min'], 0)}–{fmt_pct(F['lome_max'], 0)} selon la mesure."])),
            (H_MET, _ul(["Taux brut d'inscription et effectifs sont deux mesures distinctes, présentées dans des vues séparées.",
                         "Croissance annuelle calculée seulement entre années consécutives ; taux moyen (CAGR) = (V fin / V début)^(1/n) − 1.",
                         "Part des femmes : fusion documentée de deux séries identiques sur 2015–2017 ; filles en STEM : lecture retenue (hypothèse) = part des filles parmi les étudiants STEM.",
                         "Établissements : somme des quatre cases type × statut de chaque ville (les lignes « Total » publiées ne réconcilient pas)."])),
            (H_SRC, "DICES-TG (indicateurs clés, 2014–2019, national) ; DISES-TG (taux brut, Banque mondiale SE.TER.ENRR, 2010–2020 dans le data mart, national) ; DREESTSL-TG (INSEED, 2018, 8 villes)."),
            (H_LIM, _ul(["Séries lacunaires : ratio sur 3 points, filles STEM sur 2 points ; hausse STEM 2017→2018 = rupture de périmètre possible.",
                         "Indicateurs nationaux : aucun filtre territorial ne les ventile.", "Statut public/privé des établissements = nombre d'établissements, pas effectifs."])),
            (H_ACT, _ul(["Accompagner l'orientation des filles vers les filières scientifiques (bourses, mentorat, objectifs chiffrés) — priorité 3.",
                         "Planifier le recrutement d'enseignants-chercheurs au regard du ratio d'encadrement — long terme.",
                         "Publier les effectifs par filière et par établissement pour suivre l'offre réelle."])),
            ("Mini-glossaire", GLOSSAIRE_HTML),
        ])
    if page == "financement":
        return ("Détails — financement public", [
            (H_CTX, "Mettre en regard l'investissement public, son exécution et la dépense par étudiant (objectif 5)."),
            (H_RES, _ul([f"Budget de l'ES voté : {fmt_num(F['bud13'])} (2013) → {fmt_num(F['bud18'])} (2018) millions de FCFA (unité supposée), {fmt_signed(F['bud_growth18'], 0)} % en 2018.",
                         f"Taux d'exécution de l'ES : {fmt_pct(F['ex16'])} en 2016, {fmt_pct(F['ex18'])} en 2018 (plage {fmt_pct(F['ex_min'])}–{fmt_pct(F['ex_max'])}).",
                         f"Dépense publique par étudiant : {fmt_num(F['dep14'], 1)} % (2014) → {fmt_num(F['dep17'], 1)} % (2017) du PIB par habitant, soit {fmt_signed(F['dep_chg'], 0)} %."])),
            (H_MET, _ul(["Taux d'exécution = exécuté / voté × 100 ; écart = voté − exécuté.",
                         "Unité des budgets publiée comme « Nombre » : <b>millions de FCFA</b> est une <b>hypothèse</b> validée par recoupement dans le notebook (dépense par étudiant recalculée à ±2 %).",
                         "Dépense par étudiant : deux unités (% du PIB par habitant ; FCFA) toujours présentées séparément, sans conversion."])),
            (H_SRC, "DBESBNVE-TG (INSEED, 2013–2018, national) ; DDPEES-TG (Banque mondiale SE.XPD.TERT.PC.ZS, 2007–2017, national) ; DICES-TG (dépense en FCFA : 2015, 2016, 2019)."),
            (H_LIM, _ul(["Montants nominaux, non déflatés ; série budgétaire arrêtée en 2018.", "Un taux d'exécution mesure l'absorption des crédits, pas l'efficacité de la dépense.",
                         "Croisements financement–effectifs : 4 à 6 années communes, associations descriptives, aucune causalité."])),
            (H_ACT, _ul(["Sécuriser l'exécution : plan de passation anticipé, suivi trimestriel, rapports de variance publics — priorité 1 (cause du recul de 2018 = hypothèse à documenter).",
                         "Étudier un plancher de dépense par étudiant et une allocation partiellement liée aux effectifs — priorité 2."])),
        ])
    if page == "insertion":
        return ("Détails — insertion des diplômés", [
            (H_CTX, "Situer l'insertion des diplômés du supérieur avec la seule mesure disponible, sans surinterpréter une série très lacunaire."),
            (H_RES, _ul([f"{F['ch_n']} observations nationales entre 2006 et 2022 ; dernière : {fmt_pct(F['ch_last'], 3)} en {F['ch_last_year']}.",
                         f"Plage observée : {fmt_pct(F['ch_min'])} à {fmt_pct(F['ch_max'])} ; variations calculées entre observations espacées, avec le nombre d'années écoulées."])),
            (H_MET, "Chômage des diplômés du supérieur = part de la population active titulaire d'un diplôme du supérieur qui est au chômage (indicateur Banque mondiale SL.UEM.ADVN.ZS). Points non reliés : aucune interpolation."),
            (H_SRC, "DCDES-TG (Banque mondiale, producteur indiqué sur la fiche du portail) ; CSV fourni (6 observations) + XML (ajoute 2010). National uniquement."),
            (H_LIM, _ul(["Ne mesure ni le sous-emploi, ni l'adéquation entre une filière et un emploi.", "Aucune ventilation par région, filière, cohorte ou établissement n'existe.",
                         "Chute de 2010 à 2011 : rupture de source ou de méthode possible (hypothèse)."])),
            (H_ACT, _ul(["Lancer une enquête annuelle de cheminement des diplômés par cohorte, filière et région — priorité 1.",
                         "Publier délai d'accès au premier emploi, type de contrat, salaire et adéquation emploi/diplôme."])),
        ])
    if page == "adequation":
        return ("Détails — adéquation formation–emploi et priorités", [
            (H_CTX, "Construire un indice d'adéquation formation–emploi défendable (objectif 6), en tester la robustesse et relier chaque priorité à une preuve calculée (objectif 7)."),
            (H_RES, _ul(["IAFE-socle (scénario A, poids égaux) : " + " ; ".join(f"{y} = {fmt_num(v, 1)}" for y, v in iafe.items()) + ".",
                         f"{F['iafe_worst']} est l'année la moins favorable dans les trois scénarios ; l'ordre entre 2015 et 2019 dépend des pondérations.",
                         "Score territorial : décrit la capacité de l'offre observée ; intervalles P5–P95 larges, aucun classement certain."])),
            (H_MET, _ul(["IAFE-socle : 3 dimensions (dynamique de formation : taux brut + part STEM ; financement : budget de l'ES en % du PIB ; insertion : chômage, score inversé).",
                         "Normalisation Min-Max sur l'historique 2006–2022 ; dimension = moyenne de ses indicateurs ; IAFE = moyenne pondérée × 100.",
                         "Robustesse : scénarios A (poids égaux), B (poids experts), C1 (z-score), 5 000 jeux de poids aléatoires (P5–P95), exclusion successive des indicateurs.",
                         "IAFE étendu : ajoute la capacité (ratio étudiants/enseignant) et deux mesures de financement ; couverture inégale selon l'année."])),
            (H_SRC, "DICES-TG, DISES-TG, DBESBNVE-TG, DCDES-TG, DDPEES-TG (national) ; DEFT-TG et DREESTSL-TG pour le score territorial. Années comparables de l'IAFE : 2015, 2017, 2019."),
            (H_LIM, _ul(["L'IAFE est un <b>diagnostic composite relatif et expérimental</b> : ni mesure du matching formation–emploi, ni prévision, ni causalité.",
                         "Trois années comparables seulement : aucune tendance ne peut être affirmée.",
                         "Le score territorial ne signifie ni besoin, ni déficit, ni vulnérabilité ; les préfectures de moins de 5 établissements ne sont pas classées."])),
            (H_ACT, "Les priorités (onglet « Priorités et leviers ») reprennent la règle impact × faisabilité du notebook ; chacune indique son constat, sa preuve, sa limite et son statut de validation."),
        ])
    return ("Détails — méthodologie, qualité et recommandations", [
        (H_CTX, "Rendre traçable chaque chiffre : sources, traitements, contrôles, limites, couverture du cahier des charges."),
        (H_RES, _ul(["23 fichiers de l'archive source audités ; 12 tests qualité par jeu de données ; 21 contrôles finaux réussis dans le notebook.",
                     "Anomalie critique documentée : totaux des établissements d'ES non réconciliables."])),
        (H_MET, "Inventaire → audit qualité → nettoyage sans suppression silencieuse → harmonisation → indicateurs sur les années réellement communes → IAFE et robustesse → data marts."),
        (H_SRC, "Fiches officielles du portail opendata.gouv.tg (titre, producteur, licence, mise à jour) ; versions archivées conservées, aucune substitution."),
        (H_LIM, "Les contrôles attestent des vérifications réalisées dans ce livrable, pas d'une validation indépendante de toutes les hypothèses."),
        (H_ACT, "Voir le tableau constat → preuve → problème → levier → action → priorité → limite."),
    ])
