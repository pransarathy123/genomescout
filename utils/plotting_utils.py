import matplotlib.pyplot as plt
import matplotlib.patches as patches


def plot_nucleotide_frequency(stats):
    fig, ax = plt.subplots(figsize=(7, 4))

    bases = ["A", "T", "G", "C", "N"]
    values = [
        stats["A"],
        stats["T"],
        stats["G"],
        stats["C"],
        stats["N / ambiguous"],
    ]

    ax.bar(bases, values)
    ax.set_xlabel("Base")
    ax.set_ylabel("Count")
    ax.set_title("Base Composition")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    return fig


def plot_gc_windows(gc_df):
    fig, ax = plt.subplots(figsize=(7, 4))

    ax.plot(
        gc_df["Window Start"],
        gc_df["GC Content (%)"],
        marker="o",
        linewidth=2,
    )

    ax.set_xlabel("Sequence Position")
    ax.set_ylabel("GC Content (%)")
    ax.set_title("GC Content Across Sequence")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    return fig


def plot_codon_usage(codon_df):
    top_codons = codon_df.head(15)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(top_codons["Codon"], top_codons["Count"])
    ax.set_xlabel("Codon")
    ax.set_ylabel("Count")
    ax.set_title("Top 15 Codons")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.xticks(rotation=45)

    return fig


def plot_orf_map(orf_df, sequence_length):
    display_df = orf_df.head(14).copy()
    fig_height = max(3.0, 0.48 * len(display_df) + 1.4)

    fig, ax = plt.subplots(figsize=(11, fig_height))
    ax.hlines(y=0, xmin=1, xmax=sequence_length, linewidth=3)
    ax.text(1, 0.35, "1 bp", fontsize=9)
    ax.text(sequence_length, 0.35, f"{sequence_length} bp", fontsize=9, ha="right")

    for idx, (_, row) in enumerate(display_df.iterrows(), start=1):
        start = int(row["Start Position"])
        stop = int(row["Stop Position"])
        x = min(start, stop)
        width = abs(stop - start) + 1
        y = -idx

        rect = patches.Rectangle((x, y - 0.16), width, 0.32, alpha=0.82)
        ax.add_patch(rect)

        label = (
            f"ORF {idx}: {row['Length (bp)']} bp | "
            f"strand {row['Strand']} | frame {row['Frame']}"
        )
        ax.text(x, y + 0.22, label, fontsize=9, va="bottom")

        direction = "→" if row["Strand"] == "+" else "←"
        ax.text(x + width / 2, y - 0.03, direction, ha="center", va="center", fontsize=10)

    ax.set_xlim(1, max(sequence_length, 2))
    ax.set_ylim(-len(display_df) - 0.8, 0.9)
    ax.set_xlabel("Sequence position (bp)")
    ax.set_yticks([])
    ax.set_title("ORF Map: Predicted Open Reading Frames")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)

    return fig


def plot_protein_composition(comp_df):
    top = comp_df.head(12)

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(top["Amino Acid"], top["Count"])
    ax.set_xlabel("Amino Acid")
    ax.set_ylabel("Count")
    ax.set_title("Top Amino Acids")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    return fig