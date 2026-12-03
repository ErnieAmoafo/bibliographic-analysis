# Bibliographic Data Analysis

## Overview

This repository contains the data pipelines, normalization scripts, and
exploratory analyses for a bibliographic data science study. The study
examines the history, structure, and metadata quality of library catalogues
in selected African contexts, with an initial focus on Ghana.

Centralized, exportable digital catalogues from individual Ghanaian university
libraries are largely unavailable. The project therefore combines international
bibliographic repositories and regional literature to map Ghana's publishing
and cataloguing landscape.

**Principal Investigator:** Dr. Péter Király, GWDG

**Lead Researcher:** Ernest Osei Amoafo, University of Göttingen

## Research Data Sources

- **Library of Congress MDSConnect — Books All (2016 retrospective):** Open-access
  MARC 21 records encoded in UTF-8. The bulk collection was downloaded in 43
  segments. Approximately 10.5 million records were scanned, and 4,291 records
  were identified as Ghanaian using the `gh` country code in MARC Field 008.
- **IFLA Repository:** Historical documentation, conference proceedings, and
  cataloguing guidelines relevant to the development of bibliographic practices
  in West Africa.
- **Ghana Library Journal via AJOL:** Bibliometric studies addressing
  digitization and structural change in Ghanaian academic libraries.
- **Commercial distribution networks:** Contextual information on book delivery
  chains, publishers, and book clubs in Accra, Tema, and surrounding areas.

## Repository Structure

```text
bibliographic-analysis/
├── data/
│   ├── external/          # Reference tables and literature metadata
│   ├── processed/         # Extracted and normalized JSONL/CSV datasets
│   └── raw/               # Temporary downloaded MARC archive segments
├── docs/                  # Literature reviews and methodology drafts
├── notebooks/             # Exploratory data analysis and visualizations
├── src/
│   ├── __init__.py
│   ├── clean_data.py      # Normalizes places, publishers, and dates
│   ├── eda_summary.py     # Audits metadata completeness and distributions
│   └── mds_pipeline.py    # Downloads and filters segmented MARC records
├── tests/
│   ├── __init__.py
│   └── test_parser.py     # Tests for MARC filtering and normalization
├── .gitignore
├── README.md
└── requirements.txt
```

Generated raw and processed data are intended to remain outside version
control.

## Setup and Installation

All ingestion, parsing, and analysis are designed to run locally on macOS
rather than on a university high-performance computing cluster.

### Prerequisites

- Python 3.12 or later
- Git

### Clone the Repository

```bash
git clone https://github.com/ErnieAmoafo/bibliographic-analysis.git
cd bibliographic-analysis
```

### Create a Virtual Environment

On macOS or Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

On Windows:

```powershell
python -m venv venv
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## Data Processing Workflow

Run the pipeline stages in the following order.

### 1. Download and Filter MARC Records

The ingestion script streams the segmented
`BooksAll.2016.partXX.utf8.gz` files from Library of Congress MDSConnect. It
filters for the Ghana country code in `Field 008[15:18] == "gh"` and writes
matching records to `data/processed/ghana_books_all.jsonl`.

```bash
# Prevent macOS from sleeping during a complete, multi-part run.
caffeinate -i python src/mds_pipeline.py
```

The pipeline processes all segments by default. Downloaded archive segments
are deleted after processing unless `keep_raw=True` is enabled in
`run_pipeline()`.

### 2. Normalize the Dataset

The normalization script cleans International Standard Bibliographic
Description punctuation, canonicalizes publication places and publisher names,
and identifies uncertain publication dates.

```bash
python src/clean_data.py
```

The cleaned records are written to:

- `data/processed/ghana_books_clean.jsonl`
- `data/processed/ghana_books_clean.csv`

### 3. Run the Baseline Audit

Generate metadata completeness and distribution summaries:

```bash
python src/eda_summary.py
```

Run the automated tests:

```bash
pytest tests/
```

## Future Scope

Future work may include comparative analysis of other African national
catalogues, identification of works about Ghana published internationally
through MARC fields 650/651, and the development of Jupyter notebook
visualizations.
