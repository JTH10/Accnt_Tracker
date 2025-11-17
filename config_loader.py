from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple, Any


CONFIG_DEFAULT_PATH = Path("loans_config.json")


def load_loans_config(path: Path | str | None = None) -> dict:
    """
    Load the loans/borrowers config from JSON.

    Returns a plain dict; callers can decide how to interpret it.
    """
    config_path = Path(path) if path is not None else CONFIG_DEFAULT_PATH

    if not config_path.exists():
        raise FileNotFoundError(
            f"Config file not found at {config_path}. "
            "Create loans_config.json or pass --config to investments.py."
        )

    with config_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise ValueError("Config file must contain a JSON object at the top level.")

    return data


def build_match_rules_from_config(
    config: dict,
) -> Tuple[Dict[str, str], Dict[float, str], float]:
    """
    Turn borrower-centric config into the flat dictionaries used by the parser:

    - name_substring_rules: substring -> normalized_name
    - amount_rules: amount -> normalized_name
    - min_amount: default minimum amount filter

    This keeps your existing matching logic intact while making the rules
    fully data-driven.
    """
    borrowers: List[dict] = config.get("borrowers", [])
    if not isinstance(borrowers, list):
        raise ValueError("Config 'borrowers' must be a list.")

    name_substring_rules: Dict[str, str] = {}
    amount_rules: Dict[float, str] = {}

    for borrower in borrowers:
        name = borrower.get("name")
        if not name:
            continue

        # Substring rules
        for sub in borrower.get("match_substrings", []) or []:
            if not isinstance(sub, str):
                continue
            # Last one wins if there is a collision
            name_substring_rules[sub] = name

        # Exact-amount rules
        for amt in borrower.get("match_amounts", []) or []:
            try:
                amount_rules[float(amt)] = name
            except (TypeError, ValueError):
                # Ignore invalid amounts rather than crash
                continue

    min_amount_default = float(config.get("min_amount_default", 150.0))

    return name_substring_rules, amount_rules, min_amount_default


def get_expected_payments_from_config(config: dict) -> dict[str, float]:
    """
    Build a mapping of borrower name -> expected monthly payment amount
    from the config's 'expected_monthly_payment' entries.
    """
    expected: dict[str, float] = {}
    borrowers = config.get("borrowers", []) or []

    for borrower in borrowers:
        name = borrower.get("name")
        if not name:
            continue

        exp = borrower.get("expected_monthly_payment")
        if not isinstance(exp, dict):
            continue

        amount = exp.get("amount")
        try:
            if amount is not None:
                expected[name] = float(amount)
        except (TypeError, ValueError):
            # Ignore bad config values rather than crash
            continue

    return expected

