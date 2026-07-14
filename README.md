# Orange Summer Challenge 2026 — Data / ML / AI Engineering

Projet d'analyse et de modélisation du **churn client** dans un contexte télécom
(clients Orange Cameroun).

> ⚠️ **Transparence sur les données.**
> Le fichier `clients.csv` original du sujet n'était pas disponible. Le dataset
> utilisé ici (`data/clients_raw.csv`) est **entièrement synthétique**. Il a été
> généré par `scripts/generate_synthetic_data.py` afin de **reproduire fidèlement
> les caractéristiques décrites dans le sujet Orange** : volumétrie (915 lignes,
> 12 colonnes), distributions réalistes, valeurs manquantes, doublons, valeurs
> aberrantes, incohérences de casse, et un lien logique entre les indicateurs de
> friction (contacts support, incidents réseau, ancienneté) et le churn.
> Aucune donnée réelle de clients n'est utilisée.

## Structure du projet

```
orange-summer-challenge-2026/
├── data/
│   ├── clients_raw.csv          # dataset synthétique brut (généré)
│   └── clients_clean.csv        # dataset nettoyé (produit par le notebook 01)
├── notebooks/
│   ├── 01_eda_nettoyage.ipynb   # Tâches 1 & 2 : nettoyage + analyse exploratoire
│   └── 02_modelisation.ipynb    # Tâches 3 & 4 : modélisation + restitution
├── reports/
│   └── figures/                 # 11 figures exportées pour le rapport
├── scripts/
│   └── generate_synthetic_data.py
├── README.md
└── requirements.txt
```

Les **12 questions du formulaire** sont répondues dans des cellules markdown
`## Question X` : **Q1–Q6** en fin de notebook `01_eda_nettoyage.ipynb`,
**Q7–Q12** en fin de notebook `02_modelisation.ipynb`.

## Description du dataset (`data/clients_raw.csv`)

| Colonne              | Description |
|----------------------|-------------|
| `client_id`          | Identifiant unique du client |
| `anciennete_mois`    | Ancienneté du client en mois (0–120) |
| `age`                | Âge du client (18–85 ; outliers volontaires) |
| `region`             | Région du Cameroun (Littoral, Centre, Ouest, Nord, Sud-Ouest, Adamaoua) |
| `type_offre`         | Type d'offre (Prepaid / Postpaid / Hybrid ; incohérences de casse volontaires) |
| `moyen_paiement`     | Mobile Money, Carte bancaire, Espèces, Virement |
| `conso_data_go`      | Consommation data mensuelle en Go (distribution réaliste + outliers) |
| `conso_voix_min`     | Minutes voix mensuelles |
| `conso_sms`          | Nombre de SMS mensuels |
| `nb_contacts_support`| Nombre de contacts au support (corrélé + au churn) |
| `nb_incidents_reseau`| Nombre d'incidents réseau signalés (corrélé + au churn) |
| `churn`              | Cible binaire 0/1 (déséquilibrée, ~13 %) |

Le dataset contient **volontairement** des imperfections (NaN, doublons, outliers,
incohérences de casse) afin de permettre un travail réaliste de nettoyage, d'EDA
et de modélisation.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Génération des données

```bash
python scripts/generate_synthetic_data.py
```

Le script utilise une **graine fixe** (`SEED = 42`) pour garantir la
reproductibilité, exporte `data/clients_raw.csv` et affiche un résumé
(dimensions, % de valeurs manquantes par colonne, nombre de doublons, taux de churn).

## Exécution des notebooks

À lancer **dans l'ordre** (le notebook 01 produit `data/clients_clean.csv`
consommé par le notebook 02) :

```bash
# En interactif
jupyter lab            # puis Kernel > Restart & Run All sur chaque notebook

# Ou en ligne de commande (exécution complète, dans l'ordre)
jupyter nbconvert --to notebook --execute --inplace notebooks/01_eda_nettoyage.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/02_modelisation.ipynb
```

- **`01_eda_nettoyage.ipynb`** — diagnostic qualité, nettoyage, analyse
  exploratoire, export de `data/clients_clean.csv` et des figures `01`–`07`.
- **`02_modelisation.ipynb`** — préprocessing, entraînement, évaluation sur le
  test set, importance des variables, figures `08`–`11`.

## Résultats clés

| Élément | Valeur |
|---|---|
| Dataset nettoyé | 885 lignes × 12 colonnes (0 NaN, 0 doublon) |
| **Taux de churn** | **≈ 13 %** (cible déséquilibrée) |
| Modèle retenu | **Régression logistique** (`class_weight="balanced"`) |
| **Métrique principale (test set)** | **PR-AUC = 0,358** (vs 0,130 au hasard) ; **recall churn = 0,61** |
| ROC-AUC (test) | 0,663 |
| **Top variables influentes** | `anciennete_mois` (−), `nb_contacts_support` (+), `nb_incidents_reseau` (+) |

Métriques calculées **sur le jeu de test uniquement** (177 clients, 23 churners
réels). Le **recall** et la **PR-AUC** sont priorisés car, en rétention, un
**faux négatif** (churner manqué) coûte bien plus cher qu'un **faux positif**
(contact commercial superflu). Les variables influentes issues de la
**permutation importance** confirment les facteurs identifiés à l'EDA :
**faible ancienneté** et **friction** (contacts support, incidents réseau).
