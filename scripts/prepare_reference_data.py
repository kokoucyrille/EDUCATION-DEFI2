"""Prépare les tables de référence complémentaires non contenues dans les data marts.

Usage :  python scripts/prepare_reference_data.py chemin/vers/DataEducation2.zip

Produit data/reference/rep_totaux_publies.csv : lignes « Total » publiées du fichier DREESTSL-TG (répartition des
établissements d'ES), telles quelles, pour documenter l'incohérence des totaux (anomalie critique du notebook).
Les data marts du notebook restent la base des résultats ; ce script n'y change rien.
"""
import sys, zipfile, io
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def main(zip_path: str):
    with zipfile.ZipFile(zip_path) as z:
        name = next(n for n in z.namelist() if n.split("/")[-1].startswith("repartition-des-etablissements") and n.endswith(".csv"))
        raw = pd.read_csv(io.BytesIO(z.read(name)), encoding="utf-8-sig")
    raw = raw.rename(columns={"villes": "ville", "Value": "valeur", "Date": "annee"})
    out = raw[["ville", "type", "statut", "annee", "valeur"]].copy()
    out.to_csv(ROOT / "data" / "reference" / "rep_totaux_publies.csv", index=False, encoding="utf-8-sig")
    print(f"{len(out)} lignes écrites ({name})")


if __name__ == "__main__":
    main(sys.argv[1])
