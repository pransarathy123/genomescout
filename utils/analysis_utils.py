import pandas as pd

from utils.constants import ALLOWED_BASES
from utils.orf_utils import find_orfs
from utils.sequence_utils import nucleotide_stats, validate_dna


def multi_sequence_summary(records, min_orf_length, strand_mode, include_partial):
    rows = []

    for record in records:
        seq = record["sequence"]
        stats = nucleotide_stats(seq)
        valid, _ = validate_dna(seq, ALLOWED_BASES)

        if valid:
            orf_df = find_orfs(
                seq,
                min_orf_length,
                strand_mode,
                include_partial,
            )
        else:
            orf_df = pd.DataFrame()

        longest_orf = int(orf_df["Length (bp)"].max()) if not orf_df.empty else 0

        rows.append({
            "Sequence ID": record["header"],
            "Length (bp)": stats["Length"],
            "GC Content (%)": stats["GC Content (%)"],
            "AT Content (%)": stats["AT Content (%)"],
            "N bases": stats["N / ambiguous"],
            "Valid DNA": "Yes" if valid else "No",
            "ORFs Found": len(orf_df) if valid else 0,
            "Longest ORF (bp)": longest_orf,
        })

    return pd.DataFrame(rows)


def compare_sequences(seq1, seq2):
    min_len = min(len(seq1), len(seq2))
    matches = 0
    mismatches = []

    for i in range(min_len):
        if seq1[i] == seq2[i]:
            matches += 1
        else:
            mismatches.append({
                "Position": i + 1,
                "Sequence 1 Base": seq1[i],
                "Sequence 2 Base": seq2[i],
            })

    identity = (matches / min_len) * 100 if min_len else 0

    summary = pd.DataFrame({
        "Metric": [
            "Sequence 1 length",
            "Sequence 2 length",
            "Compared positions",
            "Matches",
            "Mismatches",
            "Percent identity over shared length",
            "Length difference",
        ],
        "Value": [
            len(seq1),
            len(seq2),
            min_len,
            matches,
            len(mismatches),
            round(identity, 2),
            abs(len(seq1) - len(seq2)),
        ],
    })

    return summary, pd.DataFrame(mismatches), max(len(seq1), len(seq2))