GENETIC_CODE = {
    "TTT": "F", "TTC": "F", "TTA": "L", "TTG": "L",
    "TCT": "S", "TCC": "S", "TCA": "S", "TCG": "S",
    "TAT": "Y", "TAC": "Y", "TAA": "*", "TAG": "*",
    "TGT": "C", "TGC": "C", "TGA": "*", "TGG": "W",
    "CTT": "L", "CTC": "L", "CTA": "L", "CTG": "L",
    "CCT": "P", "CCC": "P", "CCA": "P", "CCG": "P",
    "CAT": "H", "CAC": "H", "CAA": "Q", "CAG": "Q",
    "CGT": "R", "CGC": "R", "CGA": "R", "CGG": "R",
    "ATT": "I", "ATC": "I", "ATA": "I", "ATG": "M",
    "ACT": "T", "ACC": "T", "ACA": "T", "ACG": "T",
    "AAT": "N", "AAC": "N", "AAA": "K", "AAG": "K",
    "AGT": "S", "AGC": "S", "AGA": "R", "AGG": "R",
    "GTT": "V", "GTC": "V", "GTA": "V", "GTG": "V",
    "GCT": "A", "GCC": "A", "GCA": "A", "GCG": "A",
    "GAT": "D", "GAC": "D", "GAA": "E", "GAG": "E",
    "GGT": "G", "GGC": "G", "GGA": "G", "GGG": "G",
}

AA_NAMES = {
    "A": "Alanine",
    "R": "Arginine",
    "N": "Asparagine",
    "D": "Aspartic acid",
    "C": "Cysteine",
    "Q": "Glutamine",
    "E": "Glutamic acid",
    "G": "Glycine",
    "H": "Histidine",
    "I": "Isoleucine",
    "L": "Leucine",
    "K": "Lysine",
    "M": "Methionine",
    "F": "Phenylalanine",
    "P": "Proline",
    "S": "Serine",
    "T": "Threonine",
    "W": "Tryptophan",
    "Y": "Tyrosine",
    "V": "Valine",
    "*": "Stop",
    "X": "Unknown",
}

AA_WEIGHTS = {
    "A": 89.09,
    "R": 174.20,
    "N": 132.12,
    "D": 133.10,
    "C": 121.15,
    "Q": 146.15,
    "E": 147.13,
    "G": 75.07,
    "H": 155.16,
    "I": 131.17,
    "L": 131.17,
    "K": 146.19,
    "M": 149.21,
    "F": 165.19,
    "P": 115.13,
    "S": 105.09,
    "T": 119.12,
    "W": 204.23,
    "Y": 181.19,
    "V": 117.15,
}

HYDROPHOBIC_AA = set("AILMFWYV")
POLAR_CHARGED_AA = set("RNDQEHKSTCY")

START_CODON = "ATG"
STOP_CODONS = {"TAA", "TAG", "TGA"}
ALLOWED_BASES = {"A", "T", "G", "C", "N"}

COMPLEMENT_MAP = str.maketrans({
    "A": "T",
    "T": "A",
    "G": "C",
    "C": "G",
    "N": "N",
})

RESTRICTION_ENZYMES = {
    "EcoRI — GAATTC": "GAATTC",
    "BamHI — GGATCC": "GGATCC",
    "HindIII — AAGCTT": "AAGCTT",
    "NotI — GCGGCCGC": "GCGGCCGC",
    "XhoI — CTCGAG": "CTCGAG",
    "PstI — CTGCAG": "CTGCAG",
    "SmaI — CCCGGG": "CCCGGG",
    "KpnI — GGTACC": "GGTACC",
}

MOTIF_PRESETS = {
    "Start codon — ATG": "ATG",
    "Stop codons — TAA/TAG/TGA": "STOP_SET",
    "TATA box-like motif — TATAAA": "TATAAA",
    "Shine-Dalgarno-like motif — AGGAGG": "AGGAGG",
    "EcoRI restriction site — GAATTC": "GAATTC",
    "Custom motif": "CUSTOM",
}

EXAMPLE_MULTI = """>Short_demo_sequence
ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAGATGAAATTTGGGCCCTAA
>ORF_rich_demo_sequence
TTGACCATGAAACCCGGGTTTAAACCCGGGAAATAGCCCATGGCTGCTGCTGCTTGAACGTTAA
>High_GC_demo_sequence
ATGGCGGCCGCGGCGGCCGCCGCGGCGGCCGCGGCGGCGTAA
"""

EXAMPLE_LONG = """>Synthetic_microbial_sequence
ATGACCGTTGACGATGCTAACGCTTACGGTGGTGACCTGAAAGCTGCCGTTGATGGTAACCGTATCGATGCCGATGACCTGCTGAAATTCGGTGCTTACGGTAACTGACCGTAAGCTGATGCCGTTGACGCTAACCGTGGTGATGCTGCCGTTAAATGACCGGTTACGATGAACTGCCGATGGTGACCGTAACTGAGGCTAACGCTTACGGTGAACTGATCGCCGTTTAA
"""