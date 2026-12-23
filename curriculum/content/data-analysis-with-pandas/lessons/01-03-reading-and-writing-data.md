---
title: Reading and writing data
module: 1
position: 3
minutes: 35
objectives:
  - Read CSV, Excel, JSON and Parquet
  - Query SQL databases into DataFrames
  - Write results to files
skills: [pandas-data-wrangling]
sources:
  - title: "pandas: IO tools"
    url: https://pandas.pydata.org/docs/user_guide/io.html
  - title: "pandas: read_sql"
    url: https://pandas.pydata.org/docs/reference/api/pandas.read_sql.html
  - title: "Apache Parquet"
    url: https://parquet.apache.org/
---

## Why this matters

Real data arrives in many shapes: CSV exports with semicolons and Russian decimal commas, Excel workbooks with several sheets, JSON from APIs, tables in PostgreSQL. Loading it correctly (right separators, encodings, types and dates) prevents most later problems. A bad load is the most expensive bug in analysis because everything downstream inherits it.

## CSV

```python
import io
import pandas as pd

# A typical export from Russian-locale Excel: semicolons, decimal commas, Windows-1251 text, dates as DD.MM.YYYY
raw = "Дата;Город;Выручка, руб.;Заказов\n01.12.2026;Москва;125 400,50;42\n02.12.2026;Казань;98 120,00;31\n03.12.2026;Москва;;18\n".encode("cp1251")

naive = pd.read_csv(io.BytesIO(raw), encoding="cp1251")
print("naive read: columns =", list(naive.columns)[:2], "... shape", naive.shape)

df = pd.read_csv(
    io.BytesIO(raw), sep=";", decimal=",", thousands=" ", encoding="cp1251",
    parse_dates=["Дата"], dayfirst=True,
)
df = df.rename(columns={"Дата": "date", "Город": "city", "Выручка, руб.": "revenue", "Заказов": "orders"})
print(df, "\n")
print(df.dtypes)
```

```text
naive read: columns = ['Дата;Город;Выручка', ' руб.;Заказов'] ... shape (3, 2)
        date    city   revenue  orders
0 2026-12-01  Москва  125400.5      42
1 2026-12-02  Казань   98120.0      31
2 2026-12-03  Москва       NaN      18 

date       datetime64[us]
city                  str
revenue           float64
orders              int64
dtype: object
```

Key `read_csv` options: `sep`, `decimal`, `thousands`, `encoding` (`utf-8`, `cp1251`), `parse_dates` with `dayfirst` or `date_format`, `dtype` (force types, for example keep postal codes as strings), `usecols`, `na_values` ("—", "n/a"), `skiprows`, and `nrows` for a quick peek at huge files.

## Excel, JSON and Parquet

```python
import io, json
import pandas as pd

# Excel: write and read a workbook with two sheets (needs openpyxl)
buf = io.BytesIO()
with pd.ExcelWriter(buf) as xl:
    pd.DataFrame({"sku": ["A-1", "B-2"], "stock": [12, 0]}).to_excel(xl, sheet_name="Moscow", index=False)
    pd.DataFrame({"sku": ["A-1", "C-3"], "stock": [5, 7]}).to_excel(xl, sheet_name="Kazan", index=False)
sheets = pd.read_excel(io.BytesIO(buf.getvalue()), sheet_name=None)        # dict of all sheets
print({name: len(frame) for name, frame in sheets.items()})
stock = pd.concat(sheets, names=["warehouse", "row"]).reset_index(level=0)
print(stock, "\n")

# JSON from an API: nested records flattened with json_normalize
payload = json.loads('''[{"id": 1, "customer": {"name": "Anna", "city": "Moscow"}, "items": 3},
                         {"id": 2, "customer": {"name": "Ivan", "city": "Kazan"}, "items": 1}]''')
print(pd.json_normalize(payload))
```

```text
{'Moscow': 2, 'Kazan': 2}
    warehouse  sku  stock
row                      
0      Moscow  A-1     12
1      Moscow  B-2      0
0       Kazan  A-1      5
1       Kazan  C-3      7 

   id  items customer.name customer.city
0   1      3          Anna        Moscow
1   2      1          Ivan         Kazan
```

**Parquet** (`df.to_parquet("sales.parquet")`, `pd.read_parquet(...)`, needs the `pyarrow` package) is a compressed, columnar format that stores dtypes: smaller and much faster than CSV and the standard for data pipelines and data lakes. Prefer it for intermediate files.

## SQL databases

```python
import sqlite3
import pandas as pd

con = sqlite3.connect(":memory:")                     # PostgreSQL: create_engine("postgresql+psycopg://...") with SQLAlchemy
con.executescript("""
CREATE TABLE orders(id INTEGER, city TEXT, total REAL, created TEXT);
INSERT INTO orders VALUES (1,'Moscow',1300,'2026-11-02'),(2,'Kazan',15990,'2026-11-02'),(3,'Moscow',4990,'2026-11-03'),(4,'Kazan',3870,'2026-11-07');
""")
q = "SELECT city, COUNT(*) AS orders, SUM(total) AS revenue FROM orders WHERE created >= ? GROUP BY city ORDER BY revenue DESC"
summary = pd.read_sql(q, con, params=("2026-11-02",))
print(summary)

summary.to_sql("city_summary", con, index=False, if_exists="replace")      # write back
print(pd.read_sql("SELECT * FROM city_summary", con).shape)
```

```text
     city  orders  revenue
0   Kazan       2  19860.0
1  Moscow       2   6290.0
(2, 3)
```

Push heavy filtering and aggregation **into the database** (it's built for that) and bring only what you need into pandas. Use **parameters** (`params=`) rather than formatting values into SQL strings (SQL injection, and correct quoting).

## Writing results

`df.to_csv("out.csv", index=False)` (add `encoding="utf-8-sig"` so Excel opens Cyrillic text correctly), `to_excel`, `to_parquet`, `to_json(orient="records")`, `to_sql`. Usually pass `index=False` unless the index carries meaning.

## Common mistakes

- **Wrong separator, decimal or encoding**, producing one giant column or text numbers.
- **Dates parsed month-first** when the data is day-first.
- **Losing leading zeros** in codes (postal codes, phone numbers) by letting pandas parse them as numbers.
- **Pulling whole tables** into pandas instead of filtering in SQL.
- **Writing the index** as an unwanted extra column.

## Try it

You receive `sales.csv` with semicolons, decimal commas, dates like `31.12.2026`, and a `postcode` column such as `050012`. Write the `read_csv` call.

Possible answer: `pd.read_csv("sales.csv", sep=";", decimal=",", parse_dates=["date"], dayfirst=True, dtype={"postcode": "str"}, encoding="utf-8")` (or `cp1251` for older Windows exports), then check `df.dtypes` and `df.head()`.

## Summary

- Read CSV carefully: separators, decimals, thousands, encodings, dates and explicit dtypes.
- Excel sheets, nested JSON (`json_normalize`), Parquet and SQL (`read_sql` with parameters) all load into DataFrames.
- Aggregate in the database when possible, write results with `index=False`, and prefer Parquet for intermediate data.

## Key terms

- **CSV:** Comma- (or semicolon-) separated values text format.
- **Encoding:** How text characters are stored as bytes (UTF-8, CP1251).
- **Parquet:** A columnar, compressed file format that preserves types.
- **json_normalize:** Flattens nested JSON into columns.
- **read_sql:** Runs a SQL query and returns a DataFrame.
