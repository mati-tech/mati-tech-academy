---
title: Path tracing and global illumination
module: 5
position: 2
minutes: 40
objectives:
  - Explain the rendering equation
  - Estimate lighting with Monte Carlo sampling
  - Reduce noise
skills: [ray-tracing-rendering]
sources:
  - title: "Kajiya (1986): The rendering equation"
    url: https://dl.acm.org/doi/10.1145/15886.15902
  - title: "Pharr, Jakob and Humphreys: Physically Based Rendering, Monte Carlo integration"
    url: https://pbr-book.org/4ed/Monte_Carlo_Integration
  - title: "Intel Open Image Denoise"
    url: https://www.openimagedenoise.org/
---

## Why this matters

Real light bounces: a red wall tints a white floor, sunlight through a window lights a whole room, a lampshade glows softly. This **indirect** or **global illumination** is a big part of why photographs look real and early computer graphics looked flat. **Path tracing** simulates it by following random light paths and averaging many of them. It's how Pixar, Weta and Blender's Cycles render, and with denoising and hardware ray tracing, it's now possible in real time for some games.

## The rendering equation

Kajiya's equation describes the light leaving a point x in direction ω₀:

`L₀(x, ω₀) = Lₑ(x, ω₀) + ∫ f(x, ωᵢ, ω₀) · Lᵢ(x, ωᵢ) · (n · ωᵢ) dωᵢ`

emitted light plus, integrated over all incoming directions, the BRDF (lesson 3.3) times incoming light times the cosine term. The incoming light is itself outgoing light from other surfaces, so the equation is recursive, with no closed-form solution for real scenes.

## Monte Carlo estimation

Estimate the integral by sampling random directions and averaging `f · Lᵢ · cos / pdf`. The estimate is correct on average (unbiased), and its **noise** (standard error) falls as 1/√N with N samples per pixel: four times the samples halves the noise.

```python
import numpy as np
rng = np.random.default_rng(1)
# a point on a white floor under a sky with a bright sun patch; true irradiance computed with many samples
def sky(cos_theta, phi):                       # incoming radiance by direction
    sun = (cos_theta > 0.95) & (np.abs(phi - 1.0) < 0.3)
    return np.where(sun, 40.0, 1.0)

def estimate(n, importance):
    if importance:                             # cosine-weighted directions: pdf = cos / pi
        u = rng.random(n); cos_t = np.sqrt(u); phi = rng.random(n) * 2 * np.pi
        return np.mean(sky(cos_t, phi) * np.pi)          # f*L*cos/pdf with Lambert f = 1/pi, times pi for irradiance
    cos_t = rng.random(n); phi = rng.random(n) * 2 * np.pi   # uniform hemisphere: pdf = 1 / (2 pi)
    return np.mean(sky(cos_t, phi) * cos_t * 2 * np.pi)

truth = np.mean([estimate(200_000, True) for _ in range(10)])
print(f"reference irradiance: {truth:.3f}")
print(f"{'samples':>8} {'uniform: rel. error':>20} {'cosine-weighted: rel. error':>28}")
for n in (4, 16, 64, 256, 1024):
    errs = {imp: np.std([estimate(n, imp) for _ in range(400)]) / truth for imp in (False, True)}
    print(f"{n:8} {errs[False]:19.1%} {errs[True]:27.1%}")
```

```text
reference irradiance: 4.284
 samples  uniform: rel. error  cosine-weighted: rel. error
       4              252.1%                      140.1%
      16               95.5%                       67.9%
      64               47.1%                       35.2%
     256               23.0%                       17.5%
    1024               12.3%                        8.8%
```

Noise halves each time the sample count quadruples, so clean images are expensive: hundreds or thousands of samples per pixel in film. Better sampling helps for the same cost: **importance sampling** (here, choosing directions in proportion to the cosine term) lowers the noise at every sample count. The remaining noise is high because most of the light comes from a small, bright sun patch that random directions rarely hit: exactly the case where sampling the light directly (next-event estimation, below) helps most.

## A path tracer in outline

For each pixel, repeat N times: shoot a camera ray; at each hit, add emitted light, sample a direction from the BRDF, multiply the path's **throughput** by f·cos/pdf, and continue; stop by **Russian roulette** (randomly terminating low-contribution paths, keeping the estimate unbiased) or a depth limit. **Next-event estimation** also samples lights directly at each hit, which hugely reduces noise from small bright lights, combined with BRDF sampling through **multiple importance sampling**.

## Fighting noise

- More samples (costly), better sampling (importance, MIS, low-discrepancy sequences such as Sobol).
- **Denoisers**: neural or filter-based (Intel Open Image Denoise, NVIDIA OptiX denoiser) turn a few samples per pixel into clean images using albedo and normal buffers.
- **Real-time reuse**: ReSTIR and temporal accumulation reuse samples across pixels and frames; hybrid renderers ray trace only selected effects.
- Biased but fast alternatives: irradiance caching, photon mapping, light probes and baked lightmaps in games.

## Common mistakes

- **Forgetting the pdf** in the estimator, biasing results.
- **Terminating paths deterministically** at shallow depth, darkening scenes.
- **Only BRDF sampling** with small lights (fireflies).
- **Too few samples** without denoising.
- **Comparing renderers** at equal samples rather than equal time.

## Try it

A path-traced frame at 64 samples per pixel shows noise with a standard error of 8%. How many samples for 2%? What else could you do?

Possible answer: noise ∝ 1/√N, so reducing it by 4× needs 16× the samples: 1,024 spp. Alternatives: importance sampling lights and BRDFs (with MIS), better sample sequences, and a denoiser, which can make 64 spp (or fewer) look clean for preview and many final uses.

## Summary

- The rendering equation sums emitted and reflected light over all incoming directions, recursively; path tracing estimates it with random paths.
- Monte Carlo noise falls as 1/√N; importance sampling, next-event estimation and MIS reduce noise at equal cost.
- Denoisers, sample reuse and hybrid techniques make path tracing practical, including in real time.

## Key terms

- **Global illumination:** Lighting including indirect bounces.
- **Rendering equation:** The integral equation for light transport.
- **Monte Carlo integration:** Estimating integrals by random sampling.
- **Importance sampling:** Sampling more where the integrand is large.
- **Russian roulette:** Random, unbiased path termination.
- **Denoiser:** A filter that removes Monte Carlo noise.
