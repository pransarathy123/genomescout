import re

import pandas as pd

from utils.constants import STOP_CODONS
from utils.sequence_utils import clean_sequence, reverse_complement


def find_single_motif(sequence, motif, strand="+"):
    motif = clean_sequence(motif)
    matches = []

    for match_number, match in enumerate(
        re.finditer("(?=" + re.escape(motif) + ")", sequence),
        start=1,
    ):
        start = match.start() + 1
        end = start + len(motif) - 1

        matches.append({
            "Match #": match_number,
            "Strand": strand,
            "Start Position": start,
            "End Position": end,
            "Matched Sequence": motif,
        })

    return matches


def find_motif(sequence, motif):
    motif = clean_sequence(motif)

    if not motif:
        return pd.DataFrame(
            columns=[
                "Match #",
                "Strand",
                "Start Position",
                "End Position",
                "Matched Sequence",
            ]
        )

    matches = []
    matches.extend(find_single_motif(sequence, motif, "+"))

    rc = reverse_complement(sequence)
    rc_matches = find_single_motif(rc, motif, "-")

    offset = len(matches)
    fixed_rc_matches = []

    for idx, row in enumerate(rc_matches, start=1):
        start = len(sequence) - row["End Position"] + 1
        end = len(sequence) - row["Start Position"] + 1

        fixed_rc_matches.append({
            "Match #": offset + idx,
            "Strand": "-",
            "Start Position": start,
            "End Position": end,
            "Matched Sequence": motif,
        })

    matches.extend(fixed_rc_matches)
    return pd.DataFrame(matches)


def find_stop_codons(sequence):
    rows = []
    match_number = 1

    for stop in sorted(STOP_CODONS):
        stop_df = find_motif(sequence, stop)

        if not stop_df.empty:
            for _, row in stop_df.iterrows():
                rows.append({
                    "Match #": match_number,
                    "Strand": row["Strand"],
                    "Start Position": row["Start Position"],
                    "End Position": row["End Position"],
                    "Matched Sequence": stop,
                })
                match_number += 1

    return pd.DataFrame(rows)