---
title: Find groups and look at them
kind: homework
submit: [link, text]
points: 15
minutes: 50
---

## Task

Use the wine dataset, but **pretend you don't have the labels**: cluster only the 13 features.

1. Standardise the features.
2. Run k-means (`n_init=10`, `random_state=0`) for k = 2 to 8. Report the inertia and the silhouette score for each k, and choose k with both, explaining your choice.
3. For your chosen k, describe each cluster: its size and the average of three features you find interesting (on the original, unscaled values).
4. Reduce the standardised data to 2 components with PCA and make a scatter plot coloured by cluster. Save it as an image, upload it (for example to GitHub), and include the link. How much of the variation do the 2 components keep?
5. **Now** compare your clusters with the real grower labels using `pd.crosstab(labels, y)`. How well do the clusters match the growers? Remember that cluster numbers are arbitrary.
6. In 3–4 sentences: if you hadn't had the labels, what would you have been able to say about these clusters, and what would you **not** have been able to claim?

## What to hand in

Your code, the table from step 2, the cluster descriptions, the plot link and your answers to steps 5 and 6, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Scaling, k-means runs, inertia and silhouette for k = 2–8 | 4 |
| A justified choice of k | 2 |
| Clusters described with sizes and original-scale feature averages | 3 |
| PCA plot linked, with the explained variance stated | 3 |
| Honest comparison with the labels and a thoughtful answer to step 6 | 3 |
