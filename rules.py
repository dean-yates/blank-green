"""What we expect of each field, in Google Merchant Center shape."""

from __future__ import annotations

import pandas as pd

from checks import Rule, as_text

# GTIN lengths in use: 8 (EAN-8), 12 (UPC-A), 13 (EAN-13), 14 (GTIN-14).
# Note `\d{12,14}` — a quantifier takes at most two numbers. `\d{12,13,14}` is
# not a quantifier at all; Python silently treats it as literal text.
GTIN = r"\d{8}|\d{12,14}"

AVAILABILITY = {"in_stock", "out_of_stock", "preorder", "backorder"}


def money(s: pd.Series) -> pd.Series:
    """£1,299.00, 1299, 1299.00 → 1299.0. Garbage → NaN."""
    return pd.to_numeric(
        as_text(s).str.replace(r"[^0-9.]", "", regex=True), errors="coerce"
    )


RULES = [
    Rule("gtin", lambda d: as_text(d["gtin"]).str.fullmatch(GTIN)),
    Rule("title", lambda d: as_text(d["title"]).str.len() >= 3),
    Rule("price", lambda d: money(d["price"]) > 0),
    Rule(
        "sale_price",
        lambda d: (money(d["sale_price"]) > 0)
        & (money(d["sale_price"]) < money(d["price"])),
        optional=True,  # a product need not be on sale
    ),
    Rule("availability", lambda d: as_text(d["availability"]).isin(AVAILABILITY)),
    Rule("image_link", lambda d: as_text(d["image_link"]).str.startswith("https://")),
]
