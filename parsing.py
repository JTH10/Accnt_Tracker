from pathlib import Path
import pandas as pd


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


def sort_payments(df: pd.DataFrame) -> pd.DataFrame:
    """
    Sort the DataFrame by date and amount.
    """
    return df.sort_values(["Date", "Amount"]).reset_index(drop=True)
