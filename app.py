from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image

from utils.analysis_utils import compare_sequences, multi_sequence_summary
from utils.constants import (
    ALLOWED_BASES,
    EXAMPLE_LONG,
    EXAMPLE_MULTI,
    MOTIF_PRESETS,
    RESTRICTION_ENZYMES,
    STOP_CODONS,
)
from utils.motif_utils import find_motif, find_stop_codons
from utils.orf_utils import find_orfs, orfs_to_fasta
from utils.plotting_utils import (
    plot_codon_usage,
    plot_gc_windows,
    plot_nucleotide_frequency,
    plot_orf_map,
    plot_protein_composition,
)
from utils.protein_utils import protein_analysis
from utils.report_utils import build_analysis_report, quality_checks
from utils.sequence_utils import (
    clean_sequence,
    codon_usage,
    format_sequence,
    gc_content_windows,
    gc_interpretation,
    nucleotide_stats,
    parse_fasta_records,
    reverse_complement,
    six_frame_translations,
    to_csv_download,
    transcribe_dna,
    translate_dna,
    validate_dna,
)
from utils.styles import load_custom_css
from utils.motif_utils import find_motif, find_stop_codons
from utils.orf_utils import find_orfs, orfs_to_fasta
from utils.protein_utils import protein_analysis
from utils.report_utils import build_analysis_report, quality_checks
from utils.plotting_utils import (
    plot_codon_usage,
    plot_gc_windows,
    plot_nucleotide_frequency,
    plot_orf_map,
    plot_protein_composition,
)
from utils.analysis_utils import compare_sequences, multi_sequence_summary


# =========================================================
# GenomeScout — Accessible Bioinformatics Sequence Workbench
# =========================================================

ASSETS_DIR = Path("assets")
ICON_PATH = ASSETS_DIR / "genomescout_gs_icon.png"

page_icon = Image.open(ICON_PATH) if ICON_PATH.exists() else "🔬"

st.set_page_config(
    page_title="GenomeScout | DNA Sequence Workbench",
    page_icon=page_icon,
    layout="wide",
    initial_sidebar_state="expanded",
)


load_custom_css()


# Sidebar controls
st.sidebar.markdown("### Start here")
input_mode = st.sidebar.radio(
    "Choose input method",
    ["Paste sequence", "Upload FASTA/TXT", "Multi-sequence demo", "Long demo"],
)

with st.sidebar.expander("Analysis controls", expanded=True):
    window_size = st.slider("GC window size", min_value=10, max_value=300, value=60, step=10)
    step_size = st.slider("GC step size", min_value=10, max_value=150, value=30, step=10)
    min_orf_length = st.slider("Minimum ORF length (bp)", min_value=9, max_value=900, value=30, step=3)
    strand_mode = st.selectbox("ORF strand search", ["Both strands", "Forward strand only", "Reverse strand only"])
    include_partial_orfs = st.toggle("Include partial ORFs without stop codon", value=False)
    reading_frame = st.selectbox("Reading frame for codon usage", [1, 2, 3]) - 1

with st.sidebar.expander("Accessibility & display", expanded=False):
    large_text = st.toggle("Larger text", value=False)
    high_contrast = st.toggle("High contrast mode", value=False)
    reduce_visual_noise = st.toggle("Reduce visual effects", value=False)
    plain_language = st.toggle("Plain-language explanations", value=True)

st.sidebar.markdown("---")
st.sidebar.caption("GenomeScout currently supports local DNA/FASTA analysis. It does not send sequences to an external server.")

accessibility_overrides = "<style>"
if large_text:
    accessibility_overrides += """
    html, body, [class*="css"] { font-size: 18px !important; }
    .hero-subtitle, .ui-note { font-size: 1.08rem !important; }
    .metric-label { font-size: 0.98rem !important; }
    .metric-note { font-size: 0.9rem !important; }
    """
if high_contrast:
    accessibility_overrides += """
    :root {
        --bg: #020707;
        --panel: #071818;
        --panel-soft: #0c2424;
        --text: #ffffff;
        --muted: #d3dedb;
        --line: rgba(255,255,255,0.32);
        --accent: #7fffee;
        --accent-2: #ecff88;
    }
    .hero-card, .metric-card { border: 2px solid rgba(127, 255, 238, 0.55) !important; }
    .badge { border: 2px solid rgba(236, 255, 136, 0.55) !important; }
    """
if reduce_visual_noise:
    accessibility_overrides += """
    .stApp { background: #071112 !important; }
    .hero-card, .metric-card { box-shadow: none !important; }
    """
accessibility_overrides += "</style>"
st.markdown(accessibility_overrides, unsafe_allow_html=True)


# Header
st.markdown(
    """
    <div class="brand-header">
        <h1 class="brand-title">
            <span class="brand-genome">Genome</span><span class="brand-scout">Scout</span>
        </h1>
        <div class="brand-rule"></div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-card">
        <div class="eyebrow">Accessible microbial bioinformatics workbench</div>
        <div class="hero-subtitle">
            Analyze one sequence or a multi-record FASTA file, screen sequence quality, find ORFs across strands,
            translate all six reading frames, search motifs and restriction sites, compare sequences, and export results.
        </div>
        <div class="badge-row">
            <span class="badge">Multi-FASTA support</span>
            <span class="badge">Six-frame translation</span>
            <span class="badge">ORF FASTA export</span>
            <span class="badge">Restriction sites</span>
            <span class="badge">Protein analysis</span>
            <span class="badge">Accessible UI</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


st.markdown(
    """
    <div class="workflow-grid">
        <div class="workflow-step">
            <div class="workflow-number">Step 01</div>
            <div class="workflow-title">Input</div>
            <div class="workflow-desc">Paste DNA or upload FASTA records.</div>
        </div>
        <div class="workflow-step">
            <div class="workflow-number">Step 02</div>
            <div class="workflow-title">Quality</div>
            <div class="workflow-desc">Check length, N bases, GC range, and frame issues.</div>
        </div>
        <div class="workflow-step">
            <div class="workflow-number">Step 03</div>
            <div class="workflow-title">Composition</div>
            <div class="workflow-desc">Review GC content, codons, and sequence profile.</div>
        </div>
        <div class="workflow-step">
            <div class="workflow-number">Step 04</div>
            <div class="workflow-title">Coding regions</div>
            <div class="workflow-desc">Find ORFs, translate frames, and inspect proteins.</div>
        </div>
        <div class="workflow-step">
            <div class="workflow-number">Step 05</div>
            <div class="workflow-title">Export</div>
            <div class="workflow-desc">Download reports, CSVs, and FASTA outputs.</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------
# Input section
# -----------------------------
raw_text = ""
if input_mode == "Paste sequence":
    raw_text = st.text_area(
        "Paste a DNA or FASTA sequence",
        height=180,
        placeholder="Example: ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG",
    )
elif input_mode == "Upload FASTA/TXT":
    uploaded_file = st.file_uploader("Upload a .fasta, .fa, or .txt file", type=["fasta", "fa", "txt"])
    if uploaded_file is not None:
        raw_text = uploaded_file.read().decode("utf-8")
elif input_mode == "Multi-sequence demo":
    raw_text = EXAMPLE_MULTI
    st.text_area("Multi-sequence demo FASTA", raw_text, height=180)
else:
    raw_text = EXAMPLE_LONG
    st.text_area("Long demo sequence", raw_text, height=150)

records = parse_fasta_records(raw_text)
if not records:
    st.info("Paste a sequence, upload a FASTA/TXT file, or choose a demo sequence from the sidebar to begin.")
    st.stop()

summary_df = multi_sequence_summary(records, min_orf_length, strand_mode, include_partial_orfs)

if len(records) > 1:
    st.markdown("<div class='section-kicker'>Input dashboard</div>", unsafe_allow_html=True)
    st.markdown("### Multi-sequence FASTA overview")
    st.markdown(
        "<p class='ui-note'>GenomeScout detected multiple sequence records. Choose one sequence below for detailed analysis, or export the full summary table.</p>",
        unsafe_allow_html=True,
    )
    st.dataframe(summary_df, use_container_width=True, hide_index=True)
    st.download_button(
        "Download multi-sequence summary CSV",
        data=to_csv_download(summary_df),
        file_name="genomescout_multi_sequence_summary.csv",
        mime="text/csv",
    )

sequence_labels = [record["header"] for record in records]
selected_label = st.selectbox("Select sequence for detailed analysis", sequence_labels)
selected_index = sequence_labels.index(selected_label)
header = records[selected_index]["header"]
sequence = records[selected_index]["sequence"]

is_valid, invalid_chars = validate_dna(sequence, ALLOWED_BASES)
if not is_valid:
    st.error(f"Invalid DNA sequence. Remove these characters: {', '.join(sorted(invalid_chars))}")
    st.stop()

stats = nucleotide_stats(sequence)
rc_sequence = reverse_complement(sequence)
orf_df_global = find_orfs(sequence, min_orf_length, strand_mode, include_partial_orfs)
codon_df_global = codon_usage(sequence, reading_frame)
checks_df_global = quality_checks(sequence, stats)


# -----------------------------
# Sequence overview
# -----------------------------
st.markdown("<div class='section-kicker'>Selected record</div>", unsafe_allow_html=True)
st.markdown("### Sequence overview")
st.markdown(f"<p class='ui-note'><strong>Selected sequence:</strong> {header}</p>", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>Length</div><div class='metric-value'>{stats['Length']:,} bp</div><div class='metric-note'>Total sequence size</div></div>", unsafe_allow_html=True)
with col2:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>GC content</div><div class='metric-value'>{stats['GC Content (%)']}%</div><div class='metric-note'>Known bases</div></div>", unsafe_allow_html=True)
with col3:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>ORFs found</div><div class='metric-value'>{len(orf_df_global)}</div><div class='metric-note'>Current settings</div></div>", unsafe_allow_html=True)
with col4:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>Ambiguous</div><div class='metric-value'>{stats['N / ambiguous']}</div><div class='metric-note'>N bases detected</div></div>", unsafe_allow_html=True)

with st.expander("View cleaned sequence"):
    st.code(format_sequence(sequence), language="text")

st.markdown(
    f"""
    <div class="screen-reader-summary">
        <strong>Plain-language sequence summary:</strong>
        This sequence contains {stats['Length']:,} total bases, with {stats['GC Content (%)']}% GC content,
        {stats['AT Content (%)']}% AT content, {len(orf_df_global)} predicted ORF(s), and {stats['N / ambiguous']} ambiguous N bases.
    </div>
    """,
    unsafe_allow_html=True,
)


# -----------------------------
# Tabs
# -----------------------------
tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9, tab10, tab11 = st.tabs([
    "1 Profile",
    "2 Report",
    "3 Translate",
    "4 ORFs",
    "5 Codons",
    "6 Motifs & Sites",
    "7 Reverse",
    "8 Protein",
    "9 Compare",
    "10 Export",
    "Glossary",
])

with tab1:
    st.markdown("### Base composition")
    st.markdown("<p class='ui-note'>The table appears before the chart so the same information is available without relying on color or image interpretation.</p>", unsafe_allow_html=True)
    stats_df = pd.DataFrame({"Metric": list(stats.keys()), "Value": list(stats.values())})
    left, right = st.columns([0.9, 1.1])
    with left:
        st.dataframe(stats_df, use_container_width=True, hide_index=True)
        st.download_button("Download sequence stats CSV", data=to_csv_download(stats_df), file_name="genomescout_sequence_stats.csv", mime="text/csv")
    with right:
        st.pyplot(plot_nucleotide_frequency(stats))
        st.caption(f"Chart summary: A={stats['A']}, T={stats['T']}, G={stats['G']}, C={stats['C']}, N={stats['N / ambiguous']}.")

    st.markdown("### GC content windows")
    gc_df = gc_content_windows(sequence, window_size, step_size)
    if gc_df.empty:
        st.info("Sequence is too short for GC window visualization.")
    else:
        graph_col, table_col = st.columns([1.2, 0.8])
        with graph_col:
            st.pyplot(plot_gc_windows(gc_df))
            st.caption(f"GC window summary: minimum {gc_df['GC Content (%)'].min()}%, maximum {gc_df['GC Content (%)'].max()}%, average {round(gc_df['GC Content (%)'].mean(), 2)}%.")
        with table_col:
            st.dataframe(gc_df, use_container_width=True, hide_index=True)
            st.download_button("Download GC windows CSV", data=to_csv_download(gc_df), file_name="genomescout_gc_windows.csv", mime="text/csv")

with tab2:
    st.markdown("### Full analysis report")
    st.markdown("<p class='ui-note'>This report turns the sequence results into a readable summary that can be saved, shared, or used as a quick lab-style note.</p>", unsafe_allow_html=True)

    report_motif = st.text_input("Optional motif to include in report", placeholder="Example: ATG, TATA, GAATTC", key="report_motif_input")
    report_motif_df = find_motif(sequence, report_motif) if report_motif else None

    total_checks = len(checks_df_global)
    review_count = int((checks_df_global["Status"] == "Review").sum())
    note_count = int((checks_df_global["Status"] == "Note").sum())
    pass_count = int((checks_df_global["Status"] == "Pass").sum())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Quality checks", total_checks)
    c2.metric("Pass", pass_count)
    c3.metric("Notes", note_count)
    c4.metric("Review", review_count)

    st.markdown(
        f"""
        <div class="interpretation-card">
            <strong>Automated interpretation:</strong><br>
            {gc_interpretation(stats['GC Content (%)'])}
            {' The app detected ' + str(len(orf_df_global)) + ' ORF(s) using the current settings.' if not orf_df_global.empty else ' No ORFs were detected using the current settings.'}
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Sequence quality checks")
    st.dataframe(checks_df_global, use_container_width=True, hide_index=True)

    if not orf_df_global.empty:
        st.markdown("#### Longest predicted ORF")
        st.dataframe(orf_df_global.iloc[[0]], use_container_width=True, hide_index=True)
        st.markdown("#### ORF map")
        st.pyplot(plot_orf_map(orf_df_global, stats["Length"]))
        st.caption("ORF map summary: each horizontal block represents a predicted ORF positioned along the input sequence.")
    else:
        st.info("No ORFs were found for the current ORF settings. Try lowering the minimum ORF length or allowing partial ORFs.")

    if not codon_df_global.empty:
        st.markdown("#### Top codons in selected reading frame")
        st.dataframe(codon_df_global.head(8), use_container_width=True, hide_index=True)

    if report_motif:
        st.markdown("#### Motif result included in report")
        if report_motif_df is not None and not report_motif_df.empty:
            st.success(f"Found {len(report_motif_df)} match(es) for {clean_sequence(report_motif)}.")
            st.dataframe(report_motif_df, use_container_width=True, hide_index=True)
        else:
            st.warning(f"No matches found for {clean_sequence(report_motif)}.")

    report_text = build_analysis_report(header, sequence, stats, orf_df_global, codon_df_global, checks_df_global, report_motif_df, report_motif)
    st.markdown("#### Downloadable text report")
    st.code(report_text, language="text")
    st.download_button("Download full analysis report", data=report_text.encode("utf-8"), file_name="genomescout_analysis_report.txt", mime="text/plain")

with tab3:
    st.markdown("### Six-frame translation")
    six_df = six_frame_translations(sequence)
    st.markdown("<p class='ui-note'>Six-frame translation checks all three forward reading frames and all three reverse-complement reading frames.</p>", unsafe_allow_html=True)
    st.dataframe(six_df, use_container_width=True, hide_index=True)
    protein_fasta = ""
    for _, row in six_df.iterrows():
        frame_label = row["Frame"]
        protein_sequence = row["Predicted Protein"]
        protein_fasta += f">{header}_frame_{frame_label}" + chr(10)
        protein_fasta += format_sequence(protein_sequence) + chr(10)
    st.download_button(
        "Download six-frame proteins FASTA",
        data=protein_fasta.encode("utf-8"),
        file_name="genomescout_six_frame_proteins.fasta",
        mime="text/plain",
    )

    selected_frame_label = st.selectbox("View one translated frame", six_df["Frame"].tolist())
    selected_protein = six_df.loc[six_df["Frame"] == selected_frame_label, "Predicted Protein"].iloc[0]
    st.code(format_sequence(selected_protein), language="text")

with tab4:
    st.markdown("### Open reading frame finder")
    st.markdown("<p class='ui-note'>ORF results include strand, frame, coordinates, length, stop codon, and predicted protein so the output is readable as a table even without the visual layout.</p>", unsafe_allow_html=True)
    if orf_df_global.empty:
        st.warning("No ORFs found with the current settings.")
        st.markdown("Try lowering the minimum ORF length, allowing partial ORFs, or switching strand search to both strands.")
    else:
        st.success(f"Found {len(orf_df_global)} ORF(s).")
        st.pyplot(plot_orf_map(orf_df_global, stats["Length"]))
        st.caption("ORF map summary: blocks show predicted ORFs along the sequence. The table below gives exact coordinates and predicted proteins.")
        st.dataframe(orf_df_global, use_container_width=True, hide_index=True)
        st.download_button("Download ORF results CSV", data=to_csv_download(orf_df_global), file_name="genomescout_orfs.csv", mime="text/csv")
        st.download_button("Download ORF proteins FASTA", data=orfs_to_fasta(orf_df_global, "protein").encode("utf-8"), file_name="genomescout_orf_proteins.fasta", mime="text/plain")
        st.download_button("Download ORF DNA FASTA", data=orfs_to_fasta(orf_df_global, "dna").encode("utf-8"), file_name="genomescout_orf_dna.fasta", mime="text/plain")

with tab5:
    st.markdown("### Codon usage")
    if codon_df_global.empty:
        st.warning("Sequence is too short for codon usage analysis.")
    else:
        table_col, chart_col = st.columns([0.9, 1.1])
        with table_col:
            st.dataframe(codon_df_global, use_container_width=True, hide_index=True)
            st.download_button("Download codon usage CSV", data=to_csv_download(codon_df_global), file_name="genomescout_codon_usage.csv", mime="text/csv")
        with chart_col:
            st.pyplot(plot_codon_usage(codon_df_global))
            top_codon = codon_df_global.iloc[0]
            st.caption(f"Codon chart summary: the most frequent codon in the selected reading frame is {top_codon['Codon']} with {top_codon['Count']} occurrence(s).")

with tab6:
    st.markdown("### Motif and restriction site search")
    search_mode = st.radio("Search type", ["Motif preset", "Restriction enzyme", "Custom motif"], horizontal=True)

    motifs_to_search = []
    display_label = ""
    if search_mode == "Motif preset":
        preset = st.selectbox("Choose a motif preset", list(MOTIF_PRESETS.keys()))
        preset_value = MOTIF_PRESETS[preset]
        display_label = preset
        if preset_value == "STOP_SET":
            motifs_to_search = sorted(STOP_CODONS)
        elif preset_value == "CUSTOM":
            custom = st.text_input("Enter custom motif", placeholder="Example: ATG")
            motifs_to_search = [custom] if custom else []
            display_label = custom
        else:
            motifs_to_search = [preset_value]
    elif search_mode == "Restriction enzyme":
        enzyme = st.selectbox("Choose a restriction enzyme", list(RESTRICTION_ENZYMES.keys()))
        motifs_to_search = [RESTRICTION_ENZYMES[enzyme]]
        display_label = enzyme
    else:
        custom = st.text_input("Enter a DNA motif", placeholder="Example: ATG, TATA, GAATTC")
        motifs_to_search = [custom] if custom else []
        display_label = custom

    combined_matches = []
    for motif_item in motifs_to_search:
        if motif_item:
            df = find_motif(sequence, motif_item)
            if not df.empty:
                df.insert(0, "Query", motif_item)
                combined_matches.append(df)

    if motifs_to_search:
        if combined_matches:
            motif_results = pd.concat(combined_matches, ignore_index=True)
            st.success(f"Found {len(motif_results)} total match(es) for {display_label}.")
            st.dataframe(motif_results, use_container_width=True, hide_index=True)
            st.download_button("Download motif/restriction results CSV", data=to_csv_download(motif_results), file_name="genomescout_motif_restriction_matches.csv", mime="text/csv")
        else:
            st.warning("No matches found with the current search settings.")
    else:
        st.caption("Choose a preset, restriction enzyme, or custom motif to begin.")

with tab7:
    st.markdown("### Reverse complement")
    col_a, col_b = st.columns(2)
    with col_a:
        st.write("**Original sequence**")
        st.code(format_sequence(sequence[:3000]) + (chr(10) + "..." if len(sequence) > 3000 else ""), language="text")
    with col_b:
        st.write("**Reverse complement**")
        st.code(format_sequence(rc_sequence[:3000]) + (chr(10) + "..." if len(rc_sequence) > 3000 else ""), language="text")
    fasta_download = f">{header}_reverse_complement{chr(10)}{format_sequence(rc_sequence)}{chr(10)}"
    st.download_button("Download reverse complement FASTA", data=fasta_download.encode("utf-8"), file_name="genomescout_reverse_complement.fasta", mime="text/plain")

with tab8:
    st.markdown("### Protein analysis")
    protein_source = st.radio("Choose protein source", ["Selected reading frame", "Longest ORF protein"], horizontal=True)
    if protein_source == "Longest ORF protein" and not orf_df_global.empty:
        protein = orf_df_global.iloc[0]["Predicted Protein"]
    else:
        protein = translate_dna(sequence, reading_frame)

    protein_summary, protein_comp = protein_analysis(protein)
    st.markdown("<p class='ui-note'>Protein analysis is estimated from the translated sequence and should be treated as a quick screening result, not a replacement for dedicated protein tools.</p>", unsafe_allow_html=True)
    st.dataframe(protein_summary, use_container_width=True, hide_index=True)
    if not protein_comp.empty:
        left, right = st.columns([0.9, 1.1])
        with left:
            st.dataframe(protein_comp, use_container_width=True, hide_index=True)
            st.download_button("Download amino acid composition CSV", data=to_csv_download(protein_comp), file_name="genomescout_amino_acid_composition.csv", mime="text/csv")
        with right:
            st.pyplot(plot_protein_composition(protein_comp))
            top_aa = protein_comp.iloc[0]
            st.caption(f"Protein chart summary: the most common amino acid is {top_aa['Amino Acid']} ({top_aa['Name']}) with {top_aa['Count']} occurrence(s).")
    st.write("**Protein sequence used for analysis**")
    st.code(format_sequence(protein), language="text")

with tab9:
    st.markdown("### Compare sequences")
    if len(records) < 2:
        st.info("Upload or paste a multi-sequence FASTA file to compare two records. The Multi-sequence demo in the sidebar is a quick way to test this.")
    else:
        seq1_label = st.selectbox("Sequence 1", sequence_labels, index=0, key="compare_seq_1")
        seq2_label = st.selectbox("Sequence 2", sequence_labels, index=min(1, len(sequence_labels) - 1), key="compare_seq_2")
        seq1 = records[sequence_labels.index(seq1_label)]["sequence"]
        seq2 = records[sequence_labels.index(seq2_label)]["sequence"]
        comp_summary, mismatch_df, max_len = compare_sequences(seq1, seq2)
        st.dataframe(comp_summary, use_container_width=True, hide_index=True)
        if mismatch_df.empty:
            st.success("No mismatches were found across the shared sequence length.")
        else:
            st.warning(f"Found {len(mismatch_df)} mismatch(es) across the shared sequence length.")
            st.dataframe(mismatch_df.head(200), use_container_width=True, hide_index=True)
            st.caption("Only the first 200 mismatches are shown to keep the interface readable.")
            st.download_button("Download mismatch table CSV", data=to_csv_download(mismatch_df), file_name="genomescout_sequence_mismatches.csv", mime="text/csv")

with tab10:
    st.markdown("### Export Center")
    st.markdown(
        "<p class='ui-note'>Download the main outputs for the selected sequence from one place. This keeps the workflow cleaner than searching through every analysis tab.</p>",
        unsafe_allow_html=True,
    )

    export_gc_df = gc_content_windows(sequence, window_size, step_size)
    export_six_df = six_frame_translations(sequence)
    export_stats_df = pd.DataFrame({"Metric": list(stats.keys()), "Value": list(stats.values())})

    export_report_text = build_analysis_report(
        header=header,
        sequence=sequence,
        stats=stats,
        orf_df=orf_df_global,
        codon_df=codon_df_global,
        checks_df=checks_df_global,
    )

    export_six_frame_fasta = ""
    for _, row in export_six_df.iterrows():
        frame_label = row["Frame"]
        protein_sequence = row["Predicted Protein"]
        export_six_frame_fasta += f">{header}_frame_{frame_label}" + chr(10)
        export_six_frame_fasta += format_sequence(protein_sequence) + chr(10)

    reverse_fasta = f">{header}_reverse_complement" + chr(10) + format_sequence(rc_sequence) + chr(10)

    export_col1, export_col2, export_col3 = st.columns(3)

    with export_col1:
        st.markdown("#### Reports")
        st.download_button(
            "Download full analysis report",
            data=export_report_text.encode("utf-8"),
            file_name="genomescout_analysis_report.txt",
            mime="text/plain",
            key="export_full_report",
        )
        st.download_button(
            "Download quality checks CSV",
            data=to_csv_download(checks_df_global),
            file_name="genomescout_quality_checks.csv",
            mime="text/csv",
            key="export_quality_checks",
        )
        st.download_button(
            "Download sequence stats CSV",
            data=to_csv_download(export_stats_df),
            file_name="genomescout_sequence_stats.csv",
            mime="text/csv",
            key="export_sequence_stats",
        )

    with export_col2:
        st.markdown("#### Sequence outputs")
        if not export_gc_df.empty:
            st.download_button(
                "Download GC windows CSV",
                data=to_csv_download(export_gc_df),
                file_name="genomescout_gc_windows.csv",
                mime="text/csv",
                key="export_gc_windows",
            )
        st.download_button(
            "Download reverse complement FASTA",
            data=reverse_fasta.encode("utf-8"),
            file_name="genomescout_reverse_complement.fasta",
            mime="text/plain",
            key="export_reverse_fasta",
        )
        st.download_button(
            "Download six-frame proteins FASTA",
            data=export_six_frame_fasta.encode("utf-8"),
            file_name="genomescout_six_frame_proteins.fasta",
            mime="text/plain",
            key="export_six_frame_fasta",
        )

    with export_col3:
        st.markdown("#### ORF outputs")
        if orf_df_global.empty:
            st.info("No ORFs available with the current settings.")
        else:
            st.download_button(
                "Download ORF table CSV",
                data=to_csv_download(orf_df_global),
                file_name="genomescout_orfs.csv",
                mime="text/csv",
                key="export_orf_csv",
            )
            st.download_button(
                "Download ORF proteins FASTA",
                data=orfs_to_fasta(orf_df_global, "protein").encode("utf-8"),
                file_name="genomescout_orf_proteins.fasta",
                mime="text/plain",
                key="export_orf_proteins",
            )
            st.download_button(
                "Download ORF DNA FASTA",
                data=orfs_to_fasta(orf_df_global, "dna").encode("utf-8"),
                file_name="genomescout_orf_dna.fasta",
                mime="text/plain",
                key="export_orf_dna",
            )

    st.markdown("#### Optional motif export")
    export_motif = st.text_input(
        "Enter a motif to export matches",
        placeholder="Example: ATG, TATA, GAATTC",
        key="export_motif_input",
    )
    if export_motif:
        export_motif_df = find_motif(sequence, export_motif)
        if export_motif_df.empty:
            st.warning(f"No matches found for {clean_sequence(export_motif)}.")
        else:
            st.success(f"Found {len(export_motif_df)} match(es) for {clean_sequence(export_motif)}.")
            st.dataframe(export_motif_df, use_container_width=True, hide_index=True)
            st.download_button(
                "Download motif matches CSV",
                data=to_csv_download(export_motif_df),
                file_name="genomescout_motif_matches.csv",
                mime="text/csv",
                key="export_motif_matches",
            )

with tab11:
    st.markdown("### Glossary")
    glossary_df = pd.DataFrame({
        "Term": ["GC content", "ORF", "Codon", "Motif", "Reverse complement", "Six-frame translation", "Restriction site"],
        "Plain-language explanation": [
            "The percentage of known bases in a DNA sequence that are G or C.",
            "An open reading frame: a stretch of DNA that starts with ATG and continues to a stop codon in the same frame.",
            "A group of three DNA bases that corresponds to an amino acid or stop signal.",
            "A short DNA pattern that may have biological meaning, such as a start codon or enzyme recognition site.",
            "The opposite strand of DNA written in reverse direction using base-pair rules A-T and G-C.",
            "Translation of all three reading frames on the forward strand and all three on the reverse-complement strand.",
            "A DNA sequence recognized by a restriction enzyme, often used in cloning and molecular biology.",
        ],
    })
    st.dataframe(glossary_df, use_container_width=True, hide_index=True)
    if plain_language:
        st.markdown(
            """
            <div class="interpretation-card">
                <strong>Design note:</strong><br>
                GenomeScout is built so a beginner can understand the output, while still giving tables, coordinates,
                FASTA exports, and sequence-level summaries that are useful for more technical users.
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("---")
st.caption("GenomeScout is a local educational bioinformatics workbench built with Python and Streamlit. Future versions can add BLAST integration, organism-specific annotation, and database-backed microbial comparative-genomics modules.")
