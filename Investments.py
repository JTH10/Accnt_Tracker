"""
Bank Statement Transaction Parser

This script processes raw bank-statement CSV files by:
- Loading and parsing a CSV export with a consistent column structure
- Filtering transactions based on a minimum amount threshold
- Normalizing payer or transaction names using configurable matching rules
- Sorting transactions by date and amount
- Exporting a cleaned CSV file suitable for analysis or recordkeeping

The script supports command-line arguments for specifying input/output paths,
default month-based filenames, and custom minimum-amount filters. It is designed
to work with both synthetic example data (included in this repository) and
local CSV files that should remain untracked and private.

Usage examples:
    python investments.py --month august
    python investments.py --input example_data/sample_august.csv --output august_payments.csv
    python investments.py --min-amount 200
"""

import argparse
from pathlib import Path
import pandas as pd

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DEFAULT_MIN_AMOUNT = 150.00

# Substring-based rules to normalize payer/transaction names
NAME_SUBSTRING_RULES = {
    "700001": "BorrowerA",
    "02525": "BorrowerB",
}

# Exact-amount rules for fixed recurring payments
AMOUNT_RULES = {
    574.56: "BorrowerC",
    916.67: "BorrowerD",
}

# ---------------------------------------------------------------------------
# Core Processing Functions
# ---------------------------------------------------------------------------

def load_statement(csv_path: Path) -> pd.DataFrame:
    """
    Load a bank-statement CSV file into a DataFrame and standardize columns.

    Expected CSV structure (no header):
        0: Date
        1: Amount
        2: Star marker (ignored)
        3: Blank/unused
        4: Transaction name/description
    """
    df = pd.read_csv(csv_path, header=None)
    df.columns = ["Date", "Amount", "Star", "Blank", "Name"]
    return df[["Name", "Amount", "Date"]]


def filter_payments(df: pd.DataFrame, min_amount: float) -> pd.DataFrame:
    """
    Filter the DataFrame to only include transactions equal to or above a
    specified minimum amount.
    """
    return df.loc[df["Amount"] >= min_amount].copy()


def normalize_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize 'Name' values using substring rules and amount-based rules.
    """
    # Apply substring rules (e.g., internal reference codes)
    for substring, friendly_name in NAME_SUBSTRING_RULES.items():
        mask = df["Name"].str.contains(substring, na=False)
        df.loc[mask, "Name"] = friendly_name

    # Apply exact-amount rules (useful for fixed recurring payments)
    for amount, friendly_name in AMOUNT_RULES.items():
        df.loc[df["Amount"] == amount, "Name"] = friendly_name

    return df


def sort_payments(df: pd.DataFrame) -> pd.DataFrame:
    """
    Sort the DataFrame by date and amount.
    """
    return df.sort_values(["Date", "Amount"]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# CLI Helpers
# ---------------------------------------------------------------------------

def build_default_paths(month: str) -> tuple[Path, Path]:
    """
    Build default input/output file paths using the provided month name.

    Input:  statement_<month>.csv
    Output: <month>_payments.csv
    """
    month = month.lower()
    input_path = Path(f"statement_{month}.csv")
    output_path = Path(f"{month}_payments.csv")
    return input_path, output_path


def parse_args() -> argparse.Namespace:
    """
    Parse command-line arguments for the script.
    """
    parser = argparse.ArgumentParser(
        description="Parse a bank-statement CSV and export a cleaned payment file."
    )

    parser.add_argument(
        "--month",
        type=str,
        default="august",
        help=(
            "Month used to build default filenames "
            "(statement_<month>.csv -> <month>_payments.csv). "
            "Ignored if --input and --output are provided."
        ),
    )

    parser.add_argument(
        "--input",
        type=Path,
        help="Path to the input CSV file. Optional if --month is used.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        help="Path to the output CSV file. Optional if --month is used.",
    )

    parser.add_argument(
        "--min-amount",
        type=float,
        default=DEFAULT_MIN_AMOUNT,
        help=f"Minimum transaction amount to include (default: {DEFAULT_MIN_AMOUNT}).",
    )

    return parser.parse_args()


# ---------------------------------------------------------------------------
# Main Execution
# ---------------------------------------------------------------------------

def main() -> None:
    args = parse_args()

    # Determine input/output paths
    if args.input is None and args.output is None:
        input_path, output_path = build_default_paths(args.month)
    else:
        input_path = args.input or build_default_paths(args.month)[0]
        output_path = args.output or Path(f"{args.month}_payments.csv")

    # Validate input file
    if not input_path.exists():
        raise FileNotFoundError(f"Input CSV not found: {input_path}")

    # Pipeline
    df = load_statement(input_path)
    df = filter_payments(df, args.min_amount)
    df = normalize_names(df)
    df = sort_payments(df)

    # Export
    df.to_csv(output_path, index=False)
    print(f"Exported {len(df)} transactions to {output_path}")


if __name__ == "__main__":
    main()
