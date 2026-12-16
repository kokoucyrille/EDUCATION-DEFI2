# Dictionnaire des données et des indicateurs

Généré à partir de `core/config.py` et des data marts. Statuts de preuve : OBSERVATION, CALCUL, PROXY, ESTIMATION, HYPOTHÈSE.

## Jeux de données sources (fiches consultées le 11 décembre 2026)

| Identifiant | Titre | Producteur (fiche) | Licence | Mise à jour (fiche) | Fiche officielle |
|---|---|---|---|---|---|
| DEFT-TG | Données Ouvertes sur les Établissements de Formations Techniques au Togo | Ministère de l’Enseignement Technique, de la Formation Professionnelle et de l’Apprentissage | Other (Open) | 7 janvier 2025 | https://opendata.gouv.tg/datasets/donnees-ouvertes-sur-les-etablissements-de-formations-techniques-au-togo |
| DICES-TG | Données Ouvertes sur les Indicateurs Clés de l’Enseignement Supérieur au Togo | Ministère de l’Enseignement Supérieur et de la Recherche | Other (Open) | 8 janvier 2025 | https://opendata.gouv.tg/datasets/donnees-ouvertes-sur-les-indicateurs-cles-de-lenseignement-superieur-au-togo |
| DREESTSL-TG | Répartition des Établissements d’Enseignement Supérieur ayant fonctionné par Type, Statut et Localisation géographique au Togo | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | Other (Open) | 31 décembre 2024 | https://opendata.gouv.tg/datasets/donnee-ouverte-sur-la-repartition-des-etablissements-denseignement-superieur-ayant-fonctionne-par-type-statut-et-localisation-geographique-au-togo |
| DISES-TG | Inscriptions scolaires, enseignement supérieur (% brut) au Togo | Banque Mondiale (producteur indiqué sur la fiche du portail) | Creative Commons Attribution 4.0 | 18 mars 2025 | https://opendata.gouv.tg/datasets/donnees-ouvertes-sur-les-inscriptions-scolaires-enseignement-superieur-brut-au-togo |
| DCDES-TG | Chômage des diplômés de l’Enseignement Supérieur au Togo (% de la population active diplômée) | Banque Mondiale (producteur indiqué sur la fiche du portail) | Creative Commons Attribution 4.0 | 13 janvier 2025 | https://opendata.gouv.tg/datasets/donnees-ouvertes-sur-le-chomage-des-diplomes-de-lenseignement-superieur-au-togo-de-la-population-active-totale-diplomee-de-lenseignement-superieur |
| DBESBNVE-TG | Budget de l’Enseignement Supérieur et Budget National Votés et Exécutés au Togo | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | Other (Open) | 8 janvier 2025 | https://opendata.gouv.tg/datasets/donnees-ouvertes-sur-le-budget-de-lenseignement-superieur-et-budget-national-votes-et-executes-au-togo |
| DDPEES-TG | Dépenses Publiques par Étudiant dans l’Enseignement Supérieur au Togo (% du PIB par habitant) | Banque Mondiale (producteur indiqué sur la fiche du portail) | Creative Commons Attribution 4.0 | 21 janvier 2025 | https://opendata.gouv.tg/datasets/donnees-ouvertes-sur-les-depenses-publiques-par-etudiant-dans-lenseignement-superieur-au-togo |

## Data marts

| Data mart | Lignes | Colonnes | Rôle |
|---|---|---|---|
| `dm_formation_territoriale` | 89 | 21 | Offre technique agrégée par région, préfecture, commune + score territorial |
| `dm_formation_etablissements` | 254 | 19 | Un établissement par ligne (254), avec coordonnées WGS84 et attributs harmonisés |
| `dm_enseignement_superieur` | 47 | 4 | Indicateurs nationaux de l'ES (format long, avec niveau de preuve) |
| `dm_etablissements_es` | 32 | 8 | Établissements d'ES par ville, type et statut (2018, décomposition) |
| `dm_inscriptions` | 11 | 11 | Taux brut d'inscription, effectifs, croissance, base 100 |
| `dm_financement` | 107 | 5 | Budgets, taux d'exécution, parts, dépense par étudiant (format long) |
| `dm_insertion` | 7 | 8 | Chômage des diplômés : 7 observations nationales |
| `dm_iafe` | 6 | 20 | IAFE-socle et étendu : scénarios, intervalles, contributions |
| `dm_kpi_dashboard` | 12 | 8 | 12 indicateurs clés de la page d'accueil |

## Indicateurs

| Code | Indicateur | Unité | Jeu de données | Producteur | Preuve | Définition | Limite |
|---|---|---|---|---|---|---|---|
| `effectifs` | Effectifs d'étudiants inscrits | étudiants | DICES-TG | Ministère de l’Enseignement Supérieur et de la Recherche | OBSERVATION | Nombre d'étudiants inscrits dans l'enseignement supérieur. | 2018 absent ; ne pas confondre avec le taux brut d'inscription. |
| `etud_100k` | Étudiants pour 100 000 habitants | pour 100 000 hab. | DICES-TG | Ministère de l’Enseignement Supérieur et de la Recherche | OBSERVATION | Effectifs d'étudiants rapportés à la population (pour 100 000 habitants). | Dénominateur démographique non fourni dans l'archive. |
| `etud_pub_100k` | Étudiants des universités publiques pour 100 000 hab. | pour 100 000 hab. | DICES-TG | Ministère de l’Enseignement Supérieur et de la Recherche | OBSERVATION | Étudiants des universités publiques rapportés à la population. | Même réserve que ci-dessus. |
| `part_public_etud` | Part du public dans les effectifs | % | DICES-TG | Ministère de l’Enseignement Supérieur et de la Recherche | PROXY | Rapport des taux « public » et « total » pour 100 000 habitants. | Proxy : n'est pas un décompte direct des étudiants du public. |
| `femmes_pct` | Part des femmes parmi les étudiants | % | DICES-TG | Ministère de l’Enseignement Supérieur et de la Recherche | OBSERVATION | Deux séries (« Proportion de femmes » 2014–2017 et « Rapport de féminité » 2015–2019, identiques en 2015–2017) fusionnées. | Fusion de deux séries : décision méthodologique du notebook (hypothèse même concept en 2018–2019). |
| `stem_pct` | Part des étudiants en filières scientifiques et technologiques (STEM) | % | DICES-TG | Ministère de l’Enseignement Supérieur et de la Recherche | OBSERVATION | Part des étudiants inscrits en filières scientifiques et technologiques. | Hausse de 3,8 points entre 2017 et 2018 : rupture de périmètre possible (hypothèse à valider). |
| `filles_stem_pct` | Filles dans les filières scientifiques et technologiques | % | DICES-TG | Ministère de l’Enseignement Supérieur et de la Recherche | OBSERVATION | Définition ambiguë ; lecture retenue (hypothèse) : part des filles parmi les étudiants STEM. | Deux observations seulement (2018, 2019). |
| `ratio_etud_ens` | Ratio étudiants/enseignants (universités publiques) | étudiants par enseignant | DICES-TG | Ministère de l’Enseignement Supérieur et de la Recherche | OBSERVATION | Nombre d'étudiants par enseignant dans les universités publiques. | Trois points (2016, 2017, 2019) ; ne mesure pas la qualité pédagogique ; unité déduite du libellé. |
| `tx_insc_bac` | Taux d'inscription immédiat des nouveaux bacheliers | % (supposé) | DICES-TG | Ministère de l’Enseignement Supérieur et de la Recherche | OBSERVATION | Taux d'inscription immédiat des nouveaux bacheliers dans les universités publiques. | Unité absente du fichier ; trois observations. |
| `effectifs_stem_est` | Effectifs STEM estimés | étudiants | DICES-TG | Ministère de l’Enseignement Supérieur et de la Recherche | ESTIMATION | Effectifs × part STEM, uniquement les années où les deux séries existent. | Estimation ; 2018 impossible (effectifs absents). |
| `effectifs_filles_stem_est` | Filles STEM estimées | étudiantes | DICES-TG | Ministère de l’Enseignement Supérieur et de la Recherche | ESTIMATION | Effectifs STEM estimés × part de filles en STEM. | Estimation conditionnelle à l'hypothèse de définition. |
| `ger` | Taux brut d'inscription dans l'enseignement supérieur | % brut | DISES-TG | Banque Mondiale (producteur indiqué sur la fiche du portail) | OBSERVATION | Inscrits dans le supérieur / population du groupe d'âge officiel, sans distinction d'âge. | Source Banque Mondiale (XML) ; ne mesure pas les effectifs. |
| `bud_sup_vote` | Budget de l'enseignement supérieur voté | M FCFA (hyp.) | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | OBSERVATION | Crédits votés pour l'enseignement supérieur. | Unité hypothétique ; montants nominaux. |
| `bud_sup_exec` | Budget de l'enseignement supérieur exécuté | M FCFA (hyp.) | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | OBSERVATION | Crédits exécutés pour l'enseignement supérieur. | Unité hypothétique ; montants nominaux. |
| `ecart_sup` | Écart voté − exécuté (enseignement supérieur) | M FCFA (hyp.) | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | CALCUL | Budget voté moins budget exécuté. | Mesure l'absorption, pas la qualité de la dépense. |
| `bud_edu_vote` | Budget du secteur de l'éducation voté | M FCFA (hyp.) | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | OBSERVATION | Crédits votés du secteur de l'éducation. | Unité hypothétique. |
| `bud_edu_exec` | Budget du secteur de l'éducation exécuté | M FCFA (hyp.) | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | OBSERVATION | Crédits exécutés du secteur de l'éducation. | Unité hypothétique. |
| `bud_nat_vote` | Budget national voté | M FCFA (hyp.) | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | OBSERVATION | Budget national voté. | Unité hypothétique. |
| `bud_nat_exec` | Budget national exécuté | M FCFA (hyp.) | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | OBSERVATION | Budget national exécuté. | Unité hypothétique. |
| `taux_exec_sup` | Taux d'exécution — enseignement supérieur | % | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | CALCUL | Budget exécuté / budget voté × 100. | Mesure l'absorption, pas l'efficacité. |
| `taux_exec_edu` | Taux d'exécution — secteur de l'éducation | % | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | CALCUL | Budget exécuté / budget voté × 100. | Peut dépasser 100 % (2015). |
| `taux_exec_nat` | Taux d'exécution — budget national | % | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | CALCUL | Budget exécuté / budget voté × 100. | Contexte de comparaison. |
| `part_sup_nat_vote` | Part de l'ES dans le budget national (voté) | % | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | CALCUL | Budget ES voté / budget national voté × 100. | Montants nominaux. |
| `part_sup_nat_exec` | Part de l'ES dans le budget national (exécuté) | % | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | CALCUL | Budget ES exécuté / budget national exécuté × 100. | Montants nominaux. |
| `part_sup_edu_exec` | Part de l'ES dans le budget de l'éducation (exécuté) | % | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | CALCUL | Budget ES exécuté / budget éducation exécuté × 100. | Montants nominaux. |
| `bud_sup_pib_pct` | Budget de l'ES rapporté au PIB | % du PIB | DICES-TG | Ministère de l’Enseignement Supérieur et de la Recherche | OBSERVATION | Indicateur publié « budget de l'ES dans le budget national et par rapport au PIB » ; la lecture « % du PIB » est validée sur 2016 par le notebook. | Libellé ambigu ; valeurs 2015–2019. |
| `dep_pibhab` | Dépense publique par étudiant du supérieur | % du PIB par habitant | DDPEES-TG | Banque Mondiale (producteur indiqué sur la fiche du portail) | OBSERVATION | Dépenses publiques moyennes (courantes, en capital, transferts) par étudiant, en % du PIB par habitant. | Aucune valeur après 2017 ; ne pas mélanger avec la série en FCFA. |
| `dep_etud_fcfa` | Dépense annuelle par étudiant | FCFA | DICES-TG | Ministère de l’Enseignement Supérieur et de la Recherche | OBSERVATION | Dépense annuelle par étudiant publiée dans les indicateurs clés. | Trois observations (2015, 2016, 2019) ; FCFA courants. |
| `bud_exec_par_etud_public` | Budget exécuté ÷ étudiants du public (recalcul) | FCFA | DICES-TG | Ministère de l’Enseignement Supérieur et de la Recherche | PROXY | Budget ES exécuté ÷ effectifs estimés du public ; recoupement de l'unité. | Recalcul de contrôle, non publié par la source. |
| `pib` | Produit intérieur brut | M FCFA (hyp.) | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | OBSERVATION | PIB. | Renseigné en 2013 et 2016 seulement. |
| `subv_prive` | Subvention de l'État aux établissements privés d'ES | M FCFA (hyp.) | DBESBNVE-TG | Institut National de la Statistique et des Études Économiques et Démographiques (INSEED) | OBSERVATION | Subvention déclarée. | Zéro déclaré sur 2013–2018 : zéro réel ou non renseigné, à valider. |
| `chom` | Chômage des diplômés de l'enseignement supérieur | % de la population active diplômée | DCDES-TG | Banque Mondiale (producteur indiqué sur la fiche du portail) | OBSERVATION | Part de la population active diplômée du supérieur qui est au chômage (CITE 2011). | Série nationale de 7 observations ; ne mesure pas l'adéquation ni le sous-emploi. |

