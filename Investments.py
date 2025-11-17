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

from config_loader import (
    load_loans_config,
    build_match_rules_from_config,
    get_expected_payments_from_config,
)

from parsing import load_statement, filter_payments, sort_payments
from matching import normalize_names
from reporting import (
    build_borrower_summary,
    build_payment_alerts,
    print_alerts_to_console,
    print_portfolio_totals,
)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# These will be populated at runtime from config.
NAME_SUBSTRING_RULES = {}
AMOUNT_RULES = {}
MIN_AMOUNT_DEFAULT = 150.0
EXPECTED_PAYMENTS = {}  # borrower_name -> expected monthly amount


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
    parser = argparse.ArgumentParser(description="Bank Statement Transaction Parser")

    parser.add_argument(
        "--month",
        default="august",
        help="Month name used for default file naming (statement_<month>.csv).",
    )
    parser.add_argument(
        "--input",
        help="Explicit input CSV path (overrides --month).",
    )
    parser.add_argument(
        "--output",
        help="Explicit output CSV path.",
    )
    parser.add_argument(
        "--min-amount",
        type=float,
        help="Minimum amount filter. Overrides the config default if provided.",
    )
    parser.add_argument(
        "--config",
        type=str,
        default="loans_config.json",
        help="Path to JSON config with borrower rules (default: loans_config.json).",
    )
    parser.add_argument(
        "--summary-output",
        type=str,
        help=(
            "Optional path for a borrower summary CSV. "
            "If omitted, a default '<stem>_summary.csv' is used "
            "next to the main output."
        ),
    )
    parser.add_argument(
        "--alerts-output",
        type=str,
        help=(
            "Optional path for a borrower alerts CSV comparing expected vs actual. "
            "If omitted, a default '<stem>_alerts.csv' is used next to the main output."
        ),
    )



    return parser.parse_args()



# ---------------------------------------------------------------------------
# Main Execution
# ---------------------------------------------------------------------------

def main() -> None:
    global NAME_SUBSTRING_RULES, AMOUNT_RULES, MIN_AMOUNT_DEFAULT, EXPECTED_PAYMENTS

    args = parse_args()
    print(f"Using config: {args.config}")

    # 1) Load config
    print("Loading config...")
    config = load_loans_config(args.config)

    # 2) Turn borrower-centric config into flat rules
    print("Building borrower match rules from config...")
    name_rules, amount_rules, config_min_amount = build_match_rules_from_config(config)

    NAME_SUBSTRING_RULES = name_rules
    AMOUNT_RULES = amount_rules
    MIN_AMOUNT_DEFAULT = config_min_amount
    EXPECTED_PAYMENTS = get_expected_payments_from_config(config)

    # 3) Determine actual min_amount (CLI overrides config, which overrides hard default)
    if args.min_amount is not None:
        min_amount = args.min_amount
    else:
        min_amount = MIN_AMOUNT_DEFAULT

    # Determine input/output paths
    if args.input is None and args.output is None:
        input_path, output_path = build_default_paths(args.month)
    else:
        default_input, default_output = build_default_paths(args.month)
        input_path = Path(args.input) if args.input else default_input
        output_path = Path(args.output) if args.output else default_output

    # Determine summary output path
    if args.summary_output:
        summary_output_path = Path(args.summary_output)
    else:
        summary_output_path = output_path.with_name(
            f"{output_path.stem}_summary{output_path.suffix}"
        )

    # Determine alerts output path
    if args.alerts_output:
        alerts_output_path = Path(args.alerts_output)
    else:
        alerts_output_path = output_path.with_name(
            f"{output_path.stem}_alerts{output_path.suffix}"
        )


    # Validate input file
    if not input_path.exists():
        raise FileNotFoundError(f"Input CSV not found: {input_path}")


    # Pipeline
    print(f"Reading input CSV: {input_path}")
    df = load_statement(input_path)

    print(f"Filtering payments with min_amount >= {min_amount}...")
    df = filter_payments(df, min_amount)

    print("Normalizing borrower names...")
    df = normalize_names(df, NAME_SUBSTRING_RULES, AMOUNT_RULES)

    print("Sorting payments...")
    df = sort_payments(df)

    # Export detailed payments
    df.to_csv(output_path, index=False)

    # Build and export borrower summary
    summary_df = build_borrower_summary(df)
    summary_df.to_csv(summary_output_path, index=False)

    alerts_df = None
    if EXPECTED_PAYMENTS:
        alerts_df = build_payment_alerts(summary_df, EXPECTED_PAYMENTS)
        formatted_alerts_df = alerts_df.copy()
        formatted_alerts_df["ExpectedAmount"] = formatted_alerts_df["ExpectedAmount"].map(lambda x: f"${x:,.2f}")
        formatted_alerts_df["ActualAmount"] = formatted_alerts_df["ActualAmount"].map(lambda x: f"${x:,.2f}")
        formatted_alerts_df["Variance"] = formatted_alerts_df["Variance"].map(lambda x: f"${x:,.2f}")

        formatted_alerts_df.to_csv(alerts_output_path, index=False)

        print(f"Exported borrower alerts to {alerts_output_path}")
        print_alerts_to_console(alerts_df)

    print(f"Exported {len(df)} transactions to {output_path}")
    print(f"Exported borrower summary to {summary_output_path}")

    # Portfolio totals
    print_portfolio_totals(summary_df, alerts_df, EXPECTED_PAYMENTS)



if __name__ == "__main__":
    main()
