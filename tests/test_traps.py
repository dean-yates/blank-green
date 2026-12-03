"""Each test pins one way the same file can be reported as fine when it is not.

If a future pandas, or a future edit here, quietly fixes one of these, the test
goes red — because the trap is the thing being demonstrated, not a bug to patch.
"""

from __future__ import annotations

import json

from checks import evaluate, present
from loaders import load_default, load_strings, load_strings_keep_blank
from rules import RULES

GTIN_RULE = RULES[0]
TITLE_RULE = RULES[1]
SALE_RULE = RULES[3]

MANIFEST = json.loads(open("feed.manifest.json", encoding="utf-8").read())


def test_null_denominator_makes_an_empty_field_look_perfect() -> None:
    result = evaluate(load_strings("feed.csv"), GTIN_RULE)

    assert result.valid_of_present == 1.0  # every GTIN that exists is valid
    assert result.coverage == 0.6  # but only 60% of the catalogue has one
    assert result.rows - result.present == MANIFEST["gtin_blank"]


def test_empty_string_passes_a_notna_completeness_check() -> None:
    df = load_strings_keep_blank("feed.csv")
    blank = MANIFEST["title_blank"]

    assert df["title"].notna().mean() == 1.0  # the lie
    assert present(df["title"]).mean() == (df.shape[0] - blank) / df.shape[0]


def test_naive_read_invents_failures_that_are_not_in_the_file() -> None:
    naive = evaluate(load_default("feed.csv"), GTIN_RULE)

    assert "float" in naive.loaded_as  # a numeric guess, not text
    assert naive.valid_of_present == 0.0  # every GTIN broken by the reader
    assert naive.present == evaluate(load_strings("feed.csv"), GTIN_RULE).present


def test_a_missing_optional_field_is_not_a_failure() -> None:
    df = load_strings_keep_blank("feed.csv")
    result = evaluate(df, SALE_RULE)

    assert result.coverage is None  # absence is legitimate, so no coverage figure
    assert result.valid_of_present == 1.0
    assert result.present == MANIFEST["sale_price_present"]


def test_report_matches_the_numbers_the_feed_was_built_with() -> None:
    df = load_strings_keep_blank("feed.csv")
    by_field = {r.field: r for r in (evaluate(df, rule) for rule in RULES)}

    assert by_field["availability"].failed == MANIFEST["availability_invalid"]
    assert by_field["image_link"].failed == MANIFEST["image_link_invalid"]
    assert by_field["price"].coverage == 1.0
