from collections import Counter

import pandas as pd

from utils.constants import (
    AA_NAMES,
    AA_WEIGHTS,
    HYDROPHOBIC_AA,
    POLAR_CHARGED_AA,
)


def protein_analysis(protein):
    cleaned = protein.replace("*", "").replace("X", "")
    length = len(cleaned)
    counts = Counter(cleaned)

    molecular_weight = sum(AA_WEIGHTS.get(aa, 0) for aa in cleaned)
    hydrophobic = sum(counts.get(aa, 0) for aa in HYDROPHOBIC_AA)
    polar_charged = sum(counts.get(aa, 0) for aa in POLAR_CHARGED_AA)

    summary = pd.DataFrame({
        "Metric": [
            "Protein length without stops/unknowns",
            "Stop symbols in translation",
            "Unknown residues",
            "Estimated molecular weight (Da)",
            "Hydrophobic residues (%)",
            "Polar/charged residues (%)",
        ],
        "Value": [
            length,
            protein.count("*"),
            protein.count("X"),
            round(molecular_weight, 2),
            round((hydrophobic / length) * 100, 2) if length else 0,
            round((polar_charged / length) * 100, 2) if length else 0,
        ],
    })

    composition_rows = []

    for aa, count in sorted(counts.items()):
        composition_rows.append({
            "Amino Acid": aa,
            "Name": AA_NAMES.get(aa, "Unknown"),
            "Count": count,
            "Frequency (%)": round((count / length) * 100, 2) if length else 0,
        })

    if composition_rows:
        composition_df = pd.DataFrame(composition_rows).sort_values(
            by="Count",
            ascending=False,
        )
    else:
        composition_df = pd.DataFrame()

    return summary, composition_df