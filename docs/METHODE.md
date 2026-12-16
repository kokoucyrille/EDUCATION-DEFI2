# Méthode, règles de fidélité et traçabilité

## Chaîne de production
1. **Notebook d'analyse** (`Notebook_Adequation_Formation_Emploi_Togo.ipynb`, livrable amont, non modifié) : inventaire de 23 fichiers, audit qualité (12 tests), nettoyage, indicateurs, croisements, IAFE, robustesse, data marts. Graine aléatoire 42.
2. **Data marts** copiés dans `data/marts/` ; tables d'indicateurs dans `data/indicators/`, `data/tables/`, `data/quality/`, série annuelle de référence dans `data/reference/panel_annuel.csv`.
3. **Application Streamlit** : lit uniquement ces fichiers (aucun appel réseau pour les données ; seul le fond de carte en ligne requiert internet).
4. **Rapport PDF** : `scripts/build_report.py` recalcule tous les chiffres depuis les mêmes fichiers.

## Règles de fidélité appliquées
- Aucune interpolation ni extrapolation : une année absente reste vide et grisée ; aucune ligne ne traverse un trou (les points isolés sont des marqueurs).
- Croissance et variation uniquement entre années consécutives ; entre années éloignées, seul un taux moyen explicite (CAGR) est affiché.
- Chômage des diplômés : 7 observations nationales ; jamais ventilé ; variations indiquées avec le nombre d'années écoulées.
- Unité budgétaire « millions de FCFA » : **hypothèse** (validée par recoupement dans le notebook), montants nominaux.
- Deux mesures de dépense par étudiant (% du PIB par habitant ; FCFA) toujours séparées.
- Taux brut d'inscription (XML Banque Mondiale) ≠ effectifs (DICES-TG).
- IAFE : diagnostic composite relatif à l'historique, trois années comparables, jamais une mesure directe du matching ; scénarios et intervalles toujours montrés.
- Score territorial : capacité de formation observée, jamais « besoin », « déficit » ou « insertion » ; préfectures de moins de 5 établissements non classées.
- Aucun seuil nouveau n'est créé ; les niveaux de priorité reprennent la règle impact × faisabilité du notebook.

## Écarts assumés par rapport au notebook
- **Reformulations de prudence** (fonction `reco_display`, `core/content.py`) : trois formulations de recommandations qui assimilaient une faible offre observée à une sous-dotation ont été adoucies. Les données ne sont pas modifiées.
- **Taux brut d'inscription** : le data mart couvre 2010–2020 ; les points 2006 et 2007 du fichier source ne sont pas affichés (ils existent dans `panel_annuel.csv`, utilisé uniquement pour la normalisation de l'IAFE, fenêtre 2006–2022).
- **Tables de référence ajoutées** : `data/reference/rep_totaux_publies.csv` (lignes « Total » publiées du fichier DREESTSL-TG, pour documenter leur incohérence), produite par `scripts/prepare_reference_data.py`.
- **Contributions des dimensions de l'IAFE** (fonction `iafe_contrib_table`, `core/content.py`) : une dimension dont le score est absent une année donnée (Capacité de l'IAFE étendu en 2015) est affichée « n.d. » au lieu du 0 inscrit dans le data mart. Les autres valeurs sont reprises telles quelles ; la somme des contributions de l'IAFE-socle (scénario A) redonne l'indice publié (40,3 ; 33,1 ; 44,4).

## Audit du graphique des contributions de l'IAFE
Le graphique « Contribution de chaque dimension au score » de la page « Adéquation formation–emploi et priorités » pouvait s'afficher vide (seuls les totaux visibles). Cause : axe des années numérique avec plage et largeur de barre imposées, recalculé selon le contexte de rendu, si bien que les barres sortaient du cadre. Correction (`ui/charts.py`, `iafe_contrib`) : axe catégoriel 2015, 2017, 2019, sans plage ni largeur imposées ; échelle verticale de 0 à max(100, total × 1,12), qui n'exclut aucune observation. Contrôlé par `tests/test_shell_logic.py`.

## Règles des filtres (interface)
- Les filtres sont globaux (panneau « Filtres » de la barre supérieure) et conservés d'une page à l'autre ; chaque page n'applique que ceux qui la concernent (`SCOPE`, `core/filters_logic.py`) et signale les autres comme « sans effet ici ».
- Territoire (région → préfecture → commune) et attributs de l'offre : offre technique (carte, comptages), listes du score territorial (scores non recalculés), établissements d'enseignement supérieur (région seulement).
- Période : séries nationales (enseignement supérieur, financement, insertion), bornée aux années observées ; aucune interpolation, état vide explicite quand la fenêtre ne contient aucune observation.
- Non disponibles dans les données fournies : filière, chômage territorial, population de référence.

## Versions des données
Les résultats reposent sur les archives fournies (`DataEducation2.zip`). Les fiches officielles ont été consultées pour les métadonnées (producteur, licence, date de mise à jour) ; **aucun fichier plus récent n'a été téléchargé ni substitué**. En cas de mise à jour du portail, comparer les nouvelles versions aux archives, documenter les écarts et décider avant de recalculer.

## Traçabilité page → données
| Page | Data marts / tables |
|---|---|
| Vue d'ensemble | `dm_kpi_dashboard`, `dm_formation_etablissements`, `kpi_reference` |
| Offre territoriale de formation technique | `dm_formation_etablissements` |
| Enseignement supérieur et inscriptions | `dm_enseignement_superieur`, `dm_inscriptions`, `dm_etablissements_es`, `rep_totaux_publies` |
| Financement public | `dm_financement`, `resultats_correlations` |
| Insertion des diplômés | `dm_insertion` |
| Adéquation formation–emploi et priorités | `dm_iafe`, `panel_annuel`, `score_territorial_*`, `iafe_*`, `dm_formation_territoriale`, `recommandations*` |
| Méthodologie | `data/quality/*`, `data/tables/*`, `core/config.py` |
