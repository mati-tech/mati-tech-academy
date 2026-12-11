---
title: Clustering with k-means
module: 5
position: 2
minutes: 25
objectives:
  - Explain how k-means groups unlabelled data
  - Run k-means in scikit-learn on scaled data
  - Choose the number of clusters with inertia and the silhouette score
  - Interpret clusters carefully and know k-means' limits
skills: [ml-unsupervised-learning]
sources:
  - title: "scikit-learn: Clustering: k-means"
    url: https://scikit-learn.org/stable/modules/clustering.html#k-means
  - title: "scikit-learn: Silhouette coefficient"
    url: https://scikit-learn.org/stable/modules/clustering.html#silhouette-coefficient
---

## Why this matters

Often you have lots of data and **no labels**: customer purchase histories, sensor readings, documents. **Clustering** finds groups of similar examples on its own, which helps you discover customer segments, organise documents, spot unusual behaviour, or simply understand your data before building other models. **k-means** is the classic clustering algorithm: simple, fast, and a good first tool.

## How k-means works

You choose the number of clusters, k. Then the algorithm repeats two steps:

1. **Assign** each example to the nearest cluster centre (the **centroid**).
2. **Move** each centroid to the average of the examples assigned to it.

It starts from random centroids and repeats until the assignments stop changing. The result: k groups, each described by its centroid. k-means tries to make the total squared distance from each example to its centroid, called the **inertia**, as small as possible.

Because it uses distances, **scale your features first**, exactly as with k-NN.

## An example: customer segments

Made-up data for 120 customers of a shop: visits per month and average spend per visit. We generated three groups (occasional buyers, regulars, big spenders), but k-means doesn't know that.

```python
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# Customers: [visits per month, average spend in rubles] (made-up)
rng = np.random.default_rng(0)
casual = rng.normal([2, 800], [1, 200], size=(50, 2))
regular = rng.normal([8, 1500], [2, 300], size=(50, 2))
big = rng.normal([4, 6000], [1, 800], size=(20, 2))
X = np.vstack([casual, regular, big])
Xs = StandardScaler().fit_transform(X)

for k in (2, 3, 4, 5):
    km = KMeans(n_clusters=k, n_init=10, random_state=0).fit(Xs)
    print(k, round(km.inertia_, 1))

km = KMeans(n_clusters=3, n_init=10, random_state=0).fit(Xs)
for c in range(3):
    members = X[km.labels_ == c]
    print(c, len(members), members.mean(axis=0).round().astype(int).tolist())
```

```text
2 127.7
3 29.3
4 20.7
5 15.9
0 57 [2, 923]
1 20 [4, 6055]
2 43 [8, 1501]
```

- `n_init=10` runs k-means 10 times from different random starts and keeps the best result, because a single run can get stuck in a poor solution. `random_state` makes it reproducible.
- `km.labels_` gives each customer's cluster number. The numbers themselves (0, 1, 2) mean nothing; you interpret clusters by looking at them.
- With k = 3, the clusters match our three groups well: about 2 visits and 900 rubles (occasional buyers), about 4 visits and 6,000 rubles (big spenders), about 8 visits and 1,500 rubles (regulars). The sizes (57, 20, 43) aren't exactly the 50, 20, 50 we generated: some occasional and regular customers overlap, and k-means put the boundary in a slightly different place. Real groups rarely have sharp edges.

## How many clusters?

Inertia always falls as k grows (with as many clusters as customers, it would be zero), so you can't just minimise it. Two common guides:

- **The elbow method:** look for the k where inertia stops falling quickly. Here it drops from 127.7 to 29.3 between k = 2 and k = 3, then only slowly. The "elbow" is at 3.
- **The silhouette score** measures, for each example, how much closer it is to its own cluster than to the next nearest one, averaged over all examples. It ranges from −1 to 1; higher means better-separated clusters.

```python
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(0)
casual = rng.normal([2, 800], [1, 200], size=(50, 2))
regular = rng.normal([8, 1500], [2, 300], size=(50, 2))
big = rng.normal([4, 6000], [1, 800], size=(20, 2))
Xs = StandardScaler().fit_transform(np.vstack([casual, regular, big]))
for k in (2, 3, 4, 5):
    labels = KMeans(n_clusters=k, n_init=10, random_state=0).fit_predict(Xs)
    print(k, round(silhouette_score(Xs, labels), 3))
```

```text
2 0.578
3 0.702
4 0.621
5 0.587
```

k = 3 has the highest silhouette score, agreeing with the elbow. With real data, the signals are often less clear. The final choice should also make **business sense**: three segments the marketing team can actually act on beat seven segments nobody can tell apart.

## Interpreting clusters honestly

- **Clusters are always found.** k-means divides any data into k groups, even random noise. Check that the groups are stable (rerun with other seeds, or on a subset) and meaningful (do their averages differ in ways that matter?).
- **Describe each cluster** with feature averages or typical examples, and give it a name only after looking.
- **k-means assumes round, similar-sized blobs.** It struggles with long, curved or very unequal clusters. Other algorithms (DBSCAN, agglomerative clustering, Gaussian mixtures in scikit-learn) handle other shapes.
- **Clusters aren't labels.** If you have real labels, use supervised learning; clustering doesn't optimise for predicting them.

## Common mistakes

- **Not scaling features.** Spend in rubles would dominate visits per month.
- **Choosing k by inertia alone.** It always prefers more clusters.
- **Reading meaning into cluster numbers.** Interpret by inspecting members.
- **Trusting one run.** Use `n_init` and check stability.

## Try it

1. Why must the spend and visits features be scaled before k-means?
2. Inertia for k = 1 to 6 is 400, 180, 90, 80, 72, 66. Where is the elbow?

Possible answers: 1. Spend is in hundreds or thousands while visits are under 15, so unscaled distances would depend almost only on spend. 2. At k = 3: the big drops end there (180 to 90), after which improvements are small.

## Summary

- k-means alternates between assigning examples to the nearest centroid and moving centroids to the mean; it minimises inertia.
- Scale features first; use `n_init` and `random_state`.
- Choose k with the elbow in inertia, the silhouette score and common sense.
- Clusters always appear; check that they're stable and meaningful, and remember k-means prefers round, similar-sized groups.

## Key terms

- **Clustering:** Grouping similar examples without labels.
- **k-means:** A clustering algorithm that represents each cluster by its mean (centroid).
- **Centroid:** The centre (average) of a cluster.
- **Inertia:** The sum of squared distances from examples to their cluster centroids.
- **Silhouette score:** A measure of how well separated clusters are, from −1 to 1.
