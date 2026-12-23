---
title: Duplicates and inconsistent values
module: 3
position: 2
minutes: 35
objectives:
  - Find and remove duplicates
  - Standardise text and categories
  - Fix types and parse numbers
skills: [data-cleaning-validation]
sources:
  - title: "pandas: DataFrame.duplicated"
    url: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html
  - title: "pandas: to_numeric"
    url: https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html
  - title: "pandas: to_datetime"
    url: https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html
---

## Why this matters

"Moscow", "moscow ", "Москва" and "MSK" are one city to a person and four to a computer. The same order exported twice doubles revenue. Prices like "1 290 ₽" can't be summed. Cleaning these inconsistencies is a large part of real analysis work, and doing it with explicit, repeatable rules is what makes results trustworthy.

## Duplicates

```python
import pandas as pd
pd.set_option("display.width", 120, "display.max_columns", 20)

orders = pd.DataFrame({
    "order_id": [501, 502, 502, 503, 504, 505, 505],
    "email": ["anna@mail.ru", "ivan@example.com", "ivan@example.com", "LEILA@yandex.ru ", "anna@mail.ru", "timur@example.com", "timur@example.com"],
    "total": [1300, 4990, 4990, 2100, 980, 7800, 7900],
    "updated": pd.to_datetime(["2026-12-01 10:00", "2026-12-01 11:00", "2026-12-01 11:00", "2026-12-02 09:00",
                               "2026-12-02 12:00", "2026-12-03 08:00", "2026-12-03 09:30"]),
})
print("exact duplicate rows:", orders.duplicated().sum())
print("duplicate order_ids:", orders.duplicated("order_id").sum(), "->", orders.loc[orders.duplicated("order_id", keep=False), ["order_id", "total", "updated"]].to_dict("records"))

latest = orders.sort_values("updated").drop_duplicates("order_id", keep="last")      # keep the most recent version
print("\nafter de-duplication:", len(orders), "->", len(latest), "rows; total revenue", orders["total"].sum(), "->", latest["total"].sum())
```

```text
exact duplicate rows: 1
duplicate order_ids: 2 -> [{'order_id': 502, 'total': 4990, 'updated': Timestamp('2026-12-01 11:00:00')}, {'order_id': 502, 'total': 4990, 'updated': Timestamp('2026-12-01 11:00:00')}, {'order_id': 505, 'total': 7800, 'updated': Timestamp('2026-12-03 08:00:00')}, {'order_id': 505, 'total': 7900, 'updated': Timestamp('2026-12-03 09:30:00')}]

after de-duplication: 7 -> 5 rows; total revenue 30060 -> 17270
```

Decide what a duplicate **is** (same key? same everything?) and which version to keep (latest update, most complete). Always check whether duplicate keys have **different** values (order 505 changed its total): that may be a correction, not a copy.

## Standardising text and categories

```python
import pandas as pd

cities = pd.Series(["Moscow", "moscow ", "МОСКВА", "Msk", "Saint Petersburg", "St. Petersburg", "SPb", "Kazan", "Kazan'", None])
normalised = cities.str.strip().str.lower().str.replace(r"[.'’]", "", regex=True)
aliases = {"moscow": "Moscow", "москва": "Moscow", "msk": "Moscow",
           "saint petersburg": "Saint Petersburg", "st petersburg": "Saint Petersburg", "spb": "Saint Petersburg",
           "kazan": "Kazan"}
clean = normalised.map(aliases)
print(pd.DataFrame({"raw": cities, "clean": clean}).to_string(index=False))
print("\nunmapped values to review:", sorted(set(normalised[clean.isna() & cities.notna()])))
print(clean.value_counts().to_dict())
```

```text
             raw            clean
          Moscow           Moscow
         moscow            Moscow
          МОСКВА           Moscow
             Msk           Moscow
Saint Petersburg Saint Petersburg
  St. Petersburg Saint Petersburg
             SPb Saint Petersburg
           Kazan            Kazan
          Kazan'            Kazan
             NaN              NaN

unmapped values to review: []
{'Moscow': 4, 'Saint Petersburg': 3, 'Kazan': 2}
```

Steps: trim spaces, unify case, remove punctuation, then map known variants to canonical values, and **list what didn't map** for review. For many variants, fuzzy matching libraries (rapidfuzz) suggest candidates, but a human should confirm the mapping table, which then becomes part of the pipeline.

## Fixing types and numbers

```python
import pandas as pd

raw = pd.DataFrame({
    "price": ["1 290 ₽", "990", "2 490,50 ₽", "free", "1.5k", None],
    "date": ["01.12.2026", "2026-12-02", "03/12/2026", "yesterday", "04.12.2026", None],
    "phone": ["+7 (912) 345-67-89", "89123456789", "912-345-67-89", "", "+7 912 3456789", None],
})
price_txt = (raw["price"].str.replace("₽", "", regex=False).str.replace(r"\s", "", regex=True).str.replace(",", ".", regex=False))
raw["price_num"] = pd.to_numeric(price_txt, errors="coerce")                   # unparseable -> NaN, not a crash
raw["date_parsed"] = pd.to_datetime(raw["date"], format="mixed", dayfirst=True, errors="coerce")
digits = raw["phone"].str.replace(r"\D", "", regex=True)
raw["phone_e164"] = ("+7" + digits.str[-10:]).where(digits.str.len() >= 10)
print(raw.to_string(index=False))
print("\nprices that failed to parse:", raw.loc[raw["price_num"].isna() & raw["price"].notna(), "price"].tolist())
```

```text
     price       date              phone  price_num date_parsed   phone_e164
   1 290 ₽ 01.12.2026 +7 (912) 345-67-89     1290.0  2026-12-01 +79123456789
       990 2026-12-02        89123456789      990.0  2026-02-12 +79123456789
2 490,50 ₽ 03/12/2026      912-345-67-89     2490.5  2026-12-03 +79123456789
      free  yesterday                           NaN         NaT          NaN
      1.5k 04.12.2026     +7 912 3456789        NaN  2026-12-04 +79123456789
       NaN        NaN                NaN        NaN         NaT          NaN

prices that failed to parse: ['free', '1.5k']
```

`errors="coerce"` turns bad values into missing ones **so you can find them**; never let it silently hide problems: always list and review what failed ("free" may mean 0, "1.5k" means 1500, "yesterday" needs the export date). Mixed date formats are risky, and the output shows it: with `dayfirst=True`, the ISO date "2026-12-02" was read as **12 February** (2026-02-12), and "03/12/2026" could mean 3 December or 12 March depending on the source. Agree on each source's format and parse with an explicit `format` (for example `format="%d.%m.%Y"`), handling each format separately if a column mixes them.

## Common mistakes

- **Removing duplicates without defining the key** or checking differing values.
- **Fixing spelling by hand** in Excel instead of a mapping table in code.
- **`errors="coerce"` without reviewing** what became missing.
- **Ambiguous date formats** parsed silently.
- **Phone numbers and codes as numbers**, losing leading zeros and "+".

## Try it

A product table has SKUs like "AB-001", "ab001", " AB 001 " referring to the same product. Write the normalisation.

Possible answer: `df["sku_norm"] = df["sku"].str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)` giving "AB001" for all three, then check for collisions with `df.groupby("sku_norm")["product_name"].nunique() > 1` to catch different products that normalise to the same code.

## Summary

- Define duplicates by key, inspect differing versions, and keep the right one (latest, most complete).
- Standardise text with trimming, case, punctuation removal and a reviewed mapping table; report unmapped values.
- Parse numbers, dates and codes explicitly with `to_numeric`/`to_datetime` and review everything that failed to parse.

## Key terms

- **Duplicate:** A repeated record by full row or by key.
- **Canonical value:** The agreed standard form of a value.
- **Mapping table:** A reviewed list translating variants to canonical values.
- **Coercion:** Converting invalid values to missing instead of raising errors.
- **E.164:** The international phone number format (+79123456789).
