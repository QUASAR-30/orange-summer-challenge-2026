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
├── data/                 # jeux de données (clients_raw.csv généré)
├── notebooks/            # notebooks d'exploration (EDA) et de modélisation
├── reports/
│   └── figures/          # figures exportées pour le rapport
├── scripts/
│   └── generate_synthetic_data.py
├── README.md
└── requirements.txt
```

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
