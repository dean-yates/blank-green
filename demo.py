"""One feed. Three loaders. Four numbers that disagree about whether it is any good.

    make demo
"""

from __future__ import annotations

import pandas as pd

from checks import evaluate, present, report, show
from loaders import load_default, load_strings, load_strings_keep_blank
from rules import RULES

FEED = "feed.csv"
GTIN_RULE = RULES[0]
TITLE_RULE = RULES[1]


def heading(text: str) -> None:
    print(f"\n{text}")
    print("-" * len(text))


def main() -> None:
    strings = load_strings(FEED)
    keep_blank = load_strings_keep_blank(FEED)
    default = load_default(FEED)

    heading("1. The validity rate rises as data disappears")
    gtin = evaluate(strings, GTIN_RULE)
    print(f"gtin valid, of rows that have one   {gtin.valid_of_present:6.1%}   what a validator prints")
    print(f"gtin valid, of every row            {gtin.coverage:6.1%}   what a buyer experiences")
    print(f"{gtin.rows - gtin.present} rows have no GTIN. They are not failures, they are absent —")
    print("and absence is what the first number is silently protected from.")

    heading("2. An empty string is not a value")
    print(f"title present, asking notna()       {keep_blank['title'].notna().mean():6.1%}   blanks counted as content")
    print(f"title present, asking present()     {present(keep_blank['title']).mean():6.1%}   blanks counted as blanks")
    print("Same frame, same file. Only the question changed.")

    heading("3. The loader decides the answer")
    print(f"gtin arrived as {evaluate(default, GTIN_RULE).loaded_as}")
    print(f"  as written   {strings['gtin'].dropna().head(3).tolist()}")
    print(f"  as reloaded  {default['gtin'].dropna().head(3).tolist()}")
    print(f"gtin valid, of present              {evaluate(default, GTIN_RULE).valid_of_present:6.1%}   the data never changed")
    print("Leading zero gone, .0 appended, and a clean record now looks broken.")

    heading("4. Same file, three loaders")
    verdicts = []
    for label, frame in [
        ("read_csv()", default),
        ("dtype=str", strings),
        ("dtype=str, keep blanks", keep_blank),
    ]:
        g, t = evaluate(frame, GTIN_RULE), evaluate(frame, TITLE_RULE)
        verdicts.append(
            {
                "loader": label,
                "gtin valid of present": g.valid_of_present,
                "gtin coverage": g.coverage,
                "title present": t.present_pct,
            }
        )
    table = pd.DataFrame(verdicts)
    for col in table.columns[1:]:
        table[col] = table[col].map(lambda v: f"{v:.1%}")
    print(table.to_string(index=False))

    heading("5. The only number worth putting on a dashboard")
    show(report(keep_blank, RULES))
    print("\ncoverage = present and valid, over every row. It cannot be raised by")
    print("deleting values, so it is the one field-level figure that stays honest.")


if __name__ == "__main__":
    main()
