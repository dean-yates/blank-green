"""Field-level quality built on one rule: never publish a number absence can raise.

A validity rate is computed over rows that have a value. Remove values and the
rate climbs. That is not a bug in any one tool; it is what a conditional
percentage means. So this module reports two numbers and privileges the second:

    valid_of_present  what most tools print        (conditional — gameable)
    coverage          present AND valid / all rows (absolute — not gameable)

Everything here treats a field as text. A GTIN is text that happens to be digits.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import pandas as pd

Validator = Callable[[pd.DataFrame], pd.Series]

# Values a person would read as "nothing here". Empty string is the big one:
# it survives almost every CSV, JSON and spreadsheet export.
MISSING_TOKENS = ("", "n/a", "na", "none", "null", "-")


def as_text(s: pd.Series) -> pd.Series:
    """Coerce to text, with missing values as empty strings, never as NaN."""
    return s.astype("string").fillna("")


def present(s: pd.Series) -> pd.Series:
    """True where the field carries a value a person would call a value."""
    return ~as_text(s).str.strip().str.lower().isin(MISSING_TOKENS)


@dataclass(frozen=True)
class Rule:
    field: str
    test: Validator
    # Optional fields may be absent. Absence then costs nothing and coverage
    # would be meaningless, so it is not reported for them.
    optional: bool = False


@dataclass(frozen=True)
class Result:
    field: str
    loaded_as: str
    rows: int
    present: int
    valid_of_present: float
    coverage: float | None
    failed: int
    examples: list[str]

    @property
    def present_pct(self) -> float:
        return self.present / self.rows


def evaluate(df: pd.DataFrame, rule: Rule, key: str = "id") -> Result:
    has_value = present(df[rule.field])
    is_valid = pd.Series(rule.test(df), index=df.index).fillna(False).astype(bool)

    wrong_value = (has_value & ~is_valid).astype(bool)
    ok = (has_value & is_valid).astype(bool)

    n_present = int(has_value.sum())
    valid_of_present = float(is_valid[has_value].mean()) if n_present else float("nan")
    coverage = None if rule.optional else ok.sum() / len(df)

    examples = df.loc[wrong_value, key].head(3).tolist() if key in df.columns else []

    return Result(
        field=rule.field,
        loaded_as=str(df[rule.field].dtype),
        rows=len(df),
        present=n_present,
        valid_of_present=valid_of_present,
        coverage=coverage,
        failed=int((~ok).sum()) if not rule.optional else int(wrong_value.sum()),
        examples=examples,
    )


def report(df: pd.DataFrame, rules: list[Rule], key: str = "id") -> pd.DataFrame:
    results = [evaluate(df, rule, key) for rule in rules]
    return pd.DataFrame(
        [
            {
                "field": r.field,
                "loaded as": r.loaded_as,
                "present": r.present_pct,
                "valid of present": r.valid_of_present,
                "coverage": r.coverage,
                "failed rows": r.failed,
            }
            for r in results
        ]
    )


def show(table: pd.DataFrame) -> None:
    """Print a report as percentages, with an em dash where a rate means nothing."""
    view = table.copy()
    for col in ("present", "valid of present", "coverage"):
        view[col] = view[col].map(
            lambda v: "—" if v is None or pd.isna(v) else f"{v:.1%}"
        )
    print(view.to_string(index=False))
