import pandas as pd

from utils.constants import START_CODON, STOP_CODONS
from utils.sequence_utils import clean_sequence, gc_interpretation


def quality_checks(sequence, stats):
    checks = []
    length = stats["Length"]
    n_count = stats["N / ambiguous"]
    n_percent = (n_count / length) * 100 if length else 0

    def add(status, check, message):
        checks.append({
            "Status": status,
            "Check": check,
            "Message": message,
        })

    if length < 90:
        add(
            "Note",
            "Sequence length",
            "This is a short sequence, so ORF and GC-window results may be limited.",
        )
    else:
        add(
            "Pass",
            "Sequence length",
            "Sequence is long enough for basic composition and ORF screening.",
        )

    if n_count == 0:
        add("Pass", "Ambiguous bases", "No ambiguous N bases were detected.")
    elif n_percent <= 5:
        add(
            "Note",
            "Ambiguous bases",
            f"{n_count} N base(s) detected ({n_percent:.2f}%). This is usually manageable.",
        )
    else:
        add(
            "Review",
            "Ambiguous bases",
            f"{n_count} N base(s) detected ({n_percent:.2f}%). Consider checking sequence quality.",
        )

    if length % 3 == 0:
        add(
            "Pass",
            "Reading frame",
            "Sequence length is divisible by 3, which is useful for coding-sequence translation.",
        )
    else:
        add(
            "Note",
            "Reading frame",
            "Sequence length is not divisible by 3. Translation may include an incomplete final codon.",
        )

    if START_CODON in sequence:
        add("Pass", "Start codon", "At least one ATG start codon was found.")
    else:
        add("Review", "Start codon", "No ATG start codon was found in the cleaned sequence.")

    stop_count = sum(sequence.count(stop) for stop in STOP_CODONS)

    if stop_count > 0:
        add("Pass", "Stop codons", f"Detected {stop_count} stop-codon occurrence(s) across all frames.")
    else:
        add("Review", "Stop codons", "No TAA, TAG, or TGA stop codons were found.")

    gc = stats["GC Content (%)"]

    if gc < 35 or gc > 65:
        add("Note", "GC content", gc_interpretation(gc))
    else:
        add("Pass", "GC content", gc_interpretation(gc))

    return pd.DataFrame(checks)


def build_analysis_report(
    header,
    sequence,
    stats,
    orf_df,
    codon_df,
    checks_df,
    motif_df=None,
    motif="",
):
    lines = []

    lines.append("GenomeScout Analysis Report")
    lines.append("=" * 30)
    lines.append(f"Sequence name: {header}")
    lines.append(f"Sequence length: {stats['Length']} bp")
    lines.append(f"GC content: {stats['GC Content (%)']}%")
    lines.append(f"AT content: {stats['AT Content (%)']}%")
    lines.append(f"Ambiguous N bases: {stats['N / ambiguous']}")
    lines.append("")

    lines.append("Base composition")
    lines.append("-" * 16)
    lines.append(f"A: {stats['A']}")
    lines.append(f"T: {stats['T']}")
    lines.append(f"G: {stats['G']}")
    lines.append(f"C: {stats['C']}")
    lines.append("")

    lines.append("Interpretation")
    lines.append("-" * 14)
    lines.append(gc_interpretation(stats["GC Content (%)"]))

    if orf_df.empty:
        lines.append("No ORFs were detected with the current ORF settings.")
    else:
        longest = orf_df.iloc[0]
        lines.append(
            f"Detected {len(orf_df)} ORF(s). "
            f"The longest ORF is {longest['Length (bp)']} bp on the {longest['Strand']} strand."
        )

    if codon_df.empty:
        lines.append("Codon usage could not be calculated because the sequence is too short.")
    else:
        top_codon = codon_df.iloc[0]
        lines.append(
            f"Most frequent codon in the selected frame: {top_codon['Codon']} "
            f"({top_codon['Count']} occurrence(s)), coding for {top_codon['Amino Acid']}."
        )

    if motif and motif_df is not None:
        lines.append(f"Motif search for {clean_sequence(motif)} returned {len(motif_df)} match(es).")

    lines.append("")
    lines.append("Quality checks")
    lines.append("-" * 14)

    for _, row in checks_df.iterrows():
        lines.append(f"[{row['Status']}] {row['Check']}: {row['Message']}")

    lines.append("")
    lines.append("Limitations")
    lines.append("-" * 11)
    lines.append(
        "This is an educational sequence-screening tool. ORF prediction is rule-based "
        "and does not replace full gene annotation, BLAST, or organism-specific genome analysis."
    )

    return chr(10).join(lines)