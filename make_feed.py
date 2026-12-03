"""Generate a product feed with faults you can count.

Everything here is invented. No client data, no real catalogue, no live URLs.
The planted faults are constants at the top so the tests can assert exact numbers
and the README can quote them without drifting.
"""

from __future__ import annotations

import csv
import json
import random

SEED = 7
ROWS = 500

BLANK_GTIN = 200  # 40% of the feed has no GTIN at all
BLANK_TITLE = 55  # 11% has an empty title
BAD_AVAILABILITY = 24  # 4.8% uses a value Google will not accept
BAD_IMAGE_LINK = 18  # 3.6% is http, not https
SALE_ROWS = 120  # sale_price is optional; most rows have none

BRANDS = ["Northmoor", "Halden", "Aldwick", "Brisco", "Tarn", "Corrie"]
ITEMS = ["Jumper", "Overshirt", "Tote", "Mug", "Headtorch", "Flask", "Scarf", "Boot"]
FABRICS = ["Merino", "Waxed", "Canvas", "Wool", "Enamel", "Steel", "Recycled"]
COLOURS = ["Charcoal", "Ochre", "Slate", "Moss", "Sand", "Ink"]

GOOD_AVAILABILITY = ["in_stock", "out_of_stock", "preorder", "backorder"]
BAD_AVAILABILITY_VALUES = ["In Stock", "in stock", "IN_STOCK", "discontinued"]


def gtin(index: int, rng: random.Random) -> str:
    """A syntactically valid GTIN with a leading zero, which is the point.

    Zero-padding to the requested length gives us both a unique code and the
    leading zero that a naive CSV round-trip destroys.
    """
    length = rng.choice([8, 12, 13, 13, 14])
    return f"{1000 + index:0{length}d}"


def build() -> list[dict]:
    rng = random.Random(SEED)
    rows = []

    blank_gtin = set(rng.sample(range(ROWS), BLANK_GTIN))
    blank_title = set(rng.sample(range(ROWS), BLANK_TITLE))
    bad_avail = set(rng.sample(range(ROWS), BAD_AVAILABILITY))
    bad_image = set(rng.sample(range(ROWS), BAD_IMAGE_LINK))
    on_sale = set(rng.sample(range(ROWS), SALE_ROWS))

    for i in range(ROWS):
        sku = f"SKU-{1000 + i}"
        price = round(rng.uniform(5, 120), 2)
        sale = round(price * rng.uniform(0.6, 0.95), 2)

        rows.append(
            {
                "id": sku,
                "title": (
                    ""
                    if i in blank_title
                    else f"{rng.choice(BRANDS)} {rng.choice(FABRICS)} "
                    f"{rng.choice(ITEMS)} — {rng.choice(COLOURS)}"
                ),
                "gtin": "" if i in blank_gtin else gtin(i, rng),
                "price": f"{price:.2f}",
                # Optional field: absent is legitimate, so it must not be scored
                # like a required one.
                "sale_price": f"{sale:.2f}" if i in on_sale and sale < price else "",
                "availability": (
                    rng.choice(BAD_AVAILABILITY_VALUES)
                    if i in bad_avail
                    else rng.choice(GOOD_AVAILABILITY)
                ),
                "image_link": (
                    f"http://images.example.com/{sku.lower()}.jpg"
                    if i in bad_image
                    else f"https://images.example.com/{sku.lower()}.jpg"
                ),
            }
        )

    return rows


def main() -> None:
    rows = build()

    with open("feed.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    manifest = {
        "rows": len(rows),
        "gtin_blank": sum(1 for r in rows if r["gtin"] == ""),
        "title_blank": sum(1 for r in rows if r["title"] == ""),
        "availability_invalid": sum(
            1 for r in rows if r["availability"] not in GOOD_AVAILABILITY
        ),
        "image_link_invalid": sum(
            1 for r in rows if not r["image_link"].startswith("https://")
        ),
        "sale_price_present": sum(1 for r in rows if r["sale_price"] != ""),
    }

    with open("feed.manifest.json", "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)

    print(f"wrote feed.csv — {len(rows)} rows")
    for key, value in manifest.items():
        if key != "rows":
            print(f"  {key:22} {value:>4}   {value / len(rows):6.1%}")


if __name__ == "__main__":
    main()
