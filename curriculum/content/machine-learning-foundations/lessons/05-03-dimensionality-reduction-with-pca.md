---
title: Dimensionality reduction with PCA
module: 5
position: 3
minutes: 25
objectives:
  - Explain what PCA does and why fewer features can help
  - Read the explained variance ratio to choose a number of components
  - Use PCA for visualisation and inside a model pipeline
  - Know PCA's trade-offs
skills: [ml-unsupervised-learning]
sources:
  - title: "scikit-learn: Decomposing signals in components: PCA"
    url: https://scikit-learn.org/stable/modules/decomposition.html#pca
  - title: "scikit-learn: Toy datasets (digits)"
    url: https://scikit-learn.org/stable/datasets/toy_dataset.html
---

## Why this matters

Datasets often have many features: 64 pixel values per small image, hundreds of survey answers, thousands of word counts. Many of them are redundant (neighbouring pixels have similar values) or mostly noise. **Principal component analysis** (PCA) rewrites the data with a small number of new features that keep most of the information. That lets you plot high-dimensional data in 2D, speed up models, and sometimes reduce noise.

## What PCA does

PCA finds new axes, called **principal components**, for your data:

- The first component is the direction along which the data **varies the most**.
- The second is the direction of most remaining variation, at right angles to the first.
- And so on, one component per original feature.

Each component is a **combination** of the original features. Keeping only the first few components describes each example with fewer numbers while losing as little variation as possible. (If you took the Linear Algebra for Computing course: PCA is the SVD of the centred data matrix. scikit-learn centres the data for you, but doesn't scale it, so standardise first when features have different units.)

## How much information do components keep?

The digits dataset has 1,797 images of handwritten digits, each 8 × 8 pixels, so 64 features:

```python
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA

digits = load_digits()
print(digits.data.shape)          # 1,797 images of 8x8 = 64 pixels
pca = PCA().fit(digits.data)
cum = pca.explained_variance_ratio_.cumsum()
for n in (2, 10, 20, 40):
    print(n, round(cum[n - 1], 3))
pca90 = PCA(n_components=0.9).fit(digits.data)
print(pca90.n_components_)
```

```text
(1797, 64)
2 0.285
10 0.738
20 0.894
40 0.988
21
```

`explained_variance_ratio_` gives each component's share of the total variation; `cumsum()` adds them up. So:

- 2 components keep 28.5% of the variation: enough for a rough picture, not for detail.
- 20 components keep 89.4%; 40 keep 98.8%.
- `PCA(n_components=0.9)` picks the smallest number of components that keeps at least 90%: 21 here. The other 43 dimensions together hold only 10% of the variation.

## Use 1: visualisation

You can't plot 64 dimensions, but you can plot the first two components: `X2 = PCA(n_components=2).fit_transform(digits.data)` gives each image two coordinates. Plotted with matplotlib and coloured by digit, images of the same digit tend to form clouds, with some overlap (2 components keep only 28.5% of the variation). It's a quick way to see whether classes are separable and to spot unusual examples. The plot shows the data's structure; it doesn't prove that a model will or won't work.

## Use 2: inside a model

PCA can go into a pipeline before a model. scikit-learn fits it on the training folds only, like any other preparation step:

```python
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_digits(return_X_y=True)
full = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
small = make_pipeline(StandardScaler(), PCA(n_components=20), LogisticRegression(max_iter=2000))
print(round(cross_val_score(full, X, y, cv=5).mean(), 3))
print(round(cross_val_score(small, X, y, cv=5).mean(), 3))
```

```text
0.92
0.899
```

With all 64 features, cross-validated accuracy is 92.0%; with only 20 components, 89.9%. Here PCA costs about 2 points of accuracy in exchange for a third of the features. Whether that's worth it depends on the situation: with very many features, slow models, or noisy features, PCA can make models faster and sometimes **better**; with already-small data like this, it often costs a little accuracy. As always, measure with cross-validation instead of assuming. (The number of components is a hyperparameter you can tune with `GridSearchCV`.)

## Trade-offs

- **Interpretability:** components are mixtures of all the original features, so "component 3" has no simple meaning. If you need to explain which features matter, PCA makes that harder.
- **Scale:** PCA is driven by variance, so features with large numbers dominate unless you standardise first.
- **Linear only:** PCA finds straight-line directions. Curved structure needs other methods (scikit-learn has several under "manifold learning", such as t-SNE, which is popular for visualisation).
- **Variation isn't always importance:** a low-variance direction can still be the one that separates the classes. PCA doesn't look at labels.

## Common mistakes

- **Fitting PCA on all data before splitting or cross-validating.** Put it in a pipeline.
- **Not standardising features with different units.**
- **Assuming PCA always improves models.** Measure it.
- **Reading too much into a 2D plot that keeps a small share of the variation.**

## Try it

1. A PCA on 50 features gives cumulative explained variance 0.55, 0.72, 0.83, 0.91, 0.95 for the first 5 components. How many components keep at least 90%?
2. Why should PCA be inside the pipeline when you cross-validate?

Possible answers: 1. Four (0.91). 2. PCA learns the component directions from data; fitting it on all data would let information from the test folds influence training, making scores optimistic.

## Summary

- PCA finds new axes (principal components) ordered by how much variation they capture; each is a combination of the original features.
- `explained_variance_ratio_` (and its cumulative sum) shows how many components you need; `PCA(n_components=0.9)` keeps 90%.
- Use PCA for 2D visualisation and as a pipeline step before a model; check with cross-validation whether it helps.
- Standardise first; components are hard to interpret and PCA ignores labels.

## Key terms

- **Dimensionality reduction:** Describing data with fewer features while keeping most of the information.
- **Principal component analysis (PCA):** A method that finds directions of greatest variation in data.
- **Principal component:** One of the new axes found by PCA.
- **Explained variance ratio:** The share of total variation captured by a component.
