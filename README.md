# Éducation, formation et insertion — Togo : tableau de bord (Streamlit)

Tableau de bord décisionnel sur l'offre de formation, l'enseignement supérieur, le financement public et l'insertion des diplômés au Togo. Il s'appuie sur sept jeux de données du portail opendata.gouv.tg, traités dans un notebook documenté dont les data marts alimentent l'application.

> **L'adéquation formation–emploi n'est pas mesurée directement par les données actuelles.** L'IAFE est un diagnostic composite relatif et expérimental (3 années comparables), jamais une mesure du matching formation–emploi, une prévision ou une causalité.

## Contenu du dépôt
```
app.py                  point d'entrée Streamlit (navigation, barre supérieure, panneau de filtres, thème)
core/                   configuration, chargement des données, calculs, logique des filtres, textes « Détails » (sans dépendance à Streamlit)
ui/                     thème clair/sombre, coque (barre supérieure, bandeau, Détails, panneau Filtres), composants, graphiques Plotly, filtres persistants
views/                  7 pages : vue d'ensemble, offre territoriale, enseignement supérieur et inscriptions, financement, insertion, adéquation et priorités, méthodologie
data/                   data marts, indicateurs, tables, contrôles qualité, série de référence
assets/                 logos fournis (originaux conservés), polices du rapport PDF
report/                 Rapport_Dashboard_Education_Togo.pdf (+ captures utilisées par le rapport)
scripts/                prepare_reference_data.py, prepare_logos.py, build_report.py, capture_screens.py (facultatif)
tests/                  tests de données, de calculs et d'interface
docs/                   METHODE.md, DICTIONNAIRE_DONNEES.md
.streamlit/config.toml  thème et options serveur (aucun secret)
```

## Lancer en local
Python 3.11 ou supérieur (développé et testé avec Python 3.14, Streamlit 1.63, Plotly 7, pandas 3).
```bash
python -m venv .venv && source .venv/bin/activate      # Windows : .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
L'application s'ouvre sur http://localhost:8501 (page « Vue d'ensemble »). Le fond de carte (Carto / OpenStreetMap) nécessite internet ; la page « Offre territoriale de formation technique » propose aussi un **fond blanc hors ligne** (menu « Couches et fond de carte ») qui affiche les points sans tuiles.

## Déployer (à faire par vos soins)
Le projet est prêt à déployer ; il n'a pas été déployé. Exemple avec Streamlit Community Cloud :
1. Placer le contenu de ce dossier à la racine d'un dépôt Git (public ou privé).
2. Créer l'application en choisissant ce dépôt, la branche principale et le fichier principal **`app.py`** ; version de Python 3.11 ou 3.12.
3. Aucun secret ni variable d'environnement n'est requis. Les dépendances sont lues dans `requirements.txt`.
Tout autre hébergeur compatible Streamlit convient : commande de démarrage `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`.

## Tests et rapport
```bash
pip install -r requirements-dev.txt
python -m pytest tests -q                        # 50 tests (+1 optionnel, ignoré sans RAW_ZIP=chemin/DataEducation2.zip)
python scripts/build_report.py                   # régénère le rapport PDF depuis les data marts
python scripts/prepare_logos.py                  # recompose le bandeau des deux logos de la barre latérale
# Captures du rapport (facultatif, nécessite Playwright + Chromium et l'application lancée) :
python scripts/capture_screens.py http://localhost:8501
python scripts/prepare_reference_data.py DataEducation2.zip   # régénère la table de totaux publiés
```

## Fonctionnement
- **Navigation latérale** : Vue d'ensemble ; Formation (Offre technique, Enseignement supérieur) ; Financement & insertion ; Priorités & méthode (Priorités d'action, Méthode & sources).
- **Barre supérieure** : périmètre institutionnel (logos et noms exacts des deux ministères), bouton plein écran (selon le navigateur), bouton **Filtres** (avec le nombre de filtres actifs) et, à côté, l'interrupteur **clair / sombre** (clair au démarrage) appliqué à la navigation, aux tuiles, aux graphiques, aux tableaux, aux fenêtres et à la carte.
- **Bandeau de page** : titre, sous-titre-message et bouton **Détails** ouvrant une fenêtre en six rubriques (contexte et objectif, résultats clés, méthode et définitions, sources / périodes / niveaux géographiques, limites, décisions ou actions suggérées) ; mini-glossaire (niveau, diplôme, filière, type d'établissement) sans prétention de définition officielle.
- **Filtres globaux** (panneau responsive sous l'en-tête, sans recouvrir les visuels) : sélecteurs regroupés par domaine, territoire en cascade région → préfecture → commune, catégorie, statut, assainissement, période de création, type et statut des établissements d'enseignement supérieur, période. Les changements s'appliquent immédiatement ; les filtres sont **persistants** d'une page à l'autre et peuvent être réinitialisés en un clic. La ligne « Périmètre » indique les filtres actifs et ceux sans effet sur la page (séries nationales) ; les états vides sont explicites. Filières, chômage territorial et population : non disponibles, signalés comme tels.
- **Carte** : 254 points aux coordonnées publiées (aucun géocodage, aucun point déplacé), zoom et déplacement, regroupement des points proches, infobulles limitées aux attributs disponibles, nombre de points cartographiés et sans coordonnées exploitables, attribution du fond de carte ; pas de carte en aplats faute de limites administratives vérifiées.
- Chaque visuel affiche période, unité, source (avec lien vers la fiche officielle), dénominateur, limite et statut de preuve (OBSERVATION, CALCUL, PROXY, ESTIMATION, HYPOTHÈSE).
- Mise en page adaptée au bureau, à la tablette et au téléphone ; formats de nombres français.
- Exports : rapport PDF, synthèse exécutive, indicateurs clés et tableaux en CSV. Impression : la barre latérale et les boutons sont masqués.

## Données, licences et crédits
- Données : portail opendata.gouv.tg — licences et producteurs indiqués par fiche (voir `docs/DICTIONNAIRE_DONNEES.md` et la page « Méthodologie »). Pour DISES-TG, DCDES-TG et DDPEES-TG, le producteur est celui indiqué sur la fiche du portail.
- Logos du Ministère de l'Éducation nationale et du Ministère délégué chargé de l'Enseignement supérieur et de la Recherche scientifique : ressources graphiques fournies, intégrées sans retouche du dessin (marges blanches rognées pour l'en-tête ; originaux dans `assets/logos/originals/`). Leur présence n'implique aucune validation officielle.
- Polices du rapport : DejaVu Sans (licence libre, voir `assets/fonts/`). Polices de l'interface : Public Sans et Source Serif 4 (Google Fonts, repli sur les polices système hors ligne).

## Limites principales
Offre technique non datée, sans effectifs ni population ; séries d'enseignement supérieur lacunaires (2018 absent pour les effectifs) ; budgets jusqu'en 2018 (unité supposée : millions de FCFA, valeurs nominales) ; dépense par étudiant jusqu'en 2017 ; chômage des diplômés : 7 observations nationales ; IAFE relatif et non robuste pour classer 2015 et 2019 ; aucun chômage ni insertion par territoire ou filière. Détails : page « Méthodologie » et `docs/METHODE.md`.
