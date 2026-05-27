# GenomeScout

**Live App:** [Open GenomeScout](https://genomescout.streamlit.app/)

GenomeScout is an accessible bioinformatics web app for DNA and FASTA sequence analysis. It allows users to paste or upload sequence data and quickly explore sequence composition, GC content, open reading frames, codon usage, motif and restriction-site matches, reverse complements, translated protein sequences, sequence comparisons, and downloadable reports.

The goal of GenomeScout is to make common sequence-screening tasks easier to understand, especially for students, early researchers, and users who want a clean interface for basic bioinformatics analysis.

## Preview

### Home Dashboard

![GenomeScout home dashboard](assets/screenshots/Homepage.png)

### Analysis Report

![GenomeScout analysis report](assets/screenshots/Analysis Report.png)

### Export Center

![GenomeScout export center](assets/screenshots/Export.png)

## Features

- Single-sequence and multi-sequence FASTA support
- DNA sequence validation and cleaning
- Base composition analysis
- GC and AT content calculation
- Sliding-window GC content visualization
- Six-frame translation
- Open reading frame detection across forward and reverse strands
- ORF map visualization
- ORF export as CSV, DNA FASTA, and protein FASTA
- Motif preset search
- Restriction enzyme site search
- Reverse-complement generation
- Protein composition analysis
- Basic sequence comparison for multi-record FASTA files
- Downloadable analysis report
- Centralized Export Center
- Accessibility options including larger text, high contrast mode, reduced visual effects, and plain-language explanations

## Tech Stack

- Python
- Streamlit
- Pandas
- Matplotlib
- Pillow

## Project Structure

```text
genomescout/
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
├── assets/
│   └── genomescout_gs_icon.png
├── sample_data/
│   └── example_sequences.fasta
└── utils/
    ├── __init__.py
    ├── analysis_utils.py
    ├── constants.py
    ├── motif_utils.py
    ├── orf_utils.py
    ├── plotting_utils.py
    ├── protein_utils.py
    ├── report_utils.py
    ├── sequence_utils.py
    └── styles.py