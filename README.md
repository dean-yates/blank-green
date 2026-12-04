# blank-green

A 500-row product feed whose GTIN check passes **100%** of the rows it looks at, and
the short check that shows why that number is worthless.

```
gtin valid, of rows that have one   100.0%   ← what a validator prints
gtin valid, of every row             60.0%   ← what a buyer experiences
```

Two hundred rows have no GTIN at all. They are not failures. They are *absent*, and
absence is exactly what a conditional percentage protects itself from.

## Run it

```bash
make setup
make demo
make test
```

No data needed — `make demo` writes the feed first. Python 3 and pandas; pytest for
the tests.

## The rule

> A validity rate is computed over rows that *have* a value. Delete values and the
> rate rises. So never put one on a dashboard.

The only field-level figure that survives contact with missing data is **coverage**:

```
coverage = rows both present and valid / all rows
```

It cannot be raised by removing data. Everything else — "valid of present", per-check
pass rates, whatever your tool calls it — is diagnostic detail for whoever is fixing
the feed, not a headline for whoever is buying from it.

## Three ways the same file lies

### 1. The null denominator

`gtin` holds 300 valid codes and 200 blanks. A regex check reports **100%**. Not
because the check is wrong, but because the denominator is the 300 rows that had
something to check.

Fix: report coverage beside every validity rate, and never without it.

### 2. An empty string is not a value

`title` has 55 empty strings. Ask `notna()` and they count as content — **100%
complete**. Ask `present()` and they don't — **89%**.

Empty strings survive CSV exports, spreadsheet saves and JSON APIs where a null would
not. Missing is a property of the value, not of the dtype.

Fix: one definition of missing, used everywhere. Here it is `MISSING_TOKENS` in
`checks.py`: `""`, `"n/a"`, `"na"`, `"none"`, `"null"`, `"-"`.

### 3. The loader decides the answer

Read the same file with `pd.read_csv(path)` and the GTIN column arrives as `float64`:

```
as written    ['000000001000', '00001001', '00001003']
as reloaded   [1000.0, 1001.0, 1003.0]
```

Leading zeros gone, `.0` appended. Every one of the 300 clean codes now fails the
regex that passed a moment ago, and the report says **0% valid** about data that
never changed.

Fix: `pd.read_csv(path, dtype=str)`. Identifiers are text. A GTIN that parses as a
number is a GTIN you have already corrupted.

## What the report looks like when it is honest

```
       field loaded as present valid of present coverage  failed rows
        gtin       str   60.0%           100.0%    60.0%          200
       title       str   89.0%           100.0%    89.0%           55
       price       str  100.0%           100.0%   100.0%            0
  sale_price       str   24.0%           100.0%        —            0
availability       str  100.0%            95.2%    95.2%           24
  image_link       str  100.0%            96.4%    96.4%           18
```

`sale_price` shows no coverage on purpose: a product need not be on sale, so absence
there costs nothing. Marking a field optional is a decision you have to make
explicitly — the alternative is a report that punishes correct data.

## Where this bites

If you've been on the wrong end of one of these, this is why:

- Everything is green, and the feed is still disapproved.
- The import says it worked, and the numbers don't add up afterwards.
- A completeness column reads 100% over a field with nothing in it.
- Someone asks whether the feed is any good, and nobody can give a straight answer.

## Same trap, other tools

The mechanism is not a pandas quirk. It is what a conditional percentage means.

- **dbt** — `not_null` is a separate test from `accepted_values`. The value test
  groups the column, counts the rows per value, then reports the values outside your
  list. A NULL is outside the list too, but `NULL not in (...)` evaluates to NULL
  rather than true, so the null group is quietly dropped. A column that is 40% empty
  passes its value test.
- **Great Expectations** — value expectations skip nulls; `expect_column_values_to_not_be_null`
  is a second, separate expectation that you have to remember to add.
- **pandera** — `nullable` on the `Column` is a separate declaration from its `Check`s,
  and a check ignores nulls by default (`ignore_na=True`). A nullable column can pass
  every value check while empty.
- **Anything else** — find its null policy before you trust its percentage. The
  question is always "out of what?".

## Limits

- **pandas only.** No Spark, no SQL. The idea ports; the code does not.
- **Length and digits only.** Real GTINs carry a check digit. This rule does not
  validate it, so `000000001000` passes although it is not a real product code.
- **Synthetic data.** Every product, brand and URL here is invented. No client
  catalogue, no live links, nothing scraped.
- **One file, one shape.** Merchant Center–flavoured, because that is what prompted
  it. The checks are ordinary field checks; the point is the denominator.

## Where this came from

`gchq/gchq-data-quality` skips nulls when computing a validity rate — deliberately,
and unit-tested. Reading its output on a feed is what made the denominator visible.
This repo is not affiliated with GCHQ and is not a critique of that package; it is
the short check that stopped me trusting a green cell.

MIT.
