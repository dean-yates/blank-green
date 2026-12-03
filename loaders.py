"""Three ways to read the same file. They disagree by 40 percentage points."""

from __future__ import annotations

import pandas as pd


def load_default(path: str) -> pd.DataFrame:
    """What you get from `pd.read_csv(path)`. Let pandas guess the types."""
    return pd.read_csv(path)


def load_strings(path: str) -> pd.DataFrame:
    """Read every field as text, but let pandas still treat empty as missing."""
    return pd.read_csv(path, dtype=str)


def load_strings_keep_blank(path: str) -> pd.DataFrame:
    """Read as text and keep `""` as a value, as an API or Sheet export would."""
    return pd.read_csv(path, dtype=str, keep_default_na=False)
