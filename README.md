# Bank Statement Transaction Parser

A lightweight Python utility that processes raw bank-statement CSV files, normalizes transaction names, filters transactions based on configurable rules, and outputs a clean, analysis-ready dataset.

This tool was designed to automate monthly reconciliation of recurring payments. It supports configurable name-mapping rules, optional amount thresholds, and flexible input/output paths.

## Features

- Processes raw CSV bank-statement exports (no header row required)
- Filters transactions by a configurable minimum amount (default: 150.00)
- Normalizes payer/transaction names using:
  - Substring-based matching rules
  - Exact-amount matching rules
- Sorts results by date and amount
- Exports a clean CSV file ready for analysis or import into other tools
- Provides a simple command-line interface (CLI)

## Project Structure

.
├── example_data/              # Synthetic example CSVs (safe for GitHub)
│   ├── sample_august.csv
│   └── sample_september.csv
├── investments.py             # Main script
├── requirements.txt
└── README.md

Real bank-statement CSV files should **not** be committed to the repository. Only synthetic example CSVs are included for demonstration and testing.

## Installation

### 1. Clone the repository
git clone https://github.com/JTH10/Accnt_Tracker.git
cd Accnt_Tracker

### 2. (Optional) Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # macOS / Linux
.venv\Scripts\activate      # Windows

### 3. Install dependencies
pip install -r requirements.txt

## Usage

### Using synthetic example data (recommended for first-time users)

python investments.py --input example_data/sample_august.csv --output august_payments.csv

This will:
- Read a synthetic example CSV
- Filter transactions with `Amount >= 150`
- Normalize names based on rules in the script
- Sort by date and amount
- Output `august_payments.csv`

### Using your own bank-statement CSVs (local use only)

Place your real CSV in the project root and run:

python investments.py --month august

Default behavior:
- Input:  statement_august.csv
- Output: august_payments.csv

Real CSV files are ignored by `.gitignore` and will never be committed.

## Command-line Options

Option | Description
-------|-------------
`--month <name>`      | Used for default naming (`statement_<month>.csv`). Default: august
`--input <path>`      | Explicit input CSV path
`--output <path>`     | Explicit output CSV path
`--min-amount <amt>`  | Minimum amount filter. Default: 150.00

Examples:
python investments.py --month september
python investments.py --input data/raw.csv --output cleaned.csv
python investments.py --min-amount 200

## Customizing Name Rules

Two dictionaries at the top of `investments.py` control how names are normalized:

NAME_SUBSTRING_RULES = {
    "700001": "BorrowerA",
    "02525": "BorrowerB",
}

AMOUNT_RULES = {
    574.56: "BorrowerC",
    916.67: "BorrowerD",
}

Adjust or extend these rules to match new transaction patterns or recurring payments.

## Example Data

The `example_data/` directory contains synthetic CSVs that mimic the structure of real bank statements. These are safe to publish and allow others to run the script without access to real financial data.

## Future Improvements

- Load normalization rules from a JSON or YAML config file
- Add reporting (totals by payer, monthly summaries)
- Add unit tests
- Package as an installable CLI tool
