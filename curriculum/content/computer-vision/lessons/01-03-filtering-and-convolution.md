---
title: Filtering and convolution
module: 1
position: 3
minutes: 35
objectives:
  - Apply convolution with kernels
  - Blur, sharpen and denoise images
  - Explain why convolution matters for CNNs
skills: [image-processing]
sources:
  - title: "OpenCV: Smoothing images"
    url: https://docs.opencv.org/4.x/d4/d13/tutorial_py_filtering.html
  - title: "Stanford CS231n: Convolutional networks"
    url: https://cs231n.github.io/convolutional-networks/
  - title: "Richard Szeliski: Computer Vision: Algorithms and Applications, chapter 3"
    url: https://szeliski.org/Book/
---

## Why this matters

Almost every vision pipeline filters images: to remove sensor noise before measuring, to blur before downsampling, to sharpen for display, to find edges. And **convolution**, the operation behind filtering, is exactly what the layers of a convolutional neural network do, except that the network learns its kernels instead of you choosing them. Understanding convolution by hand makes CNNs much less mysterious.

## Convolution

A **kernel** (a small matrix, for example 3 × 3) slides over the image; at each position, output = sum of kernel values times the pixels under them. (Strictly, convolution flips the kernel; image libraries and CNNs usually compute **correlation**, which is the same for symmetric kernels.)

```python
import numpy as np

def conv2d(img, k):
    kh, kw = k.shape; ph, pw = kh // 2, kw // 2
    padded = np.pad(img.astype(float), ((ph, ph), (pw, pw)), mode="edge")   # handle borders
    out = np.zeros(img.shape)
    for y in range(img.shape[0]):
        for x in range(img.shape[1]):
            out[y, x] = (padded[y:y + kh, x:x + kw] * k).sum()
    return out

img = np.array([[10, 10, 10, 10, 10],
                [10, 10, 10, 10, 10],
                [10, 10, 90, 10, 10],     # one bright noisy pixel
                [10, 10, 10, 200, 200],
                [10, 10, 10, 200, 200]])
box = np.ones((3, 3)) / 9
sobel_x = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]])
print("box blur:\n", conv2d(img, box).round(0).astype(int))
print("horizontal gradient (Sobel x):\n", conv2d(img, sobel_x).astype(int))
```

```text
box blur:
 [[ 10  10  10  10  10]
 [ 10  19  19  19  10]
 [ 10  19  40  61  73]
 [ 10  19  61 103 137]
 [ 10  10  73 137 200]]
horizontal gradient (Sobel x):
 [[  0   0   0   0   0]
 [  0  80   0 -80   0]
 [  0 160 190  30   0]
 [  0  80 570 490   0]
 [  0   0 760 760   0]]
```

The box blur spreads the noisy pixel out (and softens the edge of the bright square); the Sobel kernel responds strongly where brightness changes from left to right and is zero in flat areas.

## Common filters

| Filter | Kernel idea | Use |
|---|---|---|
| Box / mean | All equal | Fast blur |
| **Gaussian** | Bell-shaped weights, size set by σ | Smooth noise, anti-aliasing before downsampling |
| **Median** (not a convolution) | Middle value in the window | Salt-and-pepper noise, preserves edges |
| **Bilateral** | Weights by distance and intensity similarity | Smooths while keeping edges |
| Sharpen / unsharp mask | Original + amount × (original − blurred) | Enhance detail |
| Sobel / Scharr | Derivatives | Gradients and edges (lesson 2.1) |

## Comparing denoising filters

Add noise to a known image and measure how close each filter gets back, using **PSNR** (peak signal-to-noise ratio, higher is better):

```python
import numpy as np, cv2
from skimage import data

rng = np.random.default_rng(0)
clean = data.camera()
gauss_noisy = np.clip(clean + rng.normal(0, 20, clean.shape), 0, 255).astype(np.uint8)
sp_noisy = clean.copy()
mask = rng.random(clean.shape)
sp_noisy[mask < 0.03] = 0; sp_noisy[mask > 0.97] = 255             # 6% salt-and-pepper

def psnr(a, b):
    mse = np.mean((a.astype(float) - b.astype(float)) ** 2)
    return 10 * np.log10(255 ** 2 / mse)

filters = {
    "none": lambda im: im,
    "box 5x5": lambda im: cv2.blur(im, (5, 5)),
    "Gaussian 5x5": lambda im: cv2.GaussianBlur(im, (5, 5), 0),
    "median 3x3": lambda im: cv2.medianBlur(im, 3),
    "bilateral": lambda im: cv2.bilateralFilter(im, 7, 50, 7),
}
print(f"{'filter':14} {'Gaussian noise':>15} {'salt & pepper':>14}")
for name, f in filters.items():
    print(f"{name:14} {psnr(clean, f(gauss_noisy)):13.1f} dB {psnr(clean, f(sp_noisy)):12.1f} dB")
```

```text
filter          Gaussian noise  salt & pepper
none                    22.4 dB         17.0 dB
box 5x5                 26.2 dB         24.8 dB
Gaussian 5x5            27.9 dB         25.2 dB
median 3x3              27.0 dB         30.0 dB
bilateral               29.1 dB         17.6 dB
```

The median filter wins clearly on salt-and-pepper noise (30.0 dB, about 5 dB ahead of the Gaussian), because a few extreme pixels don't move the median. For Gaussian noise the bilateral filter is best (29.1 dB) because it smooths flat regions while keeping edges, but it barely helps with salt-and-pepper noise (17.6 dB): an extreme pixel isn't similar in intensity to its neighbours, so the bilateral filter leaves it alone. Match the filter to the noise. PSNR is a rough guide: it doesn't fully capture how sharp edges look, so inspect results visually too.

## From filters to CNNs

A CNN layer applies many kernels (say 64) to its input, adds a bias and an activation, and stacks the results as channels. Early layers learn kernels that look like edge and colour detectors, much like Sobel; deeper layers combine them into textures, parts and objects. Lesson 3.2 builds on this.

## Common mistakes

- **Ignoring borders** (padding mode changes results at edges).
- **Blurring too much** and destroying the details you need.
- **Downsampling without smoothing**, causing aliasing (moiré).
- **Computing on uint8** and overflowing in custom kernels.
- **Using mean filters on salt-and-pepper noise** instead of median.

## Try it

Write the 3 × 3 kernel for an unsharp mask with amount 1 using a box blur, and explain what it does.

Possible answer: sharpened = original + 1 × (original − blur) = 2 × original − blur. With a box blur this is the kernel with −1/9 everywhere except the centre, which is 2 − 1/9 = 17/9. It increases the difference between each pixel and its neighbours, so edges and fine details become more pronounced (and noise too).

## Summary

- Convolution slides a kernel over the image and sums products; borders need padding.
- Gaussian, median and bilateral filters denoise in different ways; median is best for salt-and-pepper noise; measure with PSNR and by eye.
- CNN layers are learned convolutions; hand-made filters like Sobel show what early layers learn.

## Key terms

- **Kernel:** A small matrix used in convolution.
- **Convolution / correlation:** Sliding a kernel over an image and summing products.
- **Gaussian blur:** Smoothing with bell-shaped weights.
- **Median filter:** Replacing each pixel with the median of its neighbourhood.
- **PSNR:** Peak signal-to-noise ratio, a fidelity measure in decibels.
- **Aliasing:** Artefacts from sampling too coarsely.
