---
title: Overfitting and regularisation
module: 3
position: 1
minutes: 30
objectives:
  - Read training and validation learning curves
  - Tell underfitting from overfitting
  - Apply weight decay, dropout, data augmentation and early stopping
  - Choose regularisation strength with a validation set
skills: [pytorch-training]
sources:
  - title: "Dive into Deep Learning: Weight decay"
    url: https://d2l.ai/chapter_linear-regression/weight-decay.html
  - title: "Dive into Deep Learning: Dropout"
    url: https://d2l.ai/chapter_multilayer-perceptrons/dropout.html
  - title: "PyTorch documentation: torch.nn.Dropout"
    url: https://docs.pytorch.org/docs/stable/generated/torch.nn.Dropout.html
---

## Why this matters

Neural networks have so many parameters that they can memorise their training data, noise included. A model that scores 100% on training data and poorly on new data is useless. Recognising overfitting from learning curves, and knowing the standard remedies, is a daily skill in deep learning.

## Learning curves

Plot training and validation loss per epoch:

| Pattern | Diagnosis | What to try |
| --- | --- | --- |
| Both high and flat | **Underfitting**: model too simple, too little training, learning rate wrong | Bigger model, train longer, tune the learning rate |
| Training falls, validation falls then **rises** | **Overfitting** after the turning point | Regularisation, more data, augmentation, early stopping |
| Both low and close | Good fit | Done, or try a bigger model for more |
| Validation much better than training | Usually dropout or augmentation active only in training, or a data leak | Check the data split |

## Regularisation in action: weight decay

**Weight decay** (L2 regularisation) adds a penalty proportional to the squared weights, pushing the network towards smaller weights and smoother functions. Here a large network (two hidden layers of 200 neurons) trains on only 60 noisy points, with scikit-learn's MLP, whose `alpha` is the weight decay:

```python
import warnings
from sklearn.datasets import make_moons
from sklearn.exceptions import ConvergenceWarning
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier

warnings.filterwarnings("ignore", category=ConvergenceWarning)
X, y = make_moons(n_samples=120, noise=0.35, random_state=1)        # small, noisy dataset
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.5, random_state=1)

for alpha in [0.0, 0.01, 1.0, 10.0]:                                # alpha = L2 weight decay
    model = MLPClassifier(hidden_layer_sizes=(200, 200), alpha=alpha,
                          max_iter=3000, random_state=0).fit(X_train, y_train)
    print(f"weight decay {alpha:5}:  train {model.score(X_train, y_train):.2f}  test {model.score(X_test, y_test):.2f}")
```

Output:

```text
weight decay   0.0:  train 1.00  test 0.82
weight decay  0.01:  train 1.00  test 0.78
weight decay   1.0:  train 0.88  test 0.87
weight decay  10.0:  train 0.58  test 0.42
```

Without regularisation the network fits every training point (100%) but generalises worse. A moderate penalty (1.0) lowers training accuracy and **raises** test accuracy. Too strong (10.0) and the model underfits. The right strength is found with a **validation set**, never the test set. (With only 60 test points, these numbers are noisy: treat them as an illustration.)

In PyTorch, weight decay is an optimiser setting: `torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=0.01)`. Use **AdamW**, whose weight decay is implemented correctly for Adam.

## Dropout

**Dropout** randomly sets a fraction of activations to zero during training, so the network can't rely on any single neuron:

```python
nn.Sequential(
    nn.Linear(784, 256), nn.ReLU(), nn.Dropout(p=0.3),
    nn.Linear(256, 10),
)
```

During training each activation is dropped with probability p (and the rest scaled up); in `model.eval()` mode dropout does nothing. Typical p: 0.1–0.5.

## Data augmentation

For images, audio and text, create varied versions of training examples: flips, crops, small rotations, colour changes, noise (lesson 4.2). The model sees "new" data each epoch, which is one of the most effective remedies for overfitting. Only augment training data, and only in ways that keep the label correct (a flipped "6" isn't a "9").

## Early stopping

Keep the checkpoint with the best validation loss and stop when it hasn't improved for some epochs (lesson 2.3). Simple and almost always worth doing.

## More data, simpler models, pretrained models

- **More (real) data** beats every trick.
- **A smaller model** can generalise better on small datasets.
- **Transfer learning** (lesson 4.3): start from a model pretrained on millions of examples.

## Common mistakes

- **Tuning on the test set**, so the reported score is optimistic.
- **Forgetting `model.eval()`**, so dropout stays active during validation.
- **Augmentations that change the meaning** of examples.
- **Regularising an underfitting model**, making it worse.

## Try it

1. Training loss 0.05, validation loss 0.9 and rising. What's happening and what three things would you try?
2. Why must the regularisation strength be chosen on a validation set rather than the test set?

Possible answers: 1. Overfitting. Try early stopping at the best validation epoch, add weight decay or dropout, use data augmentation or more data (or a smaller or pretrained model). 2. If you choose it by test performance, the test set becomes part of training decisions and no longer gives an honest estimate of performance on new data.

## Summary

- Learning curves show underfitting (both high) and overfitting (validation rising while training falls).
- Weight decay, dropout, augmentation and early stopping reduce overfitting; tune their strength on validation data.
- More data, smaller or pretrained models also help.

## Key terms

- **Underfitting / overfitting:** Too simple to capture the pattern / fitting noise in the training data.
- **Weight decay:** A penalty on large weights (L2 regularisation).
- **Dropout:** Randomly zeroing activations during training.
- **Data augmentation:** Creating varied training examples by label-preserving transformations.
- **Early stopping:** Stopping training when validation performance stops improving.
