import pandas as pd


def normalize_names(
    df: pd.DataFrame,
    name_substring_rules: dict[str, str],
    amount_rules: dict[float, str],
) -> pd.DataFrame:
    """
    Normalize 'Name' values using substring rules and amount-based rules.
    """
    # Apply substring rules (e.g., internal reference codes)
    for substring, friendly_name in name_substring_rules.items():
        mask = df["Name"].str.contains(substring, na=False)
        df.loc[mask, "Name"] = friendly_name

    # Apply exact-amount rules (useful for fixed recurring payments)
    for amount, friendly_name in amount_rules.items():
        df.loc[df["Amount"] == amount, "Name"] = friendly_name

    return df
