---
title: Sorting and ranking
module: 2
position: 3
minutes: 25
objectives:
  - Sort by one or more columns
  - Rank and find top values
  - Work with the index
skills: [pandas-data-wrangling]
sources:
  - title: "pandas: DataFrame.sort_values"
    url: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html
  - title: "pandas: DataFrame.rank"
    url: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.rank.html
  - title: "pandas: DataFrame.nlargest"
    url: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.nlargest.html
---

## Why this matters

"Top 10 products", "worst-performing stores", "students in order of score, ties broken by time" — ranking questions are everywhere in reporting. pandas makes them one-liners, as long as you control sort order, ties and missing values.

## Sorting

```python
import pandas as pd

results = pd.DataFrame({
    "student": ["Anna", "Ivan", "Leila", "Timur", "Olga", "Dmitry", "Zarina"],
    "group": ["IT-21", "IT-21", "IT-22", "IT-22", "IT-21", "IT-22", "IT-21"],
    "score": [87, 72, 91, None, 87, 91, 65],
    "minutes": [41, 55, 38, 60, 35, 44, 50],
})

print(results.sort_values("score", ascending=False))                       # missing values go last by default
print("\nscore desc, then faster first:\n",
      results.sort_values(["score", "minutes"], ascending=[False, True], na_position="last")[["student", "score", "minutes"]].head(4))
print("\ntop 3 by score:", results.nlargest(3, "score")["student"].tolist())
print("fastest 2 by minutes:", results.nsmallest(2, "minutes")["student"].tolist())
```

```text
  student  group  score  minutes
5  Dmitry  IT-22   91.0       44
2   Leila  IT-22   91.0       38
4    Olga  IT-21   87.0       35
0    Anna  IT-21   87.0       41
1    Ivan  IT-21   72.0       55
6  Zarina  IT-21   65.0       50
3   Timur  IT-22    NaN       60

score desc, then faster first:
   student  score  minutes
2   Leila   91.0       38
5  Dmitry   91.0       44
4    Olga   87.0       35
0    Anna   87.0       41

top 3 by score: ['Leila', 'Dmitry', 'Anna']
fastest 2 by minutes: ['Olga', 'Leila']
```

## Ranking

`rank` assigns positions; the `method` decides ties:

```python
import pandas as pd

scores = pd.DataFrame({"student": ["Anna", "Ivan", "Leila", "Olga", "Dmitry", "Zarina"], "group": ["A", "A", "B", "A", "B", "A"],
                       "score": [87, 72, 91, 87, 91, 65]})
for method in ["average", "min", "dense", "first"]:
    scores[method] = scores["score"].rank(ascending=False, method=method)
print(scores, "\n")

scores["rank_in_group"] = scores.groupby("group")["score"].rank(ascending=False, method="min").astype(int)
scores["pct"] = scores["score"].rank(pct=True).round(2)        # percentile rank
print(scores[["student", "group", "score", "rank_in_group", "pct"]].sort_values(["group", "rank_in_group"]))
```

```text
  student group  score  average  min  dense  first
0    Anna     A     87      3.5  3.0    2.0    3.0
1    Ivan     A     72      5.0  5.0    3.0    5.0
2   Leila     B     91      1.5  1.0    1.0    1.0
3    Olga     A     87      3.5  3.0    2.0    4.0
4  Dmitry     B     91      1.5  1.0    1.0    2.0
5  Zarina     A     65      6.0  6.0    4.0    6.0 

  student group  score  rank_in_group   pct
0    Anna     A     87              1  0.58
3    Olga     A     87              1  0.58
1    Ivan     A     72              3  0.33
5  Zarina     A     65              4  0.17
2   Leila     B     91              1  0.92
4  Dmitry     B     91              1  0.92
```

- `min`: ties share the best position, next rank skips (1, 1, 3) like sports rankings.
- `dense`: no gaps (1, 1, 2).
- `first`: ties broken by order in the data.
- `average`: ties share the average (1.5, 1.5).
- `groupby(...).rank()` ranks within groups (top seller per region).

## The index and sorting

`sort_index()` sorts by the index (useful after grouping or setting a date index). After sorting or filtering, the index keeps original labels: use `reset_index(drop=True)` when you want fresh 0..n positions, for example before exporting or when using `iloc` thinking of row numbers.

## Common mistakes

- **Forgetting `ascending=False`** for "top" lists.
- **Unclear tie handling** in rankings that people care about (prizes, bonuses).
- **Missing values** sorted unexpectedly or ranked as `NaN` without noticing.
- **Assuming the index is 0..n** after sorting.
- **Sorting text numbers** ("10" before "9") because of a wrong dtype.

## Try it

Find the two best scores per group, breaking ties by fewer minutes.

Possible answer: `results.sort_values(["score", "minutes"], ascending=[False, True]).groupby("group").head(2)`, which keeps the first two rows of each group in the sorted order (missing scores sort last and are excluded unless a group has fewer than two scores).

## Summary

- `sort_values` sorts by one or more columns with per-column directions and `na_position`.
- `nlargest`/`nsmallest` give top lists; `rank` with an explicit `method` handles ties; `groupby().rank()` ranks within groups.
- Keep track of the index after sorting; reset it when you need positions.

## Key terms

- **sort_values:** Sorts rows by column values.
- **rank:** Assigns ranking positions to values.
- **Tie-breaking method:** How equal values are ranked (min, dense, first, average).
- **Percentile rank:** The proportion of values at or below a value.
- **reset_index:** Replaces the index with a default range.
