---
title: Data, features and labels
module: 2
position: 1
minutes: 25
objectives:
  - Load a dataset into a pandas DataFrame and explore it
  - Separate the features X from the label y
  - Summarise features and compare them across classes
  - Recognise feature types and data-quality problems
skills: [ml-data-preparation]
sources:
  - title: "pandas: 10 minutes to pandas"
    url: https://pandas.pydata.org/docs/user_guide/10min.html
  - title: "scikit-learn: Toy datasets (wine)"
    url: https://scikit-learn.org/stable/datasets/toy_dataset.html
---

## Why this matters

A model can only be as good as its data. Experienced practitioners spend much of their time looking at data before modelling: what each column means, how values are distributed, what's missing, and what looks wrong. Ten minutes of exploring often saves days of confusing results. The standard tool for this in Python is **pandas**.

## Loading data into a DataFrame

A **DataFrame** is a table with named columns, like a spreadsheet in code. scikit-learn datasets can be loaded as one with `as_frame=True`; real projects usually read a file with `pd.read_csv("data.csv")`.

```python
from sklearn.datasets import load_wine

wine = load_wine(as_frame=True)
df = wine.frame
print(df.shape)
print(df.columns[:4].tolist(), "...", df.columns[-1])
print(df["target"].value_counts().sort_index())
print(df[["alcohol", "malic_acid", "proline"]].describe().round(2))
```

```text
(178, 14)
['alcohol', 'malic_acid', 'ash', 'alcalinity_of_ash'] ... target
target
0    59
1    71
2    48
Name: count, dtype: int64
       alcohol  malic_acid  proline
count   178.00      178.00   178.00
mean     13.00        2.34   746.89
std       0.81        1.12   314.91
min      11.03        0.74   278.00
25%      12.36        1.60   500.50
50%      13.05        1.87   673.50
75%      13.68        3.08   985.00
max      14.83        5.80  1680.00
```

What we learn:

- 178 wines, 14 columns: 13 chemical measurements plus `target`, the grower (class 0, 1 or 2).
- `value_counts()` shows the classes are reasonably **balanced** (59, 71, 48). Very unequal classes need special care (lesson 4.2).
- `describe()` gives, for each column: the count of non-missing values, the mean, the **standard deviation** (`std`, the typical distance from the mean), the minimum, the quartiles (25% of values are below the "25%" figure, and so on; "50%" is the median) and the maximum.
- Look at the scales: `alcohol` ranges from 11 to 15, `proline` from 278 to 1,680. That difference matters for models that use distances (you met this in the wine practice task) and is fixed by scaling (lesson 2.3).

## Features and label

Split the table into the inputs and the answer:

```python
from sklearn.datasets import load_wine

wine = load_wine(as_frame=True)
X = wine.frame.drop(columns="target")
y = wine.frame["target"]
print(X.shape, y.shape)
print(X.groupby(y)["alcohol"].mean().round(2))
print(X.isna().sum().sum())
```

```text
(178, 13) (178,)
target
0    13.74
1    12.28
2    13.15
Name: alcohol, dtype: float64
0
```

- `X` keeps the 13 feature columns; `y` is the label column.
- `groupby(y)` compares a feature across classes: class 1 wines have clearly lower alcohol on average. Features whose values differ between classes are the ones that help a model.
- `X.isna().sum().sum()` counts missing values in the whole table: none here. Real datasets almost always have some.

## Kinds of features

| Kind | Examples | What models need |
| --- | --- | --- |
| **Numerical** | age, price, alcohol % | Numbers are fine; often scaled |
| **Categorical** | city, plan type, colour | Converted to numbers, usually one-hot encoding (lesson 2.3) |
| **Ordinal** (ordered categories) | small/medium/large, rating 1–5 | Sometimes as numbers in order, sometimes as categories |
| **Text** | reviews, emails | Converted to numbers, such as word counts or embeddings |
| **Dates and times** | order date | Turned into useful parts: day of week, month, days since… |
| **Identifiers** | customer ID, row number | Usually **removed**: an ID has no meaning, and a model may find false patterns in it |

## What to look for when exploring

- **Missing values:** how many, in which columns, and **why**? (A missing "income" may mean the customer refused to answer, which can itself be informative.)
- **Impossible or suspicious values:** negative ages, a price of 0, a temperature of 999 used as a code for "unknown".
- **Duplicates:** the same example twice, which can leak between training and test sets.
- **The label:** is it reliable? Who decided it, and how? Errors in labels teach the model errors.
- **Class balance** for classification, and the **range** of the label for regression.
- **Columns that couldn't be known at prediction time** (lesson 6.1, data leakage). A column "refund issued" can't be used to predict whether an order will be refunded.

## Common mistakes

- **Modelling before looking.** Always run `shape`, `head()`, `describe()`, `isna().sum()` and `value_counts()` first.
- **Leaving the label inside X.** The model then "predicts" perfectly by copying it.
- **Keeping ID columns as features.**
- **Ignoring units and scales.**

## Try it

Using the wine DataFrame:

1. Which feature has the largest standard deviation?
2. Which class has the highest average `proline`?
3. How would you check the dataset for duplicate rows?

Possible answers: 1. `df.drop(columns="target").std().idxmax()` returns `proline`, whose numbers are by far the largest. 2. `X.groupby(y)["proline"].mean()` shows class 0. 3. `df.duplicated().sum()` counts rows identical to an earlier row.

## Summary

- pandas DataFrames hold tables with named columns; explore with `shape`, `describe()`, `value_counts()`, `groupby()` and `isna()`.
- Split the data into features `X` and the label `y`, and never leave the label in `X`.
- Features can be numerical, categorical, ordinal, text or dates; IDs are usually removed.
- Look for missing values, impossible values, duplicates, unreliable labels, class imbalance and information that wouldn't be available at prediction time.

## Key terms

- **DataFrame:** A pandas table with labelled columns.
- **Standard deviation:** A measure of how spread out values are around their mean.
- **Median:** The middle value when values are sorted.
- **Class balance:** How evenly examples are spread across the classes.
- **Categorical feature:** A feature whose values are names of categories.
