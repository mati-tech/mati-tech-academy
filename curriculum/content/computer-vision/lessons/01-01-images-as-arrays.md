---
title: Images as arrays
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Represent images as NumPy arrays
  - Load, crop, resize and save images
  - Explain resolution, bit depth and channels
skills: [image-processing]
sources:
  - title: "OpenCV: Getting started with images"
    url: https://docs.opencv.org/4.x/db/deb/tutorial_display_image.html
  - title: "scikit-image: A crash course on NumPy for images"
    url: https://scikit-image.org/docs/stable/user_guide/numpy_images.html
  - title: "Richard Szeliski: Computer Vision: Algorithms and Applications (2nd ed.)"
    url: https://szeliski.org/Book/
---

## Why this matters

Computer vision powers phone cameras that blur backgrounds, factory systems that reject faulty parts, medical tools that highlight tumours in scans, cars that keep their lane, and apps that read text from photos. All of them start from the same thing: to a computer, an image is just a grid of numbers. Once you're comfortable treating images as arrays, every technique in this course (filters, features, neural networks) becomes arithmetic on those arrays.

## Pixels, channels and bit depth

- A **greyscale** image is a 2-D array of shape `(height, width)`; each value is brightness.
- A **colour** image is 3-D: `(height, width, channels)`, usually 3 channels (red, green, blue), sometimes 4 with alpha (transparency).
- **Bit depth**: most images use 8 bits per channel (`uint8`, values 0–255); medical, scientific and HDR images often use 16-bit integers or floats.
- **Resolution** is the number of pixels (for example 1920 × 1080); it limits the smallest detail you can see.
- Coordinates: `image[row, column]`, so `y` comes first. The origin is the **top-left** corner.

```python
import numpy as np
from skimage import data

img = data.astronaut()                        # a sample photo bundled with scikit-image
print("shape:", img.shape, "dtype:", img.dtype, "min/max:", img.min(), img.max())
print("pixel at row 100, col 200 (R, G, B):", img[100, 200])
print("memory:", img.nbytes / 1024, "KiB")

grey = data.camera()
print("\ngreyscale shape:", grey.shape, "mean brightness:", round(grey.mean(), 1))
print("top-left 4x6 block:\n", grey[:4, :6])
```

```text
shape: (512, 512, 3) dtype: uint8 min/max: 0 255
pixel at row 100, col 200 (R, G, B): [81 57 17]
memory: 768.0 KiB

greyscale shape: (512, 512) mean brightness: 129.1
top-left 4x6 block:
 [[200 200 200 200 199 200]
 [200 199 199 200 199 200]
 [199 199 199 200 200 200]
 [200 200 199 199 199 199]]
```

## Basic operations are array operations

```python
import numpy as np, cv2
from skimage import data

img = data.astronaut()
crop = img[30:230, 150:330]                   # rows 30-229, columns 150-329
print("crop:", crop.shape)

small = cv2.resize(img, (128, 128), interpolation=cv2.INTER_AREA)   # cv2 uses (width, height)
print("resized:", small.shape)

flipped = img[:, ::-1]                        # mirror horizontally
brighter = np.clip(img.astype(np.int16) + 60, 0, 255).astype(np.uint8)   # avoid uint8 wrap-around
print("mean brightness before/after:", round(img.mean(), 1), round(brighter.mean(), 1))

print("without clipping, 250 + 60 wraps to:", (np.array([250], np.uint8) + np.uint8(60))[0])

bgr = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)    # OpenCV stores colour as BGR
cv2.imwrite("/tmp/astronaut.png", bgr)
back = cv2.imread("/tmp/astronaut.png")
print("saved and reloaded as BGR:", back.shape, "same pixels:", np.array_equal(back, bgr))
```

```text
crop: (200, 180, 3)
resized: (128, 128, 3)
mean brightness before/after: 114.6 170.0
without clipping, 250 + 60 wraps to: 54
saved and reloaded as BGR: (512, 512, 3) same pixels: True
```

Two traps appear immediately: **uint8 overflow** (250 + 60 wraps around to 54 instead of saturating) and **channel order** (OpenCV uses BGR, most other libraries RGB). Convert to a wider type or float before arithmetic, and convert channel order at library boundaries.

## Interpolation when resizing

Shrinking discards pixels, enlarging invents them. `INTER_AREA` is good for shrinking (averages pixels, avoids aliasing); `INTER_LINEAR` or `INTER_CUBIC` for enlarging; `INTER_NEAREST` for label masks, where you must not create in-between label values.

## Common mistakes

- **Swapping x and y**: `img[x, y]` instead of `img[y, x]`.
- **uint8 overflow** in arithmetic.
- **RGB/BGR confusion** between OpenCV and other libraries or models.
- **Resizing masks with interpolation** that creates invalid labels.
- **Assuming 0–255** when an image is float 0–1 or 16-bit.

## Try it

A 4000 × 3000 RGB photo stored as uint8: how many bytes in memory? If you convert it to float32 for processing, how many? Why might a pipeline resize it before running a model?

Possible answer: 4000 × 3000 × 3 = 36,000,000 bytes (about 34 MiB); as float32, four times that, 144,000,000 bytes (about 137 MiB). Models usually expect a fixed, smaller input (for example 224 × 224 or 640 × 640); processing full resolution would be slow and memory-hungry, though small details may need tiling instead of shrinking.

## Summary

- Images are NumPy arrays: `(H, W)` greyscale or `(H, W, C)` colour, typically uint8 0–255, indexed `[row, column]` from the top-left.
- Cropping, flipping and brightness are array slicing and arithmetic; watch for overflow and BGR versus RGB.
- Choose interpolation by purpose: area for shrinking, linear or cubic for enlarging, nearest for masks.

## Key terms

- **Pixel:** One element of the image grid.
- **Channel:** One colour component (R, G, B, alpha).
- **Bit depth:** Bits used per channel value.
- **Resolution:** Number of pixels in each dimension.
- **Interpolation:** Estimating pixel values when resizing or transforming.
