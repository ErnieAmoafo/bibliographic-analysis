# Bibliographic Data Analysis

## Project Overview
This repository contains the data pipelines, extraction scripts, and exploratory analysis for a bibliographic data science study focusing on the history, structure, and evolution of library catalogues in selected parts of Africa. 

Due to the lack of centralized, exportable digital catalogues from individual Ghanaian university libraries, this project utilizes secondary international repositories and commercial distribution data to map the region's bibliographic landscape. The research encompasses both quantitative data extraction (via machine-readable cataloging records) and qualitative historical context.

**Principal Investigator:** Dr. Péter Király (GWDG)  
**Lead Researcher:** Ernest Osei Amoafo (University of Göttingen)

## Data Sources
The analysis integrates data and literature from the following primary sources:
* **Library of Congress (LOC) MARC Distribution Services (MDS):** Bulk extraction of MARC 21 records via FTP, filtered for Ghanaian publication codes and authors.
* **IFLA Repository:** Historical documentation, conference proceedings, and structural guidelines detailing the evolution of cataloging practices in West Africa.
* **Ghana Library Journal (via AJOL):** Bibliometric studies on the digitization and structural transitions of academic libraries in Ghana.
* **Commercial Distribution Networks:** Data mapping of modern book delivery chains, publishers, and book clubs in Accra, Tema, and neighboring regions (e.g., Togo).

## Repository Structure
```text
├── data/
│   ├── raw/               # Uncompressed LOC .mrc files (Gitignored)
│   ├── processed/         # Cleaned JSON/CSV subsets (Filtered for 'gh')
│   └── external/          # Metadata from commercial networks and journals
├── docs/                  # Literature review notes, IFLA historical contexts
├── notebooks/             # Exploratory Data Analysis (EDA) on extracted sets
├── src/
│   ├── __init__.py
│   ├── ftp_ingestion.py   # Script handling LOC MDS bulk downloads
│   ├── marc_parser.py     # pymarc extraction and field 008 filtering logic
│   └── utils.py
├── tests/
│   ├── __init__.py
│   └── test_parser.py     # Unit tests for MARC parsing logic
├── .gitignore
├── requirements.txt
└── README.md
´´´

## Setup and Installation
* **Environment Note:** the data ingestion, extraction processes, and subsequent analytical benchmarking for this project are configured to be executed on a local laptop environment rather than a university HPC cluster.

* **Prerequisites:**
    Python 3.12+
    Git

* **1. Clone the repository:**
    ```bash
    git clone [https://github.com/ErnieAmoafo/bibliographic-analysis.git]
    cd bibliographic-analysis
    ´´´
* **2. Create and activate virtual environment:**
    ```bash
        # On macOS/Linux
        python3 -m venv venv
        source venv/bin/activate

        # On Windows
        python -m venv venv
        venv\Scripts\activate
    ´´´
* **3. Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ´´´

## Execution Guide 
* **Phase 1: Data Ingestion**
To download the target MARC dataset from the Library of Congress FTP servers, run the ingestion script. This will deposot the raw .mrc and .gz files into the data/raw/ directory.

```bash
python src/ftp_ingestion.py
´´´

* **Phase 2: MARC Parsing and Filtering**
To process the massive .mrc files without overloading localm memory, executer the parser. this script utilizes `pymarc´to stream the records, filtering for the gh(Ghana) country code in Field 00ß, and outputs the cleaned metadata to data/processed/.

```bash
python src/marc_parser.py
´´´

* **Phase 3: Testing**
To ensure the parsing logic correctly identifies target MARC fields (e.g., 008, 100, 245, 260), run the test suite:

```bash
pytest tests/
´´´

## Future Scope
This README is subject to expansion as the scope of the study evolves. Future updates will include detailed instructions for the qualitative analysis workflow, integration of commercial API inventory data, and Jupyter notebook benchmarking metrics.