# Bank Statement Transaction Parser

A modular, configurable Python tool that processes raw bank-statement CSV files, normalizes borrower/payment data, and generates clean outputs for monthly reconciliation.

This project is designed to support a real hard-money lending portfolio while remaining completely generic, resume-safe, and easy to extend.

It provides:

- Config-driven borrower matching  
- Name normalization and fixed-amount detection  
- Expected-vs-actual payment alerts  
- Monthly borrower summaries  
- Clean CSV outputs  
- A professional CLI interface  

All real data remains local and private — only synthetic examples are included.

---

## Features Overview

### 1. Config-Driven Borrower Rules

Borrowers are defined in `loans_config.json` with:

- Borrower name  
- Substring match rules  
- Exact-amount match rules  
- Optional tags and notes  
- Expected monthly payment (amount + due date)

### 2. Modular Architecture

Each part of the system lives in its own module:

    parsing.py        -> CSV loading, cleaning, filtering
    matching.py       -> Borrower name normalization
    reporting.py      -> Summaries, alerts, CLI formatting
    config_loader.py  -> Load and validate JSON config
    investments.py    -> CLI entry point / orchestrator

### 3. Multi-File Reporting Output

Each run produces up to three files:

| Output File                     | Description                               |
|---------------------------------|-------------------------------------------|
| `<month>_payments.csv`          | Clean, normalized transaction-level data  |
| `<month>_payments_summary.csv`  | Totals per borrower (amount + count)      |
| `<month>_payments_alerts.csv`   | Expected-vs-actual payment analysis       |

All amounts are dollar-formatted with two decimals.

### 4. CLI Color Output (ANSI)

Readable, color-coded borrower status indicators:

- Green `✓` OK  
- Yellow `!` SHORT  
- Red `✗` MISSING  

Example console output:

    Borrower Payment Status:
      ! BorrowerA: SHORT (expected $574.56, actual $366.62, variance -$207.94)

    Portfolio Summary:
      Total payments received: $2,832.12
      Borrowers who paid (with expectations): 1/1 (100.0%)

---

## Project Structure

    .
    ├── example_data/
    │   ├── sample_august.csv
    │   └── sample_september.csv
    ├── loans_config.json        # Borrower rules and expected payments
    ├── parsing.py               # CSV loading and filtering
    ├── matching.py              # Name normalization
    ├── reporting.py             # Summaries, alerts, CLI formatting
    ├── config_loader.py         # Config loading and rule building
    ├── investments.py           # Main CLI interface
    ├── requirements.txt
    └── README.md

Real bank CSVs must remain private and are ignored via `.gitignore`.

---

## Installation

1. Clone the repository:

        git clone https://github.com/JTH10/Accnt_Tracker.git
        cd Accnt_Tracker

2. (Optional) Create and activate a virtual environment:

        python -m venv .venv
        source .venv/bin/activate      # macOS / Linux
        .venv\Scripts\activate         # Windows

3. Install dependencies:

        pip install -r requirements.txt

---

## Usage

### Using example data (recommended for first-time users)

Run:

    python investments.py --input example_data/sample_august.csv --output august_payments.csv

This will:

- Load the sample CSV  
- Apply config-driven rules  
- Filter by minimum amount (default 150.00)  
- Normalize borrower names  
- Export:

  - `august_payments.csv`  
  - `august_payments_summary.csv`  
  - `august_payments_alerts.csv`  

### Using your own bank statement

Place your real CSV in the project root as:

    statement_<month>.csv

Then run:

    python investments.py --month august

Default behavior:

- Input → `statement_<month>.csv`  
- Output → `<month>_payments.csv`  
- Summary and alerts generated automatically  

Real data remains private and local.

---

## Command-Line Options

| Option                | Description                                              |
|-----------------------|----------------------------------------------------------|
| `--month <name>`      | Used for default naming (`statement_<month>.csv`)       |
| `--input <path>`      | Explicit CSV input path                                  |
| `--output <path>`     | Explicit CSV output path                                 |
| `--config <path>`     | Path to borrower config (`loans_config.json`)           |
| `--min-amount <amt>`  | Minimum payment amount (overrides config default)        |
| `--summary-output`    | Custom output path for summary CSV                       |
| `--alerts-output`     | Custom output path for alerts CSV                        |

Examples:

    python investments.py --month september
    python investments.py --input bank_raw.csv --output cleaned.csv
    python investments.py --min-amount 200

---

## Borrower Configuration (`loans_config.json`)

Borrowers, rules, and expected payments are defined in JSON. Example:

    {
      "version": 1,
      "min_amount_default": 150.0,
      "borrowers": [
        {
          "name": "BorrowerA",
          "match_substrings": ["700001"],
          "match_amounts": [574.56],
          "expected_monthly_payment": {
            "amount": 574.56,
            "day_of_month": 5
          },
          "tags": ["example"],
          "notes": "Synthetic demo borrower"
        }
      ]
    }

This makes the tool future-proof — you can add or remove deals without touching Python code.

---

## Example Output Files

### 1. Detailed Payments (`august_payments.csv`)

Example schema:

| Name       | Amount  | Date       |
|------------|---------|-----------|
| BorrowerA  | 366.62  | 2024-08-05 |
| BorrowerA  | 208.94  | 2024-08-06 |

### 2. Summary (`august_payments_summary.csv`)

| Name       | TotalAmount | PaymentCount |
|------------|-------------|--------------|
| BorrowerA  | $575.56     | 2            |

### 3. Alerts (`august_payments_alerts.csv`)

| Name       | ExpectedAmount | ActualAmount | Variance  | Status |
|------------|----------------|--------------|-----------|--------|
| BorrowerA  | $574.56        | $366.62      | -$207.94  | SHORT  |

---

## Future Enhancements

- Auto-detect month and year from input filenames  
- Add date parsing and validation  
- Add unit tests  
- Package as an installable CLI tool  
- Create PDF or web-based monthly portfolio reports  
