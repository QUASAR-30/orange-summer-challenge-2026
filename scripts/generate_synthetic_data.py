"""Génération d'un dataset synthétique de clients Orange.

Ce script reconstruit de façon *synthétique* un dataset de clients fidèle aux
spécifications du sujet Orange (Data / ML / AI Engineering). Le fichier réel
`clients.csv` n'étant pas disponible, on reproduit ici ses caractéristiques :
volumétrie, colonnes, distributions réalistes, valeurs manquantes, doublons,
valeurs aberrantes, incohérences de casse et lien logique avec le churn.

Sortie : data/clients_raw.csv

Usage :
    python scripts/generate_synthetic_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
SEED = 42
N_BASE = 885          # lignes générées avant ajout des doublons
N_DUPLICATES = 30     # doublons exacts ajoutés -> 915 lignes au total
TARGET_ROWS = 915

OUTPUT_PATH = Path(__file__).resolve().parents[1] / "data" / "clients_raw.csv"

REGIONS = ["Littoral", "Centre", "Ouest", "Nord", "Sud-Ouest", "Adamaoua"]
MOYENS_PAIEMENT = ["Mobile Money", "Carte bancaire", "Espèces", "Virement"]

# Variantes volontairement "sales" de type_offre (casse + espaces incohérents)
TYPE_OFFRE_VARIANTS = {
    "Prepaid": ["Prepaid", "prepaid", "PREPAID", " prepaid ", "PrePaid", "  Prepaid"],
    "Postpaid": ["Postpaid", "postpaid", "POSTPAID", " postpaid", "PostPaid", "Post-paid"],
    "Hybrid": ["Hybrid", "hybrid", "HYBRID", " Hybrid ", "HyBrid"],
}

rng = np.random.default_rng(SEED)


# --------------------------------------------------------------------------- #
# Fonctions utilitaires
# --------------------------------------------------------------------------- #
def messy_type_offre(clean_label: str) -> str:
    """Renvoie une variante 'sale' (casse/espaces) d'un label d'offre."""
    return rng.choice(TYPE_OFFRE_VARIANTS[clean_label])


def inject_missing(series: pd.Series, frac: float) -> pd.Series:
    """Remplace aléatoirement une fraction des valeurs par NaN."""
    s = series.copy()
    n_missing = int(round(len(s) * frac))
    idx = rng.choice(s.index, size=n_missing, replace=False)
    s.loc[idx] = np.nan
    return s


# --------------------------------------------------------------------------- #
# Génération des colonnes
# --------------------------------------------------------------------------- #
def generate() -> pd.DataFrame:
    n = N_BASE

    client_id = np.array([f"ORG{100000 + i}" for i in range(n)])

    anciennete_mois = rng.integers(0, 121, size=n)          # 0 à 120 mois
    age = rng.integers(18, 86, size=n)                       # 18 à 85 ans

    region = rng.choice(REGIONS, size=n, p=[0.30, 0.22, 0.18, 0.12, 0.10, 0.08])

    # Offre : label "propre" tiré, puis rendu "sale"
    offre_clean = rng.choice(["Prepaid", "Postpaid", "Hybrid"], size=n, p=[0.6, 0.3, 0.1])
    type_offre = np.array([messy_type_offre(lbl) for lbl in offre_clean])

    moyen_paiement = rng.choice(MOYENS_PAIEMENT, size=n, p=[0.55, 0.15, 0.20, 0.10])

    # Consommation data (Go) : log-normale -> distribution réaliste à droite
    conso_data_go = np.round(rng.lognormal(mean=1.2, sigma=0.8, size=n), 2)

    # Consommation voix (min) et SMS : distributions plausibles
    conso_voix_min = np.round(rng.gamma(shape=2.0, scale=120.0, size=n)).astype(float)
    conso_sms = rng.poisson(lam=25, size=n).astype(float)

    # Contacts support & incidents réseau : comptages faibles
    nb_contacts_support = rng.poisson(lam=1.0, size=n)
    nb_incidents_reseau = rng.poisson(lam=0.8, size=n)

    # ------------------------------------------------------------------- #
    # Churn : lié logiquement à incidents, contacts support et ancienneté
    #   - plus d'incidents  -> churn +
    #   - plus de contacts  -> churn +
    #   - moins d'ancienneté -> churn +
    # On construit un score logit, puis on calibre l'intercept pour viser ~13 %.
    # ------------------------------------------------------------------- #
    z = (
        0.55 * nb_incidents_reseau
        + 0.45 * nb_contacts_support
        - 0.025 * anciennete_mois
    )
    intercept = -1.66  # calibré pour un taux de churn ~13 %
    prob_churn = 1.0 / (1.0 + np.exp(-(intercept + z)))
    churn = (rng.random(n) < prob_churn).astype(int)

    df = pd.DataFrame(
        {
            "client_id": client_id,
            "anciennete_mois": anciennete_mois.astype(float),
            "age": age.astype(float),
            "region": region,
            "type_offre": type_offre,
            "moyen_paiement": moyen_paiement,
            "conso_data_go": conso_data_go,
            "conso_voix_min": conso_voix_min,
            "conso_sms": conso_sms,
            "nb_contacts_support": nb_contacts_support.astype(float),
            "nb_incidents_reseau": nb_incidents_reseau.astype(float),
            "churn": churn,
        }
    )

    # ------------------------------------------------------------------- #
    # Valeurs aberrantes (outliers) sur age et conso_data_go
    # ------------------------------------------------------------------- #
    outlier_age_idx = rng.choice(df.index, size=6, replace=False)
    df.loc[outlier_age_idx, "age"] = rng.choice([120, 135, 150], size=6)

    outlier_data_idx = rng.choice(df.index, size=8, replace=False)
    df.loc[outlier_data_idx, "conso_data_go"] = rng.choice(
        [1500.0, 2800.0, 4200.0, 5000.0], size=8
    )

    # ------------------------------------------------------------------- #
    # Valeurs manquantes : au moins 2 num. + 1 catégorielle
    #   ~5-8 % par colonne concernée
    # ------------------------------------------------------------------- #
    df["conso_data_go"] = inject_missing(df["conso_data_go"], 0.07)   # numérique
    df["age"] = inject_missing(df["age"], 0.05)                       # numérique
    df["conso_voix_min"] = inject_missing(df["conso_voix_min"], 0.06)  # numérique
    df["moyen_paiement"] = inject_missing(df["moyen_paiement"], 0.06)  # catégorielle
    df["region"] = inject_missing(df["region"], 0.05)                  # catégorielle

    return df


def add_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute des doublons exacts de lignes puis mélange l'ensemble."""
    dup_idx = rng.choice(df.index, size=N_DUPLICATES, replace=False)
    duplicates = df.loc[dup_idx].copy()
    out = pd.concat([df, duplicates], ignore_index=True)
    # Mélange final pour disperser les doublons
    out = out.sample(frac=1.0, random_state=SEED).reset_index(drop=True)
    return out


# --------------------------------------------------------------------------- #
# Résumé
# --------------------------------------------------------------------------- #
def summarize(df: pd.DataFrame) -> None:
    print("=" * 60)
    print("RÉSUMÉ DU DATASET SYNTHÉTIQUE")
    print("=" * 60)
    print(f"Shape : {df.shape}")
    print(f"\nTaux de churn : {df['churn'].mean() * 100:.2f} %")
    print(f"Doublons exacts : {df.duplicated().sum()}")

    print("\n% de valeurs manquantes par colonne :")
    miss = (df.isna().mean() * 100).round(2)
    for col, pct in miss.items():
        flag = "  <-- manquants" if pct > 0 else ""
        print(f"  {col:<22} {pct:>6.2f} %{flag}")

    print("\nValeurs distinctes 'type_offre' (incohérences de casse) :")
    print(df["type_offre"].value_counts(dropna=False).to_string())
    print("=" * 60)


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main() -> None:
    df = generate()
    df = add_duplicates(df)

    assert df.shape[0] == TARGET_ROWS, f"Attendu {TARGET_ROWS} lignes, obtenu {df.shape[0]}"
    assert df.shape[1] == 12, f"Attendu 12 colonnes, obtenu {df.shape[1]}"

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Dataset exporté -> {OUTPUT_PATH}\n")

    summarize(df)


if __name__ == "__main__":
    main()
