---
title: Tensors and automatic differentiation
module: 2
position: 1
minutes: 30
objectives:
  - Create and manipulate PyTorch tensors
  - Move tensors between CPU and GPU
  - Compute gradients automatically with autograd
  - Explain the computational graph and when to disable gradient tracking
skills: [pytorch-training]
sources:
  - title: "PyTorch tutorial: Tensors"
    url: https://docs.pytorch.org/tutorials/beginner/basics/tensorqs_tutorial.html
  - title: "PyTorch tutorial: Automatic differentiation with torch.autograd"
    url: https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html
---

## Why this matters

In lesson 1.3 you wrote every gradient by hand. That doesn't scale to networks with hundreds of layers. PyTorch gives you **tensors** (NumPy-like arrays that can live on a GPU) and **autograd**, which records the operations you perform and computes all gradients automatically. These two features are the core of PyTorch.

## Tensors

```python
import torch

a = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
b = torch.ones(2, 2)
print(a.shape, a.dtype)          # torch.Size([2, 2]) torch.float32
print(a @ b)                     # matrix product
print(a * 2 + 1)                 # element-wise, broadcasting like NumPy
print(a.mean(), a.max(dim=1).values)
x = torch.randn(64, 3, 32, 32)   # a batch of 64 colour images, 32×32 pixels
print(x.view(64, -1).shape)      # flatten each image: torch.Size([64, 3072])
```

- Most NumPy operations have PyTorch equivalents; `torch.from_numpy(arr)` and `tensor.numpy()` convert (sharing memory on the CPU).
- The default floating type is `float32`, which is what deep learning normally uses.
- Images use the shape convention **(batch, channels, height, width)**.

## CPU and GPU

```python
device = "cuda" if torch.cuda.is_available() else "cpu"   # "mps" on Apple silicon Macs
x = x.to(device)
```

All tensors in one operation must be on the **same device**; mixing them raises an error ("Expected all tensors to be on the same device"). Models are moved the same way (`model.to(device)`, lesson 2.3).

## Autograd

Mark tensors that need gradients with `requires_grad=True`. PyTorch records every operation on them in a **computational graph**; `.backward()` runs backpropagation through it:

```python
import torch

x = torch.tensor(3.0, requires_grad=True)
y = x ** 2 + 2 * x            # y = x² + 2x
y.backward()                  # dy/dx = 2x + 2
print(x.grad)                 # tensor(8.)
```

For a tiny linear model and its loss:

```python
w = torch.randn(3, 1, requires_grad=True)
b = torch.zeros(1, requires_grad=True)
X = torch.randn(10, 3)
y = torch.randn(10, 1)

loss = ((X @ w + b - y) ** 2).mean()
loss.backward()
print(w.grad.shape, b.grad.shape)   # torch.Size([3, 1]) torch.Size([1])
```

`w.grad` now holds dloss/dw, exactly the gradient you'd derive by hand (Mathematics for ML, lesson 2.2).

## Three things to know

1. **Gradients accumulate.** Each `.backward()` *adds* to `.grad`. Training loops reset them every step (`optimizer.zero_grad()`, lesson 2.2).
2. **The graph is freed after `backward()`.** Build a new one on each forward pass (which happens naturally in a loop).
3. **Turn tracking off when you don't need it.** For evaluation and inference, wrap code in `with torch.no_grad():` (or `torch.inference_mode()`): faster and uses less memory. To update parameters by hand, do it inside `no_grad` too:

```python
with torch.no_grad():
    w -= 0.1 * w.grad
    b -= 0.1 * b.grad
w.grad.zero_(); b.grad.zero_()
```

`tensor.detach()` gives a copy of a tensor that's cut off from the graph, for example to log a value or convert it with `.item()` (for a single number) or `.cpu().numpy()`.

## Common mistakes

- **Mixing devices** (model on GPU, data on CPU).
- **Forgetting to zero gradients**, so they grow every step.
- **Calling `.numpy()` on a tensor that requires grad or lives on the GPU** (use `.detach().cpu().numpy()`).
- **Evaluating without `no_grad`**, wasting memory.
- **Integer tensors** where floats are needed (`torch.tensor([1, 2])` is `int64`).

## Try it

1. Use autograd to compute the derivative of f(x) = sin(x) · x² at x = 1, and compare with the formula cos(x)·x² + 2x·sin(x).
2. What does this print, and why? `x = torch.tensor(2.0, requires_grad=True); (x * x).backward(); (x * x).backward(); print(x.grad)`

Possible answers: 1. `x = torch.tensor(1.0, requires_grad=True); (torch.sin(x) * x**2).backward(); x.grad` gives about 2.2232, matching cos(1) + 2·sin(1) ≈ 0.5403 + 1.6829. 2. `tensor(8.)`: each backward adds 2x = 4, and gradients accumulate.

## Summary

- Tensors are GPU-capable arrays with NumPy-like operations; keep everything on one device.
- `requires_grad=True` records operations; `.backward()` fills `.grad` with gradients.
- Gradients accumulate: zero them each step. Use `no_grad()` for evaluation and manual updates.

## Key terms

- **Tensor:** A multi-dimensional array, PyTorch's basic data type.
- **Device:** Where a tensor lives: CPU, CUDA GPU or Apple MPS.
- **Autograd:** PyTorch's automatic differentiation engine.
- **Computational graph:** The recorded operations used to compute gradients.
- **no_grad:** A context that disables gradient tracking.
