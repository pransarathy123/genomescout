import re
from collections import Counter

import pandas as pd

from utils.constants import COMPLEMENT_MAP, GENETIC_CODE


def clean_sequence(sequence):
    return re.sub(r"[^A-Za-z]", "", sequence).upper().replace("U", "T")


def format_sequence(sequence, line_length=80):
    return chr(10).join(
        sequence[i:i + line_length]
        for i in range(0, len(sequence), line_length)
    )


def parse_fasta_records(text):
    records = []
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    if not lines:
        return records

    if not any(line.startswith(">") for line in lines):
        seq = clean_sequence("".join(lines))
        if seq:
            records.append({"header": "Pasted sequence", "sequence": seq})
        return records

    current_header = None
    current_parts = []

    for line in lines:
        if line.startswith(">"):
            if current_header is not None:
                seq = clean_sequence("".join(current_parts))
                if seq:
                    records.append({"header": current_header, "sequence": seq})

            current_header = line[1:].strip() or "Unnamed FASTA sequence"
            current_parts = []
        else:
            current_parts.append(line)

    if current_header is not None:
        seq = clean_sequence("".join(current_parts))
        if seq:
            records.append({"header": current_header, "sequence": seq})

    return records


def validate_dna(sequence, allowed_bases):
    invalid = set(sequence) - allowed_bases
    return len(invalid) == 0, invalid


def known_base_length(sequence):
    return sum(sequence.count(base) for base in ["A", "T", "G", "C"])


def nucleotide_stats(sequence):
    counts = Counter(sequence)
    length = len(sequence)
    known_length = known_base_length(sequence)
    gc_count = counts["G"] + counts["C"]
    at_count = counts["A"] + counts["T"]

    return {
        "Length": length,
        "Known bases": known_length,
        "A": counts["A"],
        "T": counts["T"],
        "G": counts["G"],
        "C": counts["C"],
        "N / ambiguous": counts["N"],
        "GC Content (%)": round((gc_count / known_length) * 100, 2) if known_length else 0,
        "AT Content (%)": round((at_count / known_length) * 100, 2) if known_length else 0,
    }


def reverse_complement(sequence):
    return sequence.translate(COMPLEMENT_MAP)[::-1]


def transcribe_dna(sequence):
    return sequence.replace("T", "U")


def split_codons(sequence, frame=0):
    trimmed = sequence[frame:]
    return [
        trimmed[i:i + 3]
        for i in range(0, len(trimmed) - 2, 3)
    ]


def translate_dna(sequence, frame=0):
    codons = split_codons(sequence, frame)
    return "".join(GENETIC_CODE.get(codon, "X") for codon in codons)


def six_frame_translations(sequence):
    rc = reverse_complement(sequence)
    rows = []

    for frame in range(3):
        protein = translate_dna(sequence, frame)
        rows.append({
            "Frame": "+" + str(frame + 1),
            "Strand": "+",
            "Frame Number": frame + 1,
            "Protein Length (aa)": len(protein),
            "Stop Count": protein.count("*"),
            "Predicted Protein": protein,
        })

    for frame in range(3):
        protein = translate_dna(rc, frame)
        rows.append({
            "Frame": "-" + str(frame + 1),
            "Strand": "-",
            "Frame Number": frame + 1,
            "Protein Length (aa)": len(protein),
            "Stop Count": protein.count("*"),
            "Predicted Protein": protein,
        })

    return pd.DataFrame(rows)


def codon_usage(sequence, frame=0):
    codons = split_codons(sequence, frame)
    counts = Counter(codons)
    total = sum(counts.values())

    rows = []
    for codon, count in sorted(counts.items()):
        rows.append({
            "Codon": codon,
            "Amino Acid": GENETIC_CODE.get(codon, "X"),
            "Count": count,
            "Frequency (%)": round((count / total) * 100, 2) if total else 0,
        })

    if not rows:
        return pd.DataFrame(columns=["Codon", "Amino Acid", "Count", "Frequency (%)"])

    return pd.DataFrame(rows).sort_values(by="Count", ascending=False)


def gc_content_windows(sequence, window_size=60, step_size=30):
    rows = []

    if len(sequence) == 0:
        return pd.DataFrame(rows)

    window_size = min(window_size, len(sequence))
    step_size = max(1, min(step_size, window_size))

    for start in range(0, len(sequence) - window_size + 1, step_size):
        window = sequence[start:start + window_size]
        known = known_base_length(window)
        gc = ((window.count("G") + window.count("C")) / known) * 100 if known else 0

        rows.append({
            "Window Start": start + 1,
            "Window End": start + window_size,
            "GC Content (%)": round(gc, 2),
        })

    return pd.DataFrame(rows)


def gc_interpretation(gc_percent):
    if gc_percent < 35:
        return (
            "Low GC content. This may be normal for some organisms, "
            "but it can also be a sign to double-check the sequence source."
        )

    if gc_percent > 65:
        return (
            "High GC content. This can be common in some microbial genomes "
            "and may affect primer design or amplification behavior."
        )

    return "Moderate GC content. This sequence falls in a broadly typical range for many DNA sequences."


def to_csv_download(df):
    return df.to_csv(index=False).encode("utf-8")