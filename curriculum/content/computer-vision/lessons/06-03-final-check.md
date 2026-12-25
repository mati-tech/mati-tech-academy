---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Plan a vision project from a brief
  - Show the course outcomes in a final quiz
skills: [image-processing, visual-recognition-models, vision-systems-deployment]
sources:
  - title: "Richard Szeliski: Computer Vision: Algorithms and Applications (2nd ed.)"
    url: https://szeliski.org/Book/
  - title: "Stanford CS231n: Deep learning for computer vision"
    url: https://cs231n.github.io/
---

## You've reached the end

You can now build vision systems: treat images as arrays and avoid overflow and channel-order traps; use colour spaces and histograms; filter and denoise with convolution; detect edges, corners and features and match them; threshold, clean and measure objects; estimate homographies robustly with RANSAC and rectify images; train classical classifiers and read confusion matrices; reason about CNN shapes, parameters and training; fine-tune pretrained models with sensible augmentation and no leakage; detect objects with IoU and NMS; segment and measure masks with IoU and Dice; compute optical flow and track objects; calibrate cameras and estimate stereo depth; evaluate with precision, recall, AP and slices; deploy fast, quantised models and monitor drift; design an inspection system from business costs; and handle privacy and bias responsibly.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Images and pixels | Manipulate images, use colour spaces, filter |
| 2. Classical vision | Find features, segment and measure, estimate transforms |
| 3. Learning to see | Train classifiers, understand CNNs, fine-tune with augmentation |
| 4. Detection, segmentation, video | Detect, segment and track objects |
| 5. Cameras, evaluation, deployment | Calibrate, evaluate honestly, deploy and monitor |
| 6. Putting it together | Build a costed inspection system responsibly |

## Planning a vision project

For any new brief, write down: the decision the system supports and the cost of each error; imaging (camera, lens, lighting, resolution in units per pixel); whether a classical method suffices; data plan (collection, annotation rules, splits by group); baseline and model choice; evaluation (metrics, slices, thresholds from costs); deployment target and latency budget; monitoring; privacy and fairness review.

## Where to go next

- **Courses here:** Deep Learning, Machine Learning Foundations, Mathematics for Machine Learning, Embedded Systems Programming, IoT Systems and Edge Computing, Building Applications with LLMs (for vision-language models).
- **Coming later:** Computer graphics and rendering, Parallel and high-performance computing.
- **Practice:** a Kaggle vision competition, the MVTec AD anomaly benchmark, or a small project with your phone camera.
- **Reading:** Szeliski's *Computer Vision: Algorithms and Applications*, CS231n notes, Hartley and Zisserman's *Multiple View Geometry* for 3-D.

## Key terms

- **Convolution:** Sliding a kernel over an image.
- **Homography:** A projective transform between views of a plane.
- **Transfer learning:** Adapting a pretrained model.
- **IoU:** Intersection over union.
- **Average precision:** Area under the precision–recall curve.
- **Calibration:** Measuring a camera's intrinsics and distortion.
