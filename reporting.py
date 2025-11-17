import pandas as pd

RESET = "\033[0m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
CYAN = "\033[96m"


def build_borrower_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Build a summary table aggregated by normalized 'Name':
    - total amount per borrower
    - number of payments per borrower
    """
    if df.empty:
        return pd.DataFrame(columns=["Name", "TotalAmount", "PaymentCount"])

    summary = (
        df.groupby("Name", as_index=False)
        .agg(
            TotalAmount=("Amount", "sum"),
            PaymentCount=("Amount", "count"),
        )
        .sort_values("TotalAmount", ascending=False)
        .reset_index(drop=True)
    )

    return summary


def build_payment_alerts(
    summary_df: pd.DataFrame,
    expected_payments: dict[str, float],
) -> pd.DataFrame:
    """
    Compare expected monthly payments from config with actual totals
    from the summary DataFrame and classify each borrower as:

    - OK:      actual >= expected
    - SHORT:   0 < actual < expected
    - MISSING: actual == 0
    """
    rows = []

    actual_by_name = {}
    if not summary_df.empty:
        actual_by_name = dict(zip(summary_df["Name"], summary_df["TotalAmount"]))

    for name, expected_amount in expected_payments.items():
        actual_amount = float(actual_by_name.get(name, 0.0))
        variance = round(actual_amount - expected_amount, 2)

        if actual_amount == 0:
            status = "MISSING"
        elif actual_amount + 0.01 < expected_amount:
            status = "SHORT"
        else:
            status = "OK"

        rows.append(
            {
                "Name": name,
                "ExpectedAmount": expected_amount,
                "ActualAmount": actual_amount,
                "Variance": variance,
                "Status": status,
            }
        )

    return pd.DataFrame(
        rows,
        columns=["Name", "ExpectedAmount", "ActualAmount", "Variance", "Status"],
    )


def print_alerts_to_console(alerts_df: pd.DataFrame) -> None:
    """
    Pretty-print borrower payment status with simple colors.
    """
    if alerts_df.empty:
        print("No expected payments configured; no alerts to display.")
        return

    print("\nBorrower Payment Status:")
    for _, row in alerts_df.iterrows():
        name = row["Name"]
        status = row["Status"]
        expected = row["ExpectedAmount"]
        actual = row["ActualAmount"]
        variance = row["Variance"]

        if status == "OK":
            color = GREEN
            icon = "✓"
        elif status == "SHORT":
            color = YELLOW
            icon = "!"
        else:  # MISSING
            color = RED
            icon = "✗"

        variance_str = f"${variance:,.2f}"

        # IMPORTANT: RESET at the *end* of the line
        line = (
            f"  {color}{icon} {name}: {status}"
            f" (expected ${expected:,.2f}, actual ${actual:,.2f}, variance {variance_str})"
            f"{RESET}"
        )

        print(line)



def print_portfolio_totals(
    summary_df: pd.DataFrame,
    alerts_df: pd.DataFrame | None,
    expected_payments: dict[str, float],
) -> None:
    """
    Print a high-level monthly portfolio overview:
    - Total payments received
    - How many expected borrowers paid
    - Completion percentage
    """
    total_received = float(summary_df["TotalAmount"].sum()) if not summary_df.empty else 0.0

    total_expected_borrowers = len(expected_payments)
    paid_expected_borrowers = None

    if alerts_df is not None and not alerts_df.empty:
        paid_expected_borrowers = int((alerts_df["Status"] != "MISSING").sum())
    elif total_expected_borrowers > 0:
        paid_expected_borrowers = sum(
            1 for name in expected_payments if name in summary_df["Name"].values
        )

    print("\nPortfolio Summary:")
    print(f"  {CYAN}Total payments received: ${total_received:,.2f}{RESET}")

    if total_expected_borrowers > 0 and paid_expected_borrowers is not None:
        completion = (paid_expected_borrowers / total_expected_borrowers) * 100
        print(
            f"  Borrowers who paid (with expectations): "
            f"{paid_expected_borrowers}/{total_expected_borrowers} "
            f"({completion:.1f}%)"
        )
    elif total_expected_borrowers == 0:
        print("  No expected payments configured; portfolio completion not calculated.")
