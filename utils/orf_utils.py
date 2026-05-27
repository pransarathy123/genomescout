import pandas as pd

from utils.constants import START_CODON, STOP_CODONS
from utils.sequence_utils import format_sequence, reverse_complement, translate_dna


def find_orfs_on_strand(sequence, strand, min_length, include_partial=False):
    orfs = []
    seq_to_scan = sequence if strand == "+" else reverse_complement(sequence)
    seq_len = len(sequence)

    for frame in range(3):
        i = frame

        while i <= len(seq_to_scan) - 3:
            codon = seq_to_scan[i:i + 3]

            if codon == START_CODON:
                j = i + 3
                found_stop = False

                while j <= len(seq_to_scan) - 3:
                    stop = seq_to_scan[j:j + 3]

                    if stop in STOP_CODONS:
                        found_stop = True
                        break

                    j += 3

                if found_stop:
                    orf_sequence = seq_to_scan[i:j + 3]
                    stop_codon = seq_to_scan[j:j + 3]
                elif include_partial:
                    usable_end = len(seq_to_scan) - ((len(seq_to_scan) - i) % 3)
                    orf_sequence = seq_to_scan[i:usable_end]
                    stop_codon = "None"
                else:
                    i += 3
                    continue

                if len(orf_sequence) >= min_length:
                    protein = translate_dna(orf_sequence)

                    if strand == "+":
                        start_pos = i + 1
                        stop_pos = i + len(orf_sequence)
                    else:
                        start_pos = seq_len - (i + len(orf_sequence)) + 1
                        stop_pos = seq_len - i

                    orfs.append({
                        "Strand": strand,
                        "Frame": frame + 1,
                        "Start Position": start_pos,
                        "Stop Position": stop_pos,
                        "Length (bp)": len(orf_sequence),
                        "Stop Codon": stop_codon,
                        "Complete ORF": "Yes" if found_stop else "Partial",
                        "Protein Length (aa)": len(protein),
                        "DNA Sequence": orf_sequence,
                        "Predicted Protein": protein,
                    })

            i += 3

    return orfs


def find_orfs(sequence, min_length=90, strand_mode="Both strands", include_partial=False):
    orfs = []

    if strand_mode in ["Forward strand only", "Both strands"]:
        orfs.extend(find_orfs_on_strand(sequence, "+", min_length, include_partial))

    if strand_mode in ["Reverse strand only", "Both strands"]:
        orfs.extend(find_orfs_on_strand(sequence, "-", min_length, include_partial))

    columns = [
        "Strand",
        "Frame",
        "Start Position",
        "Stop Position",
        "Length (bp)",
        "Stop Codon",
        "Complete ORF",
        "Protein Length (aa)",
        "DNA Sequence",
        "Predicted Protein",
    ]

    if not orfs:
        return pd.DataFrame(columns=columns)

    return pd.DataFrame(orfs).sort_values(by="Length (bp)", ascending=False)


def orfs_to_fasta(orf_df, sequence_type="protein"):
    if orf_df.empty:
        return ""

    lines = []

    for idx, row in orf_df.reset_index(drop=True).iterrows():
        start = row["Start Position"]
        stop = row["Stop Position"]
        strand = row["Strand"]
        frame = row["Frame"]
        length = row["Length (bp)"]
        label = "protein" if sequence_type == "protein" else "dna"

        lines.append(
            f">ORF_{idx + 1}_{label}_strand_{strand}_frame_{frame}_start_{start}_stop_{stop}_length_{length}"
        )

        seq = row["Predicted Protein"] if sequence_type == "protein" else row["DNA Sequence"]
        lines.append(format_sequence(seq))

    return chr(10).join(lines) + chr(10)